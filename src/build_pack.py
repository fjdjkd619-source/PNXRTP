"""Reproducible, single standalone resource pack. No copied source raster assets or atlas/model overrides."""
import json,hashlib,zipfile,sys
from pathlib import Path
from PIL import Image,ImageDraw
from terrain_art import make_terrain
from mob_art import make_mobs
from animal_art import make_animals
from item_art import make_items
from decor_art import make_decor
from fauna_art import make_fauna
from villager_art import make_villagers
from loot_art import make_loot
HERE=Path(__file__).parent
CONTRACT=json.loads((HERE/'paths_contract.json').read_text())
MANIFEST={'format_version':2,'header':{'name':'R16 | Luminara Storybook 2.1','description':'Original richly drawn pastel fantasy terrain, true biome-tinted foliage, UV-checked creatures and adventure icons. Single coherent pack.','uuid':'b7bcffc0-f5c1-4f5c-b3e6-fac3ff58d8eb','version':[2,1,0],'min_engine_version':[1,20,0]},'modules':[{'type':'resources','uuid':'0ff9a08e-88fc-4af4-869b-50f7d9de2011','version':[2,1,0]}]}
def icon(path):
 im=Image.new('RGB',(256,256),'#8facc6');d=ImageDraw.Draw(im)
 # Original storybook keep against dawn. Actual pack icon (not concept generator).
 for y in range(256):
  t=y/255; a=(153,179,204);b=(239,206,196);d.line((0,y,255,y),fill=tuple(round(x+(z-x)*t) for x,z in zip(a,b)))
 d.ellipse((140,25,218,103),fill='#fae1ac');d.polygon([(0,166),(35,116),(89,150),(138,91),(196,151),(255,106),(255,255),(0,255)],fill='#91b0a1')
 d.polygon([(0,188),(71,155),(132,201),(206,152),(255,180),(255,255),(0,255)],fill='#789c91')
 for x,y,w,h in [(40,111,46,99),(102,75,52,136),(170,111,46,99)]:
  d.rectangle((x,y,x+w,y+h),fill='#dcd3c8',outline='#817c93',width=3)
  d.rectangle((x+4,y,x+8,y+h),fill='#f0e2d5');d.rectangle((x+w-7,y,x+w-2,y+h),fill='#b5a6b0')
  d.polygon([(x-6,y+2),(x+w/2,y-36),(x+w+6,y+2)],fill='#8c90b7',outline='#6c6d91',width=3)
  d.line([(x+3,y-1),(x+w/2,y-29),(x+w-3,y-1)],fill='#b4c7d6',width=2)
  for yy in range(y+16,y+h-15,23):
   d.rounded_rectangle((x+15,yy,x+w-15,yy+15),radius=6,fill='#7fadb7',outline='#a899b3',width=2)
 d.rectangle((70,156,185,213),fill='#dcd2c7',outline='#817c93',width=3);d.rounded_rectangle((113,176,145,218),radius=14,fill='#857c92')
 d.polygon([(0,217),(255,217),(255,255),(0,255)],fill='#d4c6a9')
 for x,y in [(15,229),(49,235),(203,237),(232,221)]:
  d.line((x,y,x,y-19),fill='#618b79',width=3)
  for dx,dy in [(0,-3),(-4,0),(4,0),(0,4)]:d.ellipse((x+dx-4,y-19+dy-4,x+dx+4,y-19+dy+4),fill='#e8a9c5')
  d.ellipse((x-2,y-21,x+2,y-17),fill='#f3db9f')
 im.save(path)
def build(out,archive):
 out=Path(out);archive=Path(archive)
 if out.exists():raise ValueError('fresh output directory required')
 out.mkdir(parents=True)
 t=make_terrain(out,CONTRACT['terrain']);t={**t,**make_decor(out,CONTRACT['terrain'])}
 m=make_mobs(out,set(CONTRACT['entity']));a=make_animals(out,set(CONTRACT['entity']),CONTRACT['animal_paths']);a={**a,**make_fauna(out,json.loads((HERE/'fauna_contract.json').read_text())),**make_villagers(out,json.loads((HERE/'villager_contract.json').read_text()))};items=make_items(out,CONTRACT['items']);items={**items,**make_loot(out,CONTRACT['items'])}
 expected=set(CONTRACT['entity'])|{p+'.png' for p in CONTRACT['items']}
 assert set(m)|set(a)==set(CONTRACT['entity'])
 assert {p.rsplit('.',1)[0] for p in t}==set(CONTRACT['terrain'])
 assert {p.rsplit('.',1)[0] for p in items}==set(CONTRACT['items'])
 (out/'manifest.json').write_text(json.dumps(MANIFEST,ensure_ascii=False,indent=2)+'\n');icon(out/'pack_icon.png')
 metadata={'terrain':t,'entity':{**m,**a},'items':items}
 paths=sorted(x for x in out.rglob('*') if x.is_file());assert len(paths)==len(t)+len(set(m)|set(a))+len(items)+2
 archive.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in paths:
   n=p.relative_to(out).as_posix();info=zipfile.ZipInfo(n,date_time=(2026,12,30,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
   z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 print('TEXTURE_BUILD',len(t),'block variants',len(set(m)|set(a)),'entity atlases',len(items),'item icons',len(paths),'ZIP entries',archive.stat().st_size,hashlib.sha256(archive.read_bytes()).hexdigest())
 return metadata
if __name__=='__main__':
 assert len(sys.argv)==4,'build_pack.py OUT_DIR ARCHIVE METADATA'
 md=build(sys.argv[1],sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(md,indent=2,sort_keys=True)+'\n')
