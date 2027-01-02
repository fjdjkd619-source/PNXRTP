#!/usr/bin/env python3
"""Stage782 deterministic raw ZIP splice. Exact record parser reused from Stage775b overlay_raw.py; build-only packaging proof."""
import hashlib,io,json,pathlib,struct,sys,zipfile,zlib
H=lambda b:hashlib.sha256(b).hexdigest()
def need(x,reason):
 if not x:raise AssertionError(reason)
def openzip(raw):
 z=zipfile.ZipFile(io.BytesIO(raw))
 need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'exact ZIP CRC/unique members')
 return z
def records(raw,z):
 # Explicitly reject ZIP64, multidisk, comment/trailer ambiguity.
 need(len(raw)>=22,'EOCD')
 e=struct.unpack_from('<4s4H2IH',raw,len(raw)-22);sig,disk,cd_disk,on_disk,count,cd_size,cd_offset,comment=e
 need(sig==b'PK\x05\x06' and disk==cd_disk==comment==0 and on_disk==count==len(z.namelist()) and cd_offset==z.start_dir and cd_offset+cd_size==len(raw)-22,'exact single disk EOCD')
 p=cd_offset;central={}
 for zi in z.infolist():
  f=struct.unpack_from('<4s6H3I5H2I',raw,p)
  sig,made,ver,flags,method,tm,dt,crc,csize,usize,nlen,xlen,clen,disknum,iattr,eattr,offset=f
  q=p+46+nlen+xlen+clen
  need(sig==b'PK\x01\x02' and disknum==0 and raw[p+46:p+46+nlen].decode('utf-8')==zi.filename and (flags,method,crc,csize,usize,offset,eattr,iattr)==(zi.flag_bits,zi.compress_type,zi.CRC,zi.compress_size,zi.file_size,zi.header_offset,zi.external_attr,zi.internal_attr),'central exact fields')
  central[zi.filename]=raw[p:q];p=q
 need(p==cd_offset+cd_size,'central exact length')
 local={}
 by=sorted(z.infolist(),key=lambda i:i.header_offset)
 need(by[0].header_offset==0,'no archive prefix')
 for i,zi in enumerate(by):
  p=zi.header_offset;q=by[i+1].header_offset if i+1<len(by) else cd_offset
  f=struct.unpack_from('<4s5H3I2H',raw,p)
  sig,ver,flags,method,tm,dt,crc,csize,usize,nlen,xlen=f
  start=p+30+nlen+xlen;end=start+zi.compress_size
  need(sig==b'PK\x03\x04' and raw[p+30:p+30+nlen].decode('utf-8')==zi.filename and (flags,method)==(zi.flag_bits,zi.compress_type) and end<=q,'local exact fields')
  trailer=raw[end:q]
  if flags&8:
   need((crc,csize,usize)==(0,0,0) and trailer==struct.pack('<4s3I',b'PK\x07\x08',zi.CRC,zi.compress_size,zi.file_size),'exact signed data descriptor')
  else:
   need((crc,csize,usize)==(zi.CRC,zi.compress_size,zi.file_size) and not trailer,'exact non-descriptor local')
  local[zi.filename]={'record':raw[p:q],'header':raw[p:start],'compressed':raw[start:end],'trailer':trailer,'offset':p}
 return central,local,raw[-22:]

