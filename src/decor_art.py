"""V2.1 new original details for actual R16 materials: metalwork, textiles, light, plant and interior textures."""
from pathlib import Path
import math,random,hashlib
import numpy as np
from PIL import Image,ImageDraw
from terrain_art import Tile,base,shade,c,rgb,rng,grass,pebbles,strata,masonry,wood,grain,ore,leaves,bloom,N
def wool(name,col,n=N):
 t=Tile(base(name,col,4,n));r=rng(name)
 # Tactile basket weave, distinct from stone/clay. Tiny interlaced strands + soft fiber tufts.
 for iy in range(0,n,4):
  for ix in range(0,n,4):
   v=r.randrange(-6,8);cc=shade(col,v)
   if (ix//4+iy//4)%2:
    t.rect((ix,iy+1,ix+3,iy+2),shade(cc,-8));t.line([(ix+1,iy),(ix+1,iy+3)],shade(cc,16));t.line([(ix+2,iy),(ix+2,iy+3)],cc)
   else:
    t.rect((ix+1,iy,ix+2,iy+3),shade(cc,-8));t.line([(ix,iy+1),(ix+3,iy+1)],shade(cc,15));t.line([(ix,iy+2),(ix+3,iy+2)],cc)
 for q in range(30):
  x,y=r.randrange(n),r.randrange(n);t.line([(x,y),(x+1,y-2),(x+2,y-1)],shade(col,r.choice([-7,12])))
 return t.result()
def metal(name,col,n=N,cut=False,oxidized=False,ornate=False):
 r=rng(name);t=Tile(base(name,col,6,n))
 # Brushed plate highlights and hammered fine surface, bevel and rivets. Oxidation uses varied patina areas.
 if cut: return metal_cut(name,col,n,oxidized)
 t.rect((0,0,n-1,n-1),shade(col,-22));t.rect((2,2,n-3,n-3),shade(col,5));t.line([(2,n-3),(2,2),(n-3,2)],shade(col,25),2);t.line([(n-3,2),(n-3,n-3),(2,n-3)],shade(col,-29),2)
 for g in range(100):
  x,y=r.randrange(4,n-5),r.randrange(4,n-5);ln=r.randrange(1,5);t.line([(x,y),(min(n-5,x+ln),y)],shade(col,r.randrange(-9,12)))
 if oxidized:
  for _ in range(32):
   x,y=r.randrange(4,n-5),r.randrange(4,n-5);q=r.randrange(2,7);cc=r.choice(['83aca1','91baa9','719d98']);t.ellipse((x,y,min(n-5,x+q),min(n-5,y+q//2)),c(cc))
 for x,y in [(8,8),(n-9,8),(8,n-9),(n-9,n-9)]:
  t.ellipse((x-2,y-2,x+2,y+2),shade(col,-30));t.ellipse((x-1,y-2,x+1,y),shade(col,27))
 if ornate:
  cx=cy=n/2
  for k in range(8):
   a=k*math.tau/8;xx=cx+math.cos(a)*11;yy=cy+math.sin(a)*11
   t.line([(cx,cy),(xx,yy),(cx+math.cos(a)*17,cy+math.sin(a)*17)],shade(col,-18),2);t.ellipse((xx-2,yy-2,xx+2,yy+2),shade(col,18))
  t.ellipse((cx-5,cy-5,cx+5,cy+5),shade(col,-18));t.ellipse((cx-3,cy-4,cx+3,cy+3),shade(col,28))
 return t.result()
def metal_cut(name,col,n=N,oxidized=False):
 t=Tile(base(name,shade(col,-23),4,n));r=rng(name)
 for x in (0,n//2):
  for y in (0,n//2):
   cc=shade(col,r.randint(-8,8));t.rect((x+1,y+1,x+n//2-2,y+n//2-2),cc)
   t.rect((x+3,y+3,x+n//2-4,y+n//2-4),shade(cc,6));t.line([(x+2,y+n//2-3),(x+2,y+2),(x+n//2-3,y+2)],shade(cc,22),1)
   t.line([(x+n//2-3,y+3),(x+n//2-3,y+n//2-3),(x+3,y+n//2-3)],shade(cc,-22),1)
   for q in range(19):
    a=x+r.randint(4,n//2-5);b=y+r.randint(4,n//2-5);t.line([(a,b),(a+1,b)],shade(cc,r.randrange(-8,12)))
   if oxidized:
    for q in range(15):
     a=x+r.randint(4,n//2-5);b=y+r.randint(4,n//2-5);t.ellipse((a,b,a+2,b+1),c(r.choice(['83ada0','86b2a5','78a299'])))
 return t.result()
def bookshelf(name,mode='books',n=N):
 r=rng(name);t=Tile(wood(name,'b99c82','plank',n));dark=c('77616c')
 # Recessed shelves; readable leather bindings with tiny brass filigree and paper edges.
 t.rect((2,3,n-3,n-4),dark)
 for y in (1,n//2,n-4):t.rect((0,y,n-1,y+3),c('b7997d'));t.line([(0,y),(n-1,y)],c('e0c3a0'))
 for j in range(2):
  y0=4+j*n//2;y1=n//2-2+j*n//2
  for slot in range(3 if mode!='books' else 6):
   w=(n-6)/(3 if mode!='books' else 6);x=3+slot*w
   if mode=='empty':
    t.rect((x+1,y0,x+w-2,y1),shade(dark,11));t.line([(x+1,y0),(x+1,y1),(x+w-2,y1)],c('9c806f'),1)
    continue
   h=r.randrange(8,max(9,int(y1-y0)));cc=c(r.choice(['b287a7','8ca9bd','c8af83','8fae94','a698c0','bf9194','a58c77']))
   if mode=='occupied':h=int(y1-y0)-1
   t.rect((x+1,y1-h,x+w-2,y1),cc)
   t.line([(x+2,y1-h+1),(x+w-3,y1-h+1)],shade(cc,30))
   t.line([(x+1,y1-h+4),(x+w-2,y1-h+4)],c('d8bc8d'),1)
   t.line([(x+1,y1-4),(x+w-2,y1-4)],shade(cc,-22))
   for q in range(2):t.line([(x+3,y1-h+7+q*3),(x+w-4,y1-h+7+q*3)],shade(cc,18))
  # distinct dark shelf base.
  t.line([(2,y1+1),(n-3,y1+1)],c('5f5269'),2)
 return t.result()
def lantern_sheet(name,soul=False,n=N):
 # Official square cell 16x16, 3-frame strip; geometry uses left 6x15 region and chain UVs x11..13.
 # All coordinates manually drawn, not raster mask copying.
 s=n/16;strip=Image.new('RGBA',(n,3*n));edge=c('74718d' if soul else 'a18479');dark=shade(edge,-27);gold=c('bce5df' if soul else 'f2d5a5')
 def bx(x0,y0,x1,y1):return (round(x0*s),round(y0*s),round(x1*s)-1,round(y1*s)-1)
 for phase in range(3):
  im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
  d.rectangle(bx(1,0,5,2),fill=(*edge,255));d.rectangle(bx(0,2,6,15),fill=(*dark,255))
  d.rectangle(bx(1,1,5,3),fill=(*shade(edge,22),255));d.rectangle(bx(1,3,5,8),fill=(*shade(gold,-10+phase*4),255))
  for yy in range(round(3*s),round(8*s)):
   for xx in range(round(s),round(5*s)):
    q=math.sqrt((xx-3*s)**2+(yy-5.3*s)**2)/(3*s)
    im.putpixel((xx,yy),(*shade(gold,round(16-32*q+phase*3)),255))
  d.line([(round(3*s),round(3*s)),(round(3*s),round(8*s))],fill=(*shade(edge,-12),255),width=2)
  d.rectangle(bx(0,8,6,10),fill=(*edge,255));d.line([(0,round(8*s)),(round(6*s)-1,round(8*s))],fill=(*shade(edge,28),255),width=2)
  d.rectangle(bx(0,10,6,15),fill=(*shade(edge,-13),255));d.rectangle(bx(1,11,5,14),fill=(*edge,255));d.line([(round(s),round(11*s)),(round(5*s)-1,round(11*s))],fill=(*shade(edge,18),255),width=2)
  for yy in (1,5,9):
   d.rectangle(bx(11,yy,14,yy+4),outline=(*shade(edge,7),255),width=3);d.line([(round(11.5*s),round((yy+.2)*s)),(round(13*s),round((yy+.2)*s))],fill=(*shade(edge,25),255),width=2)
  strip.paste(im,(0,phase*n))
 return strip
def lightstone(name,col,n=N,frames=1,sea=False):
 strip=Image.new('RGB',(n,n*frames))
 for f in range(frames):
  if sea:
   # Frosted luminous glass inside carved prismatic copper frame.
   t=Tile(base(name,col,6,n));d=t
   t.rect((0,0,n-1,n-1),c('7da9a9'));t.rect((2,2,n-3,n-3),c('a9cbca'))
   t.rect((6,6,n-7,n-7),shade(col,-9));t.ellipse((9,9,n-10,n-10),shade(col,3+f*2));t.ellipse((15,15,n-16,n-16),shade(col,13+f))
   for a in range(8):
    an=a*math.tau/8;xx=n/2+math.cos(an)*21;yy=n/2+math.sin(an)*21;t.line([(n/2+math.cos(an)*14,n/2+math.sin(an)*14),(xx,yy)],shade(col,-15),2)
   t.ellipse((n/2-4,n/2-4,n/2+4,n/2+4),shade(col,28))
  elif name=='magma':
   # Hot quartz veins weave between cooled basalt plates, three phase flicker.
   t=Tile(pebbles(name,'825b74',n,27,True));r=rng(name)
   for _ in range(15):
    x,y=r.randrange(n),r.randrange(n);pts=[(x,y),(x+3,y+4),(x+1,y+9),(x+8,y+13)]
    t.line(pts,c('c88d79'),3);t.line(pts,shade('efd3a0',f*4-5),1)
  else:
   t=Tile(pebbles(name,col,n,38,True));r=rng(name)
   for _ in range(25):
    x,y=r.randrange(n),r.randrange(n);t.ellipse((x,y,x+2,y+2),shade(col,35));t.line([(x,y),(x+1,y-1)],shade(col,53))
  strip.paste(t.result(),(0,f*n))
 return strip
def mushroom(name,col,n=N):
 t=Tile(base(name,col,9,n));r=rng(name)
 if 'stem' in name or 'inside' in name:
  for _ in range(28):
   x,y=r.randrange(n),r.randrange(n);t.line([(x,y),(x+1,y+6),(x+1,y+9)],shade(col,r.choice([-14,12,17])))
 else:
  for _ in range(13):
   x,y=r.randrange(n),r.randrange(n);q=r.randrange(2,6);t.ellipse((x-q,y-q,x+q,y+q),shade(col,-19));t.ellipse((x-q+1,y-q,x+q-1,y+q-2),c('e6d3c3'));t.ellipse((x-q+2,y-q,x+q-2,y+1),c('f3e5d7'))
 return t.result()
def hanging(name,n=N):
 im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im);r=rng(name);tip='tip' in name;base_side='side' in name
 for i in range(11 if not tip else 7):
  x=r.randrange(3,n-3);h=r.randrange(26,n) if tip else (r.randrange(16,54) if base_side else n);start=0 if not base_side else r.randrange(0,15);pts=[(x+2*math.sin(y*.19+i),y) for y in range(start,min(n,start+h))]
  d.line(pts,fill=(*c('9ba9a5'),255),width=3)
  for q in range(len(pts)-1):
   v0=int(182+20*math.sin(q*.13+i));d.line([pts[q],pts[q+1]],fill=(v0,min(240,v0+6),v0,255),width=1)
  for q in range(7,len(pts),8):
   x0,y0=pts[q];a=-1 if (q+i)%2 else 1;d.polygon([(x0,y0),(x0+a*4,y0+2),(x0+a*5,y0+8),(x0+a*1,y0+6)],fill=(*c('bcc8b7'),255));d.line([(x0,y0),(x0+a*4,y0+6)],fill=(*c('d5ddc9'),255))
 return im
def petals(stem=False,n=N):
 im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
 if stem:
  # Narrow stem is intentionally in the source UV region x0,y4..6.
  d.rectangle((0,16,3,27),fill=c('779b7c'));d.line([(0,16),(0,27)],fill=c('b4c39f'),width=1);d.line([(1,16),(1,26)],fill=c('92b18d'),width=1);d.point((2,18),fill=c('d5d9b8'));d.point((2,25),fill=c('62876e'));return im
 for cx,cy,r in [(15,14,7),(48,16,9),(15,47,10),(47,47,7)]:
  for i in range(5):
   a=i*math.tau/5;x=cx+math.cos(a)*r*.65;y=cy+math.sin(a)*r*.65;q=r*.57
   d.ellipse((x-q,y-q,x+q,y+q),fill=c('c991b1'));d.ellipse((x-q+1,y-q,x+q-1,y+q-2),fill=c('edc2d6'));d.ellipse((x-q+2,y-q,x+q-2,y+1),fill=c('f5d9e3'))
  d.ellipse((cx-2,cy-2,cx+2,cy+2),fill=c('d9af8a'));d.point((cx,cy-1),fill=c('fff0be'))
 return im
def iron_bars(n=N):
 im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im);col=c('adb2c3');dark=c('77788d')
 # Keep vertical rods at documented atlas columns and connecting crossbars.
 for x in (8,28,48):
  d.rectangle((x,0,x+7,n-1),fill=dark);d.rectangle((x+1,0,x+5,n-1),fill=col);d.line([(x+2,0),(x+2,n-1)],fill=c('d4d7db'),width=1)
 for x,y,w in [(8,8,28),(0,28,16),(48,28,16),(28,48,28)]:
  d.rectangle((x,y,x+w-1,y+7),fill=dark);d.rectangle((x,y+1,x+w-1,y+5),fill=col);d.line([(x,y+1),(x+w-1,y+1)],fill=c('e6e1d6'),width=1)
 for x,y in [(12,12),(32,12),(12,32),(52,32),(32,52),(52,52)]:
  d.ellipse((x-3,y-3,x+3,y+3),fill=c('8d899c'));d.ellipse((x-2,y-2,x+1,y+1),fill=c('c7b7a3'))
 return im
def make_decor(out,paths):
 out=Path(out);paths=set(paths);generated={}
 def put(k,im):
  s='textures/blocks/'+k
  if s not in paths:return
  p=out/(s+'.png');p.parent.mkdir(parents=True,exist_ok=True);im.save(p);generated[s+'.png']=im.size
 put('pale_moss_block',grass('pale_moss_block','b4bdb2'))
 for k in ('pale_hanging_moss_middle','pale_hanging_moss_tip','pale_moss_carpet_side_base','pale_moss_carpet_side_tip'):put(k,hanging(k))
 for k,col,mode in [('smooth_basalt','9294a1','strata'),('quartz_bricks','e6dfd6','brick'),('red_nether_brick','996c81','brick'),('nether_brick','7a6781','brick'),('polished_blackstone','7a7286','strata'),('chiseled_polished_blackstone','81798b','carved'),('cracked_polished_blackstone_bricks','807a8d','brick'),('hardened_clay','ba9a84','earth'),('bone_block_side','d8cebb','strata'),('bone_block_top','e0d4c0','end'),('obsidian','71677e','stone'),('crying_obsidian','78688c','stone'),('gilded_blackstone','746b7e','ore'),('bamboo_mosaic','c8b991','mosaic'),('bamboo_block','c9b68a','bark'),('bamboo_block_top','d0c29f','end'),('dried_kelp_side_a','92a795','bark'),('dried_kelp_side_b','889d95','bark'),('dried_kelp_top','9bad94','end')]:
  if mode=='strata':im=strata(k,col)
  elif mode in ('brick','carved'):im=masonry(k,col,style=mode)
  elif mode=='earth':im=grain(k,col,mode='earth')
  elif mode in ('end','bark'):im=wood(k,col,mode)
  elif mode=='ore':im=ore(k,'e0b98a',col)
  elif mode=='mosaic':im=masonry(k,col,style='tile')
  else:
   im=pebbles(k,col,count=31,stone=True);t=Tile(im);r=rng(k)
   for _ in range(9):
    x,y=r.randrange(N),r.randrange(N);pts=[(x,y),(x+3,y+4),(x+2,y+8)]
    t.line(pts,shade(col,-20),2);t.line(pts,c('c7a6df') if 'crying' in k else shade(col,17),1)
   im=t.result()
  put(k,im)
 for k,col in [('gold_block','e1bf8c'),('iron_block','c8cbd1'),('copper_block','cfa184'),('exposed_copper','bca68d'),('weathered_copper','9cae98'),('oxidized_copper','87b1aa')]:put(k,metal(k,col,oxidized='oxidized' in k or 'weathered' in k,ornate='gold' in k or 'iron' in k))
 for k,col in [('cut_copper','cba189'),('exposed_cut_copper','bca790'),('weathered_cut_copper','a0b2a0'),('oxidized_cut_copper','83aea6')]:put(k,metal(k,col,cut=True,oxidized='oxidized' in k or 'weathered' in k))
 for k,col in [('raw_gold_block','d4b68a'),('raw_iron_block','c4b3b0'),('raw_copper_block','c6a18b')]:put(k,pebbles(k,col,count=18,stone=True))
 for k,mode in [('bookshelf','books'),('chiseled_bookshelf_empty','empty'),('chiseled_bookshelf_occupied','occupied')]:put(k,bookshelf(k,mode))
 for k in ('chiseled_bookshelf_side','chiseled_bookshelf_top'):put(k,wood(k,'b59a83','plank'))
 for k,col in [('mushroom_block_skin_stem','e0d4c6'),('mushroom_block_inside','dac3ab'),('mushroom_block_skin_brown','b79588'),('mushroom_block_skin_red','bf8798')]:put(k,mushroom(k,col))
 put('sea_lantern',lightstone('sea_lantern','cfebe3',frames=5,sea=True));put('glowstone',lightstone('glowstone','dcb993'));put('magma',lightstone('magma','dca77c',frames=3))
 put('lantern',lantern_sheet('lantern'));put('soul_lantern',lantern_sheet('soul_lantern',True))
 put('iron_bars',iron_bars());put('pink_petals',petals());put('pink_petals_stem',petals(True))
 palette={'white':'e4dfd9','light_blue':'a3c9df','cyan':'91c9c4','blue':'8ea7d5','purple':'b9a2d4','pink':'dcb1ca','magenta':'c69acb','red':'ce9b9d','orange':'e0bb9b','yellow':'e6d49d','green':'9ebba0','lime':'c4d2a1','black':'6e7084','gray':'9c9fa8','silver':'c5c6ca','brown':'ad9686'}
 for k,col in palette.items():put('wool_colored_'+k,wool(k,col))
 return generated
