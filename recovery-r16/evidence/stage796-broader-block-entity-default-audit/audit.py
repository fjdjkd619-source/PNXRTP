import io,zipfile,hashlib,struct,collections,re,gzip,sys,json
from pathlib import Path
b=Path(sys.argv[1]).read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(b)=="5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722"
z=zipfile.ZipFile(io.BytesIO(b)); b2=z.read(next(n for n in z.namelist() if n.endswith('PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')))
assert sha(b2)=="2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8"
z=zipfile.ZipFile(io.BytesIO(b2))
c=z.read("powernukkitx.jar");a=z.read("plugins/PNX-Terra-1.0.0.jar");assert sha(c)=="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02";assert sha(a)=="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0";c=zipfile.ZipFile(io.BytesIO(c));a=zipfile.ZipFile(io.BytesIO(a))
def parse(b):
 p=8
 def n(k):
  nonlocal p
  v=int.from_bytes(b[p:p+k],"big");p+=k;return v
 C=[None];end=n(2)
 while len(C)<end:
  t=n(1)
  if t==1:
   l=n(2);v=b[p:p+l].decode("utf8","replace");p+=l
  elif t in (3,4):v=n(4)
  elif t in (5,6):v=n(8);C.append((t,v));C.append(None);continue
  elif t in (7,8,16,19,20):v=n(2)
  elif t in (9,10,11,12,17,18):v=n(2),n(2)
  elif t==15:v=n(1),n(2)
  else:raise ValueError(t)
  C.append((t,v))
 def fmt(i):
  if i==0:return "0"
  t,v=C[i]
  if t in (1,3,4,5,6):return str(v)
  if t in (7,8,16,19,20):return fmt(v)
  if t in (9,10,11,12):return fmt(v[0])+"."+fmt(v[1])
  return str((t,v))
 p+=6;inter=n(2);p+=2*inter
 def attrs():
  nonlocal p
  l=n(2);out=[]
  for _ in range(l):
   key=fmt(n(2));length=n(4);out.append((key,b[p:p+length]));p+=length
  return out
 f=n(2)
 for _ in range(f):p+=6;attrs()
 m=n(2);methods={}
 for _ in range(m):
  flags=n(2);name=fmt(n(2));desc=fmt(n(2));at=attrs()
  code=next((x for k,x in at if k=="Code"),None)
  if code:
   size=int.from_bytes(code[4:8],"big");methods[(name,desc)]=code[8:8+size]
 return C,fmt,methods
OP={0x12:1,0x13:2,0x14:2,0x10:1,0x11:2,0x84:2,0xbc:1,0xc5:3,0xc8:4,0xc9:4,0xb9:4,0xba:4}
for op in range(0x15,0x1a):OP[op]=1
for op in range(0x36,0x3b):OP[op]=1
for op in range(0x99,0xa9):OP[op]=2
for op in (0xc6,0xc7):OP[op]=2
for op in list(range(0xb2,0xb9))+[0xbb,0xbd,0xc0,0xc1]:OP[op]=2
def refs(code,fmt):
 o=0;out=[]
 while o<len(code):
  op=code[o]
  if op in (0xaa,0xab):
   p=(o+4)//4*4
   if op==0xaa: lo=int.from_bytes(code[p+4:p+8],"big",signed=True);hi=int.from_bytes(code[p+8:p+12],"big",signed=True);o=p+12+4*(hi-lo+1)
   else: n=int.from_bytes(code[p+4:p+8],"big",signed=True);o=p+8+8*n
   continue
  if op==0xc4:o+=6 if code[o+1]==0x84 else 4;continue
  k=OP.get(op,0)
  if op in (0x12,0x13,0x14,*range(0xb2,0xbb),0xbb,0xbd,0xc0,0xc1,0xc5):
   l=1 if op==0x12 else 2
   idx=int.from_bytes(code[o+1:o+1+l],"big");out.append((o,hex(op),fmt(idx)))
  o+=k+1
 return out
