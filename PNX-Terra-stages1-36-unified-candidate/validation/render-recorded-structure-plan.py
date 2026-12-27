#!/usr/bin/env python3
"""Diagnostic floor slices of ACTUAL private recorder cells (no artistic interpretation or game textures).
Do not distribute the captured private geometry without permission; only tool source is public.
"""
import argparse, csv, gzip, hashlib, io
from pathlib import Path
from PIL import Image,ImageDraw
p=argparse.ArgumentParser(description=__doc__);p.add_argument('cells',type=Path);p.add_argument('output',type=Path);p.add_argument('--floors',nargs=3,type=int,default=[96,98,104]);a=p.parse_args()
if a.output.exists():p.error('new output required')
data={};bounds=[9999,9999,-9999,-9999]
with gzip.open(a.cells,'rt')as f:
 for row in csv.DictReader(f,delimiter='\t'):
  x,y,z=map(int,(row['x'],row['y'],row['z']));key=x,y,z
  if key in data:raise ValueError('duplicate cell')
  data[key]=row['native_state'].split('[')[0].split(':')[-1]
  bounds=[min(bounds[0],x),min(bounds[1],z),max(bounds[2],x),max(bounds[3],z)]
minx,minz,maxx,maxz=bounds;w=maxx-minx+1;h=maxz-minz+1
if not 0<w<=513 or not 0<h<=513:raise ValueError('out of view')
palette={'stone_bricks':(173,171,182),'cobblestone':(105,112,125),'dark_oak_planks':(87,57,38),'spruce_planks':(153,108,66),'spruce_log':(98,71,48),'blue_stained_glass':(68,136,208),'red_wool':(207,55,72),'glass':(163,222,230),'quartz_block':(225,224,210),'water':(75,144,191),'bookshelf':(156,91,99),'crafting_table':(190,138,67),'gold_block':(224,195,77),'air':(244,239,220)}
top={}
for (x,y,z),m in data.items():
 if m!='air' and (x,z) not in top:top[x,z]=(y,m)
 elif m!='air' and top[x,z][0]<y:top[x,z]=(y,m)
def col(mat):return palette.get(mat,tuple(65+c%115 for c in hashlib.sha256(mat.encode()).digest()[:3]))
pictures=[];scale=max(1,min(6,520//max(w,h)))
for y in [None]+a.floors:
 panel=Image.new('RGB',(w,h),(35,46,57));pix=panel.load()
 for x in range(minx,maxx+1):
  for z in range(minz,maxz+1):
   if y is None:
    if (x,z) in top:pix[x-minx,z-minz]=col(top[x,z][1])
   elif (x,y,z) in data:pix[x-minx,z-minz]=col(data[x,y,z])
 pictures.append(panel.resize((w*scale,h*scale),Image.Resampling.NEAREST))
pw,ph=pictures[0].size;canvas=Image.new('RGB',(2*pw+36,2*(ph+32)+40),(19,29,39));d=ImageDraw.Draw(canvas)
for i,pic in enumerate(pictures):
 x=12+i%2*(pw+12);y=10+i//2*(ph+32); d.text((x,y),('TOP: highest non-air cell' if i==0 else f'Y={a.floors[i-1]}: explicit recorded cells'),fill=(240,244,246));canvas.paste(pic,(x,y+18))
d.text((12,canvas.height-20),'Dark = not written at layer. Ivory = explicit air. Approximate material colors, not game textures.',fill=(230,235,239))
canvas.save(a.output)
