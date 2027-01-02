#!/usr/bin/env python3
"""Actual raw JVM classfile comparison: CP symbolic values incl bootstrap, instruction ordinals, handlers, verification frames."""
import collections,hashlib,io,json,pathlib,re,struct,sys,zipfile
def need(x,reason):
    if not x:raise AssertionError(reason)
class R:
    def __init__(self,b):self.b=bytes(b);self.p=0
    def take(self,n):
        need(n>=0 and self.p+n<=len(self.b),"truncated class/instruction")
        v=self.b[self.p:self.p+n];self.p+=n;return v
    def u1(self):return self.take(1)[0]
    def u2(self):return int.from_bytes(self.take(2),'big')
    def u4(self):return int.from_bytes(self.take(4),'big')
    def s2(self):return int.from_bytes(self.take(2),'big',signed=True)
    def s4(self):return int.from_bytes(self.take(4),'big',signed=True)
    def done(self):need(self.p==len(self.b),"trailing class/attribute bytes")
def h(b):return hashlib.sha256(b).hexdigest()
def digest(obj):return h(json.dumps(obj,sort_keys=True,separators=(',',':')).encode())
class CF:
    def __init__(self,b):
        r=R(b);need(r.u4()==0xcafebabe,'magic');self.minor=r.u2();self.major=r.u2();need(self.major==69,'Java25')
        n=r.u2();self.cp=[None]*n;i=1
        while i<n:
            tag=r.u1()
            if tag==1:v=(tag,r.take(r.u2()).hex())
            elif tag in (3,4):v=(tag,r.take(4).hex())
            elif tag in (5,6):v=(tag,r.take(8).hex())
            elif tag in (7,8,16,19,20):v=(tag,r.u2())
            elif tag in (9,10,11,12,17,18):v=(tag,r.u2(),r.u2())
            elif tag==15:v=(tag,r.u1(),r.u2())
            else:raise AssertionError(('CP tag',tag))
            self.cp[i]=v;i+=2 if tag in (5,6) else 1
        self.access=r.u2();self.this=r.u2();self.super=r.u2()
        self.interfaces=tuple(r.u2() for _ in range(r.u2()))
        self.fields=self.members(r)
        self.methods=self.members(r)
        self.attrs=self.attrs_of(r);r.done();self.boot=[]
        if 'BootstrapMethods' in self.attrs:
            q=R(self.attrs['BootstrapMethods'])
            self.boot=[(q.u2(),tuple(q.u2() for _ in range(q.u2()))) for _ in range(q.u2())];q.done()
        self.cache={}
    def utf(self,i):need(self.cp[i][0]==1,'UTF8 index');return bytes.fromhex(self.cp[i][1]).decode('utf-8')
    def attrs_of(self,r):
        a={}
        for _ in range(r.u2()):
            n=self.utf(r.u2());need(n not in a,('duplicate attribute',n));a[n]=r.take(r.u4())
        return a
    def members(self,r):
        m={}
        for _ in range(r.u2()):
            access=r.u2();name=self.utf(r.u2());desc=self.utf(r.u2());key=(name,desc);need(key not in m,'duplicate member')
            m[key]=(access,self.attrs_of(r))
        return m
    def canon(self,i,active=()):
        need(0<i<len(self.cp) and self.cp[i] is not None,('CP index',i))
        need(i not in active,'cyclic CP dynamic constant')
        if i in self.cache:return self.cache[i]
        t,*v=self.cp[i];call=lambda k:self.canon(k,active+(i,))
        if t in (1,3,4,5,6):a=(t,*v)
        elif t in (7,8,16,19,20):a=(t,call(v[0]))
        elif t in (9,10,11,12):a=(t,call(v[0]),call(v[1]))
        elif t==15:a=(t,v[0],call(v[1]))
        elif t in (17,18):
            need(v[0]<len(self.boot),'bootstrap index')
            b,args=self.boot[v[0]];a=(t,call(b),tuple(call(j) for j in args),call(v[1]))
        else:raise AssertionError(t)
        self.cache[i]=a;return a
    def object_type(self,i):
        need(self.cp[i][0]==7,'verification class type')
        return ('object',self.utf(self.cp[i][1]))
    def initial_locals(self,key,access):
        name,desc=key;loc=[]
        if not access&8:loc.append(('uninit-this',) if name=='<init>' else self.object_type(self.this))
        need(desc.startswith('('),'method desc');p=1
        while desc[p]!=')':
            k=desc[p]
            if k in 'BCISZ':loc.append(('int',));p+=1
            elif k in 'FDJ':
                loc.append(({'F':'float','D':'double','J':'long'}[k],));p+=1
            elif k=='L':
                e=desc.index(';',p);loc.append(('object',desc[p+1:e]));p=e+1
            elif k=='[':
                st=p
                while desc[p]=='[':p+=1
                if desc[p]=='L':p=desc.index(';',p)+1
                else:need(desc[p] in 'BCISZFDJ','array desc');p+=1
                loc.append(('object',desc[st:p]))
            else:raise AssertionError(('descriptor',desc))
        return loc
