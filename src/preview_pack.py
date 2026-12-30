"""Actual texture atlas previews, not Minecraft screenshots. For tinted .tga masks, simulate tint locally only."""
import io,json,sys,zipfile,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from mob_art import layout
z=zipfile.ZipFile(sys.argv[1]);md=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);out.mkdir(exist_ok=True,parents=True)
def load(path):return Image.open(io.BytesIO(z.read(path))).convert('RGBA')
def tex(name):
 for ext in ('.png','.tga'):
  p='textures/blocks/'+name+ext
  if p in z.namelist():return load(p)
 raise ValueError(name)
def tint(im,rgb=(.75,1,.65),grass_side=False):
 arr=np.asarray(im).copy();alpha=arr[:,:,3]
 if grass_side:
  arr[:,:,:3][alpha==255]=(arr[:,:,:3][alpha==255]*np.array(rgb)).astype('uint8');arr[:,:,3]=255
 else:arr[:,:,:3]=(arr[:,:,:3]*np.array(rgb)).astype('uint8')
 return Image.fromarray(arr)
def checker(w,h):
 im=Image.new('RGB',(w,h),'#b2c3c0');d=ImageDraw.Draw(im)
 for y in range(0,h,12):
  for x in range(0,w,12):
   if (x//12+y//12)%2:d.rectangle((x,y,x+11,y+11),fill='#8faaa9')
 return im
# 3x3 exact repeated square tiles rendered at 192x192. Nature, architecture, color-specific foliage.
names=['sand','red_sand','dirt','coarse_dirt','gravel','stone','stone_andesite','stone_granite','cobblestone','grass_top','moss_block','grass_side','leaves_oak','leaves_spruce','leaves_birch','leaves_jungle','leaves_acacia','mangrove_leaves','cherry_leaves','azalea_leaves_flowers','orange_poplar_leaves','pale_oak_leaves','yellow_poplar_leaves','red_poplar_leaves','stonebrick','quartz_block_chiseled','amethyst_block','deepslate/deepslate_tiles','sandstone_carved','glazed_terracotta_blue','prismarine_bricks','log_oak','planks_oak','flower_rose','coral_blue','coral_fan_pink']
canvas=Image.new('RGB',(1080, math.ceil(len(names)/6)*199),'#34414a');d=ImageDraw.Draw(canvas)
for i,n in enumerate(names):
 im=tex(n)
 if n in ('grass_top','grass_side','leaves_oak','leaves_spruce','leaves_birch','leaves_jungle','leaves_acacia','mangrove_leaves'):im=tint(im,{'leaves_spruce':(.64,.86,.75),'leaves_birch':(.76,1,.72),'leaves_jungle':(.60,.91,.66),'leaves_acacia':(.86,.95,.62),'mangrove_leaves':(.58,.88,.69)}.get(n,(.76,1,.68)),n=='grass_side')
 tile=checker(162,162);im=im.resize((54,54),Image.Resampling.NEAREST)
 for x in range(3):
  for y in range(3):tile.paste(im,(x*54,y*54),im)
 x=i%6*180;y=i//6*199;canvas.paste(tile,(x+8,y+5));d.text((x+4,y+174),n,fill='white')
canvas.save(out/'Storybook-Terrain-3x3.png')
# Compare exact old Luminara author overlays to new output. Original pack remains private.
old=zipfile.ZipFile(Path(__file__).parent.parent/'input/PNXRTP-Luminara-Atelier-1.0.0.mcpack')
compare=['sand','red_sand','dirt','coarse_dirt','gravel','stone','grass_top','stonebrick','cobblestone','planks_oak','sandstone_carved','amethyst_block']
canvas=Image.new('RGB',(960,math.ceil(len(compare)/4)*258),'#34414a');d=ImageDraw.Draw(canvas)
for i,n in enumerate(compare):
 x=i%4*240;y=i//4*258; a=Image.open(io.BytesIO(old.read('textures/blocks/'+n+'.png'))).convert('RGBA');b=tex(n)
 if n=='grass_top':a=tint(a);b=tint(b)
 for j,(im,label) in enumerate([(a,'before'),(b,'after')]):
  im=im.resize((112,112),Image.Resampling.NEAREST);tile=checker(112,112);tile.paste(im,(0,0),im);canvas.paste(tile,(x+j*118+2,y+7));d.text((x+j*118+5,y+125),label,fill='white')
 d.text((x+5,y+145),n,fill='white')
 # 3x3 miniature new tile to inspect repeat at distance
 b=b.resize((28,28),Image.Resampling.NEAREST);tile=checker(84,84)
 for u in range(3):
  for v in range(3):tile.paste(b,(u*28,v*28),b)
 canvas.paste(tile,(x+73,y+166))
canvas.save(out/'Storybook-Ground-Before-After.png')
# Actual atlas front face, body crop, and complete atlas side by side. TGA RGB rendered opaque for eyes/material masks.
selected=['zombie/zombie.png','zombie/husk.png','zombie/drowned.tga','skeleton/skeleton.png','skeleton/stray.png','skeleton/bogged.png','creeper/creeper.png','spider/spider.tga','spider/cave_spider.tga','enderman/enderman.tga','blaze.tga','phantom.tga','ghast/ghast.png','witch.png','pillager.png','vindicator.png','illager/evoker.png','warden/warden.png','piglin/piglin.png','piglin/piglin_brute.png','vex/vex.png','zoglin/zoglin.png','dragon/dragon.tga','bee/bee.png','cat/redtabby.png','wolf/wolf_snowy.png','fox/fox.png','axolotl/axolotl_lucy.png','frog/temperate_frog.png','chicken/chicken.png']
canvas=Image.new('RGB',(1080,math.ceil(len(selected)/6)*174),'#34414a');d=ImageDraw.Draw(canvas)
for i,k in enumerate(selected):
 n='textures/entity/'+k
 if n not in md['entity']:continue
 im=load(n);spec=layout[md['entity'][n]['layout']];s=im.width/spec['size'][0];x=i%6*180;y=i//6*174
 faces=[f for f in spec['faces'] if f[2]=='north' and ('head' in f[0].lower() or f[0].lower()=='body' and any(v in k for v in ('ghast','bee','frog')))]
 if not faces:faces=[f for f in spec['faces'] if f[2]=='north']
 if not faces:continue
 f=max(faces,key=lambda f:(f[5]-f[3])*(f[6]-f[4]));head=im.crop(tuple(round(a*s) for a in f[3:]))
 if n.endswith('.tga'):head=head.convert('RGB').convert('RGBA')
 head.thumbnail((72,72));head=head.resize((head.width*max(1,72//max(head.size)),head.height*max(1,72//max(head.size))),Image.Resampling.NEAREST);canvas.paste(head,(x+4,y+3),head)
 atlas=im.convert('RGB') if n.endswith('.tga') else im;atlas.thumbnail((88,88));canvas.paste(atlas,(x+86,y+3),atlas if atlas.mode=='RGBA' else None)
 body=next((f for f in spec['faces'] if f[0].lower()=='body' and f[2]=='north'),None)
 if body:
  img=im.crop(tuple(round(a*s) for a in body[3:]));img=img.convert('RGB').convert('RGBA') if n.endswith('.tga') else img;img.thumbnail((66,65));canvas.paste(img,(x+8,y+80),img)
 d.text((x+3,y+150),k.split('/')[-1],fill='white')
canvas.save(out/'Storybook-Mob-UV-Preview.png')
icons=list(md['items']);canvas=Image.new('RGB',(900,math.ceil(len(icons)/9)*105),'#34414a');d=ImageDraw.Draw(canvas)
for i,n in enumerate(icons):
 im=load(n);x=i%9*100;y=i//9*105;canvas.paste(im,(x+17,y+5),im);d.text((x+2,y+77),n.split('/')[-1][:-4],fill='white')
canvas.save(out/'Storybook-Item-Preview.png')
