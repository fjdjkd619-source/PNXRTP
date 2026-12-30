"""Original 2x/4x-resolution character atlas art using documented cube UV boxes.
No vanilla/Pastel raster data, no model changes. Native TGA alpha encodes material behavior.
"""
from pathlib import Path
import math, json,random,hashlib
import numpy as np
from PIL import Image,ImageDraw
from terrain_art import c,shade
layout=json.loads((Path(__file__).parent/'uv_layout.json').read_text())
# body skin / tunic / trousers or secondary / ornament / eyes, cheeks
PALETTE={
'zombie':('93b49a','829bb9','7a678e','e0b98b','334754','c6b3b0'),
'husk':('c6ab86','b5a38c','867e91','e5c193','624d59','d6a38f'),
'drowned':('6baca9','748d96','657f88','d9b786','9de5d9','b5a8b7'),
'skeleton':('dfd7c7','a9a4a5','b2adb7','e1ca9c','4b4d65','d5a5a9'),
'stray':('c4dbe4','728ea9','747893','d8e5e3','516b8b','c0b9d1'),
'bogged':('bdc7a6','879c81','7a8578','e8c19c','4f6966','d5aaaa'),
'wither_skeleton':('6c687b','514e64','59566c','c4b8db','cfb3e8','9385ad'),
'creeper':('8daf83','7fa786','6a937a','e6d6a5','405d63','d8b8b0'),
'spider':('877e97','817489','746d85','d8a7c7','e699b8','cba5c4'),
'cave_spider':('648d97','638e91','547982','c2d4d7','f0a2b3','c7a1bb'),
'enderman':('514e6e','49455f','42425b','c8acdf','f6b6ed','9f91b8'),
'ghast':('e4dbe9','d3c7db','c6bfd7','ead5de','8e668a','e6b4cb'),
'blaze':('e1b06f','d5956e','a87773','f9e3aa','704c63','e9a1a1'),
'phantom':('7889b5','747aa3','7d739c','b8d5e0','e6d7f0','ccabc9'),
'witch':('c1b6a4','877ab2','6f6a97','dfbfc6','5f5773','d8a5b6'),
'pillager':('b5b6b5','a17f9e','686779','d9b5ad','55596c','d7a6ad'),
'vindicator':('b4b9b1','788f9e','697486','e5c7a7','5a5b6b','d7a7af'),
'evoker':('aaa9b7','665d90','71668b','e9c391','75709b','c9a5c4'),
'ravager':('9ba3a5','7d828f','666d7e','dac2a0','e1b8c5','c6a9ad'),
'warden':('485f70','435569','41495f','8cdbd6','c8eee8','87b7c5'),
'guardian':('82b4b1','6c9eac','678d9e','e4c59a','665b7e','c6a9b5'),
'guardian_elder':('d7c9b2','b5b1ae','a5a8ab','c79caf','6f6683','d6a9b3'),
'piglin':('d9afae','ae8f7a','897e91','e6c991','5e596a','e9b5c2'),
'piglin_brute':('c49c9e','6d657b','605c70','e8c080','5f5467','df9ca7'),
'zombie_piglin':('bea8a6','8d9f88','92808c','e1bd98','655367','d6a6b1'),
'zombie_villager':('a6b8a2','ad8a9e','847a94','d7b885','405e63','d0a6b1'),
'silverfish':('b0b2c4','8991ad','8a92a4','d0ccdf','77748f','c4abbc'),
'endermite':('9c83b6','8477ad','6d6996','cfc0e2','e4b7e6','d8acd6'),
'slime':('a2d0aa','83bc9e','84b9a2','d7edbc','526f70','d8c8bc'),
'magma_cube':('a97079','8f5f76','785b71','efbc86','fdd5a0','e6a8a2'),
'breeze':('a9bfdc','9baacf','988ebf','e3e1ef','e5b9e3','c6b5d7'),
'wither':('797286','615d76','5a536d','cfc3de','e4c2ed','c5a5d6'),
'hoglin':('cfa5a2','a77e83','8b7283','e2c6ad','624f66','ddadba'),
'zoglin':('b3b69e','8c9b8a','898089','d6baa7','576570','d3a9b8'),
'shulker':('c9b3dc','b09ecb','9287b5','ecd8e7','716384','dfafd2')}
def color(s):return c(s)
def face_art(name,bone,index,side,w,h,palette,tga=False,overlay=False):
 skin,cloth,leg,gold,eye,blush=map(color,palette);b=bone.lower()
 seed=int.from_bytes(hashlib.sha256((name+bone+str(index)+side).encode()).digest()[:8],'big');r=random.Random(seed)
 ishead='head' in b or b in ('head1','head2','head3') or (name.startswith('ghast') and b=='body')
 # Semantic character design: tunics, brocade, stitches, bones, fins, potion straps.
 humanoid=name in ('zombie','husk','drowned','skeleton','stray','bogged','wither_skeleton','witch','pillager','vindicator','evoker','piglin','piglin_brute','zombie_piglin','zombie_villager')
 bonefolk=name in ('skeleton','stray','bogged','wither_skeleton','wither')
 role='skin'
 if humanoid and not bonefolk:
  if 'body' in b or 'jacket' in b or 'sleeve' in b or ('hat' in b and name=='witch'):role='cloth'
  elif 'leg' in b or 'pants' in b:role='leg'
 if name=='warden' and ('rib' in b or 'tendril' in b):role='ornament'
 if name=='guardian' and ('spike' in b or 'tail' in b):role='ornament'
 if name=='blaze' and 'parts' in b:role='ornament'
 if name=='slime' and ('eye' in b or 'mouth' in b):role='eye'
 if name=='magma_cube' and 'inside' in b:role='ornament'
 if name=='shulker' and not ishead:role='cloth'
 bc={'skin':skin,'cloth':cloth,'leg':leg,'ornament':gold,'eye':eye}[role]
 lum={'up':7,'north':3,'down':-11,'south':-4,'east':-8,'west':-3}.get(side,0)
 alpha=252 if name=='drowned' and tga else (90 if name=='blaze' and tga else (126 if name=='magma_cube' and tga and 'inside' not in b else 255))
 if name=='magma_cube' and tga and 'inside' in b:alpha=29
 # Secondary shell/hair layer: never cover the whole face with an opaque duplicate.
 if overlay:
  im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
  if name=='enderman' and ishead:return im
  for i in range(max(1,w*h//100)):
   x=r.randrange(max(1,w));y=r.randrange(max(1,h));q=max(1,min(w,h)//7)
   d.polygon([(x,y),(x+q,y-1),(x+q+1,y+q),(x-1,y+q)],fill=(*shade(bc,-9),208 if name=='drowned' else 255))
  return im
 yy,xx=np.mgrid[:h,:w];f=3*np.sin(xx/max(1,w)*math.tau)+3*np.cos(yy/max(1,h)*math.tau)+2*np.sin((xx+yy)/max(w,h)*math.tau*2)
 arr=np.uint8(np.clip(np.array(shade(bc,lum))[None,None,:]+f[:,:,None],0,255));im=Image.fromarray(arr).convert('RGBA');im.putalpha(alpha);d=ImageDraw.Draw(im)
 def box(x0,y0,x1,y1):
  a,b=min(w-1,round(x0*w)),min(h-1,round(y0*h));return (a,b,max(a,min(w-1,round(x1*w)-1)),max(b,min(h-1,round(y1*h)-1)))
 def rect(x0,y0,x1,y1,co,a=alpha):d.rectangle(box(x0,y0,x1,y1),fill=(*co,a)) if x1>x0 and y1>y0 else None
 def line(points,co,width=1,a=alpha):d.line([(round(x*w),round(y*h)) for x,y in points],fill=(*co,a),width=max(1,width))
 def ell(x0,y0,x1,y1,co,a=alpha):d.ellipse(box(x0,y0,x1,y1),fill=(*co,a))
 # Controlled small paint clusters, natural contour shading, material-specific edge accents.
 if min(w,h)>=5:
  for i in range(max(3,w*h//95)):
   x=r.randrange(w);y=r.randrange(h);s=max(1,min(w,h)//12)
   d.line([(x,y),(x+s,y)],fill=(*shade(bc,lum+r.choice([-10,9,13])),alpha),width=1)
  rect(0,0,1,.05,shade(bc,lum+10));rect(0,.92,1,1,shade(bc,lum-12))
 if ishead:
  if side=='north':
   if name=='warden':
    # Blind beast, deep face slit and luminous branching sigils; never add ordinary eyes.
    rect(.15,.16,.85,.66,shade(skin,-20));line([(.17,.18),(.39,.31),(.28,.55)],gold,2);line([(.83,.18),(.61,.31),(.72,.55)],gold,2);ell(.30,.66,.70,.9,shade(skin,-32));line([(.35,.68),(.65,.68)],gold,1)
   elif name=='guardian' or name=='guardian_elder':
    # Separate eye bone supplies the actual iris; face is a protective keratin mask.
    rect(.24,.22,.76,.72,shade(bc,-20));line([(.15,.2),(.35,.1),(.65,.1),(.85,.2)],gold,2);line([(.2,.8),(.5,.91),(.8,.8)],shade(bc,-18),2)
   elif name=='creeper':
    # Preserve iconic distinct creeper mouth; expressive round eyes with leaf freckles.
    for a0,a1 in ((.12,.41),(.59,.88)):
     ell(a0,.29,a1,.57,eye);ell(a0+.04,.30,a0+.10,.39,shade(gold,25))
    rect(.40,.55,.60,.82,eye);rect(.28,.68,.43,.90,eye);rect(.57,.68,.72,.90,eye)
    rect(.19,.62,.30,.67,blush);rect(.70,.62,.81,.67,blush)
    line([(.30,.12),(.45,.06),(.50,.21),(.64,.1)],shade(skin,18),2)
   elif name in ('spider','cave_spider'):
    # Native emissive eyes have alpha 3; TGA shader interprets it, not opacity.
    for x,y,z in [( .13,.34,.15),(.37,.25,.23),(.62,.25,.23),(.85,.34,.15),(.28,.12,.10),(.72,.12,.10)]:
     ell(x-z/2,y,x+z/2,y+z,eye,3 if tga else 255);ell(x-z/4,y+.01,x+z/4,y+.05,shade(eye,22),3 if tga else 255)
    rect(.25,.68,.75,.73,shade(skin,-30));rect(.31,.73,.38,.88,gold);rect(.62,.73,.69,.88,gold)
    rect(.14,.55,.28,.61,blush);rect(.72,.55,.86,.61,blush)
   elif name=='enderman':
    rect(.10,.39,.45,.57,shade(eye,-40),3);rect(.55,.39,.90,.57,shade(eye,-40),3);rect(.20,.41,.38,.54,eye,3);rect(.62,.41,.80,.54,eye,3);rect(.29,.42,.35,.47,shade(eye,30),3);rect(.65,.42,.71,.47,shade(eye,30),3)
    line([(.12,.75),(.35,.82),(.65,.82),(.88,.75)],shade(skin,-16),2)
    line([(.23,.18),(.41,.1),(.50,.16),(.60,.1),(.77,.18)],shade(skin,17),1)
   else:
    # Rounded but dangerous eyes, hand-painted brow, highlights, cheeks.
    ghost=name=='ghast';shooting='shooting' in bone
    for a0,a1 in ((.13,.40),(.60,.87)):
     ell(a0,.32,a1,.57,shade(eye,-10));ell(a0+.045,.33,a1-.045,.52,eye)
     ell(a0+.065,.34,a0+.13,.40,shade(gold,32));ell(a1-.10,.48,a1-.06,.52,shade(eye,35))
     line([(a0,.25),(a1,.28)],shade(bc,-23),max(1,h//22))
    ell(.12,.62,.29,.71,blush);ell(.71,.62,.88,.71,blush)
    if name in ('skeleton','stray','bogged','wither_skeleton','wither'):
     rect(.35,.68,.65,.85,shade(eye,-8));rect(.37,.71,.44,.78,skin);rect(.53,.71,.60,.78,skin);rect(.46,.59,.54,.67,shade(skin,-30))
    elif name in ('blaze','phantom','ravager'):
     rect(.34,.72,.66,.82,shade(eye,-12));rect(.36,.72,.43,.77,gold);rect(.57,.72,.64,.77,gold)
    else:
     line([(.36,.74),(.43,.80),(.56,.80),(.64,.74)],shade(eye,-8),max(1,h//14))
     rect(.47,.59,.53,.64,shade(bc,-20))
    if name in ('zombie','husk','drowned','zombie_villager'):
     # Different story-specific details on face: linen desert wrap, kelp crown, forest moss.
     line([(.05,.12),(.21,.16),(.29,.07),(.42,.14)],shade(skin,-24),2)
     line([(.19,.12),(.19,.20)],gold,1);line([(.31,.11),(.31,.18)],gold,1)
     if name=='husk':
      rect(.05,.04,.95,.17,shade(gold,-8));line([(.08,.12),(.88,.09)],shade(cloth,-20),1)
      rect(.06,.68,.22,.85,cloth);line([(.08,.73),(.20,.75)],gold,1)
     elif name=='drowned':
      for k in range(3):
       q=.57+k*.12;line([(q,.16),(q-.06,.1),(q+.04,.02)],shade(skin,18),2)
      line([(.15,.80),(.23,.89),(.27,.96)],shade(gold,-3),1)
     else:
      rect(.06,.05,.22,.17,shade(skin,-18));rect(.75,.07,.87,.17,shade(skin,14))
      line([(.34,.75),(.45,.81),(.53,.79),(.62,.72)],eye,2)
    if name in ('pillager','vindicator','evoker','witch'):
     # Each illager has a recognizable expression, not the same happy face.
     line([(.12,.22),(.40,.30)],shade(eye,-10),max(2,h//13));line([(.60,.30),(.88,.22)],shade(eye,-10),max(2,h//13))
     rect(.35,.68,.65,.82,shade(skin,-2));line([(.34,.79),(.48,.72),(.65,.78)],eye,max(1,h//15))
     if name=='evoker':
      line([(.18,.09),(.31,.06),(.50,.14),(.69,.06),(.82,.09)],gold,2)
      ell(.45,.12,.55,.23,gold)
     elif name=='witch':
      line([(.55,.11),(.68,.16),(.80,.11)],cloth,2);ell(.82,.54,.91,.65,shade(skin,-18))
     elif name=='vindicator':
      line([(.09,.08),(.30,.14),(.42,.04)],shade(skin,-22),2);line([(.12,.07),(.15,.19)],gold,1)
    if name in ('piglin','piglin_brute','zombie_piglin'):
     rect(.33,.56,.67,.77,shade(skin,-13));ell(.40,.60,.47,.68,shade(eye,-5));ell(.53,.60,.60,.68,shade(eye,-5));rect(.24,.62,.34,.75,gold);rect(.66,.62,.76,.75,gold)
     if name=='piglin_brute':line([(.12,.19),(.40,.31)],eye,3);line([(.60,.31),(.88,.19)],eye,3)
    if name=='ghast':
     line([(.25,.55),(.24,.72),(.20,.80)],shade(blush,-12),2);line([(.75,.55),(.76,.72),(.80,.80)],shade(blush,-12),2)
    if name=='blaze':
     line([(.12,.18),(.30,.07),(.50,.15),(.70,.07),(.88,.18)],gold,2)
    if name in ('skeleton','stray','bogged','wither_skeleton','wither'):
     line([(.11,.12),(.18,.08),(.21,.19),(.34,.22)],shade(skin,-18),1)
     if name=='bogged':ell(.69,.06,.93,.21,cloth);line([(.75,.11),(.90,.09)],shade(cloth,22),1)
     if name=='stray':rect(.08,.05,.92,.16,cloth);line([(.10,.12),(.90,.12)],gold,1)
   if name in ('ghast','phantom'):line([(.12,.90),(.38,.95),(.62,.95),(.88,.9)],shade(bc,17),1)
  else:
   if side!='down':
    # Fine strands, fur scales or carved magical pattern wrapping skull.
    for i in range(4):
     x=(i+.5)/4;line([(x,.10),(x-.04,.24),(x+.03,.45)],shade(bc,-13),1);line([(x+.04,.09),(x+.01,.23)],shade(bc,13),1)
   if name=='stray':line([(.10,.1),(.10,.8),(.90,.8),(.90,.1)],cloth,max(1,h//12))
 elif bonefolk:
  if 'body' in b and side in ('north','south'):
   rect(.16,.08,.84,.83,shade(bc,-24));rect(.44,.07,.56,.94,shade(skin,12))
   for j in range(4):
    q=.18+j*.17;line([(.18,q),(.38,q+.04),(.5,q+.05),(.62,q+.04),(.82,q)],shade(skin,13),max(1,h//15));line([(.19,q+.055),(.4,q+.08)],shade(skin,-10),1)
  else:
   rect(.24,.08,.75,.92,skin);rect(.36,.07,.46,.91,shade(skin,15));rect(.14,.82,.86,.98,shade(skin,-10))
 elif humanoid and role in ('cloth','leg'):
  # Medieval embroidered clothing: layered hems, placket, leather belt, pockets.
  rect(.08,.02,.15,.98,shade(bc,-17));rect(.85,.02,.92,.98,shade(bc,-12))
  rect(.12,.82,.88,.89,shade(bc,-25));rect(.14,.85,.86,.88,gold)
  if 'body' in b or 'jacket' in b:
   line([(.15,.02),(.50,.28),(.85,.02)],shade(bc,-32),max(1,w//12));line([(.16,.04),(.50,.30),(.84,.04)],gold,1)
   rect(.45,.24,.55,.76,shade(bc,-20))
   for q in (.36,.49,.62):ell(.46,q,.54,q+.06,gold)
   rect(.12,.56,.33,.72,shade(bc,-16));rect(.16,.57,.29,.59,gold)
   rect(.08,.75,.92,.85,leg);rect(.41,.74,.59,.86,gold);rect(.46,.77,.54,.83,shade(bc,-35))
  else:
   rect(.16,.9,.84,.98,shade(leg,-22));line([(.18,.57),(.35,.50),(.56,.57)],shade(bc,18),1)
 elif humanoid and 'arm' in b:
  rect(0,0,1,.38,cloth);rect(0,.31,1,.38,gold);rect(.2,.80,.8,.93,shade(skin,-19))
 elif name=='creeper':
  for i in range(3):
   x=(i+.5)/3;line([(x,.05),(x-.12,.31),(x+.08,.51),(x-.07,.82)],shade(skin,-15),max(1,w//16));ell(x-.1,.28,x+.06,.4,shade(skin,20))
 elif name in ('spider','cave_spider','silverfish','endermite','hoglin','zoglin'):
  for i in range(5):
   q=i*.2;line([(.04,q+.06),(.30,q+.02),(.70,q+.02),(.96,q+.06)],shade(bc,-20),max(1,h//27));line([(.10,q+.09),(.90,q+.09)],shade(bc,14),1)
  if b.startswith('body1') or (name=='endermite' and side=='up'):ell(.30,.25,.70,.72,shade(gold,-8));ell(.39,.35,.61,.61,shade(bc,-13))
 elif name=='warden':
  line([(.08,.17),(.35,.30),(.28,.50),(.52,.63),(.43,.85)],gold,max(1,w//18));line([(.92,.17),(.65,.3),(.72,.5),(.48,.63),(.57,.85)],shade(gold,-10),max(1,w//22))
  if 'body' in b:
   for q in (.22,.42,.62,.82):line([(.08,q),(.32,q+.07),(.65,q+.07),(.92,q)],shade(gold,9),max(1,w//20))
 elif name in ('guardian','guardian_elder','phantom'):
  for i in range(3):
   y=(i+.5)/3;line([(.06,y),(.30,y-.10),(.54,y+.02),(.94,y-.1)],shade(bc,-20),max(1,h//24));line([(.06,y+.04),(.32,y-.06),(.56,y+.06),(.94,y-.06)],gold,1)
 elif name in ('blaze','magma_cube','breeze','wither'):
  # Layered magical rods and glowing etched bands.
  for q in (.12,.45,.78):rect(.04,q,.96,q+.07,gold);rect(.06,q+.08,.94,q+.15,shade(bc,-22))
  rect(.39,.10,.53,.90,shade(bc,25))
 elif name=='slime':
  if role=='eye':ell(.17,.17,.56,.53,shade(gold,28))
  else:ell(.12,.13,.43,.39,shade(bc,28));ell(.20,.18,.32,.28,shade(gold,20));rect(.08,.82,.92,.91,shade(bc,-16))
 elif name=='shulker':
  rect(.08,.10,.92,.90,shade(bc,-16));rect(.12,.13,.88,.86,shade(bc,9));line([(.15,.5),(.5,.15),(.85,.5),(.5,.85),(.15,.5)],gold,max(1,w//22))
 elif name=='enderman':
  line([(.12,.12),(.37,.30),(.26,.65),(.53,.89)],shade(skin,19),1);line([(.90,.11),(.70,.30),(.79,.65),(.50,.89)],shade(skin,-14),1)
 elif name in ('ghast','ravager'):
  line([(.12,.11),(.25,.28),(.18,.50),(.35,.78)],shade(bc,-18),1);line([(.85,.11),(.75,.28),(.82,.50),(.65,.78)],shade(bc,14),1)
 if name=='guardian' or name=='guardian_elder':
  if 'eye' in b:
   rect(0,0,1,1,shade(gold,10));ell(.15,.13,.85,.87,eye);ell(.26,.18,.48,.39,shade(gold,30))
 return im
def make_skin(name,model,ext='.png',variant=None):
 spec=layout[model];W,H=map(int,spec['size']);scale=4 if max(W,H)<=64 else 2
 atlas=Image.new('RGBA',(W*scale,H*scale),(0,0,0,0)); palette=PALETTE[name]
 # Shared UV boxes paint exactly once; larger base faces and explicitly mapped secondary regions.
 for bone,idx,side,u,v,x,y in spec['faces']:
  w=(x-u)*scale;h=(y-v)*scale;b=bone.lower()
  if not w or not h:continue
  overlays=('hat'==b and name!='witch') or any(t in b for t in ('jacket','sleeve','pants')) or (model=='baby_zombie' and b=='head' and idx==1) or (model=='piglin' and idx==1 and ('body' in b or 'arm' in b or 'leg' in b))
  f=face_art(name,bone,idx,side,w,h,palette,ext=='.tga',overlays)
  if variant=='shooting' and model=='ghast' and b=='body' and side=='north':
   d=ImageDraw.Draw(f);d.ellipse((int(w*.34),int(h*.61),int(w*.66),int(h*.91)),fill=(*c('936b87'),255));d.ellipse((int(w*.40),int(h*.68),int(w*.6),int(h*.83)),fill=(*c('db9eaf'),255))
  atlas.paste(f,(u*scale,v*scale))
 # Slime shell is separate logical 8³ outer cube at UV 0,0.
 if model=='slime':
  for side,u,v,w,h in [('east',0,8,8,8),('north',8,8,8,8),('west',16,8,8,8),('south',24,8,8,8),('up',8,0,8,8),('down',16,0,8,8)]:
   f=Image.new('RGBA',(w*scale,h*scale),(*c('add8b4'),85));d=ImageDraw.Draw(f);d.line([(1,1),(w*scale-2,1)],fill=(*c('dcecc7'),135),width=2);d.line([(1,1),(1,h*scale-2)],fill=(*c('c8e4b9'),125),width=2)
   atlas.paste(f,(u*scale,v*scale))
 return atlas
SPECS=[
('zombie','zombie','zombie/zombie','.png'),('zombie','baby_zombie','zombie/zombie_baby','.png'),('husk','husk','zombie/husk','.png'),('husk','baby_zombie','zombie/husk_baby','.png'),('drowned','drowned','zombie/drowned','.tga'),('drowned','baby_zombie','zombie/drowned_baby','.tga'),
('skeleton','skeleton','skeleton/skeleton','.png'),('stray','stray','skeleton/stray','.png'),('bogged','bogged','skeleton/bogged','.png'),('wither_skeleton','wither_skeleton','skeleton/wither_skeleton','.png'),
('creeper','creeper','creeper/creeper','.png'),('spider','spider','spider/spider','.tga'),('cave_spider','spider','spider/cave_spider','.tga'),('enderman','enderman','enderman/enderman','.tga'),('blaze','blaze','blaze','.tga'),('phantom','phantom','phantom','.tga'),
('ghast','ghast','ghast/ghast','.png'),('ghast','ghast','ghast/ghast_shooting','.png'),('witch','witch','witch','.png'),('pillager','pillager','pillager','.png'),('vindicator','vindicator','vindicator','.png'),('evoker','evoker','illager/evoker','.png'),('ravager','ravager','illager/ravager','.png'),('warden','warden','warden/warden','.png'),
('slime','slime','slime/slime','.png'),('magma_cube','magma_cube_v2','slime/magmacube_v2','.tga'),('silverfish','silverfish','silverfish','.png'),('endermite','endermite','endermite','.png'),('guardian','guardian','guardian','.png'),('guardian_elder','guardian','guardian_elder','.png'),('breeze','breeze','breeze/breeze','.png'),('wither','wither_boss','wither_boss/wither','.png'),
('piglin','piglin','piglin/piglin','.png'),('piglin','baby_piglin','piglin/piglin_baby','.png'),('piglin_brute','piglin','piglin/piglin_brute','.png'),('zombie_piglin','piglin','piglin/zombie_piglin','.png'),('zombie_piglin','baby_piglin','piglin/zombie_piglin_baby','.png'),
('zombie_villager','zombie_villager_v2','zombie_villager2/zombie-villager','.png'),('zombie_villager','baby_zombie_villager','zombie_villager2/zombie-villager_baby','.png'),
('hoglin','hoglin','hoglin/hoglin','.png'),('zoglin','hoglin','hoglin/zoglin','.png')]
def make_mobs(out,allowed):
 result={}
 for name,model,path,ext in SPECS:
  path='textures/entity/'+path+ext
  if path not in allowed:continue
  im=make_skin(name,model,ext,'shooting' if path.endswith('ghast_shooting.png') else None)
  p=Path(out)/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='TGA' if ext=='.tga' else 'PNG');result[path]={'size':list(im.size),'model':layout[model]['geometry'],'layout':model,'faces':len(layout[model]['faces'])}
 # Shulker variants have distinct material palettes; preserve shell/head UV and all dye names.
 orig=PALETTE['shulker']
 for key,col in {'undyed':'c9b3dc','white':'e3ded9','black':'737184','blue':'8ea7d5','cyan':'91c9c4','brown':'ad9686','gray':'9c9fa8','green':'9ebba0','light_blue':'a3c9df','lime':'c4d2a1','magenta':'c69acb','orange':'e0bb9b','pink':'dcb1ca','purple':'b9a2d4','red':'ce9b9d','silver':'c5c6ca','yellow':'e6d49d'}.items():
  path='textures/entity/shulker/shulker_'+key+'.png'
  if path not in allowed:continue
  PALETTE['shulker']=(orig[0],col,orig[2],*orig[3:])
  im=make_skin('shulker','shulker');p=Path(out)/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p);result[path]={'size':list(im.size),'model':layout['shulker']['geometry'],'layout':'shulker','faces':len(layout['shulker']['faces'])}
 PALETTE['shulker']=orig
 for name,model,k in [('stray','stray_armor','skeleton/stray_overlay'),('bogged','bogged_armor','skeleton/bogged_clothes')]:
  path='textures/entity/'+k+'.png'
  if path not in allowed:continue
  spec=layout[model];W,H=map(int,spec['size']);scale=4;im=Image.new('RGBA',(W*scale,H*scale));base=c('93aec8' if name=='stray' else '879c79');accent=c('dae3d8' if name=='stray' else 'e2c39f')
  for bone,idx,side,u,v,x,y in spec['faces']:
   w=(x-u)*scale;h=(y-v)*scale;b=bone.lower();f=Image.new('RGBA',(w,h));d=ImageDraw.Draw(f)
   # Ragged hood and scarf/cloak, leaving face and ribs visible below the original base.
   if 'head' in b or 'hat' in b:
    if side=='north':d.rectangle((0,0,w-1,max(1,h//6)),fill=(*base,255));d.line([(0,h//6),(w-1,h//6)],fill=(*accent,255),width=1)
    else:d.polygon([(0,0),(w-1,0),(w-1,h//2),(w//2,h//3),(0,h//2)],fill=(*base,255))
   else:
    d.polygon([(0,0),(w-1,0),(w-1,h//3),(w*3//4,h*2//5),(w//2,h//3),(w//4,h*3//5),(0,h//2)],fill=(*base,255));d.line([(0,1),(w-1,1)],fill=(*accent,255),width=2)
    if w>=9:
     d.line([(w//4,2),(w//4,h//3)],fill=(*shade(base,-24),255),width=1)
     for q in range(2,w-2,4):d.line([(q,2),(q+1,min(h//4,5))],fill=(*shade(base,12+(q%3)*7),255),width=1)
   im.paste(f,(u*scale,v*scale))
  p=Path(out)/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p);result[path]={'size':list(im.size),'model':spec['geometry'],'layout':model,'faces':len(spec['faces'])}
 return result
