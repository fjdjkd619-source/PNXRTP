"""Exact frozen whole-kit direct-reference census; not a claim against arbitrary reflection."""
import sys,zipfile,io,struct,hashlib,collections,json,re
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=open(sys.argv[1],'rb').read()
assert sha(raw)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
k=zipfile.ZipFile(io.BytesIO(raw));assert k.testzip() is None
targets=['com/dfsek/terra/addons/biome/extrusion/BiomeExtrusionProvider','com/dfsek/terra/addons/biome/extrusion/config/BiomeExtrusionTemplate','com/dfsek/terra/addons/biome/extrusion/config/extrusions/SamplerExtrusionTemplate','com/dfsek/terra/addons/biome/extrusion/config/extrusions/ReplaceExtrusionTemplate','com/dfsek/terra/addons/biome/extrusion/extrusions/ReplaceExtrusion']
def cp(b):
 n=struct.unpack_from('>H',b,8)[0];p=10;e=[None]*n;i=1
 while i<n:
  t=b[p];p+=1
  if t==1:
   l=struct.unpack_from('>H',b,p)[0];p+=2;e[i]=(t,b[p:p+l].decode('utf8','replace'));p+=l
  elif t in (3,4,9,10,11,12,17,18):
   e[i]=(t,*struct.unpack_from('>HH',b,p));p+=4
  elif t in (5,6):p+=8;i+=1
  elif t in (7,8,16,19,20):
   e[i]=(t,struct.unpack_from('>H',b,p)[0]);p+=2
  elif t==15:
   e[i]=(t,*struct.unpack_from('>BH',b,p));p+=3
  else:raise ValueError(t)
  i+=1
 return e
rows=[];jars=0;classes=0
for name in k.namelist():
 if not name.endswith('.jar'):continue
 jars+=1;b=k.read(name);c=zipfile.ZipFile(io.BytesIO(b))
 for n in c.namelist():
  if not n.endswith('.class'):continue
  classes+=1;raw=c.read(n)
  if not any(t.encode() in raw or t.replace('/','.').encode() in raw for t in targets):continue
  e=cp(raw);refs=[]
  for a in e:
   if not a or a[0] not in(9,10,11):continue
   o=e[e[a[1]][1]][1]
   if o in targets:
    nn,dd=e[a[2]][1:3];refs.append([a[0],o,e[nn][1],e[dd][1]])
  utf=[a[1] for a in e if a and a[0]==1 and any(t in a[1] or t.replace('/','.') in a[1] for t in targets)]
  rows.append({'jar':name,'class':n,'sha':sha(raw),'memberRefs':refs,'utfRefs':utf})
expected={
'BaseBiomeColumn.class':'f3c26db1a3c0dcc0983a27b9016bb79d505df5e549772a1d6f8ec9a206a8d62f',
'SamplerExtrusionTemplate.class':'aea183051ed8746ff5c6075faeb045fa23ee75ecf7c15622207a21d38875b91a',
'ReplaceExtrusionTemplate.class':'df4e29bb0e1c7e8eafa850e8ee770663a176fe5bf9e278cf6b5bf90b21c52d94',
'SetExtrusionTemplate.class':'acf86c2e7d27f0bf0644d33c7334a04e225fab6e533dc395cd7ad887f4930fe2',
'BiomeExtrusionTemplate.class':'23aad8cfb57dc1107a7c738584e5fbae877bb3dacbde23af9a2bcd8893361e0b',
'ReplaceExtrusion.class':'3c639f18b11053d3ea7ad4486a829e7f773495e2ff6955aea11c94f3d2c2dd07',
'BiomeExtrusionProvider.class':'45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63',
'BiomeExtrusionAddon.class':'2440968c5d6fee5006cc96b480b292628b522d22e62e5d209e03d8dd5f4fdc2f'}
assert jars==42 and classes==51151 and len(rows)==len(expected)
assert {x['class'].rsplit('/',1)[1]:x['sha'] for x in rows}==expected
# Pack literals, not runtime evidence: exact files and half-open nominal union only.
p='plugins/PNX-Terra/packs/OVERWORLD/'
files=[]
for n in k.namelist():
 if n.startswith(p+'biome-distribution/extrusions/') and n.endswith('.yml'):
  s=k.read(n).decode();types=re.findall(r'(?im)^\s*-\s*type:\s*([A-Z_]+)',s)
  files.append({'path':n,'sha':sha(k.read(n)),'types':types})
assert sum(len(f['types']) for f in files)==12 and all(t=='REPLACE' for f in files for t in f['types'])
meta=k.read(p+'meta.yml').decode()
want={'top-y':319,'bottom-y':-64,'ocean-level':62,'deepslate-bottom':-7,'deepslate-top':7}
for n,v in want.items():assert re.search(r'^'+re.escape(n)+r':\s*'+str(v)+r'(?:\s|$)',meta,re.M),n
result={'scope':'exact archived direct-reference census only; no dynamic mutation or reflection proof; pack literals not runtime','jars':jars,'classes':classes,'references':rows,'extrusionFiles':files,'meta':want,'nominalUnion':[-64,62],'productionAcceptance':False}
print(json.dumps(result,indent=2))
