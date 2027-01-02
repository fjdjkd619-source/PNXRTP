#!/usr/bin/env python3
"""Read exact archived frozen JAR classes only; enumerate direct System.gc/Runtime.gc bytecode call sites."""
import hashlib,io,json,struct,sys,zipfile
from pathlib import Path
SHA=lambda b:hashlib.sha256(b).hexdigest()
def invocations(code):
    i=0
    two={0x10,0x12,0xa9,0xbc}|set(range(0x15,0x1a))|set(range(0x36,0x3b))
    three={0x11,0x13,0x14,0x84,0xbb,0xbd,0xc0,0xc1,0xc6,0xc7}|set(range(0x99,0xa9))|set(range(0xb2,0xb9))
    while i<len(code):
        op=code[i]
        if op in (0xb6,0xb7,0xb8,0xb9):yield i,op,int.from_bytes(code[i+1:i+3],'big')
        if op in two:n=2
        elif op in three:n=3
        elif op in (0xb9,0xba,0xc8,0xc9):n=5
        elif op==0xc5:n=4
        elif op==0xc4:n=6 if code[i+1]==0x84 else 4
        elif op in (0xaa,0xab):
            p=(i+4)//4*4
            if op==0xaa:lo,hi=struct.unpack_from('>ii',code,p+4);n=(p-i)+12+4*(hi-lo+1)
            else:count=struct.unpack_from('>i',code,p+4)[0];n=(p-i)+8+8*count
        else:n=1
        assert n>0 and i+n<=len(code),(i,op,n,len(code))
        i+=n
    assert i==len(code)
def class_calls(data,mode='gc'):
    if mode=='gc' and b'java/lang/System' not in data and b'java/lang/Runtime' not in data:return []
    if mode=='gc' and b'\x00\x02gc' not in data:return []
    f=io.BytesIO(data)
    def read(n):v=f.read(n);assert len(v)==n;return v
    def u1():return read(1)[0]
    def u2():return int.from_bytes(read(2),'big')
    def u4():return int.from_bytes(read(4),'big')
    assert read(4)==b'\xca\xfe\xba\xbe'
    read(4);count=u2();cp={};i=1
    while i<count:
        t=u1()
        if t==1:cp[i]=(t,read(u2()).decode('utf-8',errors='replace'))
        elif t in (3,4):cp[i]=(t,read(4))
        elif t in (5,6):cp[i]=(t,read(8));i+=1
        elif t in (7,8,16,19,20):cp[i]=(t,u2())
        elif t in (9,10,11,12,17,18):cp[i]=(t,u2(),u2())
        elif t==15:cp[i]=(t,u1(),u2())
        else:raise AssertionError(t)
        i+=1
    def utf(i):assert cp[i][0]==1;return cp[i][1]
    def cl(i):assert cp[i][0]==7;return utf(cp[i][1])
    refs={}
    for i,r in cp.items():
        if r[0] in (10,11):
            _,a,b=r;_,c,d=cp[b]
            refs[i]=(cl(a),utf(c),utf(d))
    targets={i:r for i,r in refs.items() if r[:2] in [('java/lang/System','gc'),('java/lang/Runtime','gc')] and r[2]=='()V'} if mode=='gc' else {i:r for i,r in refs.items() if r[:2]==('org/powernukkitx/Server$2','<init>') or r[1]=='scheduleDelayedTask' and 'ServerScheduler' in r[0]}
    if not targets:return []
    read(2);this=cl(u2());read(2);read(2*u2())
    def attrs():
        for _ in range(u2()):yield utf(u2()),read(u4())
    for _ in range(u2()):read(6);list(attrs())
    output=[]
    for _ in range(u2()):
        flags=u2();name=utf(u2());desc=utf(u2())
        for attr,body in attrs():
            if attr!='Code':continue
            n=struct.unpack_from('>I',body,4)[0];code=body[8:8+n]
            calls=list(invocations(code))
            for idx,op,target in calls:
                if target not in targets:continue
                neighbors=[(p,refs[k]) for p,o,k in calls if abs(p-idx)<=64 and k in refs]
                output.append({'class':this,'method':name,'descriptor':desc,'bytecodeOffset':idx,'target':targets[target],'opcode':op,'classSHA256':SHA(data),'nearInvocations':neighbors,'codeSHA256':SHA(code)})
                if mode!='gc':output[-1]['byteWindowHex']=code[max(0,idx-12):idx+35].hex()
    sources=[body for name,body in attrs() if name=='SourceFile']
    for d in output:
        if sources:d['sourceFile']=utf(int.from_bytes(sources[0],'big'))
    assert f.tell()==len(data)
    return output
def jar(b):
    z=zipfile.ZipFile(io.BytesIO(b));out=[]
    for p in z.namelist():
        if p.endswith('.class'):
            out+=class_calls(z.read(p))
    return {'sha256':SHA(b),'classCount':sum(p.endswith('.class') for p in z.namelist()),'calls':out}
if __name__=='__main__':
    outer=sys.stdin.buffer.read() if len(sys.argv)==1 else Path(sys.argv[1]).read_bytes()
    assert SHA(outer)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
    o=zipfile.ZipFile(io.BytesIO(outer));name=next(n for n in o.namelist() if n.endswith('PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip'))
    inner=o.read(name);assert SHA(inner)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
    z=zipfile.ZipFile(io.BytesIO(inner));result={}
    for name in ('powernukkitx.jar','plugins/PNX-Terra-1.0.0.jar'):
        b=z.read(name);result[name]=jar(b)
    assert result['powernukkitx.jar']['sha256']=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
    assert result['plugins/PNX-Terra-1.0.0.jar']['sha256']=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
    core=zipfile.ZipFile(io.BytesIO(z.read('powernukkitx.jar')))
    result['serverTickProcessorSchedule']=class_calls(core.read('org/powernukkitx/Server.class'),'schedule')
    print(json.dumps(result,sort_keys=True))