# Raw opcode decoder. No unknown/illegal opcodes accepted.
CP2=set(range(0xb2,0xb9))|{0xbb,0xbd,0xc0,0xc1}
BR2=set(range(0x99,0xa9))|{0xc6,0xc7}
FIXED1={0x10,0x15,0x16,0x17,0x18,0x19,0x36,0x37,0x38,0x39,0x3a,0xa9,0xbc}
FIXED2={0x11,0x84}
NOARGS=set(range(0x00,0x10))|set(range(0x1a,0x36))|set(range(0x3b,0x84))|set(range(0x85,0x99))|set(range(0xac,0xb2))|{0xbe,0xbf,0xc2,0xc3}
def insns(cf,code):
    r=R(code);out=[]
    while r.p<len(code):
        pos=r.p;op=r.u1();canonical=op;args=()
        if op==0x12:args=(cf.canon(r.u1()),);canonical='ldc'
        elif op==0x13:args=(cf.canon(r.u2()),);canonical='ldc'
        elif op==0x14:args=(cf.canon(r.u2()),)
        elif op in CP2:args=(cf.canon(r.u2()),)
        elif op in (0xb9,0xba):
            a=cf.canon(r.u2());x=r.u1();y=r.u1();need(y==0 and (op==0xb9 and x>0 or op==0xba and x==0),'invoke reserved bytes')
            args=(a,x,y)
        elif op==0xc5:
            a=cf.canon(r.u2());dim=r.u1();need(dim>0,'multianewarray dims');args=(a,dim)
        elif op in BR2:
            args=(('target',pos+r.s2()),)
            if op==0xa7:canonical='goto'
            elif op==0xa8:canonical='jsr'
        elif op in (0xc8,0xc9):
            args=(('target',pos+r.s4()),);canonical='goto' if op==0xc8 else 'jsr'
        elif op in (0xaa,0xab):
            pad=(-r.p)%4;need(r.take(pad)==bytes(pad),'switch padding')
            default=pos+r.s4()
            if op==0xaa:
                lo=r.s4();hi=r.s4();need(0<=hi-lo<100000,'tableswitch range')
                cases=tuple((k,('target',pos+r.s4())) for k in range(lo,hi+1))
            else:
                n=r.s4();need(0<=n<=100000,'lookupswitch pairs')
                cases=tuple((r.s4(),('target',pos+r.s4())) for _ in range(n));keys=[k for k,_ in cases]
                need(keys==sorted(set(keys)),'lookupswitch key order')
            args=(('target',default),cases)
        elif op==0xc4:
            sub=r.u1();need(sub in {0x15,0x16,0x17,0x18,0x19,0x36,0x37,0x38,0x39,0x3a,0x84,0xa9},'illegal wide')
            idx=r.u2();args=(sub,idx,r.s2()) if sub==0x84 else (sub,idx)
        elif op in FIXED1:args=(r.u1(),)
        elif op in FIXED2:args=(r.u2(),)
        elif op in NOARGS:pass
        else:raise AssertionError(('unhandled raw opcode',hex(op),pos))
        out.append((pos,op,canonical,args,code[pos:r.p].hex()))
    index={p:i for i,(p,*_) in enumerate(out)};index[len(code)]=len(out)
    def target(p,allow_end=False):
        need(p in index and (allow_end or p<len(code)),('target not instruction',p));return index[p]
    def normalize(x):
        if isinstance(x,tuple):
            if len(x)==2 and x[0]=='target':return ('target',target(x[1]))
            return tuple(normalize(y) for y in x)
        return x
    return out,[(c,normalize(a)) for _,_,c,a,_ in out],target
