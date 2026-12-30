"""Original animal and special enemy skins. Art follows exact UV box contracts; variants retain recognizable markings."""
from pathlib import Path
import math,hashlib,random
import numpy as np
from PIL import Image,ImageDraw
from terrain_art import c,shade
from mob_art import layout,PALETTE,make_skin
def paint(name,variant,base,secondary,mark,model,ext):
 W,H=map(int,layout[model]['size']);scale=4 if max(W,H)<=64 else (2 if max(W,H)<=128 else 1);atlas=Image.new('RGBA',(W*scale,H*scale));base,secondary,mark=map(c,(base,secondary,mark))
 for bone,idx,side,u,v,x,y in layout[model]['faces']:
  w=(x-u)*scale;h=(y-v)*scale;b=bone.lower()
  if not w or not h:continue
  # The pig's inflated body shell is used only for the cold variant; other variants are flat fur.
  if model=='pig.v3' and b=='body' and idx==0 and 'cold' not in variant:continue
  r=random.Random(int.from_bytes(hashlib.sha256((variant+bone+str(idx)+side).encode()).digest()[:8],'big'));head=('head' in b or b in ('face','bone'))
  col=base; alpha=(1 if model.startswith('baby_') else 4) if ext=='.tga' and name in ('cat','wolf') and 'tame' in variant else 255
  if any(t in b for t in ('wing','fin','frill','gill','ear','horn','tail')):col=secondary
  if 'nose' in b or 'muzzle' in b or 'snout' in b or 'beak' in b:col=mark
  if name=='pig' and head and idx==1:col=mark
  if name=='cow' and head and idx>0:col=secondary if idx not in (1,5) else mark
  if name=='cow' and b=='body' and idx==1 and model!='cow.cold':col=mark
  if name=='chicken' and 'comb' in b:col=mark
  if name=='chicken' and 'beak' in b:col=c('d9af75')
  if 'wing' in b and name=='bee':col=c('dae7e8');alpha=145
  if 'wing' in b and name=='vex':col=c('c9cce6');alpha=175
  lum={'up':9,'north':3,'down':-11,'south':-5,'east':-8,'west':-3}.get(side,0)
  yy,xx=np.mgrid[:h,:w];f=3*np.sin(xx/max(1,w)*math.tau)+3*np.cos(yy/max(1,h)*math.tau)
  im=Image.fromarray(np.uint8(np.clip(np.array(shade(col,lum))[None,None,:]+f[:,:,None],0,255))).convert('RGBA');im.putalpha(alpha);d=ImageDraw.Draw(im)
  def box(x0,y0,x1,y1):
   a,q=min(w-1,round(x0*w)),min(h-1,round(y0*h));return (a,q,max(a,min(w-1,round(x1*w)-1)),max(q,min(h-1,round(y1*h)-1)))
  def rect(x0,y0,x1,y1,co,a=alpha):d.rectangle(box(x0,y0,x1,y1),fill=(*co,a))
  def ell(x0,y0,x1,y1,co,a=alpha):d.ellipse(box(x0,y0,x1,y1),fill=(*co,a))
  def line(pts,co,width=1,a=alpha):d.line([(round(x*w),round(y*h)) for x,y in pts],fill=(*co,a),width=max(1,width))
  for i in range(max(2,w*h//125)):
   q,r0=r.randrange(w),r.randrange(h);d.line([(q,r0),(q+max(1,w//20),r0+1)],fill=(*shade(col,lum+r.choice([-9,10,14])),alpha),width=1)
  if head and side=='north' and not(name in ('pig','cow','chicken') and idx>0) or (name=='bee' and 'body' in b and side=='north') or (name=='frog' and 'body' in b and side=='north'):
   # Distinct recognizable facial masks and eye colors.
   eyes=c('53586f') if 'angry' not in variant else c('b65e76')
   if name=='fox':eyes=c('705267')
   if name=='axolotl':eyes=c('705b79')
   if name=='dragon':eyes=c('e7a9e3')
   if name=='vex':eyes=c('b46f9c')
   if name in ('cat','wolf','fox','rabbit','goat'):
    ell(.21,.47,.79,.96,secondary)
    if name=='fox':line([(.10,.45),(.28,.65),(.49,.57),(.72,.65),(.90,.45)],secondary,max(1,h//6))
   if name=='cat' and any(v in variant for v in ('tabby','calico','jellie','tuxedo','siamese','ragdoll')):
    line([(.22,.02),(.33,.20),(.42,.03)],mark,max(1,h//11));line([(.6,.03),(.69,.20),(.78,.02)],mark,max(1,h//11))
   if name=='wolf' and any(v in variant for v in ('ashen','spotted','striped','woods','rusty')):
    line([(.11,.1),(.26,.26),(.42,.14)],mark,max(1,h//10));line([(.58,.14),(.74,.26),(.89,.1)],mark,max(1,h//10))
   eye_y=.29 if name not in ('frog','dragon') else .20
   for a0,a1 in ((.10,.36),(.64,.90)):
    ell(a0,eye_y,a1,eye_y+.23,eyes);ell(a0+.04,eye_y+.02,a1-.05,eye_y+.18,shade(eyes,12))
    ell(a0+.045,eye_y+.025,a0+.10,eye_y+.095,c('fff0e3'));ell(a1-.08,eye_y+.15,a1-.045,eye_y+.18,shade(eyes,45))
   cheek=c('dda5b5')
   ell(.12,.59,.30,.68,cheek);ell(.70,.59,.88,.68,cheek)
   if name in ('wolf','cat','fox','rabbit'):
    ell(.42,.62,.58,.75,mark);line([(.50,.73),(.50,.83),(.36,.86)],eyes,max(1,h//20));line([(.50,.83),(.64,.86)],eyes,max(1,h//20))
   elif name=='dragon':
    line([(.18,.75),(.38,.84),(.62,.84),(.82,.75)],shade(base,-20),max(1,h//11));rect(.32,.72,.40,.82,c('d6d3e2'));rect(.60,.72,.68,.82,c('d6d3e2'))
    line([(.1,.12),(.25,.03),(.42,.12)],secondary,max(1,h//14));line([(.58,.12),(.75,.03),(.9,.12)],secondary,max(1,h//14))
   else:line([(.34,.77),(.44,.83),(.56,.83),(.66,.77)],eyes,max(1,h//20))
   if 'sleep' in variant:
    rect(.06,eye_y,.94,eye_y+.27,base)
    for x0 in (.10,.64):line([(x0,eye_y+.13),(x0+.12,eye_y+.19),(x0+.26,eye_y+.13)],eyes,max(1,h//15))
   if 'angry' in variant or 'charging' in variant:
    line([(.10,.13),(.36,.30)],shade(eyes,-15),max(1,h//12));line([(.64,.30),(.90,.13)],shade(eyes,-15),max(1,h//12))
  elif name=='bee':
   if 'wing' in b:
    line([(.05,.1),(.25,.28),(.9,.89)],c('a9bcc8'),1,155);line([(.35,.25),(.8,.3)],c('eef4ed'),1,170)
   else:
    # Honey stripes and pollen powder on abdomen.
    for q in (.18,.52,.86):rect(.04,q,.96,q+.11,mark)
    if 'nectar' in variant:ell(.35,.62,.65,.90,c('f7dab0'))
  elif name=='dragon':
   if 'wing' in b:
    for q in (.2,.45,.7):
     line([(.03,.07),(q,.5),(q+.08,.98)],shade(base,-21),max(1,w//23));line([(.06,.08),(q+.04,.50),(q+.12,.96)],secondary,1)
   else:
    for j in range(4):
     q=.08+j*.24;line([(.05,q),(.25,q+.10),(.50,q),(.76,q+.1),(.95,q)],shade(col,-15),max(1,h//26));line([(.10,q+.03),(.28,q+.12),(.48,q+.03)],shade(col,18),1)
  elif name=='axolotl':
   if any(t in b for t in ('gill','fin','tail')):line([(.12,.05),(.35,.40),(.64,.7),(.86,.95)],mark,max(1,w//16));line([(.15,.12),(.50,.45)],shade(secondary,20),1)
   else:
    for q in (.15,.45,.75):ell(q,.2,q+.08,.32,secondary)
  elif name in ('cat','wolf','fox','rabbit','goat','pig','cow'):
   if head and idx>0 and name in ('pig','cow'):
    if side=='north':
     # Muzzle gets its own paired nostrils, not a second set of eyes.
     ell(.15,.23,.39,.66,shade(mark,-30));ell(.61,.23,.85,.66,shade(mark,-30));line([(.10,.12),(.90,.12)],shade(mark,22),1)
   elif name=='pig' and model=='pig.v3' and b=='body' and idx==0:
    for q in range(max(4,w*h//70)):
     xx=r.uniform(0,.95);yy=r.uniform(0,.92);line([(xx,yy),(xx+.03,yy+.06),(xx+.06,yy+.02)],shade(base,r.choice([-14,12,23])),1)
   elif 'ear' in b:ell(.20,.15,.80,.85,mark)
   elif 'tail' in b:rect(.05,.65,.95,.99,secondary)
   elif 'leg' in b or 'paw' in b:rect(0,.70,1,1,secondary);rect(.20,.88,.40,.97,mark);rect(.60,.88,.80,.97,mark)
   else:
    if 'striped' in variant or 'tabby' in variant or name=='fox':
     for q in (.15,.44,.73):line([(.03,q),(.3,q+.06),(.7,q+.02),(.97,q+.1)],mark,max(1,h//18))
    elif 'spotted' in variant or 'calico' in variant or 'splotched' in variant or name=='cow':
     for i in range(4):
      x0=r.uniform(0,.8);y0=r.uniform(0,.8);ell(x0,y0,x0+.20,y0+.17,mark)
    else:
     line([(.08,.14),(.30,.22),(.55,.17),(.73,.24),(.90,.18)],shade(col,13),1)
   if 'tame' in variant and ext=='.tga':
    # Native collar tint mask is 255, adult base material class 4, baby class 1.
    collar=None
    if model=='cat' and b=='body':
     collar={'east':(.00,0,.67,.063),'west':(.33,0,1,.063),'south':(0,0,1,.063),'up':(0,.50,1,.67)}.get(side)
    if model=='baby_cat' and b=='belly':
     collar={'east':(.72,.04,.95,.90),'west':(.05,.04,.27,.90),'north':(0,.66,1,1),'up':(0,.71,1,.86)}.get(side)
    if model=='wolf' and b=='upperbody':
     collar={'east':(0,0,1,.17),'north':(0,0,1,.17),'west':(0,0,1,.17),'south':(0,0,1,.17),'up':(.18,.16,.82,.39)}.get(side)
    if model=='baby_wolf' and b=='body':
     collar={'east':(.65,.05,.97,.94),'west':(.03,.05,.35,.94),'north':(0,.75,1,1),'up':(0,.625,1,.75)}.get(side)
    if collar:
     rect(*collar,c('d1d1d1'),255)
     x0,y0,x1,y1=collar
     if x1-x0>y1-y0:line([(x0,y0),(x1,y0)],c('e9e9e9'),1,255)
     else:line([(x0,y0),(x0,y1)],c('e9e9e9'),1,255)
  elif name=='frog':
   for i in range(6):
    x0=r.uniform(0,.8);y0=r.uniform(0,.8);ell(x0,y0,x0+.08,y0+.10,secondary)
  elif name=='chicken':
   for q in (.15,.4,.65):line([(.05,q),(.28,q+.08),(.52,q+.02),(.80,q+.1)],shade(col,-14),1)
  elif name=='vex':
   if 'wing' in b:line([(.12,.1),(.42,.4),(.85,.90)],mark,2,160)
   else:line([(.2,.05),(.5,.4),(.8,.05)],mark,2);rect(.15,.78,.85,.85,secondary)
  atlas.paste(im,(u*scale,v*scale))
 return atlas
def make_animals(out,allowed,paths):
 result={};out=Path(out)
 pals={
 'cat':{'white':('e6ded6','f1e5d7','ac8e9e'),'tuxedo':('77788b','e9e1d5','857587'),'redtabby':('d7a47f','ead3ad','ae806f'),'siamesecat':('d9c8b7','e6d7ca','9d8793'),'siamese':('d9c8b7','e6d7ca','9d8793'),'britishshorthair':('a9a9bb','c5c6cf','8c8da4'),'calico':('e5d4c7','eee2d8','c39b82'),'persian':('d4c3b9','ede0ce','a895a1'),'ragdoll':('d9d4cd','eee3db','9b93a4'),'tabby':('b3a08d','daceb7','968177'),'jellie':('b6abae','e6dacd','938e9e'),'allblackcat':('686879','888598','9f8ba7')},
 'wolf':{'default':('c3c0c2','e4ded3','9696a4'),'ashen':('a3a6b0','c8c8ce','777e94'),'black':('6d7083','9293a4','858299'),'chestnut':('b29383','d5bcaa','937b7d'),'rusty':('c59684','e0bfa5','a17b78'),'snowy':('e4e0de','ece8e1','b8b2c1'),'spotted':('c3bdad','e7dccb','9690a1'),'striped':('c1b19d','dacebc','938475'),'woods':('928d83','b7b2a1','777486')},
 'axolotl':{'blue':('a2a3d8','d3b6e0','d69eba'),'cyan':('9ed3d6','d1e3df','c2a8d7'),'gold':('e4c28c','eeddb0','df9caa'),'lucy':('e5b7cd','f0d7db','d28fb1'),'wild':('99ad9d','c4c9ad','b29aaa')},
 'rabbit':{'brown':('b99b87','e0c8b2','997f85'),'white':('e7ded7','eee5df','bba1ac'),'black':('737387','9493a5','a187a1'),'white_splotched':('ded5cb','efe4da','a497a1'),'gold':('d7b78a','eddbb6','b99386'),'salt':('b1b2c0','d4d0d5','8d8ca1'),'toast':('b59c92','dfc6b7','9b8385')}}
 for species,entries in paths.items():
  for path0 in entries:
   ext='.tga' if path0+'.tga' in allowed else '.png';path=path0+ext
   if path not in allowed:continue
   n=path0.split('/')[-1]
   if 'saddle' in n:continue
   variant=n;baby='baby' in n;model=('baby_' if baby else '')+species
   if model not in layout:continue
   if species in pals:
    key=n
    for suffix in ('_tame_baby','_angry_baby','_tame','_angry','_baby'):key=key.replace(suffix,'')
    key=key.removeprefix(species+'_')
    if species=='wolf' and key=='wolf':key='default'
    if species=='rabbit' and not baby:model='rabbit.v2'
    v=pals[species].get(key)
    if not v:continue
   elif species=='bee':v=('e3c28d','e9d9b8','967b85')
   elif species=='fox':v=('c99a83','f1decd','967984') if not any(x in n for x in ('arctic','snow')) else ('dde0de','f2e7dd','a7a5b6')
   elif species=='frog':v=('9fbd9e','c6d6ad','8da1a1') if 'temperate' in n else (('d0c7ae','e9dbc6','b8a8b4') if 'warm' in n else ('99b3bd','c5d6d7','a9a3c5'))
   elif species=='goat':v=('ddd2c0','eee2d4','b29f9c')
   elif species=='chicken':
    if 'cold' in n and not baby:model='chicken.cold'
    v=('d9d4db','eee3dc','b7a3b8') if 'cold' in n else (('e4d8c8','e9dfcf','c3a492') if 'warm' not in n else ('c9ab91','e5c4aa','b98a8c'))
   elif species=='pig':
    if not baby:model='pig.v3'
    if 'cold' in n:v=('d7c4c0','e8d8d1','bd99ab')
    elif 'warm' in n:v=('c8a08b','e0bfa5','b78d88')
    else:v=('d9b0ba','eac5ca','c98fa5')
   elif species=='cow':
    if not baby:model='cow.cold' if 'cold' in n else ('cow.warm' if 'warm' in n else 'cow.v2')
    if 'cold' in n:v=('d5b9ab','efd7c4','a68d98')
    elif 'warm' in n:v=('c6a083','e0bfa4','946f79')
    else:v=('b6a094','e2cfc0','97828b')
   elif species=='vex':v=('b7bddc','c9d4e5','a59bc9')
   else:continue
   im=paint(species,variant,*v,model,ext)
   p=out/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='TGA' if ext=='.tga' else 'PNG');result[path]={'size':list(im.size),'model':layout[model]['geometry'],'layout':model,'faces':len(layout[model]['faces'])}
 # Confirmed special enemies including original native TGA dragon.
 for name,model,k,ext in [('hoglin','baby_hoglin','hoglin/hoglin_baby','.png'),('zoglin','hoglin','zoglin/zoglin','.png'),('zoglin','baby_hoglin','zoglin/zoglin_baby','.png')]:
  path='textures/entity/'+k+ext
  if path not in allowed:continue
  im=make_skin(name,model,ext);p=out/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p);result[path]={'size':list(im.size),'model':layout[model]['geometry'],'layout':model,'faces':len(layout[model]['faces'])}
 for path,ext in [('textures/entity/dragon/dragon','.tga'),('textures/entity/dragon/dragon_exploding','.png')]:
  if path+ext not in allowed:continue
  im=paint('dragon',path,'6b6185','b7a2d0','9c83b3','ender_dragon',ext);p=out/(path+ext);p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='TGA' if ext=='.tga' else 'PNG');result[path+ext]={'size':list(im.size),'model':layout['ender_dragon']['geometry'],'layout':'ender_dragon','faces':len(layout['ender_dragon']['faces'])}
 # Sheep has a native TGA dye-mask material. Use neutral wool and intrinsic skin with target semantic alpha.
 for baby,k in [(False,'sheep/sheep'),(True,'sheep/sheep_baby')]:
  path='textures/entity/'+k+'.tga'
  if path not in allowed:continue
  model='baby_sheep' if baby else 'sheep';spec=layout[model];W,H=map(int,spec['size']);scale=4;im=Image.new('RGBA',(W*scale,H*scale));base=c('d9c8b7');mask=1 if baby else 3
  for bone,idx,side,u,v,x,y in spec['faces']:
   w=(x-u)*scale;h=(y-v)*scale;b=bone.lower();head='head' in b;wool='wool_' in b
   f=Image.new('RGBA',(w,h),(*base,mask));d=ImageDraw.Draw(f)
   r=random.Random(int.from_bytes(hashlib.sha256((bone+side).encode()).digest()[:8],'big'))
   if wool or (baby and 'body' in b):
    f=Image.new('RGBA',(w,h),(219,219,219,255));d=ImageDraw.Draw(f)
    for q in range(max(3,w*h//32)):
     xx=r.randrange(w);yy=r.randrange(h);rad=r.randrange(2,max(3,min(w,h)//5));v0=r.randrange(191,224);d.arc((xx-rad,yy-rad,xx+rad,yy+rad),0,330,fill=(v0,v0,v0,255),width=2);d.arc((xx-rad-1,yy-rad-1,xx+rad-1,yy+rad-1),190,310,fill=(235,235,235,255),width=1)
   else:
    # neutral fleece tufts on visible sheared/baby skin, preserving color-mask classes
    for q in range(max(2,w*h//50)):
     xx=r.randrange(w);yy=r.randrange(h);v0=r.randrange(195,225);d.ellipse((xx,yy,xx+2,yy+2),fill=(v0,v0,v0,255))
    if head and side=='north':
     d.rectangle((int(w*.18),int(h*.30),int(w*.82),int(h*.79)),fill=(*base,mask))
     for z in (.24,.65):
      xx=int(w*z);yy=int(h*.41);d.ellipse((xx,yy,xx+max(2,w//7),yy+max(2,h//6)),fill=(*c('655a76'),mask));d.point((xx+1,yy+1),fill=(*c('f9eee2'),mask))
     d.ellipse((int(w*.39),int(h*.63),int(w*.61),int(h*.80)),fill=(*c('c894a5'),mask));d.line([(int(w*.44),int(h*.80)),(int(w*.55),int(h*.84))],fill=(*c('8c6e83'),mask),width=1)
   im.paste(f,(u*scale,v*scale))
  p=out/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='TGA');result[path]={'size':list(im.size),'model':spec['geometry'],'layout':model,'faces':len(spec['faces'])}
 return result
