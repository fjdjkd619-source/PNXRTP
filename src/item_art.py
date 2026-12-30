"""Illustrated fantasy inventory icons, independently drawn with precise silhouettes and 64px detail."""
from pathlib import Path
from PIL import Image,ImageDraw
from terrain_art import c,shade
N=64
MATERIAL={'wood':'c6a487','stone':'bac2c8','iron':'d7dce0','gold':'e8c68b','diamond':'96d4d5','netherite':'8f819f','copper':'d8a78d'}
def polygon(d,pts,fill,outline='5e5165',width=2):
 d.polygon(pts,fill=c(fill) if isinstance(fill,str) else fill)
 d.line(pts+[pts[0]],fill=c(outline) if isinstance(outline,str) else outline,width=width)
def gem(col,shape='diamond'):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);b=c(col);dark=shade(b,-55);light=shade(b,31)
 pts=[(11,25),(19,13),(43,13),(53,25),(32,55)]
 if shape=='emerald':pts=[(23,7),(41,7),(53,22),(53,40),(41,55),(23,55),(11,40),(11,22)]
 polygon(d,pts,b,dark,3)
 d.polygon([(19,13),(43,13),(38,27),(25,27)],fill=light)
 d.polygon([(11,25),(19,13),(25,27),(32,55)],fill=shade(b,-20))
 d.polygon([(43,13),(53,25),(32,55),(38,27)],fill=shade(b,-36))
 d.polygon([(25,27),(38,27),(32,55)],fill=shade(b,12))
 d.line([(19,15),(15,25),(27,27)],fill=shade(b,50),width=2)
 d.line([(25,27),(38,27)],fill=shade(b,39),width=2)
 d.line([(11,25),(53,25)],fill=shade(b,-12),width=1)
 d.line([(21,10),(21,19)],fill=c('f8ebdf'),width=2);d.line([(17,14),(25,14)],fill=c('f8ebdf'),width=2)
 return im
def ingot(col):
 b=c(col);im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im)
 polygon(d,[(8,40),(17,22),(47,13),(57,26),(52,43),(19,53)],b,'685a69',3)
 polygon(d,[(17,22),(47,13),(55,25),(24,38),(8,40)],shade(b,22),shade(b,-22),1)
 polygon(d,[(24,38),(55,25),(52,43),(19,53)],shade(b,-27),shade(b,-39),1)
 d.line([(20,24),(46,16),(50,20)],fill=shade(b,46),width=2);d.line([(22,42),(49,31)],fill=shade(b,-5),width=2)
 return im
def tool(kind,col):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);b=c(col)
 # Leather/wood haft with brass wrapping.
 polygon(d,[(6,51),(11,57),(40,28),(34,22)],'a58b83','65566a',3)
 for i in range(5):d.line([(10+i*4,51-i*4),(15+i*4,55-i*4)],fill=c('d6b49b'),width=2)
 if kind=='sword':
  polygon(d,[(22,32),(48,7),(58,5),(56,16),(31,41)],b,'57576e',3)
  d.polygon([(24,34),(48,9),(56,7),(30,38)],fill=shade(b,32));d.line([(30,36),(53,12)],fill=shade(b,-28),width=2)
  polygon(d,[(17,32),(24,25),(40,41),(33,48)],'dfbc87','776376',2);d.line([(23,28),(36,41)],fill=c('f4dbae'),width=2)
  polygon(d,[(7,49),(15,57),(9,62),(3,56)],'bf9f82','695970',2)
 elif kind=='pickaxe':
  polygon(d,[(13,13),(25,7),(43,7),(56,18),(58,32),(52,28),(47,19),(38,16),(25,17),(17,23)],b,'57576e',3)
  d.line([(17,13),(27,10),(42,10),(54,20)],fill=shade(b,35),width=3);polygon(d,[(32,19),(40,17),(46,25),(38,31)],'d6b18c','65566a',2)
 elif kind=='axe':
  polygon(d,[(24,14),(35,8),(52,6),(59,16),(56,32),(43,39),(31,29)],b,'57576e',3);d.line([(35,10),(50,9),(56,16)],fill=shade(b,30),width=3);d.line([(45,34),(55,28),(57,19)],fill=shade(b,-27),width=2)
 elif kind=='shovel':
  polygon(d,[(31,22),(43,5),(57,7),(59,20),(43,36)],b,'57576e',3);d.polygon([(34,21),(43,8),(54,9),(39,29)],fill=shade(b,25));d.line([(43,32),(55,19)],fill=shade(b,-32),width=2)
 else:
  polygon(d,[(29,18),(47,8),(60,12),(58,22),(40,25),(36,34)],b,'57576e',3);d.line([(33,18),(47,11),(56,14)],fill=shade(b,30),width=3)
 return im
def book(col,enchanted=False):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);b=c(col)
 polygon(d,[(8,13),(41,7),(55,19),(55,48),(22,59),(8,44)],b,'68576f',3)
 polygon(d,[(22,20),(55,11),(55,43),(22,55)],'e5d7b6','a39180',2)
 for y in range(25,48,5):d.line([(25,y),(53,y-8)],fill=c('baa999'),width=1)
 polygon(d,[(8,13),(41,7),(54,18),(22,28),(22,58),(8,44)],b,'68576f',2)
 d.line([(13,17),(40,11),(48,17)],fill=shade(b,25),width=2)
 d.polygon([(24,29),(43,24),(43,40),(24,46)],fill=c('d7b68f'));d.polygon([(27,32),(40,28),(40,38),(27,42)],fill=shade(b,-9))
 if enchanted:
  d.line([(33,29),(33,41)],fill=c('f3e5b6'),width=2);d.line([(27,36),(39,33)],fill=c('f3e5b6'),width=2)
  d.line([(55,3),(55,15)],fill=c('eddaf4'),width=2);d.line([(49,9),(61,9)],fill=c('eddaf4'),width=2)
 return im
