"""Frozen source census focused on concrete mutable Range API and alias boundaries."""
import hashlib,io,json,pathlib,struct,sys,zipfile
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=pathlib.Path(sys.argv[1]).read_bytes();assert sha(raw)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
kit=zipfile.ZipFile(io.BytesIO(raw));assert kit.testzip() is None
rangeTypes={'com/dfsek/terra/api/util/Range','com/dfsek/terra/api/util/ConstantRange'}
mutators={'multiply','add','sub','setMin','setMax'}
generic='com/dfsek/tectonic/api/loader/ConfigLoader'
def cp(b):
 n=struct.unpack_from('>H',b,8)[0];p=10;e=[None]*n;i=1
 while i<n:
  t=b[p];p+=1
  if t==1:
   l=struct.unpack_from('>H',b,p)[0];p+=2;e[i]=(t,b[p:p+l].decode('utf8','replace'));p+=l
  elif t in (3,4,9,10,11,12,17,18):e[i]=(t,*struct.unpack_from('>HH',b,p));p+=4
  elif t in (5,6):p+=8;i+=1
  elif t in (7,8,16,19,20):e[i]=(t,struct.unpack_from('>H',b,p)[0]);p+=2
  elif t==15:e[i]=(t,*struct.unpack_from('>BH',b,p));p+=3
  else:raise ValueError(t)
  i+=1
 return e
rows=[];genericRows=[];jars=0;classes=0
for name in kit.namelist():
 if not name.endswith('.jar'):continue
 jars+=1;z=zipfile.ZipFile(io.BytesIO(kit.read(name)))
 for n in z.namelist():
  if not n.endswith('.class'):continue
  classes+=1;b=z.read(n)
  if not any(t.encode() in b for t in rangeTypes|{generic}):continue
  e=cp(b);refs=[];greg=[]
  for a in e:
   if not a or a[0] not in(10,11):continue
   owner=e[e[a[1]][1]][1];nn,dd=e[a[2]][1:3];method,desc=e[nn][1],e[dd][1]
   if owner in rangeTypes and method in mutators:refs.append((owner,method,desc))
   if owner==generic and method in ('registerLoader','registerPreprocessor'):greg.append((owner,method,desc))
  if refs:rows.append({'jar':name,'class':n,'sha':sha(b),'directMutatorReferences':refs})
  if greg:genericRows.append({'jar':name,'class':n,'sha':sha(b),'registryMutationReferences':greg})
assert (jars,classes)==(42,51151)
print(json.dumps({'scope':'exact constant pool direct references only; generic receiver provenance, reflective aliases and registration order NOT proven','jars':jars,'classes':classes,'rangeMutatorReferenceClasses':rows,'configRegistryMutationReferenceClasses':genericRows},indent=2))

