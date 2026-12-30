#!/usr/bin/env python3
"""Versioned experimental provider edits. Keep the four independent border operations; no universal shore or river fallback."""
import argparse,hashlib,importlib.util,json,shutil
from pathlib import Path
import yaml
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('r',D/'compose-private-flat-climate-candidate.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
SRC='c84ffd1964fc87aed9a842065dcbfafd1878b686df0572283e289dfc502cf95a'
SHORE='biome-distribution/stages/add_large_spot_coast.yml';RIVER='biome-distribution/stages/add_rivers.yml'
CLIMATES=('polar','boreal','temperate','hot')
FORESTS=('polar','boreal','temperate','tropical')
def change(base,out,shore=False,river=False,typo=False):
 base=base.resolve(strict=True);out=out.resolve();h=m.hashes(base)
 if out.exists() or out.is_relative_to(base) or base.is_relative_to(out) or not any((shore,river,typo)) or m.tree(h)!=SRC:raise ValueError('known input and fresh independent output required')
 if h[SHORE].hex()!='f4df67967df3fb49b5efd353999223ec8026fffee9d184801540405cedaa0084' or h[RIVER].hex()!='a57809c4c84a23c0fa5594353881a20af0a9e3e03e70b923e37b3cbf5652db9d':raise ValueError('wrong rules')
 expected={};content={}
 if shore or typo:
  st=(base/SHORE).read_text();p=yaml.safe_load(st);rows=p['stages'];assert len(rows)==16
  if typo:
   assert rows[8]['from']=='island' and rows[8]['replace']=='temperate-shallow--ocean' and st.count('temperate-shallow--ocean')==1
   rows[8]['replace']='temperate-shallow-ocean';st=st.replace('temperate-shallow--ocean','temperate-shallow-ocean')
  if shore:
   # Preserve all four stages, order, eight-direction neighbourhood, sampler and climate of the *adjacent forest*.
   # The second elevation stage can also produce four shallow-ocean-midlands, which map to actual ocean terrains.
   elevation=yaml.safe_load((base/'biome-distribution/stages/climate/elevation.yml').read_bytes())['stages']
   choices=yaml.safe_load((base/'biome-distribution/stages/set_biomes_in_climates.yml').read_bytes())['stages'][0]['to']
   oceans=[]
   for climate in CLIMATES:
    a=climate+'-ocean';sh=climate+'-shallow-ocean'
    primary=elevation[0]['default-to'] if climate=='polar' else elevation[0]['to'][a]
    ids=[next(iter(i)) for i in primary];assert ids==[climate+'-deep-ocean',a,sh]
    high={next(iter(i)) for i in elevation[1]['to'][sh]};assert high=={sh,sh+'-midlands'}
    oceans.extend([*ids,sh+'-midlands'])
   assert len(set(oceans))==16 and all(k in choices for k in oceans)
   for i,climate in enumerate(FORESTS):
    source=climate+'-vast-forest';target=source+'-coast';row=rows[12+i]
    assert row=={'type':'BORDER','sampler':{'type':'CONSTANT'},'from':source,'replace':'ocean','to':target}
    orig='  - type: BORDER\n    sampler:\n      type: CONSTANT\n    from: '+source+'\n    replace: ocean\n    to: '+target
    assert st.count(orig)==1
    repl='  - type: BORDER_LIST\n    sampler:\n      type: CONSTANT\n    from: '+source+'\n    default-replace: ALL\n    default-to: SELF\n    replace:\n'+'\n'.join('      '+k+': '+target for k in oceans)
    st=st.replace(orig,repl);rows[12+i]={'type':'BORDER_LIST','sampler':{'type':'CONSTANT'},'from':source,'default-replace':'ALL','default-to':'SELF','replace':dict.fromkeys(oceans,target)}
  assert yaml.safe_load(st)==p;content[SHORE]=st
 if river:
  st=(base/RIVER).read_text();p=yaml.safe_load(st);i=next(i for i,row in enumerate(p['stages']) if row.get('from')=='USE_RED_DESERT_RIVER');row=p['stages'][i]
  assert row['type']=='REPLACE' and row['to']==[{'SELF':1},{'RED_GALLERY_FOREST':1},{'RED_DESERT_RIVER':2}]
  assert len([r for r in p['stages'] if r.get('from')=='USE_RED_DESERT_RIVER'])==1 and p['stages'][0]['to']['BADLANDS']==[{'SELF':1},{'BADLANDS_RIVER':1}] and row['sampler']==p['stages'][0]['sampler']
  original='  - type: REPLACE\n    from: USE_RED_DESERT_RIVER\n    to:\n      - SELF: 1\n      - RED_GALLERY_FOREST: 1\n      - RED_DESERT_RIVER: 2\n    sampler: *riverSampler'
  edited=original.replace('type: REPLACE\n    from:', 'type: REPLACE_LIST\n    default-from:').replace('    to:','    default-to:').replace('    sampler:','    to:\n      BADLANDS_RIVER: SELF\n    sampler:')
  assert st.count(original)==1;st=st.replace(original,edited);p['stages'][i]={'type':'REPLACE_LIST','default-from':row['from'],'default-to':row['to'],'to':{'BADLANDS_RIVER':'SELF'},'sampler':row['sampler']}
  assert yaml.safe_load(st)==p;content[RIVER]=st
 shutil.copytree(base,out)
 for k,v in content.items():(out/k).write_text(v)
 after=m.hashes(out);assert after.keys()==h.keys() and set(k for k in h if h[k]!=after[k])==set(content)
 return {'input':SRC,'result':m.tree(after),'changed':{k:after[k].hex() for k in content},'forestBorderStages':4 if shore else 0,'forestOceanPlaceholderKeysPerStage':16 if shore else 0,'preservedSamplerWeights':True,'typoIndependentlySelected':typo,'badlandsOnlyProtectedFromLaterGenericPass':river,'scope':'New worlds only. Requires native final provider tests; no previous reach certificate or existing-world compatibility.'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('new_output',type=Path)
 for k in ('shore','river','typo'):p.add_argument('--'+k,action='store_true')
 a=p.parse_args();print(json.dumps(change(a.source,a.new_output,a.shore,a.river,a.typo),indent=2))