targets={
 'org/powernukkitx/blockentity/BlockEntityEndGateway.class':['loadNBT'],
 'org/powernukkitx/block/BlockEndGateway.class':['createBlockEntity'],
 'org/powernukkitx/blockentity/BlockEntitySculkSensor.class':['initBlockEntity'],
 'org/powernukkitx/blockentity/BlockEntityCalibratedSculkSensor.class':['initBlockEntity'],
 'org/powernukkitx/blockentity/BlockEntitySculkShrieker.class':['initBlockEntity'],
 'org/powernukkitx/block/BlockSculkSensor.class':['createBlockEntity'],
 'org/powernukkitx/block/BlockCalibratedSculkSensor.class':['createBlockEntity'],
 'org/powernukkitx/block/BlockSculkShrieker.class':['createBlockEntity'],
 'org/powernukkitx/level/vibration/VibrationListenerStorage.class':['createInitialData','createIdle','getListener'],
 'org/powernukkitx/blockentity/BlockEntityTrialSpawner.class':['loadNBT'],
 'org/powernukkitx/blockentity/BlockEntityVault.class':['loadNBT'],
 'org/powernukkitx/blockentity/BlockEntityBrushable.class':['loadNBT'],
 'org/powernukkitx/blockentity/BlockEntityDecoratedPot.class':['loadNBT','getSpawnCompound'],
 'org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityIntentApplier.class':['apply'],
 'org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityNbtCodec.class':['toIntent','decode'],
}
for path,methods in targets.items():
 j=a if path.startswith('org/powernukkitx/terra/') else c
 b=j.read(path);cp,fmt,m=parse(b)
 print("CLASS",path,sha(b))
 for (n,d),code in m.items():
  if n in methods:print("METHOD",n,d,sha(code),refs(code,fmt))
for n in a.namelist():
 if n.endswith('PNXServerWorld.class'):
  b=a.read(n);cp,fmt,m=parse(b);print("CLASS",n,sha(b))
  for (n,d),code in m.items():
   if 'captureDefault' in n:print("METHOD",n,d,sha(code),refs(code,fmt))
print("PACK suffix counts",collections.Counter(n.rsplit('.',1)[-1] if '.' in n.rsplit('/',1)[-1] else "<none>" for n in z.namelist() if '/packs/' in n and not n.endswith('/')))
pat=re.compile(rb'(?<![a-z0-9_])(?:minecraft:)?(end_gateway|calibrated_sculk_sensor|sculk_sensor|sculk_shrieker|sculk_catalyst|decorated_pot|moving_block|trial_spawner|vault|piston_arm|brushable|suspicious_sand|suspicious_gravel)(?![a-z0-9_])',re.I)
targetTokens=["end_gateway","calibrated_sculk_sensor","sculk_sensor","sculk_shrieker","sculk_catalyst","decorated_pot","moving_block","trial_spawner","vault","piston_arm","brushable","suspicious_sand","suspicious_gravel"]
tokenTotals=collections.Counter()
literalTotals=collections.Counter()
tokenFiles=collections.defaultdict(set)
scanned=0
gzipScanned=0
for n in z.namelist():
 if '/packs/' not in n or n.endswith('/'):continue
 scanned+=1
 b=z.read(n)
 if b.startswith(b'\x1f\x8b'):
  gzipScanned+=1
  b=gzip.decompress(b) # fail closed: malformed gzip aborts
 matches=collections.Counter((m.group(0).lower().decode(),m.group(1).lower().decode()) for m in pat.finditer(b))
 for (literal,token),count in matches.items():
  tokenTotals[token]+=count
  literalTotals[literal]+=count
  tokenFiles[token].add(n)
 if matches:print("PACKMATCH",n,dict(matches))
print("PACK_TOTALS",json.dumps({k:{"literalOccurrences":tokenTotals[k],"matchingFiles":len(tokenFiles[k])} for k in targetTokens},sort_keys=True))
print("PACK_LITERAL_TOTALS",json.dumps(dict(sorted(literalTotals.items())),sort_keys=True))
print("PACK_SCANNED",scanned,"GZIP",gzipScanned)
assert scanned==1893 and gzipScanned==25
targets={
 'org/powernukkitx/blockentity/BlockEntityMovingBlock.class':['loadNBT'],
 'org/powernukkitx/blockentity/BlockEntity.class':['<init>'],
 'org/powernukkitx/nbt/tag/CompoundTag.class':['getCompound','getList'],
 'org/powernukkitx/blockentity/BlockEntityBrushable.class':['loadNBT','<init>'],
 'org/powernukkitx/blockentity/BlockEntitySpawnable.class':['initBlockEntity']
}
for path,methods in targets.items():
 b=c.read(path);cp,fmt,m=parse(b)
 print("CLASS",path,sha(b))
 for (n,d),code in m.items():
  if n in methods:print("METHOD",n,d,sha(code),refs(code,fmt))
for n in z.namelist():
 if n.endswith('sculk_flora.yml') or n.endswith('fantasy_r16_author_dragon_oath.tesf') or n.endswith('suspicious_sand.tesf'):
  b=z.read(n);print("FILE",n,sha(b))
  for l in b.decode().splitlines():
   if 'sculk_' in l or 'trial_spawner' in l or 'minecraft:vault' in l or 'suspicious_sand' in l:print(l)
print("GZIP schem",sum(1 for n in z.namelist() if n.endswith('.schem') and z.read(n)[:2]==b'\x1f\x8b'))
