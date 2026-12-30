"""Actual V2.1 atlas and texture previews (no game screenshot claims)."""
from pathlib import Path
import math,sys,io,json,zipfile
from PIL import Image,ImageDraw
from mob_art import layout
z=zipfile.ZipFile(sys.argv[1]);md=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
def load(p):return Image.open(io.BytesIO(z.read(p))).convert('RGBA')
def tex(p):
 for ext in ('.png','.tga'):
  k='textures/blocks/'+p+ext
  if k in z.namelist():return load(k)
 raise ValueError(p)
def resize(im,size):return im.resize(size,Image.Resampling.NEAREST)
names=['pale_moss_block','pale_hanging_moss_tip','pale_moss_carpet_side_base','quartz_bricks','cut_copper','oxidized_cut_copper','gold_block','iron_block','bone_block_top','bone_block_side','sea_lantern','glowstone','lantern','soul_lantern','red_nether_brick','bookshelf','chiseled_bookshelf_occupied','polished_blackstone','gilded_blackstone','mushroom_block_skin_stem','mushroom_block_skin_red','crying_obsidian','iron_bars','pink_petals','bamboo_mosaic','bamboo_block','hardened_clay','wool_colored_pink','wool_colored_white','magma']
canvas=Image.new('RGB',(960, math.ceil(len(names)/6)*165),'#343d47');d=ImageDraw.Draw(canvas)
for i,n in enumerate(names):
 im=tex(n);im=im.crop((0,0,im.width,im.width));im=resize(im,(128,128));x=i%6*160;y=i//6*165;canvas.paste(im,(x+8,y+5),im);d.text((x+4,y+139),n,fill='white')
canvas.save(out/'Storybook21-Decor.png')
selected=['pig/pig_v3.png','pig/pig_cold.png','cow/cow_v2.png','cow/cow_warm.png','cow/cow_cold.png','rabbit/rabbit_brown.png','rabbit/rabbit_white.png','chicken/chicken_cold.png','sheep/sheep.tga','sheep/sheep_baby.tga','cat/redtabby_tame.tga','wolf/wolf_snowy_tame.tga','horse2/horse_brown.png','horse2/horse_white.png','horse2/horse_skeleton.png','horse2/donkey.png','camel/camel.png','llama/llama_creamy.png','sea_turtle.png','parrot/parrot_blue.png','dolphin.png','fish/cod.png','fish/salmon.png','fish/pufferfish.png','glow_squid/glow_squid.tga','allay/allay.png','bat_v2.png','happy_ghast/happy_ghast.png','armadillo.png','sniffer/sniffer.png','nautilus/nautilus.png','nautilus/zombie_nautilus.png','camel_husk/camel_husk.png','villager2/villager.png','villager2/villager_baby.png','zombie_villager2/zombie-villager.png']
canvas=Image.new('RGB',(1080, math.ceil(len(selected)/6)*170),'#343d47');d=ImageDraw.Draw(canvas)
for i,k in enumerate(selected):
 p='textures/entity/'+k
 if p not in md['entity']:continue
 im=load(p);spec=layout[md['entity'][p]['layout']];s=im.width/spec['size'][0];x=i%6*180;y=i//6*170
 name=k.split('/')[-1];prefer='east' if any(a in k for a in ('horse','camel','llama','fish/cod','fish/salmon')) else 'north'
 candidates=[f for f in spec['faces'] if f[2]==prefer and ('head' in f[0].lower() or f[0].lower() in ('look_at',))]
 if not candidates:candidates=[f for f in spec['faces'] if f[2]==prefer and 'body' in f[0].lower()]
 if not candidates:candidates=[f for f in spec['faces'] if f[2]==prefer]
 if candidates:
  f=max(candidates,key=lambda f:(f[5]-f[3])*(f[6]-f[4]));crop=im.crop(tuple(round(a*s) for a in f[3:]))
  if p.endswith('.tga'):crop=crop.convert('RGB').convert('RGBA')
  crop.thumbnail((75,75));crop=resize(crop,(crop.width*max(1,72//max(crop.size)),crop.height*max(1,72//max(crop.size))));canvas.paste(crop,(x+3,y+4),crop)
 body=next((f for f in spec['faces'] if 'body' in f[0].lower() and f[2]==prefer),None)
 if body:
  crop=im.crop(tuple(round(a*s) for a in body[3:]));crop=crop.convert('RGB').convert('RGBA') if p.endswith('.tga') else crop;crop.thumbnail((70,58));canvas.paste(crop,(x+5,y+80),crop)
 if p.endswith('.tga'):im=im.convert('RGB').convert('RGBA')
 im.thumbnail((88,100));canvas.paste(im,(x+85,y+4),im);d.text((x+3,y+145),name,fill='white')
canvas.save(out/'Storybook21-Fauna-UV.png')
# Composite actual villager base + biome + profession atlas textures using standard alpha for visual inspection only.
biomes=['plains','desert','jungle','snow','swamp','taiga'];profs=['farmer','armorer','librarian','cleric','weaponsmith','fisherman'];canvas=Image.new('RGB',(960,3*170),'#343d47');d=ImageDraw.Draw(canvas)
for i,biome in enumerate(biomes):
 prof=profs[i];base=load('textures/entity/villager2/villager.png')
 b=load('textures/entity/villager2/biomes/biome_'+biome+'.png')
 p=next(x for x in z.namelist() if x.startswith('textures/entity/villager2/professions/'+prof+'.'))
 q=load(p);full=Image.alpha_composite(Image.alpha_composite(base,b),q);x=i%3*320;y=i//3*170
 for j,im in enumerate((base,b,q,full)):
  im.thumbnail((72,72));canvas.paste(im,(x+4+j*78,y+8),im)
 d.text((x+3,y+88),biome+' / '+prof,fill='white')
 spec=layout['villager_v2'];s=full.width/spec['size'][0]
 for j,bone in enumerate(('head','body')):
  f=next((f for f in spec['faces'] if f[0]==bone and f[2]=='north'),None)
  if f:
   crop=full.crop(tuple(round(a*s) for a in f[3:]));crop.thumbnail((62,62));canvas.paste(crop,(x+10+j*72,y+104),crop)
canvas.save(out/'Storybook21-Villager-Layers.png')
icons=[n for n in md['items'] if any(w in n for w in ('helmet','chestplate','boots','leggings','echo_shard','spyglass','coal','paper','map_','totem','nugget','lantern','dye_powder'))];canvas=Image.new('RGB',(900,math.ceil(len(icons)/9)*105),'#343d47');d=ImageDraw.Draw(canvas)
for i,n in enumerate(icons):
 im=load(n);im=im.convert('RGB').convert('RGBA') if n.endswith('.tga') else im;x=i%9*100;y=i//9*105;canvas.paste(im,(x+17,y+5),im);d.text((x+2,y+77),n.split('/')[-1][:-4],fill='white')
canvas.save(out/'Storybook21-Loot.png')
