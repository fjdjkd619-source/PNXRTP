import sys,zipfile,io,hashlib,struct
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=open(sys.argv[1],'rb').read();assert sha(raw)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
o=zipfile.ZipFile(io.BytesIO(raw));kit=o.read(next(n for n in o.namelist() if n.endswith('PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')));assert sha(kit)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
z=zipfile.ZipFile(io.BytesIO(kit));a=z.read('plugins/PNX-Terra-1.0.0.jar');assert sha(a)=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
old=zipfile.ZipFile(io.BytesIO(a));actual=open(sys.argv[2],'rb').read();assert sha(actual)=='42d32eca824dc2827ca783660481524bcdd14270aef7b07f00b451d3d5db993e';new=zipfile.ZipFile(io.BytesIO(actual))
P='org/powernukkitx/terra/crosschunk/finalize/'
def parse(b):
 p=8
 def take(k):
  nonlocal p
  v=int.from_bytes(b[p:p+k],'big');p+=k;return v
 u1=lambda:take(1);u2=lambda:take(2);u4=lambda:take(4)
 cp=[None]*u2();i=1
 while i<len(cp):
  t=u1()
  if t==1:
   ln=u2();cp[i]=(t,b[p:p+ln].decode(errors='replace'));p+=ln
  elif t in (3,4):cp[i]=(t,u4())
  elif t in (5,6):cp[i]=(t,take(8));i+=1
  elif t in (7,8,16,19,20):cp[i]=(t,u2())
  elif t in (9,10,11,12,17,18):cp[i]=(t,u2(),u2())
  elif t==15:cp[i]=(t,u1(),u2())
  else:raise ValueError(t)
  i+=1
 def c(k):
  e=cp[k];t=e[0]
  if t==1:return e[1]
  if t==7:return c(e[1])
  if t==12:return c(e[1])+c(e[2])
  if t in (9,10,11):return c(e[1])+'.'+c(e[2])
  if t in (17,18):return c(e[2])
  return str(e)
 p+=6;cnt=u2();p+=2*cnt
 def attributes():
  nonlocal p
  cnt=u2()
  for k in range(cnt):
   name=c(u2());l=u4();d=b[p:p+l];p+=l;yield name,d
 fields={}
 for _ in range(u2()):
  access=u2();nam=c(u2());desc=c(u2());fields[nam+desc]=(access,dict(attributes()))
 methods={}
 for _ in range(u2()):
  access=u2();nam=c(u2());desc=c(u2());attrs=dict(attributes())
  methods[nam+desc]=(access,attrs)
 return cp,fields,methods,c
for name,target in [('ChunkFinalizationCoordinator','persist('),('PnxCrossChunkFinalizer','lambda$publishAfterStorageComplete$1(')]:
 a=old.read(P+name+'.class');b=new.read('classes/'+P+name+'.class');ac,af,am,ar=parse(a);bc,bf,bm,br=parse(b)
 assert bc[:len(ac)]==ac and af==bf and am.keys()==bm.keys()
 diff=[n for n in am if am[n]!=bm[n]]
 assert len(diff)==1 and diff[0].startswith(target)
 key=diff[0];ad=am[key][1]['Code'];bd=bm[key][1]['Code']
 print(name,'raw-attribute unchanged methods exact',len(am)-1,'target',key,'old raw Code',sha(ad),'new raw Code',sha(bd),'CP appended',len(bc)-len(ac),'native class version preserved',a[:8]==b[:8])