def semantic_stack(cf,raw,target,key,access):
    if raw is None:return None
    r=R(raw);prev=-1;loc=cf.initial_locals(key,access);out=[]
    def vtype():
        t=r.u1()
        if t in range(7):return ({0:'top',1:'int',2:'float',3:'double',4:'long',5:'null',6:'uninit-this'}[t],)
        if t==7:return cf.object_type(r.u2())
        if t==8:return ('uninit',target(r.u2()))
        raise AssertionError(('verification tag',t))
    for _ in range(r.u2()):
        tag=r.u1();stack=[]
        if tag<=63:delta=tag
        elif tag<=127:delta=tag-64;stack=[vtype()]
        elif tag==247:delta=r.u2();stack=[vtype()]
        elif 248<=tag<=250:
            delta=r.u2();n=251-tag;need(n<=len(loc),'chop locals');loc=loc[:-n]
        elif tag==251:delta=r.u2()
        elif 252<=tag<=254:delta=r.u2();loc=loc+[vtype() for _ in range(tag-251)]
        elif tag==255:
            delta=r.u2();loc=[vtype() for _ in range(r.u2())];stack=[vtype() for _ in range(r.u2())]
        else:raise AssertionError(('stackmap reserved tag',tag))
        prev+=delta+1;out.append((target(prev),tuple(loc),tuple(stack)))
    r.done();return out
def annotation(cf,r):
    typ=cf.canon(r.u2());pairs=[]
    for _ in range(r.u2()):pairs.append((cf.canon(r.u2()),element(cf,r)))
    return typ,tuple(pairs)
def element(cf,r):
    t=chr(r.u1())
    if t in 'BCDFIJSZsc':return t,cf.canon(r.u2())
    if t=='e':return t,cf.canon(r.u2()),cf.canon(r.u2())
    if t=='@':return t,annotation(cf,r)
    if t=='[':return t,tuple(element(cf,r) for _ in range(r.u2()))
    raise AssertionError(('annotation element',t))
def type_annotation(cf,r,target=None):
    t=r.u1()
    if t in (0x00,0x01,0x16):info=(r.u1(),)
    elif t in (0x10,0x17,0x42):info=(r.u2(),)
    elif t in (0x11,0x12):info=(r.u1(),r.u1())
    elif t in (0x13,0x14,0x15):info=()
    elif t in (0x40,0x41):
        need(target is not None,'code type annotation in declaration')
        info=[]
        for _ in range(r.u2()):
            p=r.u2();length=r.u2();idx=r.u2();info.append((target(p),target(p+length,True),idx))
    elif t in (0x43,0x44,0x45,0x46):
        need(target is not None,'code offset annotation in declaration');info=(target(r.u2()),)
    elif 0x47<=t<=0x4b:
        need(target is not None,'code type argument annotation in declaration');info=(target(r.u2()),r.u1())
    else:raise AssertionError(('type annotation target',t))
    path=tuple((r.u1(),r.u1()) for _ in range(r.u1()))
    return t,info,path,annotation(cf,r)
def type_annotations(cf,b,target=None):
    r=R(b);v=tuple(type_annotation(cf,r,target) for _ in range(r.u2()));r.done();return v
