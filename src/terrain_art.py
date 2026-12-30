"""Original R16 terrain illustrations. No bitmap inputs copied; coordinates sampled modulo a tile."""
from pathlib import Path
import math, random, hashlib
import numpy as np
from PIL import Image,ImageDraw
N=64
def rng(name):return random.Random(int.from_bytes(hashlib.sha256(name.encode()).digest()[:8],'big'))
def c(hex):return tuple(bytes.fromhex(hex.lstrip('#')))
def rgb(x):return c(x) if isinstance(x,str) else x
def shade(col,v):return tuple(max(0,min(255,round(t+v))) for t in rgb(col))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def base(name,col,amp=7,n=N):
 r=rng(name); y,x=np.mgrid[:n,:n];field=np.zeros((n,n))
 for freq,a in [(1,.6),(2,.4),(3,.23),(6,.13),(11,.07)]:
  field+=a*np.sin(2*np.pi*(x*freq+y*(freq%3-1))/n+r.random()*math.tau)
  field+=a*.6*np.cos(2*np.pi*(y*freq-x*(freq%2))/n+r.random()*math.tau)
 # Subtle clustered pigment, controlled detail, not random uniform pixels.
 field=np.floor(field*amp/2)*2
 return Image.fromarray(np.uint8(np.clip(np.array(rgb(col))[None,None,:]+field[:,:,None],0,255)),'RGB')
class Tile:
 def __init__(self,img):self.n=img.width;self.im=Image.new(img.mode,(self.n*3,self.n*3)); [self.im.paste(img,(i*self.n,j*self.n)) for i in range(3) for j in range(3)];self.d=ImageDraw.Draw(self.im)
 def each(self,pts):
  for i in range(3):
   for j in range(3):yield [(round(x+i*self.n),round(y+j*self.n)) for x,y in pts]
 def polygon(self,pts,col):
  for p in self.each(pts):self.d.polygon(p,fill=col)
 def line(self,pts,col,width=1):
  for p in self.each(pts):self.d.line(p,fill=col,width=width)
 def ellipse(self,box,col):
  for p in self.each([(box[0],box[1]),(box[2],box[3])]):self.d.ellipse([p[0],p[1]],fill=col)
 def rect(self,box,col):
  for p in self.each([(box[0],box[1]),(box[2],box[3])]):self.d.rectangle([p[0],p[1]],fill=col)
 def result(self):return self.im.crop((self.n,self.n,self.n*2,self.n*2))
