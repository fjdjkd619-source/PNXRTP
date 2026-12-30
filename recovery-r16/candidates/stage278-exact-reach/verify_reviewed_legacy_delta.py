from pathlib import Path
import sys,zipfile,hashlib,collections,json,re,math
s=Path(__file__).parent.resolve();p=s.parent.parent;sys.path.insert(0,str(p/'pnx-tech/PNX-Terra-stages1-36-unified-candidate/validation'));import verify_anchor_reach as legacy;g=legacy.bounds
rows=json.loads((s/'legacy-closure-readback.json').read_text());z=zipfile.ZipFile(p/'pass121-final-art/Fantasy-R16-Pass121-CANONICAL.zip');a=zipfile.ZipFile(p/'pass121-final-art/p121-full-native-success.zip');catalog=a.read('pass121-native/OrigenBoundsCatalog.java').decode();summary={}
def canon(src):
 src=g.strip_comments(src);src=re.sub(r'getBlock\(([^()]*)\)\s*(==|!=)\s*"minecraft:air"',lambda m:'check('+m[1]+')'+m[2]+'"AIR"',src);return re.sub(r'\s+','',src)
def expected_old(name,src):
 v=canon(src);kind='predicate-only'
 if name.startswith('fallen_') and name.endswith('_procedural'):
  hits=[]
  for m in re.finditer(r'while\(',v):
   j=m.end()-1;k=g.matching(v,j);end=k+1+len('yTranslate=yTranslate-1;')
   if v[k+1:end]=='yTranslate=yTranslate-1;':hits.append((m.start(),j,k,end))
  assert len(hits)==1,(name,hits);start,j,k,end=hits[0];cond=v[j+1:k];assert 'check(' in cond and 'LAND' in cond;v=v[:start]+'while('+cond+'&&yTranslate>-32)yTranslate=yTranslate-1;if('+cond+')fail;'+v[end:];kind='bounded vertical descent and reject only'
 if name=='mob_room':
  old='"minecraft:chest{LootTable:\'chests/simple_dungeon\'}"';new='"minecraft:chest[facing=north,type=single,waterlogged=false]"';assert v.count(old)==4;v=v.replace(old,new);kind='air predicate + chest material literal only'
 if name in ('underground_lava_stream','underground_water_stream'):
  expr='pow(x+warpX,2)+pow((y+warpY)*squish,2)+pow(z+warpZ,2)';assert v.count(expr)==3;v=v.replace(expr,'distanceSquared');v=v.replace('if(distanceSquared<radiusSquared&&y<0){','numdistanceSquared='+expr+';if(distanceSquared<radiusSquared&&y<0){',1)
  coord='x+xOffset,y+yTranslate,z+zOffset';cond='check('+coord+')!="AIR"';read='getBlock('+coord+')';tail='block('+coord+',setBlock,true);';remaining=[read+'!="minecraft:'+k+'"' for k in (('lava','magma_block') if name=='underground_lava_stream' else ('water',))];old='if('+cond+'&&'+'&&'.join(remaining)+')'+tail;new='if('+cond+'){strexistingBlock='+read+';if('+'&&'.join(t.replace(read,'existingBlock') for t in remaining)+')'+tail+'}';assert v.count(old)==1,name;v=v.replace(old,new);kind='air predicate + exact distance expression and read caching; writes unchanged'
 return v,kind
for r in rows:
 if r['match']:continue
 src=(s/'legacy-diffs'/f"{r['id']}.tesf").read_text();current=z.read(r['path']).decode();expected,kind=expected_old(r['id'],src);actual=canon(current)
 if expected!=actual:
  i=next((k for k,(a,b) in enumerate(zip(expected,actual)) if a!=b),min(len(expected),len(actual)));raise ValueError((r['id'],kind,i,expected[max(0,i-60):i+100],actual[max(0,i-60):i+100]))
 summary[r['id']]=kind
print('REVIEWED_EXACT_LEGACY_DELTA',len(summary),collections.Counter(summary.values()))
static={}
for l in catalog.splitlines():
 if 'Map.entry("' not in l or 'RUNTIME_BOUNDED_FALLBACK' in l:continue
 m=re.search(r'profile\("([^"]+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+)',l);assert m,l[:200];static[m[1]]=max(abs(int(m[n])) for n in (2,4,5,7))
print('STATIC',len(static),max(static.values()),[n for n,k in static.items() if k==max(static.values())]);print('LEGACY_DYNAMIC',len(legacy.certified_reaches()),max(legacy.certified_reaches().values()),'candidate max 108 plus chunk margin16 gives128')
(s/'reviewed-legacy-delta.json').write_text(json.dumps({'scope':'exact program transforms vs pinned upstream, no activation, no runtime A/B yet','reviewed':summary,'staticMax':max(static.values()),'dynamicLegacyMax':max(legacy.certified_reaches().values()),'candidateReach':16*math.ceil((max(max(static.values()),108)+16)/16)},indent=2,sort_keys=True))
