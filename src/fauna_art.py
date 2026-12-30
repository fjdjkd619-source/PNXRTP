"""V2.1 wild and domestic fauna, distinct UV-aware original coats, hide, scales and feathers."""
from pathlib import Path
import math,random,hashlib
import numpy as np
from PIL import Image,ImageDraw
from terrain_art import c,shade
from mob_art import layout
def make_fauna_skin(kind,key,model,col,second,mark,ext):
 W,H=map(int,layout[model]['size']);scale=4 if max(W,H)<=64 else 2;base,secondary,accent=map(c,(col,second,mark));atlas=Image.new('RGBA',(W*scale,H*scale))
 for bone,idx,side,u,v,x,y in layout[model]['faces']:
  w,h=(x-u)*scale,(y-v)*scale;b=bone.lower()
  if not w or not h:continue
  # Equipment geometry has separate texture/overlay; don't paint into a base coat.
  if kind in ('horse','camel','camel_husk') and any(t in b for t in ('saddle','bag','armor','bridle','reins')):continue
  if kind=='horse' and 'muleear' in b and 'donkey' not in key and 'mule' not in key:continue
  if kind=='llama' and any(t in b for t in ('chest','decor','bag')):continue
  r=random.Random(int.from_bytes(hashlib.sha256((key+bone+str(idx)+side).encode()).digest()[:8],'big'))
  head='head' in b or (kind=='allay' and b=='look_at') or (kind in ('squid','glow_squid','happy_ghast','pufferfish') and b=='body')
  alpha=90 if kind=='glow_squid' and ext=='.tga' else (160 if kind=='allay' and 'wing' in b else 255)
  cc=base
  if any(t in b for t in ('mane','tail','ear','horn','fin','wing','tentacle')):cc=secondary
  if any(t in b for t in ('beak','mouth','snout','nose')):cc=accent
  lum={'up':7,'north':3,'down':-10,'south':-3,'east':-6,'west':-4}.get(side,0)
  yy,xx=np.mgrid[:h,:w];f=3*np.sin(xx/max(1,w)*math.tau)+3*np.cos(yy/max(1,h)*math.tau)
  im=Image.fromarray(np.uint8(np.clip(np.array(shade(cc,lum))[None,None,:]+f[:,:,None],0,255))).convert('RGBA');im.putalpha(alpha);d=ImageDraw.Draw(im)
  def box(x0,y0,x1,y1):
   a,q=min(w-1,round(x0*w)),min(h-1,round(y0*h));return (a,q,max(a,min(w-1,round(x1*w)-1)),max(q,min(h-1,round(y1*h)-1)))
  def rect(x0,y0,x1,y1,co):d.rectangle(box(x0,y0,x1,y1),fill=(*co,alpha))
  def ell(x0,y0,x1,y1,co):d.ellipse(box(x0,y0,x1,y1),fill=(*co,alpha))
  def line(pts,co,width=1):d.line([(round(x*w),round(y*h)) for x,y in pts],fill=(*co,alpha),width=max(1,width))
  for q in range(max(2,w*h//100)):
   xx0,yy0=r.uniform(0,.95),r.uniform(0,.95);line([(xx0,yy0),(xx0+.04,yy0+.03)],shade(cc,r.choice([-9,12,17])))
  eyes=c('5f5a72');cheek=c('d6a4ae')
  if kind in ('horse','camel','camel_husk','llama','mooshroom','polar_bear'):
   if head and side in ('east','west') and idx==0:
    # Animals look sideways; eye belongs on lateral face, not just a pasted human face.
    f0=.30 if side=='east' else .40;ell(f0,.25,f0+.28,.57,eyes);ell(f0+.05,.27,f0+.14,.37,c('f5e9d8'));ell(f0+.16,.44,f0+.21,.49,shade(eyes,32));ell(f0+.05,.61,f0+.27,.72,cheek)
    line([(f0,.17),(f0+.28,.20)],shade(cc,-25),2)
   elif head and side=='north' and idx==0:
    if kind=='horse':
     line([(.43,.02),(.54,.18),(.43,.52),(.54,.76)],secondary,max(2,w//6));ell(.15,.55,.42,.82,shade(accent,-16));ell(.58,.55,.85,.82,shade(accent,-16))
    else:
     ell(.15,.29,.39,.56,eyes);ell(.61,.29,.85,.56,eyes);ell(.19,.31,.25,.39,c('f2e7db'));ell(.65,.31,.71,.39,c('f2e7db'));ell(.30,.61,.70,.82,accent);line([(.36,.84),(.5,.89),(.64,.84)],shade(accent,-30),2)
   elif 'mane' in b or 'tail' in b:
    for q in range(6):
     x0=(q+.5)/6;line([(x0,.01),(x0-.04,.32),(x0+.03,.66),(x0-.02,.98)],shade(cc,r.choice([-19,16,24])),max(1,w//20))
   elif 'leg' in b:
    rect(.03,.76,.97,1,accent);line([(.12,.76),(.35,.68),(.62,.72),(.90,.76)],shade(accent,17),1)
   elif kind=='llama' or kind=='polar_bear' or ('skeleton' in key):
    for q in range(max(4,w*h//54)):
     x0=r.uniform(0,.9);y0=r.uniform(0,.9);line([(x0,y0),(x0+.04,y0+.05),(x0+.08,y0+.01)],shade(cc,r.choice([-12,18,24])))
    if 'skeleton' in key and 'body' in b:
     rect(.09,.1,.91,.9,shade(cc,-29))
     for q in (.18,.38,.58,.78):line([(.15,q),(.48,q+.08),(.85,q)],secondary,max(1,h//13))
   elif kind=='mooshroom':
    for q in range(7):
     xx0=r.uniform(0,.8);yy0=r.uniform(0,.8);ell(xx0,yy0,xx0+.14,yy0+.12,secondary)
  elif kind=='turtle':
   if 'body' in b:
    # Carved hexagonal scutes with light rims and jewel centers.
    for j in range(3):
     for i in range(3):
      cx=.18+i*.32+(j%2)*.10;cy=.18+j*.32;pts=[(cx+math.cos(a*math.tau/6)*.17,cy+math.sin(a*math.tau/6)*.17) for a in range(6)]
      d.polygon([(round(a*w),round(q*h)) for a,q in pts],fill=(*shade(base,r.randint(-10,14)),alpha));line(pts+[pts[0]],shade(base,-27),max(1,w//27));line(pts[:3],shade(base,22),1)
   elif head and side=='north':
    for x0 in (.13,.62):ell(x0,.30,x0+.24,.55,eyes);ell(x0+.04,.32,x0+.10,.39,c('f1e7d7'))
    line([(.25,.76),(.50,.83),(.75,.76)],shade(base,-24),2)
   else:
    for q in (.20,.50,.80):line([(.05,q),(.31,q+.08),(.68,q+.02),(.95,q+.06)],shade(cc,-18),1)
  elif kind in ('cod','salmon','dolphin','squid','glow_squid','pufferfish'):
   if head and side in ('east','west','north'):
    if side=='north':
     for x0 in (.13,.63):ell(x0,.25,x0+.24,.47,eyes);ell(x0+.05,.27,x0+.11,.33,c('e9e9d7'))
     line([(.32,.68),(.50,.74),(.68,.68)],shade(cc,-26),1)
    else:
     ell(.30,.25,.59,.56,eyes);ell(.34,.28,.43,.38,c('eee6d4'))
   if kind in ('cod','salmon','pufferfish'):
    if 'body' in b:
     for j in range(4):
      for i in range(5):
       cx=.1+i*.2;cy=.13+j*.25;line([(cx-.07,cy),(cx,cy+.09),(cx+.07,cy)],shade(cc,r.choice([-12,15,20])),1)
    if 'fin' in b:
     for q in (.15,.38,.61,.84):line([(.05,q),(.90,q+.08)],shade(cc,-17),1)
   elif kind=='dolphin' and 'body' in b:
    line([(.01,.65),(.25,.59),(.50,.64),(.75,.59),(.99,.65)],secondary,max(2,h//6))
   elif kind in ('squid','glow_squid') and 'tentacle' in b:
    for q in (.13,.36,.60,.83):ell(.25,q,.77,q+.12,accent);ell(.37,q+.02,.65,q+.08,shade(accent,-21))
   elif kind=='glow_squid':
    for q in range(10):
     x0=r.uniform(.05,.9);y0=r.uniform(.05,.9);ell(x0,y0,x0+.055,y0+.06,accent)
  elif kind=='parrot':
   if head and side=='north':
    for x0 in (.12,.63):ell(x0,.25,x0+.25,.51,eyes);ell(x0+.04,.28,x0+.10,.37,c('faf0dc'))
    ell(.12,.55,.31,.69,cheek);ell(.69,.55,.88,.69,cheek)
   elif 'wing' in b or 'tail' in b:
    for q in (.14,.32,.50,.68,.86):line([(.04,q),(.45,q+.09),(.96,q)],shade(cc,-22),2);line([(.05,q+.035),(.85,q+.07)],accent,1)
  elif kind in ('happy_ghast','armadillo','sniffer','nautilus','zombie_nautilus'):
   if head and side in ('north','east','west') and idx==0:
    if side=='north':
     for x0 in (.12,.63):ell(x0,.27,x0+.25,.54,eyes);ell(x0+.04,.29,x0+.10,.37,c('f9eee2'))
     ell(.12,.61,.29,.69,cheek);ell(.71,.61,.88,.69,cheek);line([(.32,.75),(.50,.83),(.68,.75)],shade(eyes,-10),2)
     if kind=='zombie_nautilus':line([(.12,.17),(.35,.29)],eyes,2);line([(.65,.29),(.88,.17)],eyes,2)
    else:
     ell(.36,.28,.66,.55,eyes);ell(.40,.30,.48,.39,c('f8ebdf'))
   elif kind=='armadillo' and 'body' in b:
    for j in range(5):
     q=.08+j*.19;line([(.02,q),(.20,q+.08),(.40,q),(.60,q+.08),(.80,q),(1,q+.08)],shade(base,-24),max(1,h//22));line([(.03,q+.025),(.20,q+.105),(.4,q+.025),(.6,q+.105),(.8,q+.025)],shade(base,22),1)
   elif kind=='sniffer' and 'body' in b:
    # Moss carpet and long red wool fur. Green tuft shapes vary over warm body.
    if side=='up':rect(0,0,1,1,secondary)
    else:rect(0,0,1,.28,secondary)
    for i in range(20):
     x0=r.uniform(0,.95);y0=r.uniform(0,.25 if side!='up' else .95);line([(x0,y0),(x0+.025,y0+.07),(x0+.05,y0+.03)],shade(secondary,r.choice([-15,13,22])),2)
   elif kind in ('nautilus','zombie_nautilus') and 'body' in b:
    pts=[]
    for q in range(90):
     a=q/89*math.tau*2.7;r0=.04+.40*q/89;pts.append((.5+math.cos(a)*r0,.5+math.sin(a)*r0))
    line(pts,shade(base,-25),max(1,w//18));line([(a+.016,b-.012) for a,b in pts],secondary,max(1,w//23))
   elif kind=='happy_ghast':
    for q in range(5):line([(.08,q*.18+.03),(.4,q*.18+.07),(.68,q*.18+.03),(.91,q*.18+.07)],shade(cc,15),1)
   elif 'coral' in b:
    for q in range(8):
     x0=r.uniform(0,.9);y0=r.uniform(0,.9);ell(x0,y0,x0+.10,y0+.10,accent)
  elif kind in ('bat','allay'):
   if head and side=='north':
    for x0 in (.12,.64):ell(x0,.27,x0+.25,.55,eyes);ell(x0+.04,.29,x0+.10,.37,c('f1e8e2'))
    ell(.12,.61,.29,.70,cheek);ell(.71,.61,.88,.70,cheek);line([(.35,.74),(.50,.82),(.65,.74)],shade(eyes,-10),1)
   elif 'wing' in b:
    for q in (.18,.4,.65,.85):line([(.0,.08),(q,.60),(q+.08,.99)],accent,1)
   elif 'ear' in b:ell(.15,.10,.85,.84,accent)
   else:line([(.15,.17),(.5,.33),(.85,.17)],accent,1)
  atlas.paste(im,(u*scale,v*scale))
 return atlas
def make_fauna(out,paths):
 out=Path(out);result={}
 for entry in paths:
  path,kind,key,model,col,second,mark=entry
  ext='.'+path.rsplit('.',1)[1]
  assert model in layout and not layout[model]['out_of_bounds'],model
  im=make_fauna_skin(kind,key,model,col,second,mark,ext);p=out/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='TGA' if ext=='.tga' else 'PNG');result[path]={'size':list(im.size),'model':layout[model]['geometry'],'layout':model,'faces':len(layout[model]['faces'])}
 return result
