"""Static exact package, path, alpha, atlas/UV and deterministic checks; not client rendering."""
import hashlib,io,json,sys,stat,zipfile,math
from pathlib import Path,PurePosixPath
from PIL import Image
import numpy as np
from mob_art import layout
from build_pack import MANIFEST,CONTRACT
p=Path(sys.argv[1]);md=json.loads(Path(sys.argv[2]).read_text());result={}
with zipfile.ZipFile(p) as z:
 names=z.namelist();assert z.testzip() is None
 assert len(names)==len(set(names));assert not any(n.startswith('/') or '..' in PurePosixPath(n).parts or '\\' in n for n in names)
 assert all(stat.S_ISREG((i.external_attr>>16)&0xFFFF) for i in z.infolist())
 assert json.loads(z.read('manifest.json'))==MANIFEST
 assert sum(1 for n in names if n=='manifest.json')==1
 inventory=set(md['terrain'])|set(md['items'])|set(md['entity'])
 assert set(names)==inventory|{'manifest.json','pack_icon.png'}
 assert len({n.rsplit('.',1)[0] for n in inventory})==len(inventory)
 assert not any(n.endswith('.json') and n!='manifest.json' for n in names)
 assert {n.rsplit('.',1)[0] for n in md['terrain']}==set(CONTRACT['terrain'])
 assert {n.rsplit('.',1)[0] for n in md['items']}==set(CONTRACT['items'])
 assert set(md['entity'])==set(CONTRACT['entity'])
 decoded=0;alphas={};terms={};images={}
 for n in inventory:
  im=Image.open(io.BytesIO(z.read(n))).convert('RGBA');im.load();images[n]=im;decoded+=im.width*im.height*4
  a=np.asarray(im)
  if n in md['entity']:
   spec=layout[md['entity'][n]['layout']];w,h=spec['size']
   assert im.width*int(h)==im.height*int(w) and not spec['out_of_bounds'],n
  else:
   m=md['terrain'].get(n) or md['items'].get(n)
   assert list(im.size)==m and im.width in (32,64),n
  alphas[n]={'visible':round(float(np.mean(a[:,:,3]>0)),4),'palette':len(np.unique(a.reshape(-1,4),axis=0))}
  assert alphas[n]['palette']>4,n
 # PNG-only original missed native TGA bindings: verify new pack contains them exclusively.
 tga=['textures/blocks/grass_side.tga','textures/blocks/leaves_oak.tga','textures/blocks/leaves_spruce.tga','textures/blocks/leaves_birch.tga','textures/blocks/leaves_jungle.tga','textures/blocks/leaves_acacia.tga','textures/blocks/leaves_big_oak.tga','textures/blocks/mangrove_leaves.tga','textures/blocks/pale_oak_leaves.tga','textures/entity/zombie/drowned.tga','textures/entity/spider/spider.tga','textures/entity/spider/cave_spider.tga','textures/entity/enderman/enderman.tga','textures/entity/blaze.tga','textures/entity/phantom.tga','textures/entity/slime/magmacube_v2.tga','textures/entity/dragon/dragon.tga']
 for n in tga:assert n in names and n[:-4]+'.png' not in names,n
 leaves={}
 for n,im in images.items():
  if 'textures/blocks/' not in n or 'leaves' not in n:continue
  coverage=alphas[n]['visible'];a=np.asarray(im)
  if '_opaque' in n:assert coverage==1,n
  else:assert .50<=coverage<=.85,n
  if n.endswith('.tga') and '_carried' not in n and 'pale_oak' not in n:
   assert np.all(a[:,:,0]==a[:,:,1]) and np.all(a[:,:,1]==a[:,:,2]),n
  leaves[n]=coverage
 a=np.asarray(images['textures/blocks/grass_side.tga']);assert set(np.unique(a[:,:,3]))=={0,255}
 assert np.any(a[:,:,0][a[:,:,3]==0]!=a[:,:,1][a[:,:,3]==0]);assert np.all(a[:,:,0][a[:,:,3]==255]==a[:,:,1][a[:,:,3]==255])
 a=np.asarray(images['textures/blocks/grass_top.png']);assert np.all(a[:,:,0]==a[:,:,1]) and np.all(a[:,:,1]==a[:,:,2])
 for n,values in {'textures/entity/spider/spider.tga':{3,255},'textures/entity/spider/cave_spider.tga':{3,255},'textures/entity/enderman/enderman.tga':{3,255},'textures/entity/blaze.tga':{90},'textures/entity/slime/magmacube_v2.tga':{29,126},'textures/entity/zombie/drowned.tga':{252,208}}.items():
  assert values.issubset(set(np.unique(np.asarray(images[n])[:,:,3]))),n
 dye_masks={}
 for n,im in images.items():
  if n.endswith('.tga') and '/cat/' in n or n.endswith('.tga') and '/wolf/' in n:
   a=np.asarray(im);cl=set(np.unique(a[:,:,3]));base=1 if 'baby' in n else 4
   assert {0,base,255}.issubset(cl),(n,cl)
   tint=a[:,:,3]==255;assert np.all(a[:,:,0][tint]==a[:,:,1][tint]) and np.all(a[:,:,1][tint]==a[:,:,2][tint]),n
   dye_masks[n]=sorted(map(int,cl))
 for n,base in [('textures/entity/sheep/sheep.tga',3),('textures/entity/sheep/sheep_baby.tga',1),('textures/entity/glow_squid/glow_squid.tga',90),('textures/entity/glow_squid/glow_squid_baby.tga',90)]:
  assert n in images;cl=set(np.unique(np.asarray(images[n])[:,:,3]));assert {0,base}.issubset(cl),(n,cl);dye_masks[n]=sorted(map(int,cl))
 for k in ('leather_helmet','leather_boots','leather_leggings'):
  n='textures/items/'+k+'.tga';a=np.asarray(images[n]);assert {0,3,255}.issubset(set(np.unique(a[:,:,3]))),n
  tint=a[:,:,3]==255;assert np.all(a[:,:,0][tint]==a[:,:,1][tint]) and np.all(a[:,:,1][tint]==a[:,:,2][tint]),n
 animations={}
 for n,im in images.items():
  if not n.startswith('textures/blocks/') or im.height==im.width:continue
  frames=im.height//im.width;assert im.height%im.width==0
  exp=5 if 'sea_lantern' in n else 3 if n.endswith(('lantern.png','magma.png')) else 4 if 'prismarine_rough' in n else 20 if 'kelp_' in n else 19 if 'doubletall' in n else 18 if 'seagrass' in n else 0
  assert frames==exp,n;animations[n]=frames
 # Wrap-edge adjacent color delta vs internal. Architectural mortar is an intentional edge; terrain requires tame seams.
 seams={}
 for k in ('sand','red_sand','dirt','coarse_dirt','gravel','stone','stone_andesite','stone_granite','cobblestone','grass_top','moss_block','dirt_podzol_top','clay','mud','snow','calcite'):
  n='textures/blocks/'+k+'.png';arr=np.asarray(images[n]).astype(float)[:,:,:3]
  xy=[float(np.mean(np.abs(arr[:,0]-arr[:,-1]))),float(np.mean(np.abs(arr[0]-arr[-1])))]
  inner=[float(np.mean(np.abs(arr[:,1:]-arr[:,:-1]))),float(np.mean(np.abs(arr[1:]-arr[:-1])))]
  scores=[round(a/max(b,1e-6),3) for a,b in zip(xy,inner)]
  assert max(scores)<2.7,(k,scores)
  seams[k]={'edge_delta':xy,'internal_delta':inner,'ratios':scores}
 result={'archive':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'files':len(names),'block_variants':len(md['terrain']),'entity_atlases':len(md['entity']),'item_icons':len(md['items']),'decoded_rgba_bytes_without_mips':decoded,'native_tga_bindings':len([n for n in inventory if n.endswith('.tga')]),'leaves_variants':leaves,'animated_frames':animations,'dye_and_emissive_masks':dye_masks,'terrain_seams':seams,'all_texture_paths_unique':True,'uv_atlas_proportions_valid':True,'manifest_crc_safe':True,'all_asset_palettes_gt4':True,'scope':'static only; native Bedrock shader, appearance, stack/cache, mobile performance and actual client are open'}
Path(sys.argv[3]).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in result.items() if not isinstance(v,dict)},indent=2))