def grain(name,col,n=N,mode='sand'):
 r=rng(name); t=Tile(base(name,col,7,n))
 # Wind-blown sand has flowing broken contours, fine grains, warm shell-like highlights.
 if mode=='sand':
  for j in range(8):
   y=(j*8+r.uniform(-2,2))*n/64; phase=r.random()*math.tau
   pts=[(x,y+1.6*math.sin(2*math.pi*x/n+phase)+.8*math.sin(4*math.pi*x/n)) for x in range(-2,n+3)]
   for start in range(0,n,12):
    l=r.randint(5,10);p=pts[start:start+l]
    t.line([(x,y+1) for x,y in p],shade(col,-12),1);t.line([(x,y-1) for x,y in p],shade(col,15),1)
  for _ in range(155):
   x,y=r.randrange(n),r.randrange(n); v=r.choice([-13,-9,10,16]);t.line([(x,y),(x+r.choice([0,1,2]),y)],shade(col,v))
  for _ in range(5):
   x,y=r.randrange(n),r.randrange(n);t.ellipse((x,y,x+2,y+1),shade(col,-24));t.line([(x,y),(x+1,y)],shade(col,22))
 else:
  for _ in range(100):
   x,y=r.randrange(n),r.randrange(n);w=r.randrange(2,7);h=r.randrange(1,4); v=r.randrange(-18,20)
   pts=[(x,y),(x+w-1,y-1),(x+w,y+h//2),(x+w-2,y+h),(x+1,y+h)]
   t.polygon(pts,shade(col,v)); t.line(pts[:2],shade(col,v+12))
 return t.result()
def pebbles(name,col,n=N,count=78,stone=False,moss=False):
 r=rng(name);t=Tile(base(name,shade(col,-18),8,n))
 # Voronoi pebble shape with purposeful angular facets and light rim.
 centers=[(r.uniform(0,n),r.uniform(0,n),r.uniform(-14,14)) for _ in range(count)]
 yy,xx=np.mgrid[:n,:n];dist=[] 
 for x,y,_ in centers:
  dx=(xx-x+n/2)%n-n/2;dy=(yy-y+n/2)%n-n/2
  dist.append(dx*dx+dy*dy)
 d=np.array(dist); nearest=d.argmin(axis=0); two=np.partition(d,1,axis=0)[:2]; edge=np.sqrt(two[1])-np.sqrt(two[0])
 arr=np.asarray(t.result()).copy().astype(float)
 for i,(x,y,v) in enumerate(centers):
  dx=(xx-x+n/2)%n-n/2;dy=(yy-y+n/2)%n-n/2
  sel=nearest==i; lum= v - 1.7*dy-1.1*dx
  arr[sel]=np.array(rgb(col))+lum[sel,None]
  rim=sel&(edge<(.7 if stone else 1.1));arr[rim]=np.array(rgb(col))+(np.where(dy[rim]<0,15,-26)+v)[:,None]
 im=Image.fromarray(np.uint8(np.clip(arr,0,255)));t=Tile(im)
 for _ in range(count//2):
  x,y=r.randrange(n),r.randrange(n);t.line([(x,y),(x+r.randrange(1,3),y+1)],shade(col,r.choice([-14,16])))
 if moss:
  for _ in range(55):
   x,y=r.randrange(n),r.randrange(n); col2=r.choice(['7a9468','91aa72','a6bb80']);t.ellipse((x,y,x+3,y+2),c(col2));t.line([(x+1,y),(x+2,y)],shade(col2,15))
 return t.result()
def strata(name,col,n=N):
 r=rng(name);t=Tile(base(name,col,10,n))
 # Fine mineral layers and branching hairline fractures.
 for j in range(9):
  y=j*n/9+r.uniform(-3,3);phase=r.random()*math.tau
  pts=[(x,y+2.5*math.sin(x*math.tau/n+phase)+1*math.sin(x*math.tau*3/n+phase)) for x in range(n+1)]
  start=r.randrange(0,n//2);l=r.randrange(15,n//2+12)
  t.line([(x,y+1) for x,y in pts[start:start+l]],shade(col,-17),2);t.line(pts[start:start+l],shade(col,18))
 for _ in range(24):
  x,y=r.randrange(n),r.randrange(n);t.line([(x,y),(x+2,y+1),(x+3,y+1)],shade(col,r.choice([-15,10,15])))
 return t.result()
def grass(name,col='ababab',n=N,neutral=False):
 r=rng(name);t=Tile(base(name,col,8,n))
 for _ in range(160):
  x,y=r.randrange(n),r.randrange(n);w=r.randrange(2,5);h=r.randrange(3,8)
  v=r.choice([-21,-11,5,14,24]);cc=shade(col,v)
  t.polygon([(x,y),(x-2,y-h+1),(x,y-h+2),(x+1,y-h),(x+w,y-h-1),(x+2,y)],cc)
  t.line([(x+1,y-1),(x+1,y-h+2)],shade(col,v+17))
 for _ in range(17):
  x,y=r.randrange(n),r.randrange(n);cc=shade(col,30);t.ellipse((x,y,x+1,y+1),cc)
 return t.result()
def grassside(name,snow=False,n=N):
 dirt=grain(name+'earth','a98973',n,'earth'); foliage=grass(name+'leaves','b7b7b7' if not snow else 'e6edf2',n).convert('RGBA')
 out=dirt.convert('RGBA');r=rng(name);d=ImageDraw.Draw(out)
 # TGA alpha is the *biome tint mask* for grass_side. RGB earth must remain visible with alpha 0.
 for y in range(n):
  for x in range(n):
   depth=14+round(4*math.sin(x*math.tau/n*3)+2*math.cos(x*math.tau/n*7))
   if y<depth:out.putpixel((x,y),(*foliage.getpixel((x,y))[:3],255))
   else:out.putpixel((x,y),(*dirt.getpixel((x,y)),0 if not snow else 255))
 return out
def leaves(name,col,kind='oak',opaque=False,flowers=None,n=N):
 r=rng(name);t=Tile(Image.new('RGBA',(n,n),(*shade(col,-37),255) if opaque else (0,0,0,0)))
 # Leaf arrangements follow individual species morphology, not a random pixel scatter.
 leafn=156 if kind=='spruce' else (100 if kind=='jungle' else 130); leafw={'spruce':2.3,'acacia':3.5,'jungle':6.2,'birch':4.5,'mangrove':5.2,'oak':5.0,'darkoak':5.4,'pale':4.6,'poplar':3.8,'cherry':4.9,'azalea':4.7}.get(kind,4.7)
 for _ in range(leafn):
  x,y=r.randrange(n),r.randrange(n); angle=r.uniform(-math.pi,math.pi)
  if kind=='spruce':angle=r.choice([-.7,.7,2.4,-2.4])+r.uniform(-.3,.3)
  length=r.uniform(5,10) if kind!='jungle' else r.uniform(8,13); width=r.uniform(leafw*.6,leafw)
  dx,dy=math.cos(angle),math.sin(angle);px,py=-dy,dx
  pts=[(x-dx*length*.4,y-dy*length*.4),(x+px*width*.5,y+py*width*.5),(x+dx*length*.55+px*width*.24,y+dy*length*.55+py*width*.24),(x+dx*length*.8,y+dy*length*.8),(x+dx*length*.55-px*width*.23,y+dy*length*.55-py*width*.23),(x-px*width*.5,y-py*width*.5)]
  v=r.randrange(-22,19);t.polygon([(a+1,b+1) for a,b in pts],(*shade(col,v-22),255));t.polygon(pts,(*shade(col,v),255));t.line([pts[1],pts[2],pts[3]],(*shade(col,v+16),255));t.line([(x-dx*length*.3,y-dy*length*.3),(x+dx*length*.6,y+dy*length*.6)],(*shade(col,v+11),255))
 if flowers:
  for i in range(12):
   x,y=r.randrange(n),r.randrange(n);cc=flowers[i%len(flowers)]
   for dx,dy in [(0,-2),(-2,0),(2,0),(0,2)]:t.ellipse((x+dx-1,y+dy-1,x+dx+2,y+dy+2),(*shade(cc,12),255))
   t.ellipse((x-1,y-1,x+1,y+1),(*c('eacb87'),255))
 return t.result()
def masonry(name,col,n=N,style='brick'):
 r=rng(name);t=Tile(base(name,shade(col,-24),5,n))
 if style=='carved':
  img=base(name,col,9,n);t=Tile(img)
  for x in (4,n-5):
   t.rect((x-2,0,x+3,n-1),shade(col,-23));t.rect((x-1,0,x+1,n-1),shade(col,15))
  for y in (4,n-5):
   t.rect((0,y-1,n-1,y+2),shade(col,-22));t.line([(0,y-2),(n-1,y-2)],shade(col,21))
  # carved rosette and dimensional quatrefoil
  cx=cy=n/2
  for k in range(8):
   a=k*math.tau/8; x=cx+math.cos(a)*13;y=cy+math.sin(a)*13
   t.ellipse((x-6,y-6,x+6,y+6),shade(col,-25));t.ellipse((x-5,y-7,x+5,y+4),shade(col,13))
  t.ellipse((cx-8,cy-8,cx+8,cy+8),shade(col,-24));t.ellipse((cx-5,cy-6,cx+5,cy+5),shade(col,14));return t.result()
 rows=4 if style=='tile' else 3;h=n/rows;w=n/2 if style!='tile' else n/4
 for j in range(rows):
  y=j*h
  for i in range(-1,int(n/w)+1):
   x=i*w+(w*.5 if j%2 else 0);v=r.randint(-11,11);cc=shade(col,v)
   t.rect((x+1,y+2,x+w-2,y+h-2),cc)
   t.line([(x+1,y+2),(x+w-2,y+2)],shade(cc,21),2);t.line([(x+1,y+3),(x+1,y+h-3)],shade(cc,12))
   t.line([(x+2,y+h-2),(x+w-2,y+h-2)],shade(cc,-18),2);t.line([(x+w-2,y+3),(x+w-2,y+h-3)],shade(cc,-14))
   for k in range(9):
    xx=x+r.randrange(3,int(w)-3);yy=y+r.randrange(4,int(h)-3)
    t.line([(xx,yy),(xx+r.choice([1,2]),yy)],shade(cc,r.choice([-7,8])))
 if 'cracked' in name:t.line([(3,12),(18,21),(15,29),(26,36),(29,48)],shade(col,-29),2)
 if 'mossy' in name:
  for _ in range(30):
   x,y=r.randrange(n),r.randrange(n);t.ellipse((x,y,x+3,y+2),c(r.choice(['83976c','9cad81','72865f'])))
 return t.result()
def wood(name,col,style='plank',n=N):
 r=rng(name);t=Tile(base(name,col,6,n))
 if style=='end':
  for i in range(3,n//2,4):
   t.ellipse((n/2-i,n/2-i,n/2+i,n/2+i),shade(col,-12 if i%2 else 13));t.ellipse((n/2-i+1,n/2-i+1,n/2+i-1,n/2+i-1),shade(col,9))
  t.line([(n/2,n/2),(n/2+8,n/2-3),(n/2+13,n/2-12)],shade(col,-30));return t.result()
 vertical=style=='bark'; k=6 if style=='plank' else 10
 for i in range(k):
  q=i*n/k;v=r.randint(-13,15);cc=shade(col,v)
  if vertical:t.rect((q,0,q+n/k-1,n-1),cc)
  else:t.rect((0,q,n-1,q+n/k-1),cc)
  for j in range(7):
   z=r.randrange(n);pos=q+r.randint(1,max(1,int(n/k)-2));l=r.randint(6,23)
   pts=[(z,s) for s in ()]
   pts=[(z+a,pos+math.sin(a*.22+r.random()*.1)) for a in range(l)]
   if vertical:pts=[(y,x) for x,y in pts]
   t.line(pts,shade(cc,r.choice([-16,-9,15])))
  if style=='plank':
   t.line([(0,q),(n-1,q)],shade(col,-25));t.line([(0,q+1),(n-1,q+1)],shade(col,18))
   x=r.randint(12,n-12);t.line([(x,q+1),(x,q+n/k-1)],shade(col,-18))
   t.ellipse((x+2,q+2,x+3,q+3),shade(col,-25))
 return t.result()
def stained(name,col,n=N):
 t=Tile(base(name,col,4,n).convert('RGBA'));t.im.putalpha(48)
 # Delicate leaded glass; real transparent windows, not opaque colored walls.
 a=(*shade(col,-45),180);b=(*shade(col,40),220)
 for s in (0,n-1):t.line([(s,0),(s,n)],a,2);t.line([(0,s),(n,s)],a,2)
 t.line([(0,n/2),(n/2,0),(n,n/2),(n/2,n),(0,n/2)],a,2)
 t.line([(2,n/2),(n/2,2),(n-2,n/2)],b,1)
 t.ellipse((n/2-4,n/2-4,n/2+4,n/2+4),(*shade(col,24),120))
 return t.result()
def ceramic(name,col,n=N):
 t=Tile(base(name,col,5,n));light=shade(col,39);dark=shade(col,-45);accent=c('e8ba86')
 for s in (0,n-1):t.line([(s,0),(s,n)],dark,2);t.line([(0,s),(n,s)],dark,2)
 for i in range(4):
  a=i*math.tau/4; dx,dy=math.cos(a),math.sin(a);px,py=-dy,dx
  pts=[(n/2,n/2),(n/2+px*9+dx*9,n/2+py*9+dy*9),(n/2+dx*25,n/2+dy*25),(n/2-px*9+dx*9,n/2-py*9+dy*9)]
  t.polygon(pts,dark);t.polygon([(x*.92+n*.04,y*.92+n*.04) for x,y in pts],light);t.line([pts[0],pts[2]],accent,2)
 t.ellipse((n/2-5,n/2-5,n/2+5,n/2+5),dark);t.ellipse((n/2-3,n/2-3,n/2+3,n/2+3),accent)
 return t.result()
def bloom(name,color,n=N):
 r=rng(name);img=Image.new('RGBA',(n,n));d=ImageDraw.Draw(img);green=c('557a60')
 # Whole stem with paired realistic leaves, many distinct blossoms, not isolated single dot.
 for idx,(x,y,h) in enumerate([(31,59,38),(19,55,26),(44,57,32)]):
  tip=(x+r.randrange(-6,7),y-h)
  d.line([(x,y),(x-1,y-h//2),tip],fill=(*green,255),width=2)
  for k in (0,1):
   yy=y-8-k*9;xx=x+(-1 if k==0 else 1);off=-1 if (idx+k)%2 else 1
   pts=[(xx,yy),(xx+off*9,yy-3),(xx+off*13,yy-10),(xx+off*5,yy-9)]
   d.polygon(pts,fill=(*c('84a77b'),255));d.line([pts[0],pts[2]],fill=(*c('c0ce92'),255),width=1)
  xx,yy=tip;petals=7 if 'daisy' in name else 5
  for k in range(petals):
   a=k*math.tau/petals;px=xx+math.cos(a)*5;py=yy+math.sin(a)*5
   d.ellipse((px-4,py-4,px+4,py+4),fill=(*shade(color,-22),255));d.ellipse((px-3,py-4,px+3,py+2),fill=(*shade(color,16),255))
  d.ellipse((xx-3,yy-3,xx+3,yy+3),fill=(*c('d6a461'),255));d.ellipse((xx-1,yy-2,xx+1,yy),fill=(*c('ffdb9c'),255))
 return img
def coral(name,col,plant=False,fan=False,n=N):
 r=rng(name)
 if not plant and not fan:
  t=Tile(base(name,shade(col,-27),6,n))
  for _ in range(65):
   x,y=r.randrange(n),r.randrange(n);rad=r.randrange(2,5);t.ellipse((x-rad,y-rad,x+rad,y+rad),shade(col,r.randrange(-12,10)));t.ellipse((x-rad+1,y-rad+1,x+rad-1,y+rad-1),shade(col,-24));t.line([(x-rad+1,y-rad+1),(x+rad-1,y-rad+1)],shade(col,38),1)
  return t.result()
 img=Image.new('RGBA',(n,n));d=ImageDraw.Draw(img)
 for i in range(10):
  x0=32 if fan else 15+i*4; x=r.randrange(5,59);y=r.randrange(6,38);pts=[(x0,61),((x+x0)/2,38),(x,y)]
  d.line(pts,fill=(*shade(col,-28),255),width=5);d.line(pts,fill=(*col,255),width=3)
  for j in range(3):
   bx=x+(j-1)*r.randrange(3,8);by=y+8+j*4
   d.line([(x,y+12),(bx,by),(bx+(2 if j%2 else -2),by-5)],fill=(*shade(col,10+j*10),255),width=2);d.ellipse((bx-1,by-1,bx+1,by+1),fill=(*shade(col,32+j*4),255))
 return img
def meadow_plant(name,col,n=N,kind='grass'):
 r=rng(name);im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
 if kind=='lily':
  for i in range(3):
   cx,cy=16+i*16,32+(i%2)*8;d.ellipse((cx-13,cy-11,cx+13,cy+11),fill=(*shade(col,-13),255));d.ellipse((cx-12,cy-11,cx+12,cy+9),fill=(*shade(col,5),255));d.line([(cx,cy),(cx+10,cy-4)],fill=(*shade(col,26),255),width=2)
   for a in range(7):
    an=a*math.tau/7;d.line([(cx,cy),(cx+math.cos(an)*10,cy+math.sin(an)*8)],fill=(*shade(col,12+a),255),width=1)
   d.arc((cx-12,cy-10,cx+12,cy+9),175,300,fill=(*shade(col,34),255),width=2)
  d.polygon([(34,38),(46,33),(49,43)],fill=(0,0,0,0));return im
 for i in range(14 if kind=='grass' else 7):
  x=12+i*(40/(14 if kind=='grass' else 7))+r.uniform(-3,3);y=62;h=r.randrange(16,54);xx=x+r.randrange(-13,14)
  d.line([(x,y),(x+(xx-x)/3,y-h/2),(xx,y-h)],fill=(*shade(col,-18),255),width=4)
  pts=[(x+(xx-x)*(q/h)**1.35+1,y-q) for q in range(h)]
  for q in range(len(pts)-1):d.line([pts[q],pts[q+1]],fill=(*shade(col,round(10+14*math.sin(q*.1+i))),255),width=2)
  if kind=='fern':
   for j in range(4):
    yy=y-h*.25-j*h*.15; sx=x+(xx-x)*(.25+j*.15);w=9-j
    for side in (-1,1):
     d.polygon([(sx,yy),(sx+side*w,yy-5),(sx+side*(w-1),yy-8),(sx+side*2,yy-4)],fill=(*shade(col,10+j),255))
 return im
def make_terrain(out,paths):
 out=Path(out); paths=set(paths);generated={}
 def put(name,im,ext='.png'):
  path='textures/blocks/'+name
  assert path in paths, path
  p=out/(path+ext);p.parent.mkdir(parents=True,exist_ok=True)
  im.save(p,format='TGA' if ext=='.tga' else 'PNG');generated[path+ext]=im.size
 for k,col,mode in [
  ('sand','d6bd91','sand'),('red_sand','bf8869','sand'),('dirt','97775f','earth'),('coarse_dirt','977d6c','earth'),('dirt_with_roots','8f7057','earth'),
  ('clay','a6adbb','earth'),('mud','726773','earth'),('packed_mud','aa8d7e','earth'),('soul_soil','81706d','earth'),('soul_sand','917b74','sand'),
  ('grass_path_side','ad9273','earth'),('grass_path_top','c7af86','sand'),('dirt_podzol_side','8e795a','earth'),('suspicious_sand_0','cbb083','sand'),
  ('snow','e2e8ef','sand'),('hardened_clay_stained_white','e6d5bd','earth')]:
  if 'textures/blocks/'+k in paths:put(k,grain(k,col,mode=mode))
 for k,col,count,moss in [
  ('gravel','afa9a7',95,False),('cobblestone','a9aaa9',19,False),('cobblestone_mossy','9ca49a',19,True),
  ('deepslate/cobbled_deepslate','777b91',20,False),('dripstone_block','ae927c',39,False),
  ('end_stone','d4cda0',53,False),('netherrack','926d75',43,False),('blackstone','6c6275',28,False),('tuff','9ca699',45,False),
  ('basalt_top','79778a',30,False),('amethyst_block','b4a1cf',20,False),('stone_diorite','c6c7c5',58,False),('stone_granite','c39b91',48,False)]:
  put(k,pebbles(k,col,count=count,stone=True,moss=moss))
 for k,col in [('stone','b5b3b0'),('stone_andesite','a2aab0'),('stone_andesite_smooth','aeb7bd'),('stone_diorite_smooth','d2d3d1'),('stone_granite_smooth','c7a69a'),('calcite','e4ded9'),('blackstone_top','777082'),('deepslate/deepslate','73788b'),('deepslate/deepslate_top','83889a'),('deepslate/polished_deepslate','83899d'),('basalt_side','818597'),('polished_basalt_side','969aab'),('sandstone_normal','d8c29a'),('sandstone_smooth','e2cfad'),('sandstone_top','e3cda6'),('sandstone_bottom','d1ba98'),('red_sandstone_normal','bc8a77'),('red_sandstone_smooth','c69983'),('red_sandstone_top','d0a08a'),('red_sandstone_bottom','b98675'),('stone_slab_top','b8bcc0'),('stone_slab_side','aeb3b7'),('quartz_block_side','e4ddda'),('quartz_block_top','e8e1de'),('quartz_block_bottom','d9d3ce'),('quartz_block_lines','dfd8d1'),('quartz_block_lines_top','e6ded6'),('blue_ice','a6cde3'),('ice_packed','b5d5e5'),('ice','d0e9ed')]:
  put(k,strata(k,col))
 for k,col,style in [('brick','b58d83','brick'),('stonebrick','b6b7b8','brick'),('stonebrick_cracked','b6b7b8','brick'),('stonebrick_mossy','a4b2a1','brick'),('stonebrick_carved','b8b8b5','carved'),('sandstone_carved','d6c099','carved'),('red_sandstone_carved','c99a84','carved'),('quartz_block_chiseled','e6ddd1','carved'),('quartz_block_chiseled_top','e6ddd1','carved'),('deepslate/chiseled_deepslate','898597','carved'),('deepslate/deepslate_bricks','82849a','brick'),('deepslate/cracked_deepslate_bricks','82849a','brick'),('deepslate/deepslate_tiles','71788c','tile'),('deepslate/cracked_deepslate_tiles','71788c','tile'),('polished_blackstone_bricks','797083','brick'),('tuff_bricks','96a49b','brick'),('mud_bricks','c1a08a','brick'),('prismarine_bricks','82ada9','brick'),('prismarine_dark','638f8c','tile')]:
  put(k,masonry(k,col,style=style))
 for k,col in [('grass_top','b3b3b3'),('moss_block','93b07f'),('dirt_podzol_top','a09a72'),('mycelium_top','b7a4c0'),('mycelium_side','9c829e')]:put(k,grass(k,col))
 put('grass_side',grassside('grass_side'),'.tga')
 put('grass_side_snowed',grassside('snow',True).convert('RGB'))
 # Biome-colored variants are neutral in RGB for tint; carried textures have their own intrinsic palette.
 families=[('leaves_oak','oak','9a9a9a','8fac78',True,False),('leaves_big_oak','darkoak','929292','748f6f',True,False),('leaves_birch','birch','b0b0b0','a9bd83',True,False),('leaves_jungle','jungle','989898','77a77f',True,False),('leaves_spruce','spruce','9b9b9b','729b8d',True,False),('leaves_acacia','acacia','a5a5a5','a1b37a',True,False),('mangrove_leaves','mangrove','969696','739c82',True,False),('pale_oak_leaves','pale','b7bcb3','b7bcb3',False,False),('cherry_leaves','cherry','c88fae','c88fae',False,True),('azalea_leaves','azalea','8fa87e','8fa87e',False,False),('azalea_leaves_flowers','azalea','8ba47c','8ba47c',False,True),('orange_poplar_leaves','poplar','d5a16f','d5a16f',False,False),('red_poplar_leaves','poplar','ca8790','ca8790',False,False),('yellow_poplar_leaves','poplar','d7c47b','d7c47b',False,False)]
 for key,kind,col,carry,tint,flower in families:
  blooms=['edd3e3','eab2ce','f5e1dc'] if flower else None
  put(key,leaves(key,col,kind=kind,flowers=blooms),'.tga' if tint or key=='pale_oak_leaves' else '.png')
  put(key+'_opaque',leaves(key,col,kind=kind,opaque=True,flowers=blooms))
  if 'textures/blocks/'+key+'_carried' in paths:put(key+'_carried',leaves(key,carry,kind=kind,flowers=blooms),'.tga')
 for k,col in [('oak','c2a184'),('big_oak','887167'),('spruce','a38b73'),('acacia','ba927d'),('birch','d4c3a0'),('jungle','b99883')]:
  put('log_'+k,wood('log_'+k,shade(col,-16),'bark'));put('log_'+k+'_top',wood('log_'+k+'_top',col,'end'));put('planks_'+k,wood('planks_'+k,col))
 for k,col in [('cherry','c49da4'),('mangrove','aa8d8a'),('pale_oak','d1ccba'),('poplar','c4b197')]:
  put(k+'_log_side',wood(k+'_log_side',shade(col,-12),'bark'));put(k+'_log_top',wood(k+'_log_top',col,'end'));put(k+'_planks',wood(k+'_planks',col))
 put('bamboo_planks',wood('bamboo_planks','d3c28d'))
 for k,col in [('crimson','b3849a'),('warped','86a7a4')]:put('huge_fungus/'+k+'_planks',wood(k,col))
 for p in sorted(paths):
  k=p.removeprefix('textures/blocks/')
  if k.startswith('stripped_') and ('log' in k):
   col=next((v for a,v in [('cherry','c3959b'),('dark_oak','9c8175'),('spruce','b39b83'),('mangrove','b78d86'),('acacia','c9a48e'),('birch','d9c9ad'),('jungle','bb9e86'),('pale','d6d1bc'),('poplar','d6c0a3')] if a in k),'c6a889')
   put(k,wood(k,col,'end' if k.endswith('_top') else 'bark'))
 for k,col in [('allium','c5a5d5'),('blue_orchid','8ec4d3'),('cornflower','95afd9'),('dandelion','e0c779'),('houstonia','d4c4e7'),('lily_of_the_valley','f1e7db'),('oxeye_daisy','f1e3cc'),('rose','d7899c'),('tulip_pink','e2a8c4'),('tulip_white','e9e1d3'),('tulip_orange','e3b08a'),('tulip_red','c97c83'),('wither_rose','6e5d85')]:put('flower_'+k,bloom(k,col))
 palette={'white':'dde0d8','light_blue':'a3c9df','cyan':'91c9c4','blue':'8ea7d5','purple':'b9a2d4','pink':'dcb1ca','magenta':'c69acb','red':'ce9b9d','orange':'e0bb9b','yellow':'e6d49d','green':'9ebba0','lime':'c4d2a1','black':'6e7084','gray':'9c9fa8','silver':'c5c6ca','brown':'ad9686'}
 for k,col in palette.items():
  put('glass_'+k,stained('glass_'+k,col));put('glazed_terracotta_'+k,ceramic('glazed_terracotta_'+k,col))
  for prefix in ('hardened_clay_stained_','concrete_','wool_colored_'):
   key=prefix+k
   if 'textures/blocks/'+key in paths:put(key,grain(key,col,mode='earth'))
 for k,col in [('coal','656879'),('copper','c99581'),('diamond','93d6d6'),('emerald','91cba7'),('gold','e8c48a'),('iron','d5a99c'),('lapis','849bcf'),('redstone','d58c9f')]:
  put(k+'_ore',ore(k,col,'b5b3b0'))
  put('deepslate/deepslate_'+k+'_ore',ore(k+'deep',col,'73788b'))
 for key,col,basecol in [('nether_gold_ore','e3ba80','926d75'),('quartz_ore','ece2d4','926d75')]:put(key,ore(key,col,basecol))
 put('glass',stained('glass','c1dada'))
 for key,cc,kind in [('tallgrass','b7b7b7','grass'),('tallgrass_carried','9fbb87','grass'),('fern','b2b2b2','fern'),('fern_carried','92b78f','fern'),('waterlily','8ba581','lily')]:
  put(key,meadow_plant(key,cc,kind=kind),'.tga' if key in ('tallgrass','tallgrass_carried','fern','fern_carried') else '.png')
 for kind in ('grass','fern'):
  top=Image.new('RGBA',(N,2*N));d=ImageDraw.Draw(top);r=rng(kind+'tall')
  for j in range(10):
   x=7+j*5;h=r.randrange(72,116);dx=r.randrange(-9,10);pts=[(x+dx*q/h+3*math.sin(q*.09),2*N-2-q) for q in range(h)]
   d.line(pts,fill=(*c('8a8a8a'),255),width=3)
   for q in range(len(pts)-1):
    v=round(184+20*math.sin(q*.09+j*.7));d.line([pts[q],pts[q+1]],fill=(v,v,v,255),width=1)
   if kind=='fern':
    for q in range(16,h,12):
     xx,yy=pts[q];width=11-q/h*6
     for sign in (-1,1):
      d.polygon([(xx,yy),(xx+sign*width,yy-3),(xx+sign*width,yy-8),(xx+sign*3,yy-5)],fill=(*c('b4b4b4'),255));d.line([(xx,yy),(xx+sign*width,yy-7)],fill=(*c('d1d1d1'),255))
  put('double_plant_'+kind+'_top',top.crop((0,0,N,N)),'.tga');put('double_plant_'+kind+'_bottom',top.crop((0,N,N,2*N)),'.tga')
  put('double_plant_'+kind+'_carried',meadow_plant(kind+'carried','9cb88d',kind=kind))
 put('grass_carried',grass('grass_carried','9eb588'))
 for key,col,kind in [('leaf_litter','ba9273','poplar'),('azalea_plant','95b38a','azalea'),('azalea_top','95b38a','azalea'),('azalea_side','95b38a','azalea'),('bamboo_leaf','8cba95','jungle'),('bamboo_small_leaf','9cba86','birch'),('bamboo_singleleaf','91b18b','birch')]:
  if 'textures/blocks/'+key in paths:
   if key=='leaf_litter':put(key,leaves(key,col,kind=kind))
   elif key.startswith('azalea'):put(key,leaves(key,col,kind=kind))
   else:put(key,meadow_plant(key,col,kind='fern'))
 for color,col in [('blue','91bad8'),('pink','e4a6c7'),('purple','b39ad2'),('red','d78999'),('yellow','dbc58d')]:
  for typ in ('coral_','coral_plant_','coral_fan_'):
   for dead in (False,True):
    k=typ+color+('_dead' if dead else '');put(k,coral(k,c('a39b9b' if dead else col),'plant' in typ,'fan' in typ))
 # Native flipbook lengths are retained (same frame count and square cell ratio).
 for key,frames,ext in [('seagrass',18,'.png'),('seagrass_carried',1,'.png'),('seagrass_doubletall_bottom_a',19,'.tga'),('seagrass_doubletall_bottom_b',19,'.tga'),('seagrass_doubletall_top_a',19,'.tga'),('seagrass_doubletall_top_b',19,'.tga'),('kelp_a',20,'.tga'),('kelp_b',20,'.tga'),('kelp_c',20,'.tga'),('kelp_d',20,'.tga'),('kelp_top',20,'.tga'),('kelp_top_bulb',20,'.tga')]:
  put(key,aquatic(key,frames),ext)
 strip=Image.new('RGB',(N,4*N))
 for i,x in enumerate(('86ada5','90b2ad','87adae','80a7aa')):strip.paste(pebbles('prismarine_rough',x,count=29,stone=True),(0,i*N))
 put('prismarine_rough',strip)
 return generated

def aquatic(name,frames):
 n=32;strip=Image.new('RGBA',(n,frames*n));kelp=name.startswith('kelp');short=name.startswith('seagrass') and 'double' not in name
 seed=rng(name); stems=[(seed.randint(2,29),seed.randint(12,30),seed.randint(-7,8)) for _ in range(10 if short else 6)]
 for k in range(frames):
  im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im);a=k*math.tau/frames
  for i,(x,h,dx) in enumerate(stems):
   if kelp:
    x=16+(i-3)*2;h=32
   if 'bottom' in name:h=35
   if 'top' in name:h=22+(i*3)%10
   pts=[(x+dx*j/h+3*math.sin(a+j*.19+i*.4)*(j/h),31-j) for j in range(h)]
   cc=c('79a990' if kelp else '8ebca0');dark=shade(cc,-28);light=shade(cc,26)
   d.line(pts,fill=(*dark,255),width=3 if kelp else 2);d.line(pts,fill=(*cc,255),width=2)
   for j in range(len(pts)-1):
    tint=shade(cc,round(16+12*math.sin(j*.35+i*.7)))
    d.line([pts[j],pts[j+1]],fill=(*tint,255),width=1)
   if kelp:
    for j in (6,13,20,27):
     if j>=h:continue
     xx,yy=pts[j];sgn=-1 if (i+j)%2 else 1;d.polygon([(xx,yy),(xx+sgn*6,yy-2),(xx+sgn*8,yy-7),(xx+sgn*2,yy-5)],fill=(*cc,255));d.line([(xx,yy),(xx+sgn*7,yy-6)],fill=(*light,255),width=1)
   if 'bulb' in name:
    xx,yy=pts[-1];d.ellipse((xx-2,yy,xx+2,yy+4),fill=(*c('c0cfa2'),255))
  strip.paste(im,(0,k*n))
 return strip

def ore(name,col,host,n=N):
 t=Tile(strata(name+'host',host,n));r=rng(name);col=rgb(col)
 for _ in range(13):
  x,y=r.randrange(n),r.randrange(n);w=r.randrange(3,8);h=r.randrange(3,7);dark=shade(col,-35);light=shade(col,32)
  pts=[(x,y-h),(x+w,y-2),(x+w-1,y+h),(x,y+h+1),(x-w+2,y)]
  t.polygon([(a+1,b+1) for a,b in pts],shade(host,-30));t.polygon(pts,dark);t.polygon([(x,y-h+1),(x+w-1,y-2),(x,y+1),(x-w+3,y)],col);t.line([(x-w+3,y),(x,y-h+1),(x+w-1,y-2)],light)
 return t.result()
