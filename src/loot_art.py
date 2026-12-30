"""V2.1 new R16 adventure and decorative inventory icons. Distinct original shapes."""
from pathlib import Path
from PIL import Image,ImageDraw
from terrain_art import c,shade
from item_art import polygon,gem,ingot,MATERIAL,N
def armor(kind,col,material):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);b=c(col);dark=shade(b,-42);light=shade(b,26);gold=c('ddc29d')
 if kind=='helmet':
  pts=[(11,30),(12,17),(22,9),(42,9),(52,17),(54,30),(54,49),(43,49),(43,36),(21,36),(21,49),(10,49)]
  polygon(d,pts,b,dark,3);d.polygon([(14,19),(23,11),(41,11),(50,19),(46,27),(18,27)],fill=light)
  d.rectangle((15,29,49,35),fill=dark);d.rectangle((17,30,47,32),fill=c('615b75'))
  d.line([(22,11),(25,23),(38,23),(42,11)],fill=gold,width=2)
  d.ellipse((26,14,38,24),outline=shade(b,-18),width=2)
  for x in (13,50):d.ellipse((x-1,39,x+2,43),fill=gold)
 elif kind=='chestplate':
  pts=[(9,12),(21,7),(27,13),(37,13),(43,7),(55,12),(62,25),(50,34),(46,28),(46,55),(18,55),(18,28),(14,34),(2,25)]
  polygon(d,pts,b,dark,3);d.polygon([(12,13),(22,10),(28,16),(22,27),(9,24)],fill=light)
  d.polygon([(42,10),(53,13),(55,24),(42,27),(36,16)],fill=shade(b,12))
  d.polygon([(21,20),(32,16),(43,20),(40,47),(32,52),(24,47)],fill=shade(b,-10));d.line([(24,22),(32,19),(40,22)],fill=light,width=2)
  d.line([(22,43),(32,49),(42,43)],fill=gold,width=2);d.line([(22,28),(42,28)],fill=gold,width=1)
  d.ellipse((28,30,36,39),fill=shade(b,-30));d.ellipse((30,31,34,36),fill=gold)
 elif kind=='leggings':
  polygon(d,[(16,8),(48,8),(53,21),(50,55),(37,55),(33,29),(30,29),(27,55),(14,55),(11,21)],b,dark,3)
  d.rectangle((15,10,49,17),fill=shade(b,-17));d.rectangle((28,9,36,18),fill=gold)
  for x in (16,39):
   d.polygon([(x,21),(x+10,21),(x+8,49),(x+2,49)],fill=light);d.line([(x,35),(x+10,35)],fill=shade(b,-23),width=2)
 elif kind=='boots':
  for x in (7,34):
   polygon(d,[(x+6,10),(x+21,10),(x+22,35),(x+25,41),(x+24,53),(x,53),(x,41),(x+6,35)],b,dark,3)
   d.rectangle((x+7,13,x+19,19),fill=light);d.rectangle((x+5,35,x+22,38),fill=gold);d.line([(x+3,47),(x+22,47)],fill=shade(b,-22),width=2)
 if material=='chainmail':
  for y in range(13,52,5):
   for x in range(12,54,5):
    if im.getpixel((x,y))[3]:d.arc((x-2,y-2,x+2,y+2),0,330,fill=shade(b,-16),width=1)
 if material=='leather':
  for q in range(8):
   x=12+q*5;y=42
   if im.getpixel((x,y))[3]:d.point((x,y),fill=gold)
 return im
def parchment(map=False,locked=False):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);b=c('e5d5b6')
 polygon(d,[(8,11),(50,6),(55,13),(53,49),(58,54),(13,58),(8,52),(11,18)],b,'9a817b',3)
 d.line([(12,14),(48,10),(51,14)],fill=c('f5e5c7'),width=2);d.line([(13,55),(52,51)],fill=c('c2a789'),width=2)
 if not map:
  for y in (22,30,38,46):d.line([(17,y),(44,y-3)],fill=c('c4af97'),width=2)
 else:
  d.polygon([(15,20),(27,16),(39,22),(47,18),(49,42),(36,48),(21,43)],fill=c('adc2a4'));d.line([(15,28),(25,31),(33,26),(41,33),(49,29)],fill=c('94b6d2'),width=3)
  for x,y in [(25,22),(39,42),(17,37)]:d.polygon([(x,y-4),(x-4,y+3),(x+4,y+3)],fill=c('a18e9d'))
  d.line([(42,16),(42,30)],fill=c('a88f88'),width=1);d.line([(35,23),(49,23)],fill=c('a88f88'),width=1);d.ellipse((39,20,45,26),outline=c('a88f88'))
 return im
def spyglass():
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im)
 polygon(d,[(8,44),(15,56),(53,22),(46,10)],'b99782','695970',3)
 for i in range(4):
  x=10+i*9;y=46-i*9;polygon(d,[(x,y),(x+5,y+7),(x+10,y+2),(x+5,y-5)],'d8be90','817277',1)
 polygon(d,[(37,16),(45,7),(58,19),(50,28)],'bfb6a3','7a6979',3);d.ellipse((43,10,58,25),fill=c('93bccb'),outline=c('685f77'),width=2);d.arc((44,11,57,24),190,285,fill=c('d9edf0'),width=2)
 return im
