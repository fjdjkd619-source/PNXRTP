#!/usr/bin/env python3
"""Engineering preview from recorded native block cells. No third-party textures, procedural inference or client screenshots."""
import argparse,collections,csv,gzip,hashlib,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
COLORS={'stripped_spruce_log':'9d7959','spruce_slab':'a07b5b','coarse_dirt':'806953','spruce_fence':'876749','gravel':'92918a','stone_bricks':'87919d','cobblestone':'737e88','dark_oak_planks':'674c43','spruce_planks':'a07b5b','spruce_log':'765d45','blue_stained_glass':'7096b8','red_wool':'ae6971','glass':'bad2d2','quartz_block':'e4d6c3','water':'6997ab','bookshelf':'986b50','crafting_table':'a17d58','gold_block':'dfb666','grass_block':'829c78','oak_planks':'c29c72','oak_log':'957452','target':'e0ba8d','sandstone':'ddc396','oak_fence':'ac8a65','hay_block':'c6a755','bricks':'ae7761','white_wool':'e5d9c8','stone':'8f98a2','lantern':'eabf77'}
BG='#17212a'; PANEL='#202e38'; WHITE='#f5ebe0'; SOFT='#bdd0d3'; ACC='#e3b58a'
def rgb(s):return tuple(bytes.fromhex(s))
def color(name):return rgb(COLORS[name]) if name in COLORS else (lambda h:tuple(87+b%97 for b in h[:3]))(hashlib.sha256(name.encode()).digest())
def shade(c,f):return tuple(max(0,min(255,round(v*f))) for v in c)
def font(size,bold=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def load(p):
 with gzip.open(p,'rt')as f:
  d=csv.DictReader(f,delimiter='\t')
  if d.fieldnames!=['x','y','z','native_state']:raise ValueError('unexpected capture header')
  cells={}
  for r in d:
   q=tuple(int(r[c]) for c in ('x','y','z'));id=r['native_state'].split('[')[0].split(':')[-1]
   if q in cells or len(cells)>=2_000_000:raise ValueError('duplicate cell or size limit')
   cells[q]=id
 if not cells:raise ValueError('empty capture')
 return cells
def render(src,name,desc,out):
 if out.exists():raise ValueError('new output required')
 raw=load(src);filled={q:i for q,i in raw.items() if i!='air'};mins=[min(q[i] for q in raw) for i in range(3)];maxs=[max(q[i] for q in raw) for i in range(3)];dims=[u-l+1 for l,u in zip(mins,maxs)]
 img=Image.new('RGB',(1080,1100),BG);draw=ImageDraw.Draw(img)
 def line(x,y,s,sz=20,clr=WHITE,b=False):draw.text((x,y),s,font=font(sz,b),fill=clr,anchor='lt')
 line(48,34,'PNXRTP   /   FANTASY R16',19,ACC,True);line(46,75,name,42,WHITE,True);line(48,139,desc,18,SOFT)
 box=(36,185,1044,748);draw.rounded_rectangle(box,radius=18,fill=PANEL)
 line(57,207,'01   АКСОНОМЕТРИЯ',16,SOFT,True)
 # Positive X/Z faces and top, fixed geometric projection. Unrecorded cells are transparent, not inferred terrain.
 def proj(q):x,y,z=q;return x-z,(x+z)*0.46-y*0.97
 corners=[proj((x,y,z)) for x in (mins[0],maxs[0]+1) for y in (mins[1],maxs[1]+1) for z in (mins[2],maxs[2]+1)]
 lx,ly=map(min,zip(*corners));hx,hy=map(max,zip(*corners));scale=min(930/(hx-lx),426/(hy-ly));cx=540;cy=476
 def screen(q):a,b=proj(q);return (cx+(a-(lx+hx)/2)*scale,cy+(b-(ly+hy)/2)*scale)
 faces=[((1,0,0),((1,0,0),(1,0,1),(1,1,1),(1,1,0)),.73),((0,0,1),((0,0,1),(1,0,1),(1,1,1),(0,1,1)),.88),((0,1,0),((0,1,0),(1,1,0),(1,1,1),(0,1,1)),1.09)]
 for (x,y,z),id in sorted(filled.items(),key=lambda kv:(sum(kv[0]),kv[0][1],kv[0][0])):
  for (nx,ny,nz),poly,fac in faces:
   if (x+nx,y+ny,z+nz) in filled:continue
   draw.polygon([screen((x+xx,y+yy,z+zz)) for xx,yy,zz in poly],fill=shade(color(id),fac))
 line(56,704,'Условные цвета и полные кубы. Это не клиентские модели блоков.',16,SOFT)
 draw.rounded_rectangle((36,770,1044,1045),radius=18,fill=PANEL);line(55,793,'02   ПЛАН СВЕРХУ',15,SOFT,True)
 top={}
 for (x,y,z),id in filled.items():
  if (x,z) not in top or y>top[(x,z)][0]:top[(x,z)]=y,id
 plan=Image.new('RGB',(dims[0],dims[2]),PANEL);pix=plan.load()
 for (x,z),(y,id) in top.items():pix[x-mins[0],z-mins[2]]=shade(color(id),.86+.25*(y-mins[1])/max(1,dims[1]-1))
 plan.thumbnail((190,190)) if max(plan.size)>190 else None
 k=min(185/plan.width,185/plan.height);plan=plan.resize((round(plan.width*k),round(plan.height*k)),Image.Resampling.NEAREST);img.paste(plan,(60+(186-plan.width)//2,840+(185-plan.height)//2))
 line(280,835,'ГАБАРИТЫ',13,SOFT,True);line(280,863,' × '.join(map(str,dims))+' блоков',26,WHITE,True)
 line(280,912,f'{len(filled):,} непустых  ·  {len(raw)-len(filled):,} явно заданного воздуха'.replace(',',' '),18)
 line(280,952,'Верхний блок каждого столбца показан на плане слева.',16,SOFT)
 line(48,1062,'Компилированная структура  /  seed 20261227  /  не скриншот Bedrock',16,ACC)
 img.save(out,format='PNG',optimize=True)
 print(name,dims,len(raw),len(filled),hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('capture',type=Path);p.add_argument('name');p.add_argument('description');p.add_argument('output',type=Path);a=p.parse_args();render(a.capture,a.name,a.description,a.output)