def food(name):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im)
 if 'apple' in name:
  b=c('d7a47e' if 'golden' in name else 'd98c9d');outline=c('885f75')
  pts=[(32,18),(20,13),(9,17),(7,32),(13,48),(25,56),(32,53),(41,56),(53,46),(57,32),(53,18),(42,13)]
  polygon(d,pts,b,outline,3);d.polygon([(13,19),(22,17),(28,22),(22,35),(13,31)],fill=shade(b,31));d.line([(45,22),(50,31),(47,43)],fill=shade(b,-23),width=3)
  d.line([(31,19),(34,8)],fill=c('88715f'),width=4);polygon(d,[(35,12),(44,5),(53,6),(46,14)],'9fb892','647f6f',2)
 elif 'carrot' in name:
  b=c('e5bc7d' if 'golden' in name else 'dfa17d')
  polygon(d,[(22,19),(40,8),(55,18),(46,35),(5,58),(13,39)],b,'8e6d76',3)
  d.line([(24,20),(38,12),(48,16)],fill=shade(b,34),width=3)
  for k in range(4):d.line([(15+k*7,42-k*8),(23+k*7,45-k*8)],fill=shade(b,-25),width=2)
  for p in [[(42,14),(40,3),(49,6),(50,13)],[(48,14),(56,2),(61,8),(53,19)]]:polygon(d,p,'94b58c','63846d',2)
 elif name=='bread':
  pts=[(8,28),(18,15),(38,8),(53,13),(58,27),(51,45),(35,54),(17,56),(7,46)]
  polygon(d,pts,'caa079','876878',3);d.polygon([(10,28),(19,17),(38,11),(52,16),(54,25),(34,36),(16,40)],fill=c('e2bc8f'))
  for x,y in [(19,23),(30,18),(40,16)]:d.line([(x,y),(x+8,y+7)],fill=c('f2d5a5'),width=4);d.line([(x+3,y+1),(x+9,y+7)],fill=c('a57a6d'),width=1)
 else:
  pts=[(11,22),(28,10),(46,13),(58,26),(54,44),(40,55),(20,53),(8,40)]
  polygon(d,pts,'c8ab8c','887075',3);d.ellipse((14,17,28,30),fill=c('e0c49f'))
  for x,y in [(28,25),(43,21),(22,42),(40,43)]:d.ellipse((x,y,x+4,y+3),fill=c('a58d79'))
 return im
def potion(col,kind='normal'):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im);b=c(col);outline='6d627e'
 if kind=='splash':neck=[(27,8),(37,5),(42,16),(36,23),(23,17)]
 else:neck=[(22,8),(42,8),(39,21),(25,21)]
 polygon(d,neck,'d6c1ab',outline,2)
 polygon(d,[(25,18),(39,18),(42,26),(52,32),(55,45),(48,55),(32,60),(16,55),(9,45),(12,32),(23,26)],'bac6d4',outline,3)
 d.polygon([(15,35),(21,31),(32,34),(43,31),(50,36),(50,46),(44,52),(32,56),(19,51),(14,45)],fill=b)
 d.line([(18,33),(21,28),(26,26)],fill=c('f3eadc'),width=3)
 d.ellipse((18,38,23,43),fill=shade(b,35));d.ellipse((40,43,44,47),fill=shade(b,25))
 d.line([(42,24),(49,31),(52,43)],fill=c('e9e9db'),width=2)
 return im
def make_items(out,paths):
 paths=set(paths);generated={}
 def put(k,im):
  s='textures/items/'+k; 
  if s not in paths:return
  p=Path(out)/(s+'.png');p.parent.mkdir(parents=True,exist_ok=True);im.save(p);generated[s+'.png']=im.size
 for material,col in MATERIAL.items():
  for kind in ('sword','pickaxe','axe','hoe','shovel'):put(material+'_'+kind,tool(kind,col))
 for k,col in [('diamond','a1d9e0'),('emerald','91cba7'),('amethyst_shard','bea1da'),('quartz','e0d9ce')]:put(k,gem(col,'emerald' if k=='emerald' else 'diamond'))
 for k,col in [('iron_ingot','d5d8df'),('gold_ingot','e7c68b'),('copper_ingot','d4a38c'),('netherite_ingot','9990a9')]:put(k,ingot(col))
 for k,col in [('book_normal','b98b9c'),('book_enchanted','ac94c8'),('book_writable','a29dc1'),('book_written','899eae')]:put(k,book(col,'enchanted' in k))
 for k in ('apple','apple_golden','bread','carrot','carrot_golden','potato','potato_baked'):put(k,food(k))
 # Default potion overlays are still handled by vanilla dynamic tint rules. Replace only standalone glass bottle form.
 put('potion_bottle_empty',potion('d9d4db'))
 return generated