def method_metadata(cf,attrs):
    results={}
    for n,b in attrs.items():
        if n=='Code':continue
        r=R(b)
        if n=='Signature':v=cf.canon(r.u2())
        elif n=='Exceptions':v=tuple(cf.canon(r.u2()) for _ in range(r.u2()))
        elif n=='MethodParameters':
            v=[]
            for _ in range(r.u1()):
                i=r.u2();v.append((cf.canon(i) if i else None,r.u2()))
        elif n in ('RuntimeVisibleAnnotations','RuntimeInvisibleAnnotations'):
            v=tuple(annotation(cf,r) for _ in range(r.u2()))
        elif n in ('RuntimeVisibleParameterAnnotations','RuntimeInvisibleParameterAnnotations'):
            v=tuple(tuple(annotation(cf,r) for _ in range(r.u2())) for _ in range(r.u1()))
        elif n=='AnnotationDefault':v=element(cf,r)
        elif n in ('RuntimeVisibleTypeAnnotations','RuntimeInvisibleTypeAnnotations'):
            v=type_annotations(cf,b);r.take(len(b))
        elif n in ('Synthetic','Deprecated'):v=True
        else: # Do not silently normalize unimplemented metadata.
            v=('uninterpreted-bytes',b.hex());r.take(len(b))
        r.done();results[n]=v
    return results
def method(cf,key,value):
    access,attrs=value;sem={'access':access,'metadata':method_metadata(cf,attrs)}
    if 'Code' not in attrs:return sem,None,None
    r=R(attrs['Code']);stack=r.u2();locals_=r.u2();code=r.take(r.u4())
    raw,norm,target=insns(cf,code)
    handlers=[]
    for _ in range(r.u2()):
        start,end,handler,catch=r.u2(),r.u2(),r.u2(),r.u2();need(start<end,'empty exception range')
        handlers.append((target(start),target(end,True),target(handler),cf.canon(catch) if catch else None))
    nested=cf.attrs_of(r);r.done()
    sem.update({'maxStack':stack,'maxLocals':locals_,'instructions':norm,'handlers':handlers,'stackMap':semantic_stack(cf,nested.get('StackMapTable'),target,key,access)})
    # Debug variable/source tables are explicitly non-semantic. Unknown code attributes remain raw exact.
    sem['otherCodeAttributes']={n:(type_annotations(cf,b,target) if n in ('RuntimeVisibleTypeAnnotations','RuntimeInvisibleTypeAnnotations') else b.hex()) for n,b in nested.items() if n not in {'LineNumberTable','LocalVariableTable','LocalVariableTypeTable','StackMapTable'}}
    return sem,raw,code
P='org/powernukkitx/network/process/handler/LoginHandler'
def allowed(name,key):
    n,d=key
    return name==P+'.class' and (n in {'handle','validate','applyChain','completeLogin','offLoop','failLogin'} or n.startswith('lambda$offLoop$'))
def compare(a,b,name):
    x=CF(a);y=CF(b);same=[];changed=[];width=[];details={};bad=[]
    for key in sorted(set(x.methods)|set(y.methods)):
        l,lr,lb=method(x,key,x.methods[key]) if key in x.methods else (None,None,None)
        r,rr,rb=method(y,key,y.methods[key]) if key in y.methods else (None,None,None)
        label=key[0]+key[1]
        if l==r:
            same.append(label)
            if lb!=rb and lr is not None:
                widths=[{'index':i,'oldOpcode':hex(u[1]),'newOpcode':hex(v[1]),'oldPC':u[0],'newPC':v[0]} for i,(u,v) in enumerate(zip(lr,rr)) if u[1]!=v[1]]
                details[label]={'oldCodeSHA':h(lb),'newCodeSHA':h(rb),'oldCodeBytes':len(lb),'newCodeBytes':len(rb),'semanticSHA':digest(l),'widthOpcodeChanges':widths,'relocatedInstructionCount':sum(u[0]!=v[0] for u,v in zip(lr,rr)),'instructionCount':len(lr),'handlerCount':len(l['handlers']),'stackMapFrames':len(l['stackMap'] or [])}
        else:
            changed.append(label)
            if not allowed(name,key):
                delta={k:{'old':l.get(k),'new':r.get(k)} for k in set(l or {})|set(r or {}) if l is not None and r is not None and l.get(k)!=r.get(k)}
                # Compact first instruction difference for triage; retain all raw bytes in source archive.
                if 'instructions' in delta:
                    z=delta['instructions'];u=z['old'];v=z['new'];i=next((i for i,(a,b) in enumerate(zip(u,v)) if a!=b),min(len(u),len(v)))
                    delta['instructions']={'firstDiffOrdinal':i,'old':u[i:i+2],'new':v[i:i+2],'oldCount':len(u),'newCount':len(v)}
                bad.append({'method':label,'delta':delta})
    return {'same':same,'changed':changed,'unchangedRelocationDetails':details,'unallowed':bad}