def splice(old,changes,additions):
 a=openzip(old);ac,al,eo=records(old,a)
 names=a.namelist();nameSet=set(names)
 need(set(changes)<=nameSet and not(set(additions)&nameSet) and not(set(changes)&set(additions)),'target sets')
 # deterministic added-member metadata; no original member metadata altered.
 donor=io.BytesIO()
 with zipfile.ZipFile(donor,'w') as z:
  for n,b in sorted(additions.items()):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(i,b,compresslevel=6)
 if additions:
  d=openzip(donor.getvalue());dc,dl,_=records(donor.getvalue(),d)
 else:dc={};dl={}
 local={};central={};offsets={};output=bytearray()
 for n in [i.filename for i in sorted(a.infolist(),key=lambda i:i.header_offset)]+sorted(additions):
  offsets[n]=len(output)
  if n in changes:
   i=a.getinfo(n);body=changes[n];crc=zlib.crc32(body)&0xffffffff
   need(not(i.flag_bits&1) and i.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),'changed compression/encryption')
   if i.compress_type==zipfile.ZIP_STORED:comp=body
   else:
    q=zlib.compressobj(6,zlib.DEFLATED,-15);comp=q.compress(body)+q.flush()
    need(zlib.decompress(comp,-15)==body,'raw deflate exact')
   meta=(crc,len(comp),len(body));hdr=bytearray(al[n]['header'])
   if i.flag_bits&8:
    trailer=struct.pack('<4s3I',b'PK\x07\x08',*meta)
   else:
    struct.pack_into('<3I',hdr,14,*meta);trailer=b''
   local[n]=bytes(hdr)+comp+trailer
   cd=bytearray(ac[n]);struct.pack_into('<3I',cd,16,*meta);central[n]=cd
  elif n in additions:local[n]=dl[n]['record'];central[n]=bytearray(dc[n])
  else:local[n]=al[n]['record'];central[n]=bytearray(ac[n])
  output+=local[n]
 cdStart=len(output)
 allnames=names+sorted(additions)
 for n in allnames:
  struct.pack_into('<I',central[n],42,offsets[n]);output+=central[n]
 cdSize=len(output)-cdStart
 need(len(allnames)<65535 and cdStart<2**32 and cdSize<2**32,'nonZIP64 bounds')
 e=bytearray(eo);struct.pack_into('<HHII',e,8,len(allnames),len(allnames),cdSize,cdStart);output+=e
 out=bytes(output);b=openzip(out);bc,bl,be=records(out,b)
 need(b.namelist()==allnames and be==bytes(e),'final exact inventory+EOCD')
 attrs=('date_time','compress_type','create_system','create_version','external_attr','internal_attr','comment','extra','flag_bits','extract_version','reserved','volume')
 for n in allnames:
  need(bl[n]['record']==local[n] and bc[n]==bytes(central[n]),('candidate raw record exact',n))
  if n in additions:need(b.read(n)==additions[n],('added payload',n));continue
  x=a.getinfo(n);y=b.getinfo(n);need(all(getattr(x,k)==getattr(y,k) for k in attrs),('original member metadata',n))
  if n in changes:need(b.read(n)==changes[n],('changed payload',n))
  else:
   need(bl[n]['record']==al[n]['record'] and b.read(n)==a.read(n),('untouched raw local/payload',n))
   expected=bytearray(ac[n]);struct.pack_into('<I',expected,42,offsets[n]);need(bytes(expected)==bc[n],('untouched central relocation only',n))
 # Reverse using candidate's actual untouched local records and central entries with original offsets,
 # plus retained originals only for changed records. Added records omitted. Exact archive inverse.
 inv=bytearray()
 for i in sorted(a.infolist(),key=lambda i:i.header_offset):
  n=i.filename;need(len(inv)==i.header_offset,'inverse original local offset')
  inv+=al[n]['record'] if n in changes else bl[n]['record']
 need(len(inv)==a.start_dir,'inverse original central offset')
 for n in names:
  if n in changes:inv+=ac[n]
  else:
   cd=bytearray(bc[n]);struct.pack_into('<I',cd,42,al[n]['offset']);inv+=cd
 inv+=eo
 need(bytes(inv)==old,'exact raw original archive inverse')
 return out,{'originalSHA':H(old),'candidateSHA':H(out),'inverseSHA':H(bytes(inv)),'originalEntries':len(names),'changedEntries':sorted(changes),'addedEntries':sorted(additions),'untouchedRawLocalRecordsExact':len(names)-len(changes),'allOriginalMetadataExact':True,'exactArchiveInverse':True,'metadataException':'required changed CRC/sizes and central offsets; fixed added member metadata','nativeRun':False}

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

