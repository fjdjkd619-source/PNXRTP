#!/usr/bin/env python3
"""Full named R16 scope audit and strict art-delta invariants. Does not confer art/runtime acceptance."""
import argparse, csv, hashlib, json, yaml
from pathlib import Path
from collections import Counter
from biome_art_recipe import tree, ROOT_HASH, by_type, sha, COLOR_KEYS

def references(biome):
 for value in (biome.get('palette') or []):
  if isinstance(value,dict):yield from value
 for row in (biome.get('slant') or []):
  if isinstance(row,dict):
   for value in row.get('palette',[]):
    if isinstance(value,dict):yield from value

def parent_ids(d):
 e=d.get('extends') or []
 return [e] if isinstance(e,str) else e

def closure(bid,biome):
 seen=set();todo=[bid]
 while todo:
  x=todo.pop()
  if x in seen:continue
  if x not in biome:raise AssertionError('missing biome parent '+x)
  seen.add(x);todo.extend(parent_ids(biome[x][1]))
 return sorted(seen)

def palette_top(pal):
 layers=pal.get('layers') or [];return layers[0].get('materials',[]) if layers else []

def main():
 p=argparse.ArgumentParser();
 for n in ('baseline','candidate','overlay','scope','core_mapping','output'):p.add_argument(n,type=Path)
 a=p.parse_args();base,new,overlay,scope,core,out=[getattr(a,n).resolve() for n in ('baseline','candidate','overlay','scope','core_mapping','output')]
 manifest=json.loads((overlay/'manifest.json').read_text());sc=json.loads(scope.read_text());assert len(set(sc['ordinary'])|set(sc['rare']))==60
 assert tree(base)==(ROOT_HASH,1557)
 oldfiles={f.relative_to(base).as_posix():sha(f.read_bytes()) for f in base.rglob('*') if f.is_file()};newfiles={f.relative_to(new).as_posix():sha(f.read_bytes()) for f in new.rglob('*') if f.is_file()}
 delta={k:{'before':oldfiles.get(k),'after':newfiles.get(k)} for k in oldfiles.keys()|newfiles.keys() if oldfiles.get(k)!=newfiles.get(k)};assert delta==manifest['files']
 # Preserve every byte outside explicit 87-file art delta, including every feature/distributor, script, selector, and terrain equation.
 assert all(k.startswith('biomes/') or k.startswith('palettes/r16_art/') for k in delta)
 for file in new.rglob('*.yml'):yaml.safe_load(file.read_text())
 b0,b1=by_type(base,'biomes','BIOME'),by_type(new,'biomes','BIOME');p0,p1=by_type(base,'palettes','PALETTE'),by_type(new,'palettes','PALETTE');f1=by_type(new,'features','FEATURE');assert b0.keys()==b1.keys();assert len(set(p1)-set(p0))==34
 registry={k.split('[')[0] for k in json.loads(core.read_text())};palette_rows=[]
 for row in manifest['palettes']:
  path,pal=p1[row['art_palette']];assert path==row['path'];
  assert all(isinstance(layer.get('layers'),int) and layer['layers']>0 for layer in pal['layers'])
  supports=[]
  # No existing material is removed from any corresponding cloned layer.
  # Thus a prior exact-block locator is not made impossible by deleting its material.
  if not row['original_palette'].startswith('BLOCK:'):
   old_layers=p0[row['original_palette']][1]['layers'];new_layers=pal['layers'];assert len(old_layers)==len(new_layers)
   for prior,current in zip(old_layers,new_layers):
    assert prior['layers']==current['layers']
    assert {k for item in prior['materials'] for k in item} <= {k for item in current['materials'] for k in item}
  else:
   assert any(row['original_palette'][6:] in item for l in pal['layers'] for item in l['materials'])
  for layer in pal['layers']:
   for item in layer['materials']:
    assert len(item)==1
    block,weight=next(iter(item.items()));assert block in registry and weight>0,(path,block,weight);supports.append(block)
  palette_rows.append({'id':row['art_palette'],'biome':row['biome'],'material_count':len(set(supports)),'native_mapping_ids_registered':True})
 colors=set(COLOR_KEYS)|{'minecraft:visual/water_fog_color'};allowed={'palette','slant','attributes'};profile_rows=[];old_signatures=set();new_signatures=set();old_atmo=set();new_atmo=set();feature_sets=set()
 for cat in ('ordinary','rare'):
  for bid in sc[cat]:
   rel,d0=b0[bid];rel1,d1=b1[bid];assert rel==rel1
   # The entire terrain/noise/feature/rarity graph is untouched, except material substitutions.
   assert {k:v for k,v in d0.items() if k not in allowed}=={k:v for k,v in d1.items() if k not in allowed}
   a0=d0.get('attributes') or {};a1=d1.get('attributes') or {}
   assert {k:v for k,v in a0.items() if k not in colors}=={k:v for k,v in a1.items() if k not in colors}
   s0=d0.get('slant') or [];s1=d1.get('slant') or [];assert [{k:v for k,v in i.items() if k!='palette'} for i in s0]==[{k:v for k,v in i.items() if k!='palette'} for i in s1]
   refs0=list(references(d0));refs1=list(references(d1))
   for ref in refs1:
    assert ref in p1 or ref.startswith('BLOCK:'),(bid,ref)
   parent_set=closure(bid,b1);assert parent_set==closure(bid,b0)
   # Explicit union of features reachable via source inheritance; NOT Terra's runtime merge.
   stage_union={}
   for name in parent_set:
    stage_map=b1[name][1].get('features') or {}
    for stage,fs in stage_map.items():
     if isinstance(fs,list):stage_union.setdefault(stage,set()).update(fs)
   for fs in stage_union.values():assert all(fid in f1 for fid in fs),(bid, sorted(set(fs)-set(f1)))
   union_structs=sorted(stage_union.get('structures',set()));feature_sets.add(tuple(union_structs))
   def sig(d):return json.dumps({k:d.get(k) for k in ('extends','palette','slant','features')},sort_keys=True,ensure_ascii=False)
   old_signatures.add(sig(d0));new_signatures.add(sig(d1));old_atmo.add(tuple(a0.get(k) for k in COLOR_KEYS));new_atmo.add(tuple(a1.get(k) for k in COLOR_KEYS))
   profile_rows.append({'biome':bid,'category':cat,'source':rel,'parents':parent_ids(d1),'source_inheritance_closure':parent_set,'palette_references_before':refs0,'palette_references_after':refs1,'materials_before':{i:palette_top(p0[i][1]) if i in p0 else i for i in refs0},'materials_after':{i:palette_top(p1[i][1]) if i in p1 else i for i in refs1},'temperature':a1.get('terra:biome/temperature'),'downfall':a1.get('terra:biome/downfall'),'atmosphere_before':{k:a0.get(k) for k in COLOR_KEYS},'atmosphere_after':{k:a1.get(k) for k in COLOR_KEYS},'local_feature_stages':d1.get('features'),'source_union_feature_counts':{k:len(v) for k,v in sorted(stage_union.items())},'source_union_structure_features':union_structs,'changed_material_palette':refs0!=refs1,'changed_atmosphere':any(a0.get(k)!=a1.get(k) for k in COLOR_KEYS),'art_status':'staged_static_unreviewed'})
 result={'scope':'all 60 named biome source profiles; no runtime inference from inheritance union','baseline':tree(base),'candidate':tree(new),'counts':{'profiles':len(profile_rows),'ordinary':sum(r['category']=='ordinary' for r in profile_rows),'rare':sum(r['category']=='rare' for r in profile_rows),'source_design_signatures_before':len(old_signatures),'source_design_signatures_after':len(new_signatures),'distinct_atmosphere_signatures_before':len(old_atmo),'distinct_atmosphere_signatures_after':len(new_atmo),'distinct_source_union_structure_feature_sets':len(feature_sets),'changed_geology_profiles':sum(r['changed_material_palette'] for r in profile_rows),'changed_atmosphere_profiles':sum(r['changed_atmosphere'] for r in profile_rows),'changed_profiles_total':sum(r['changed_atmosphere'] or r['changed_material_palette'] for r in profile_rows),'new_palettes':len(palette_rows),'all_palette_material_ids_in_core_mapping':True,'unmodified_source_files':len(oldfiles)-sum(k in oldfiles for k in delta),'file_delta':len(delta),'all_yaml_parsed':sum(1 for _ in new.rglob('*.yml'))},'invariants':{'all_existing_features_unchanged':True,'all_existing_structure_scripts_unchanged':True,'all_biome_distribution_files_unchanged':True,'all_climate_values_unchanged':True,'all_terrain_equations_unchanged':True,'all_slant_thresholds_unchanged':True,'cloned_palette_layer_thickness_and_existing_material_ids_preserved':True,'all_biome_ids_preserved':True,'all_inherited_feature_names_resolvable':True},'palettes':palette_rows,'profiles':profile_rows}
 out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['counts'])
if __name__=='__main__':main()