def selftest():
    # Raw branch/handler ordinal renumbering and CP semantic constant, not actual fixture evidence.
    class D:
        def canon(self,i):return ('CONSTANT',) if i in (3,301) else ('OTHER',i)
    # iconst_0, ldc, ifeq -> return, return
    a=bytes([0x03,0x12,3,0x99,0,3,0xb1]);b=bytes([0x03,0x13,1,45,0x99,0,3,0xb1])
    ar,ac,at=insns(D(),a);br,bc,bt=insns(D(),b)
    need(ac==bc and at(6)==bt(7) and ar[1][1]!=br[1][1],'positive width relocation')
    for bad in [bytes([0x03,0x13,1,46,0x99,0,3,0xb1]),bytes([0x03,0x13,1,45,0x99,0,0,0xb1])]:
        need(insns(D(),bad)[1]!=ac,'negative CP/target semantic')
    print('RAW_CP_CONTRACT positive=1 negative=2')
def main():
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':selftest();return
    z=zipfile.ZipFile(sys.argv[1]);need(z.testzip() is None,'ZIP CRC');names=z.namelist()
    cap=next(n for n in names if n.endswith('/raw-capture/capture.json'));base=cap.rsplit('/',1)[0]+'/'
    manifest=json.loads(z.read(cap))
    for k,v in manifest.items():
        if not isinstance(v,dict):continue
        label,n=k.split('/',1);p=base+label+'/classes/'+n;q=base+label+'/javap/'+n+'.txt'
        bb=z.read(p);need(len(bb)==v['size'] and h(bb)==v['classSHA'] and h(z.read(q))==v['javapSHA'],('capture digest',k))
    old={n[len(base+'old/classes/'):]:z.read(n) for n in names if n.startswith(base+'old/classes/') and n.endswith('.class')}
    new={n[len(base+'new/classes/'):]:z.read(n) for n in names if n.startswith(base+'new/classes/') and n.endswith('.class')}
    selected=[n for n in old if n.startswith(P) or (n.startswith('NativeTerraOfflineSpawnProbe$') and not n.startswith('NativeTerraOfflineSpawnProbe$1'))]
    need(selected and all(n in new for n in selected),'retained class images')
    result={n:compare(old[n],new[n],n) for n in sorted(selected)}
    bad={n:v['unallowed'] for n,v in result.items() if v['unallowed']}
    main=result[P+'.class'];chain=next((k for k in main['same'] if k.startswith('validateChain(')),None)
    report={'artifactSHA':h(pathlib.Path(sys.argv[1]).read_bytes()),'selectedClasses':len(result),'sameMethods':sum(len(v['same']) for v in result.values()),'allowedChangedMethods':sum(len(v['changed']) for v in result.values()),'unallowed':bad,'validateChainExact':chain is not None,'validateChainRelocation':main['unchangedRelocationDetails'].get(chain),'classes':result,'nativeRun':False,'selected':False}
    print(json.dumps(report,indent=2,sort_keys=True))
    need(not bad and chain is not None,'raw semantic comparison red')
if __name__=='__main__':main()