#!/usr/bin/env python3
"""Read-only exact Stage703 frozen core heartbeat scheduler anchors."""
import hashlib,io,zipfile,struct,sys,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
class P:
 def __init__(self,b): self.b=b;self.i=0
 def take(self,n): a=self.b[self.i:self.i+n];self.i+=n;assert len(a)==n;return a
 def u(self,n=2): return int.from_bytes(self.take(n),'big')
 def attrs(self): return [(self.u(),self.take(self.u(4))) for _ in range(self.u())]
 def parse(self):
  assert self.u(4)==0xcafebabe
  minor,major=self.u(),self.u()
  n=self.u();cp=[None]*n;i=1
  while i<n:
   t=self.u(1)
   if t==1:v=self.take(self.u()).decode('utf-8','replace')
   elif t in (3,4):v=self.u(4)
   elif t in (5,6):v=self.u(8)
   elif t in (7,8,16,19,20):v=self.u()
   elif t in (9,10,11,12,17,18):v=(self.u(),self.u())
   elif t==15:v=(self.u(1),self.u())
   else:raise ValueError(t)
   cp[i]=(t,v);i+=2 if t in (5,6) else 1
  self.cp=cp
  self.access=self.u();self.name=self.ref(self.u());self.super=self.ref(self.u());self.take(self.u()*2)
  self.fields={}
  for _ in range(self.u()):
   ac,n,d=self.u(),self.u(),self.u();self.fields[self.ref(n)]=[ac,self.ref(d)];self.attrs()
  self.methods={}
  for _ in range(self.u()):
   ac,n,d=self.u(),self.u(),self.u();key=self.ref(n)+self.ref(d);attrs=self.attrs()
   m={'access':ac}
   codes=[x for k,x in attrs if self.ref(k)=='Code']
   if codes:
    assert len(codes)==1
    c=P(codes[0]);stack,local=c.u(),c.u();code=c.take(c.u(4));eh=[[c.u(),c.u(),c.u(),c.u()] for _ in range(c.u())]
    m.update({'ins':[[pc,op,arg.hex()] for pc,op,arg in ins(code)] ,'codeLen':len(code),'codeSHA':H(code),'stack':stack,'locals':local,'handlers':eh,'refs':[],'branches':[],'monitors':[]})
    for pc,op,arg in ins(code):
     if op in (18,19,20,178,179,180,181,182,183,184,185,186,187,189,192,193,197):
      q=int.from_bytes(arg[:1] if op==18 else arg[:2],'big');m['refs'].append([pc,op,self.ref(q)])
     if op in (194,195):m['monitors'].append([pc,op])
     if op in range(153,169) or op in (198,199,200,201):m['branches'].append([pc,op,pc+int.from_bytes(arg,'big',signed=True)])
   self.methods[key]=m
  self.attrs();assert self.i==len(self.b)
  return self
 def ref(self,i):
  if i==0:return ''
  t,v=self.cp[i]
  if t==1:return v
  if t in (7,8,16,19,20):return self.ref(v)
  if t==12:return self.ref(v[0])+':'+self.ref(v[1])
  if t in (9,10,11):return self.ref(v[0])+'.'+self.ref(v[1])
  if t in (17,18):return 'bootstrap#'+str(v[0])+':'+self.ref(v[1])
  if t==15:return 'handle#'+str(v[0])+':'+self.ref(v[1])
  return str(v)
def ins(b):
 i=0
 l1=set([16,18,21,22,23,24,25,54,55,56,57,58,169,188])
 l2=set([17,19,20,132,178,179,180,181,182,183,184,187,189,192,193,198,199])|set(range(153,169))
 while i<len(b):
  pc=i;op=b[i];i+=1
  if op in l1:n=1
  elif op in l2:n=2
  elif op in (185,186,200,201):n=4
  elif op==197:n=3
  elif op==196:n=5 if b[i]==132 else 3
  elif op in (170,171):
   p=(4-i%4)%4
   if op==170:
    low,high=struct.unpack_from('>ii',b,i+p+4);n=p+12+4*(high-low+1)
   else:
    pairs=struct.unpack_from('>i',b,i+p+4)[0];n=p+8+8*pairs
  else:n=0
  arg=b[i:i+n];assert len(arg)==n
  yield pc,op,arg;i+=n
 assert i==len(b)

