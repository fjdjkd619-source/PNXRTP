"""V2.1 cozy fantasy villager coats and profession overlays. All layers share pinned original UV contract."""
from pathlib import Path
import math,random,hashlib
import numpy as np
from PIL import Image,ImageDraw
from terrain_art import c,shade
from mob_art import layout
BIOME={
'plains':('a9b69a','d9c39d'), 'desert':('cbb08d','e7d2b1'), 'jungle':('8eae9d','c1d3ac'),
'savanna':('cba58d','e0c49c'), 'snow':('9aaac7','e3ded9'), 'swamp':('8eaaa0','b6c4a4'), 'taiga':('a4a8ba','d3c4ab')}
PROF={
'armorer':('8296ad','dce1dc','shield'),'butcher':('bc8f95','e1c0b9','knife'),'cartographer':('9e9abf','e3c9a7','map'),
'cleric':('aa94c2','e9c79b','star'),'farmer':('afaa85','e1c394','wheat'),'fisherman':('92b2ad','d1dbc4','fish'),
'fletcher':('b3998c','d7c19a','arrow'),'leatherworker':('b79b8b','e4c4a0','thread'),'librarian':('c09ba7','eddbbc','book'),
'shepherd':('b6abbf','dfd6cc','wool'),'toolsmith':('9ba0b1','d9d2b6','hammer'),'weaponsmith':('8b8b9e','d3bd9e','sword'),
'stonemason':('a19ca9','d8c8ae','brick'),'nitwit':('93b69e','d5d9ae','leaf'),'unskilled':('a9b69a','d9c39d','none')}
def coat(name,model,layer='base',zombie=False):
 spec=layout[model];W,H=map(int,spec['size']);scale=4;atlas=Image.new('RGBA',(W*scale,H*scale));base=c('a6b8a2' if zombie else 'cdb8ab')
 if layer=='biome':
  key=next((k for k in BIOME if k in name),'plains');color,accent=map(c,BIOME[key]);symbol='leaf'
 elif layer=='profession':
  key=name.split('/')[-1].split('.')[0];color,accent=map(c,PROF.get(key,PROF['unskilled'])[:2]);symbol=PROF.get(key,PROF['unskilled'])[2]
 else:color,accent=c('ad9aaa'),c('d7c0a3');symbol='none'
 if layer=='profession' and key=='unskilled':return atlas
 for bone,idx,side,u,v,x,y in spec['faces']:
  w,h=(x-u)*scale,(y-v)*scale;b=bone.lower()
  if not w or not h:continue
  if layer=='base' and any(a in b for a in ('helmet','brim','hat','sleeve','jacket')):continue
  if layer!='base' and any(a in b for a in ('head','nose')) and not any(a in b for a in ('helmet','hat')):continue
  if layer=='profession' and 'leg' in b:continue
  r=random.Random(int.from_bytes(hashlib.sha256((name+bone+str(idx)+side).encode()).digest()[:8],'big'))
  f=Image.new('RGBA',(w,h));d=ImageDraw.Draw(f)
  def box(x0,y0,x1,y1):
   a,q=min(w-1,round(x0*w)),min(h-1,round(y0*h));return (a,q,max(a,min(w-1,round(x1*w)-1)),max(q,min(h-1,round(y1*h)-1)))
  def rect(x0,y0,x1,y1,co):d.rectangle(box(x0,y0,x1,y1),fill=(*co,255))
  def ell(x0,y0,x1,y1,co):d.ellipse(box(x0,y0,x1,y1),fill=(*co,255))
  def line(pts,co,width=1):d.line([(round(a*w),round(q*h)) for a,q in pts],fill=(*co,255),width=max(1,width))
  if layer=='base':
   cc=base if ('head' in b or 'nose' in b) else color
   yy,xx=np.mgrid[:h,:w];val=3*np.sin(xx/max(1,w)*math.tau)+3*np.cos(yy/max(1,h)*math.tau)
   f=Image.fromarray(np.uint8(np.clip(np.array(cc)[None,None,:]+val[:,:,None],0,255))).convert('RGBA');d=ImageDraw.Draw(f)
   if 'head' in b and side=='north':
    eye=c('557263' if not zombie else '456166');line([(.10,.29),(.34,.24),(.48,.30),(.63,.24),(.90,.29)],shade(base,-30),max(1,h//15))
    for a0,a1 in ((.10,.37),(.63,.90)):
     ell(a0,.34,a1,.55,c('eee2d5'));ell(a0+.04,.35,a1-.04,.53,eye);ell(a0+.06,.35,a0+.11,.41,c('fff0e3'))
    ell(.12,.59,.30,.67,c('dca6ab'));ell(.70,.59,.88,.67,c('dca6ab'))
    line([(.34,.77),(.47,.82),(.53,.82),(.66,.77)],shade(base,-36),1)
    if zombie:line([(.10,.10),(.26,.17),(.35,.07)],shade(base,-23),2)
   elif 'nose' in b:rect(.05,.05,.95,.94,shade(base,-5));line([(.18,.18),(.18,.65)],shade(base,19),1)
   else:
    line([(.10,.03),(.50,.28),(.90,.03)],accent,2);rect(.43,.29,.57,.80,shade(color,-20));rect(.08,.80,.92,.89,shade(color,-18))
  elif any(a in b for a in ('helmet','hat','brim')):
   # Only meaningful region-specific hoods/profession headwear, leave face clear.
   dohat=(layer=='biome' and key in ('desert','snow','taiga','jungle')) or (layer=='profession' and key in ('farmer','fisherman','librarian','armorer','shepherd'))
   if dohat:
    if 'brim' in b:
     if layer=='profession' and key=='farmer':
      rect(.03,.03,.97,.97,color);line([(.04,.04),(.96,.04),(.96,.96),(.04,.96),(.04,.04)],accent,2)
    elif side=='north':
     rect(0,0,1,.20,color);rect(0,.17,1,.24,accent)
    else:
     rect(0,0,1,.72,color);rect(0,.63,1,.71,accent)
     for q in range(5):line([(.06,q/7+.02),(.94,q/7+.02)],shade(color,11),1)
  elif layer=='biome':
   # Long regional robe, woven border and belt. Texture layer avoids bare nose/head.
   rect(.03,.02,.97,.98,color);rect(.05,.76,.95,.87,shade(color,-20));line([(.10,.02),(.50,.28),(.90,.02)],accent,2)
   for q in (.20,.38,.56):ell(.46,q,.54,q+.055,accent)
   for q in range(6):
    x0=(q+.5)/6;line([(x0,.89),(x0-.025,.93),(x0,.97),(x0+.025,.93),(x0,.89)],accent,1)
  else:
   if side=='north' and ('body' in b or 'arms' in b):
    # Role-specific apron/brooch, base regional robe remains visible at its edges.
    rect(.15,.16,.85,.82,color);line([(.18,.14),(.48,.34),(.82,.14)],accent,2);rect(.15,.75,.85,.82,shade(color,-24))
    rect(.36,.39,.64,.65,shade(color,-14))
    if symbol in ('shield','book','map','brick','wool'):
     rect(.39,.42,.61,.62,accent);line([(.50,.43),(.50,.61)],shade(color,-35),1)
    elif symbol in ('sword','knife','arrow','hammer'):
     line([(.41,.61),(.59,.43)],accent,3);line([(.42,.45),(.59,.61)],shade(accent,-20),1)
    elif symbol in ('leaf','wheat','fish','thread','star'):
     line([(.50,.43),(.50,.61)],accent,2)
     line([(.40,.51),(.60,.51)],accent,2);ell(.44,.45,.56,.58,accent)
   elif 'body' in b or 'arms' in b:
    rect(.08,.10,.92,.72,color);rect(.08,.68,.92,.76,accent)
  if layer!='base':
   # Embroidery clusters add soft pigment depth without filling transparent parts.
   for i in range(max(2,w*h//100)):
    xx,yy=r.randrange(w),r.randrange(h)
    a=f.getpixel((xx,yy))
    if a[3] and i%2:d.line([(xx,yy),(min(w-1,xx+1),yy)],fill=(*shade(a[:3],r.choice([-7,9,13])),255),width=1)
  atlas.paste(f,(u*scale,v*scale))
 return atlas
def make_villagers(out,paths):
 out=Path(out);result={}
 for path in paths:
  zombie='zombie_villager' in path;baby='baby' in path;model=('baby_zombie_villager' if baby else 'zombie_villager_v2') if zombie else ('baby_villager' if baby else 'villager_v2')
  layer='biome' if '/biomes/' in path else 'profession' if '/professions/' in path else 'base'
  if layer=='profession' and 'unskilled' in path:continue
  im=coat(path,model,layer,zombie);p=out/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='TGA' if path.endswith('.tga') else 'PNG');result[path]={'size':list(im.size),'model':layout[model]['geometry'],'layout':model,'faces':len(layout[model]['faces'])}
 return result