def lamp(soul=False):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);metal=c('8c889f' if soul else 'b29a84');glow=c('bce5df' if soul else 'f2d5a5')
 d.ellipse((22,3,42,18),outline=shade(metal,-25),width=4);d.arc((24,4,40,16),180,290,fill=shade(metal,24),width=2)
 polygon(d,[(17,20),(46,20),(52,28),(48,53),(15,53),(11,28)],metal,shade(metal,-25),3)
 d.rounded_rectangle((17,26,46,46),radius=3,fill=glow,outline=shade(metal,-15),width=2);d.ellipse((24,29,40,43),fill=shade(glow,20))
 d.line([(31,27),(31,46)],fill=shade(metal,-10),width=3);d.line([(17,48),(46,48)],fill=shade(metal,27),width=2)
 return im
def totem():
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);gold=c('e0c49d');edge=c('8e7788')
 pts=[(23,8),(41,8),(47,18),(44,29),(53,31),(60,42),(49,47),(42,42),(42,54),(22,54),(22,42),(15,47),(4,42),(11,31),(20,29),(17,18)]
 polygon(d,pts,gold,edge,3);d.line([(23,11),(41,11),(44,18)],fill=c('f9e3b8'),width=2);d.ellipse((23,17,30,23),fill=c('7ba894'));d.ellipse((34,17,41,23),fill=c('7ba894'));d.ellipse((25,18,27,20),fill=c('e7edd8'));d.ellipse((36,18,38,20),fill=c('e7edd8'))
 d.polygon([(24,32),(32,28),(40,32),(32,46)],fill=c('a6c8b2'));d.line([(32,31),(32,44)],fill=c('d1e5c9'),width=2)
 return im
def make_loot(out,paths):
 out=Path(out);paths=set(paths);generated={}
 def put(k,im,ext='.png'):
  s='textures/items/'+k
  if s not in paths:return
  p=out/(s+ext);p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='TGA' if ext=='.tga' else 'PNG');generated[s+ext]=im.size
 for material,col in {**MATERIAL,'leather':'b99a86','chainmail':'a6a4b7'}.items():
  for kind in ('helmet','chestplate','leggings','boots'):
   if material=='leather':
    im=armor(kind,'b5b5b5','leather').convert('RGBA')
    if kind=='chestplate':
     arr=im.convert('L').convert('RGBA');arr.putalpha(im.getchannel('A'));put(material+'_'+kind,arr);continue
    for y in range(im.height):
     for x in range(im.width):
      a=im.getpixel((x,y))
      if not a[3]:continue
      # Native dyed leather item TGA: grayscale plate alpha255, intrinsic buckle/trim alpha3.
      if max(a[:3])-min(a[:3])>2:im.putpixel((x,y),(*a[:3],3))
      else:im.putpixel((x,y),(a[0],a[0],a[0],255))
    put(material+'_'+kind,im,'.tga')
   else:put(material+'_'+kind,armor(kind,col,material))
 put('turtle_helmet',armor('helmet','8aafa0','shell'))
 for k,col in [('echo_shard','8aa8c0'),('coal','807b90'),('dye_powder_blue','879ad1'),('dye_powder_blue_new','879ad1')]:
  im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im);b=c(col)
  if k=='echo_shard':
   polygon(d,[(12,45),(21,20),(46,5),(54,17),(39,45),(23,58)],b,'62637e',3);d.polygon([(21,20),(46,5),(38,24),(24,49)],fill=shade(b,28));d.polygon([(38,24),(54,17),(39,45),(24,49)],fill=shade(b,-24));d.line([(24,48),(38,24),(46,5)],fill=c('d2dfdf'),width=2)
   d.line([(30,36),(38,32),(39,25)],fill=c('a6d9d4'),width=2);d.line([(11,13),(11,24)],fill=c('e7d4e9'),width=2);d.line([(6,18),(16,18)],fill=c('e7d4e9'),width=2)
  elif k=='coal':
   polygon(d,[(7,34),(14,17),(28,9),(45,14),(57,29),(53,45),(38,55),(20,53),(10,46)],b,'5b586f',3);d.polygon([(14,17),(28,9),(39,23),(24,38),(7,34)],fill=shade(b,17));d.polygon([(39,23),(57,29),(53,45),(38,55),(24,38)],fill=shade(b,-22));d.line([(16,20),(28,12),(37,24)],fill=shade(b,30),width=2);d.line([(25,38),(41,43),(48,37)],fill=shade(b,-28),width=2)
  else:
   for x,y,q in [(21,42,11),(36,39,13),(45,46,9),(30,24,10),(40,22,6)]:
    d.ellipse((x-q,y-q,x+q,y+q),fill=shade(b,-22));d.ellipse((x-q+1,y-q,x+q-1,y+q-3),fill=b);d.line([(x-q+3,y-q+2),(x+q-3,y-q+2)],fill=shade(b,23),width=2);d.ellipse((x-2,y-2,x+2,y+2),fill=shade(b,10+(x%3)*6));d.point((x+1,y-3),fill=shade(b,32))
  put(k,im)
 for k,col in [('gold_nugget','e2c48e'),('iron_nugget','cbd0d8')]:
  im=ingot(col).resize((34,34),Image.Resampling.NEAREST);icon=Image.new('RGBA',(64,64));icon.paste(im,(15,15),im);put(k,icon)
 put('paper',parchment());put('map_empty',parchment());put('map_filled',parchment(True));put('spyglass',spyglass());put('totem',totem());put('lantern',lamp());put('soul_lantern',lamp(True))
 return generated