archives={id:Path(p).read_bytes() for id,p in zip(['18465118349','18461787962','18460994042','18457217207'],sys.argv[1:])}
pins={'18465118349':'801032e22c88a3c4364119d0287b17cec2d0b59af278edc75e43a7ac68920563','18461787962':'553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559','18460994042':'34eff0186766a12ccbeef35cc1b084d15461fbf836050e35c26db6d37d97d2ed','18457217207':'649441a3fdc410a86470c122841fa3877fc5fdfff55ff7e50bfeb39744b9835e'}
assert {n:H(b) for n,b in archives.items()}==pins
new=openzip(archives['18465118349']);actualBuild=openzip(archives['18461787962']);oldPayload=openzip(archives['18460994042']);oldMetricsArchive=openzip(archives['18457217207'])
np=new.read('build-proof.json');assert H(np)=='7ea304e4c6d1d242e924a91872bbeec60e2c069646ec8fd45c7b60b45acc6bbc'
proof=json.loads(np);bp=json.loads(actualBuild.read('build782/compose-proof.json'))
assert H(actualBuild.read('build782/compose-proof.json'))=='18b7097838f8cbd1d31475e4b969ba7d8da16ca8bc4a898e05c5e523c554da42'
assert H(new.read('offline-trace-replay.json'))=='f498fb22eff6d80c22a52eec8d28735f56cc3f6d66a43b8315b9c0a6f26f6155'
offline=json.loads(new.read('offline-trace-replay.json'));assert offline==proof['offlineTraceReplay'] and offline['offlineCorrectedTraceOpinion']=={'off':True,'off-cold':True,'on':False,'on-cold':False} and not offline['strictPass']
expected=proof['newPayloadSHA'];assert set(new.namelist())=={'build-proof.json','offline-trace-replay.json'}|{'candidate-classes/'+n for n in expected}
newp={n:new.read('candidate-classes/'+n) for n in expected};assert all(H(v)==expected[n] for n,v in newp.items())
oldp={n:oldPayload.read('candidate-classes/'+n) for n in bp['payloadSHA']};assert all(H(v)==bp['payloadSHA'][n] for n,v in oldp.items())
m='org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'
core=actualBuild.read('build771/fixture-trace.jar');assert H(core)=='fdd46dfde84fd3be21274f6acae20e81a91aa448bfc7afcbbde402d773e8614f'
metrics0=oldMetricsArchive.read('build775/NetworkReadinessProbe.jar');engine,ep=splice(core,{n:v for n,v in oldp.items() if n.startswith('org/') and n!=m},{n:v for n,v in oldp.items() if n.startswith('stage778/')})
metrics,mp=splice(metrics0,{m:oldp[m]},{});assert ep==bp['engine'] and mp==bp['metrics'] and metrics==actualBuild.read('build782/NetworkReadinessProbe.jar')
assert H(engine)==proof['baselineEngineSHA'] and H(metrics)==proof['baselineMetricsSHA']
candidate,ce=splice(engine,{n:v for n,v in newp.items() if n!=m},{});cm,me=splice(metrics,{m:newp[m]}, {})
assert ce==proof['engineRawInverse'] and me==proof['metricsRawInverse'] and ce['exactArchiveInverse'] and me['exactArchiveInverse']
cj=openzip(candidate)
for n in ('org/powernukkitx/level/Level.class','org/powernukkitx/scheduler/ServerScheduler.class'):assert cj.read(n)==oldp[n]
# Independent actual raw normalized methods, not just CI proof.
def compare(a,b):
 x=CF(a);y=CF(b);same=[];changed=[]
 for k in sorted(set(x.methods)|set(y.methods)):
  l=method(x,k,x.methods[k])[0] if k in x.methods else None
  r=method(y,k,y.methods[k])[0] if k in y.methods else None
  (same if l==r else changed).append(k[0]+k[1])
 return {'same':same,'changed':changed}
for n,k in [('stage778/HeartbeatProbe.class','helperMethods'),('stage778/HeartbeatProbe$Session.class','sessionMethods'),(m,'metricsMethods')]:
 assert compare(oldp[n],newp[n])==proof[k]
# Actual new owner request/finalize bytecode anchors.
h=P(newp['stage778/HeartbeatProbe.class']).parse();refs={}
for k,v in h.methods.items():
 if k.startswith(('armVerified','finishPending','ownerHeartbeat','activationWitness')):
  refs[k]={'sha':v['codeSHA'],'refs':[r for r in v.get('refs',[]) if any(x in r[2] for x in ('tickingThread','tickPhaseSampleCount','Field.get:','Field.getLong:','Thread.currentThread','Server.getTick','Server.getOnlinePlayers','Level.getScheduler','Server.getScheduler','activationState','activationBoundary','finishPending','StackWalker.walk','mainThreadHeartbeat','invocations'))]}
assert any('tickPhaseSampleCount' in r[2] for r in refs['armVerified(Lorg/powernukkitx/Server;)Z']['refs'])
assert any('Field.get:' in r[2] for r in refs[next(k for k in refs if k.startswith('finishPending'))]['refs'])
assert any('Field.getLong:' in r[2] for r in refs[next(k for k in refs if k.startswith('finishPending'))]['refs'])
assert any('StackWalker.walk' in r[2] for r in refs[next(k for k in refs if k.startswith('ownerHeartbeat'))]['refs'])
assert proof['actualSetupGuardContract'] and proof['syntheticBoundaryContracts']==7 and proof['ordinalParserSyntheticPositive'] and not proof['actualOwnerActivationProven'] and not proof['actualOrdinalCoverageProven'] and not proof['nativeActivationAuthorized']
print(json.dumps({'artifactSHA':pins['18465118349'],'artifactMemberPins':{n:H(new.read(n)) for n in new.namelist()},'independentBaselineRawExact':True,'independentCandidateRawExactInverse':True,'engine':ce,'metrics':me,'actualLevelSchedulerByteExact':True,'actualNormalizedMethodsExact':True,'actualOwnerRequestFinalizeBytecode':refs,'offlineTraceReplay':offline,'nativeActivationAuthorized':False},indent=2))
