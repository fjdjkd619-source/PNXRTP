"""Read-only LevelDB proof. snap <dir>: download r16persist/db into <dir>. show <dir>. diff <before> <after>.
Counts Bedrock keys: 9-byte (overworld) keys with tag 0x2c/0x76 = chunk version, 0x2f = subchunk."""
import sys,os,asyncio,struct,zlib,hashlib,collections
DB="/pnx.gen/worlds/r16persist/db"
def vi(b,p):
    r=s=0
    while 1:
        c=b[p];p+=1;r|=(c&127)<<s;s+=7
        if c<128:return r,p
def logrecs(b):
    out=b"";p=0
    while p+7<=len(b):
        left=32768-p%32768
        if left<7:p+=left;continue
        n,t=struct.unpack_from("<HB",b,p+4)
        if t==0:p+=left;continue
        d=b[p+7:p+7+n];p+=7+n
        if t==1:yield d
        elif t==2:out=d
        elif t==3:out+=d
        elif t==4:yield out+d
def batch(r):
    seq,n=struct.unpack_from("<QI",r);p=12
    for i in range(n):
        t=r[p];k,p=vi(r,p+1);key=r[p:p+k];p+=k;v=None
        if t:
            k,p=vi(r,p);v=r[p:p+k];p+=k
        yield key,seq+i,v
def block(b,o,n):
    d=b[o:o+n];t=b[o+n]
    if t==2:d=zlib.decompress(d)
    elif t==4:d=zlib.decompress(d,-15)
    elif t:raise ValueError(f"compression {t}")
    end=len(d)-4-4*struct.unpack("<I",d[-4:])[0];p=0;k=b""
    while p<end:
        s,p=vi(d,p);u,p=vi(d,p);l,p=vi(d,p);k=k[:s]+d[p:p+u];p+=u;yield k,d[p:p+l];p+=l
def table(b):
    f=b[-48:];_,p=vi(f,0);_,p=vi(f,p);o,p=vi(f,p);n,p=vi(f,p)
    for _,h in block(b,o,n):
        a,q=vi(h,0);c,q=vi(h,q)
        for k,v in block(b,a,c):
            x=struct.unpack("<Q",k[-8:])[0];yield k[:-8],x>>8,(v if x&255 else None)
def load(d):
    best={}
    for f in sorted(os.listdir(d)):
        b=open(f"{d}/{f}","rb").read()
        it=(x for r in logrecs(b) for x in batch(r)) if f.endswith(".log") else table(b) if f.endswith((".ldb",".sst")) else ()
        for k,s,v in it:
            if k not in best or s>best[k][0]:best[k]=(s,v)
    return {k:v for k,(s,v) in best.items() if v is not None}
def show(m):
    ch={k[:8] for k in m if len(k)==9 and k[8] in(0x2c,0x76)}
    print("keys",len(m),"chunks",len(ch),"subchunks",sum(len(k)==10 and k[8]==0x2f for k in m),"tags",collections.Counter(hex(k[8]) for k in m if len(k) in(9,10)).most_common(12))
    return ch
async def snap(d):
    import httpx
    from sdk.v2 import connect
    n=connect("nexuz_pnxrtp");S="/servers/bc1224dc";os.makedirs(d,exist_ok=True)
    fs=(await n.get(path=S+"/files/list",query_params={"directory":DB})).data["data"]
    async with httpx.AsyncClient(timeout=120) as h:
        for x in fs:
            f=x["attributes"]["name"]
            if not f.endswith((".log",".ldb",".sst")):continue
            r=(await n.get(path=S+"/files/download",query_params={"file":f"{DB}/{f}"})).data
            q=await h.get(r["attributes"]["url"]);q.raise_for_status()
            open(f"{d}/{f}","wb").write(q.content);print(f,len(q.content))
c,*a=sys.argv[1:]
if c=="snap":asyncio.run(snap(a[0]));show(load(a[0]))
elif c=="show":show(load(a[0]))
else:
    A,B=load(a[0]),load(a[1]);x,y=show(A),show(B)
    print("chunks lost",len(x-y),"added",len(y-x),"keys identical",sum(B.get(k)==v for k,v in A.items()),"changed",sum(k in B and B[k]!=v for k,v in A.items()),"missing",sum(k not in B for k in A))
