#!/usr/bin/env python3
"""Fantasy R16 art pass 01. Hash-pinned source, discrete material strata, atmospheric profiles.
No terrain equations, feature/structure IDs, rarity, climate, or addon changes. No runtime claims.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re, shutil
import yaml
ROOT_HASH='d70b6d4215a2f84853dd272beeb94317d36b9f8ded775bb491b882614cb4d2d0'
# Biome, parent palette, new unique palette, top material weights, optional subsurface weights.
# Retain dominant support materials for original locators, avoiding unsupported plants.
# Broad coherent noise patches, not random single-block RGB decoration.
RECIPES=[
 ('ANCIENT_HIGHLANDS','MOSS_STONE','R16_ART_ANCIENT_EMERALD',{'moss_block':16,'mossy_cobblestone':4,'calcite':3,'stone':2},{'mossy_cobblestone':8,'stone':4,'calcite':2}),
 ('ANCIENT_HIGHLANDS_MEDITERRANEAN','MOSS_STONE','R16_ART_ANCIENT_LIMESTONE',{'moss_block':12,'calcite':7,'stone':3,'smooth_sandstone':2},{'mossy_cobblestone':6,'sandstone':5,'calcite':3}),
 ('CRYSTAL_HIGHLANDS','TUFF_STONE','R16_ART_CRYSTAL_GLACIAL',{'tuff':18,'calcite':8,'diorite':3,'amethyst_block':1},{'tuff':8,'stone':6,'calcite':3}),
 ('CRYSTAL_HIGHLANDS_MEDITERRANEAN','TUFF_STONE','R16_ART_CRYSTAL_SUNLIT',{'tuff':15,'calcite':10,'smooth_sandstone':4,'amethyst_block':1},{'tuff':9,'stone':6,'sandstone':4}),
 ('ENCHANTED_GROVE','GRASS_MOSSY','R16_ART_GROVE_FERNWOOD',{'grass_block':22,'moss_block':5,'podzol':3},{'dirt':14,'rooted_dirt':6}),
 ('ENCHANTED_GROVE_SUBTROPICAL','GRASS_MOSSY','R16_ART_GROVE_ORCHID',{'grass_block':23,'moss_block':6,'mud':2},{'dirt':12,'rooted_dirt':5,'clay':2}),
 ('FANTASY_WHISPERING_PLAINS','GRASS','R16_ART_WHISPERING_GOLDEN_MEADOW',{'grass_block':38,'coarse_dirt':2},{'dirt':15,'rooted_dirt':5}),
 ('FANTASY_WHISPERING_VALLEYS','GRASS','R16_ART_WHISPERING_RIVER_VALE',{'grass_block':34,'moss_block':5,'coarse_dirt':1},{'dirt':12,'rooted_dirt':4,'clay':3}),
 ('SKYFALL_MEADOW','GRASS_MOSSY_PALE','R16_ART_SKYFALL_PALE_ALPINE',{'pale_moss_block':16,'grass_block':21,'calcite':3},{'dirt':12,'rooted_dirt':4,'calcite':2}),
 ('GOLDEN_ASPEN_SANCTUM','GRASS_PODZOL','R16_ART_ASPEN_AMBER_FLOOR',{'grass_block':10,'coarse_dirt':5,'podzol':16,'moss_block':2},{'dirt':16,'rooted_dirt':5}),
 ('THUNDERROOT_WOODLAND','GRASS_MOSSY','R16_ART_THUNDERROOT_FOREST_FLOOR',{'grass_block':20,'moss_block':8,'podzol':4,'coarse_dirt':2},{'dirt':10,'rooted_dirt':11}),
 ('AZURE_MIST_FEN','GRASS_MARSH','R16_ART_AZURE_REED_MARSH',{'moss_block':16,'grass_block':6,'coarse_dirt':4,'mud':2},{'dirt':10,'clay':6,'mud':2}),
 ('MOONLIT_CYPRESS_MARSH','GRASS_MUDDY','R16_ART_MOONLIT_CYPRESS_SOIL',{'grass_block':25,'mud':6,'moss_block':4},{'dirt':9,'mud':6,'rooted_dirt':3}),
 ('SAPPHIRE_TIDAL_REACH','MUDDY_BEACH','R16_ART_SAPPHIRE_PEARL_SHORE',{'sand':24,'mud':8,'calcite':3,'gravel':2},{'sand':16,'dirt':7,'sandstone':5}),
 ('TIDAL_GROTTO_CLIFFS','BLOCK:minecraft:stone','R16_ART_TIDAL_CHALK_CLIFF',{'stone':23,'calcite':8,'diorite':6,'gravel':2},{'stone':22,'diorite':5,'calcite':3}),
 ('BASALT_SMOKER_FIELD','BASALT_TUFF_OCEAN','R16_ART_SMOKER_VOLCANIC_SILT',{'deepslate':8,'basalt':18,'tuff':8,'blackstone':3},None),
 ('EMBERGLASS_VENTS','BASALT_TUFF_OCEAN','R16_ART_EMBERGLASS_BLACKSTONE',{'deepslate':6,'basalt':16,'tuff':7,'blackstone':6,'obsidian':2},None),
 ('GLOAMFATHOM_TRENCH','BASALT_TUFF_OCEAN','R16_ART_GLOAMFATHOM_DEEP',{'deepslate':15,'basalt':16,'tuff':6,'blackstone':5},None),
 ('SUNKEN_KELP_CATHEDRAL','SAND_OCEAN','R16_ART_KELP_CHALK_BED',{'sand':32,'gravel':4,'calcite':3},{'sandstone':16,'calcite':4,'stone':2}),
 ('FANTASY_MOSS_GROTTO','LUSH_CAVES','R16_ART_MOSS_GROTTO_JADE',{'stone':3,'moss_block':19,'clay':15,'rooted_dirt':3,'calcite':2},{'stone':3,'moss_block':18,'rooted_dirt':3}),
 ('FANTASY_MOSS_GROTTO','LUSH_CAVES_DEEPSLATE','R16_ART_MOSS_GROTTO_JADE_DEEP',{'deepslate':4,'moss_block':16,'clay':14,'tuff':3,'rooted_dirt':2},{'deepslate':4,'moss_block':17,'tuff':3}),
 ('LUMEN_MYCOGLEN','MUSHROOM_CAVES','R16_ART_LUMEN_SPOREWOOD',{'stone':2,'mycelium':24,'tuff':20,'mushroom_stem':3,'brown_mushroom_block':2,'shroomlight':1},{'stone':3,'dirt':24,'tuff':20,'mushroom_stem':4}),
 ('LUMEN_MYCOGLEN','MUSHROOM_CAVES_DEEPSLATE','R16_ART_LUMEN_SPOREWOOD_DEEP',{'deepslate':3,'mycelium':24,'tuff':20,'mushroom_stem':3,'red_mushroom_block':2,'shroomlight':1},{'deepslate':3,'dirt':24,'tuff':20,'mushroom_stem':4}),
 ('ROOTWOUND_HOLLOW','RESIN_ROOTS','R16_ART_ROOTWOUND_ANCIENT_ROOTS',{'stone':3,'pale_moss_block':24,'pale_oak_wood':21,'rooted_dirt':4,'podzol':2},{'stone':3,'pale_moss_block':20,'rooted_dirt':4}),
 ('ROOTWOUND_HOLLOW','RESIN_ROOTS_DEEPSLATE','R16_ART_ROOTWOUND_ANCIENT_ROOTS_DEEP',{'deepslate':3,'pale_moss_block':24,'pale_oak_wood':21,'rooted_dirt':4,'tuff':2},{'deepslate':3,'pale_moss_block':20,'rooted_dirt':4}),
 ('WRAITHBONE_STEPPE','GRASS_PODZOL','R16_ART_WRAITHBONE_CHALK_STEPPE',{'grass_block':10,'coarse_dirt':5,'podzol':15,'calcite':3},{'dirt':14,'tuff':4,'calcite':2}),
 ('ARID_PALE_GARDEN','SANDY_GRASS','R16_ART_PALE_GARDEN_OASIS',{'grass_block':16,'sand':16,'pale_moss_block':2},{'dirt':12,'sand':12,'rooted_dirt':2}),
 ('ARCHIPELAGO','GRASS','R16_ART_ARCHIPELAGO_COASTAL_SOD',{'grass_block':35,'moss_block':3,'coarse_dirt':2},{'dirt':18,'rooted_dirt':3}),
 ('BROADLEAF_FOREST','GRASS','R16_ART_BROADLEAF_HUMUS',{'grass_block':36,'moss_block':3,'podzol':1},{'dirt':17,'rooted_dirt':5}),
 ('COLD_STEPPE','PACKED_MUDDY_GRASS','R16_ART_COLD_STEPPE_STONY_PASTURE',{'packed_mud':12,'grass_block':28,'stone':2},{'packed_mud':9,'dirt':22,'tuff':2}),
 ('DESERT_TERRACES','SAND','R16_ART_DESERT_TERRACES_OCHRE',{'sand':34,'smooth_sandstone':2,'sandstone':1},{'sandstone':17,'smooth_sandstone':5,'terracotta':2}),
 ('BLACK_SAND_BEACH','BLACK_SAND','R16_ART_BLACK_SAND_SHINGLE',{'black_concrete_powder':25,'blackstone':4,'basalt':2},{'blackstone':15,'basalt':4,'tuff':1}),
 ('BIRCH_FOREST','GRASS','R16_ART_BIRCH_LITTER_FLOOR',{'grass_block':37,'podzol':2,'coarse_dirt':1},{'dirt':17,'rooted_dirt':5}),
 ('BAMBOO_JUNGLE','GRASS','R16_ART_BAMBOO_HUMID_SOIL',{'grass_block':35,'moss_block':4,'podzol':1},{'dirt':14,'rooted_dirt':5,'mud':2}),
]
# Atmospheric color design by real biome, preserving season/climate numeric values.
# Fog, water, sky, grass, foliage: unique purposeful temperature/humidity/art direction.
COLOR={
 'ARCHIPELAGO':('9bb8bd','367f97','b7d5d9','7aab76','629b79'),
 'ARID_PALE_GARDEN':('c3b4a1','699698','dfc9a9','a8ad8e','a8b7a3'),
 'ARID_PALE_GARDEN_COAST':('b8c2b9','5d9da5','d1d6c3','b3ba99','a7bba7'),
 'ARID_PALE_GARDEN_RIVER':('b3bfad','518e90','d3cfb9','a0b58a','93ad90'),
 'ARID_SPIKES':('c58d6c','659092','e8c3a0','b3a36a','a09a64'),
 'ASPEN_FOREST':('a2b3a7','588a89','b8d2cc','93ad75','b7ae72'),
 'AZALEA_FOREST':('9eb6a1','539596','c1d9cb','78b389','6ea483'),
 'BADLANDS':('d29873','658b90','efc29b','b4a167','9f9d6c'),
 'BADLANDS_BUTTES':('c49a85','5d8791','e2c2b6','b29d7e','999471'),
 'BADLANDS_RIVER':('baa38b','4a9095','dfc6ad','a4b67b','8eaa78'),
 'BAMBOO_JUNGLE':('91b1a1','328c92','b8d9cb','65b18a','4e9b71'),
 'BEACH':('b5cbd0','478fb0','d1e4e6','a1bc91','84af89'),
 'BIRCH_FOREST':('b7c8bc','6096a5','d7e5d7','93bd82','83ae75'),
 'BLACK_SAND_BEACH':('8a9eae','396b90','b0cad7','849d89','6c8984'),
 'BOREAL_SHRUBLAND':('b2c4cd','57859e','d3e2e8','859e8a','719789'),
 'BROADLEAF_FOREST':('9cb6ac','4b8f91','bbd3d0','789f6c','68936a'),
 'CHAPARRAL':('b8b395','6c9295','ddcfaf','a9ad74','8f9b6b'),
 'CLOUD_FOREST':('b1c9c7','4d9ba4','d2e7e5','7eb78d','60a787'),
 'COLD_RIVER':('a7bbcd','437f9a','c7dce5','7a9e88','6a9084'),
 'COLD_STEPPE':('bbc3cb','648597','d5dce1','a3ad98','899b8c'),
 'DARK_FOREST':('718d84','3d747f','adc4bd','59835d','456f58'),
 'DENSELY_WOODED_HIGHLANDS':('8aaba3','4b8a8d','b8d2ca','6b9d72','527f61'),
 'DESERT':('dac7a0','699ca7','f1dcb6','b7b177','a6a47b'),
 'DESERT_PILLARS':('cfb5a0','7095a0','edd6c2','b6a879','a6a17a'),
 'DESERT_RIVER':('c4bd9b','52959e','e6dcb9','a7b67b','8cab74'),
 'DESERT_SPIKES':('d4bb9b','648f9c','efd6ae','b4aa72','a49f69'),
 'DESERT_SPIKES_GOLD':('d9c198','719aa2','f2d6a5','b8b276','b3a16b'),
 'DESERT_TERRACES':('d0bfab','6a94a2','ecd8c4','b4ad83','a09e71'),
 'DIKSAM_PLATEAU':('b9b9a2','68999d','d9d5bd','a6af86','89a07b'),
 'DRYBRUSH':('c5b898','6e999c','e2cfad','b1aa77','969b6b'),
 'CRYSTAL_HIGHLANDS':('8da4c8','4b88ad','bacfe7','85aab1','719ca6'),
 'CRYSTAL_HIGHLANDS_MEDITERRANEAN':('b3a4c0','5b88af','d7c8da','a8b18e','8aa29a'),
 'ANCIENT_HIGHLANDS':('92b2ad','438e9b','bcd5d3','79a786','679479'),
 'ANCIENT_HIGHLANDS_MEDITERRANEAN':('bdb6a0','589a9e','dfd1bb','97a77b','899d7f'),
 'SKYFALL_MEADOW':('b6d1de','76b4c8','d6edf0','b1cda5','8fbcae'),
 'SAPPHIRE_TIDAL_REACH':('8bb6c5','218eb2','bce0e7','92b6a5','6aa49d'),
 'TIDAL_GROTTO_CLIFFS':('8babb3','367d92','c3d6d7','86aa99','6c9893'),
 'GOLDEN_ASPEN_SANCTUM':('b8a882','668d94','ddcba2','9bab68','d1aa55'),
 'FANTASY_WHISPERING_PLAINS':('adbea7','6aa4a6','d1dfd0','a2bf85','90b686'),
 'FANTASY_WHISPERING_VALLEYS':('8caeaa','4c93aa','b9d9d8','85b38d','6aa68c'),
 'AZURE_MIST_FEN':('86b0b2','357b90','a9d2d2','77a89a','5a988b'),
 'MOONLIT_CYPRESS_MARSH':('758e9d','456c89','a5b8c8','719a88','597f7e'),
 'ENCHANTED_GROVE':('789c89','467e93','b3d2c8','83b58c','659a80'),
 'ENCHANTED_GROVE_SUBTROPICAL':('8fb7a8','4d99a3','c7ded0','9ac5a0','80b59d'),
 'THUNDERROOT_WOODLAND':('667f7f','3c697a','9abcc3','719680','4d7b6e'),
}
COLOR_KEYS=('minecraft:visual/fog_color','terra:biome/water_color','minecraft:visual/sky_color','terra:biome/grass_color','terra:biome/foliage_color')

def sha(data): return hashlib.sha256(data).hexdigest()
def tree(root):
 h=hashlib.sha256();n=0
 for p in sorted(root.rglob('*'),key=lambda p:p.relative_to(root).as_posix()):
  if p.is_symlink(): raise ValueError(f'unsafe symlink: {p}')
  if p.is_dir(): continue
  if not p.is_file(): raise ValueError(f'nonregular path: {p}')
  h.update(p.relative_to(root).as_posix().encode()+b'\0');h.update(bytes.fromhex(sha(p.read_bytes())));n+=1
 return h.hexdigest(),n

def by_type(root,folder,type):
 out={}
 for f in sorted((root/folder).rglob('*.yml')):
  d=yaml.safe_load(f.read_text())
  if isinstance(d,dict) and d.get('type')==type and d.get('id'):
   if d['id'] in out: raise ValueError(f'duplicate {type} {d["id"]}')
   out[d['id']]=(f.relative_to(root).as_posix(),d)
 return out

def materials(weights): return [{'minecraft:'+k:v} for k,v in weights.items()]
def noise(salt,frequency=.075):
 # Existing CELLULAR -> CellValue is documented in stock palettes and gives
 # continuous coherent strata plus gentle edge warp; no per-voxel random confetti.
 return {'dimensions':2,'type':'DOMAIN_WARP','amplitude':4,'warp':{'type':'OPEN_SIMPLEX_2','frequency':0.1,'salt':salt},'sampler':{'type':'CELLULAR','return':'CellValue','frequency':frequency,'salt':salt+1}}
def replace_ref(text,old,new):
 pat=r'(?m)^([ \t]*-[ \t]*)'+re.escape(old)+r'(?=:[ \t])'
 text,count=re.subn(pat,lambda m:m.group(1)+new,text)
 if count<1: raise ValueError(f'{old} palette not referenced')
 return text,count

def color_change(text,key,value):
 pat=r'(?m)^([ \t]*'+re.escape(key)+r':\s*)(?:[\'\"]?#[0-9a-fA-F]{6}[\'\"]?)[ \t]*$'
 text,count=re.subn(pat,lambda m:m.group(1)+"'#"+value+"'",text)
 if count!=1: raise ValueError(f'expected exactly one color key {key}, got {count}')
 return text

def dump(d): return yaml.safe_dump(d,sort_keys=False,allow_unicode=True,width=120).encode()

def build(src,out):
 if tree(src)!=(ROOT_HASH,1557): raise ValueError('exact 1557-file source tree required')
 if out.exists():raise ValueError('new overlay directory required')
 out.mkdir();ov=out/'overlay';ov.mkdir()
 biome=by_type(src,'biomes','BIOME');pal=by_type(src,'palettes','PALETTE')
 updates={};records=[]
 for index,(bid,old,new,top,under) in enumerate(RECIPES):
  rel,d=biome[bid];text=updates.get(rel,(src/rel).read_bytes()).decode();text,count=replace_ref(text,old,new);updates[rel]=text.encode()
  if old.startswith('BLOCK:'):
   p={'id':new,'type':'PALETTE','layers':[{'materials':materials({'stone':1}),'layers':2},{'materials':materials({'stone':1}),'layers':1},{'materials':materials({'stone':1}),'layers':1}]}
  else:p=copy.deepcopy(pal[old][1]);p['id']=new
  p['layers'][0]['materials']=materials(top)
  sampler=noise(264600+index*7)
  # Override only top/subsurface material choices, preserve deep 3D geological
  # samplers from parent palette, especially ocean/bedrock transitions.
  p['layers'][0]['sampler']=sampler
  if under is not None:
   p['layers'][1]['materials']=materials(under)
   p['layers'][1]['sampler']=noise(264602+index*7,frequency=.045)
  path='palettes/r16_art/'+new.lower()+'.yml'
  if (src/path).exists() or path in updates:raise ValueError('unexpected palette collision '+path)
  updates[path]=dump(p)
  records.append({'biome':bid,'original_palette':old,'art_palette':new,'replacement_refs':count,'top_material_weights':top,'subsurface_material_weights':under,'sampler':'warped 2D CELLULAR CellValue','path':path})
 for bid,colors in COLOR.items():
  rel,d=biome[bid];text=updates.get(rel,(src/rel).read_bytes()).decode()
  for key,val in zip(COLOR_KEYS,colors):text=color_change(text,key,val)
  text=color_change(text,'minecraft:visual/water_fog_color',colors[1]);updates[rel]=text.encode()
 for rel,data in sorted(updates.items()):
  dest=ov/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 manifest={'format':'r16-art-biomes-v1','source_tree_sha256':ROOT_HASH,'source_files':1557,'palettes':records,'atmosphere':{k:dict(zip(COLOR_KEYS,v)) for k,v in COLOR.items()},'files':{rel:{'before':sha((src/rel).read_bytes()) if (src/rel).exists() else None,'after':sha(data)} for rel,data in sorted(updates.items())},'scope':'static staged art candidate; not native terrain, placement, client or Nexuz acceptance'}
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
 print('variants',len(records),'biome geology profiles',len({r['biome'] for r in records}),'atmospheres',len(COLOR),'changed/new files',len(updates))

def apply(src,overlay,dest):
 if dest.exists():raise ValueError('destination already exists; choose a fresh path')
 manifest=json.loads((overlay/'manifest.json').read_text());changes=manifest['files']
 if manifest['format']!='r16-art-biomes-v1':raise ValueError('unknown manifest format')
 # Validate complete overlay before writing. Accept a composed structure candidate
 # only when every touched input path is exact. Never overwrite another revision.
 for rel,rec in changes.items():
  p=Path(rel)
  if p.is_absolute() or '..' in p.parts:raise ValueError('unsafe path')
  inp=src/p;new=overlay/'overlay'/p
  for x in [inp,new,*list(inp.parents),*list(new.parents)]:
   if x.is_symlink():raise ValueError('unsafe path symlink '+str(x))
  if (sha(inp.read_bytes()) if inp.exists() else None)!=rec['before'] or sha(new.read_bytes())!=rec['after']:raise ValueError('overlay input/output hash mismatch '+rel)
 shutil.copytree(src,dest)
 for rel in changes:
  p=dest/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((overlay/'overlay'/rel).read_bytes())
 print('output tree',*tree(dest))

def main():
 ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='operation',required=True)
 b=sub.add_parser('build');b.add_argument('source',type=Path);b.add_argument('output',type=Path)
 a=sub.add_parser('apply');a.add_argument('source',type=Path);a.add_argument('overlay',type=Path);a.add_argument('destination',type=Path)
 args=ap.parse_args()
 if args.operation=='build':build(args.source,args.output)
 else:apply(args.source,args.overlay,args.destination)
if __name__=='__main__':main()
