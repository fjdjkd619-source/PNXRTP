#!/usr/bin/env python3
"""Reapply the four previously proven, lost provider resources to the exact
Study08 tree only. All other source paths must remain byte-identical.
This is a new-world diagnostic composition, not the current CI pack."""
import argparse, json, runpy, shutil
from pathlib import Path
import yaml

BASE='d4607f34ccc5cfb75152c027779505e995041294d6f68ea29911fd175acdd9d0'
VALIDATION=Path(__file__).resolve().parents[3]/'PNX-Terra-stages1-36-unified-candidate/validation'
flat=runpy.run_path(str(VALIDATION/'compose-private-flat-climate-candidate.py'))
headland=runpy.run_path(str(VALIDATION/'compose-private-upper-boreal-coast.py'))
ELEV='biome-distribution/stages/climate/elevation.yml'
ISLAND='biome-distribution/stages/add_islands.yml'
SHORE='biome-distribution/stages/add_large_spot_coast.yml'
RIVER='biome-distribution/stages/add_rivers.yml'
PIN={**flat['FILES'], ISLAND:'e683b663e8fbd21979745bacf5b09f04301973c06f1dc922ae4f1add452e7f0a',
 SHORE:'f4df67967df3fb49b5efd353999223ec8026fffee9d184801540405cedaa0084',
 RIVER:'a57809c4c84a23c0fa5594353881a20af0a9e3e03e70b923e37b3cbf5652db9d',
 'biome-distribution/stages/add_large_spots.yml':'2fe2991e19130244e3c0eab83ca19347da1da43329c4ef1000402a70b38382b1'}
def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f'not one occurrence: {a}')
    return s.replace(a,b)
def compose(src,out):
    src=src.resolve(strict=True); out=out.resolve(); h=flat['hashes'](src)
    if len(h)!=1591 or flat['tree'](h)!=BASE or any(h.get(k,b'').hex()!=v for k,v in PIN.items()):raise ValueError('unknown source or provider resources changed')
    if out.exists() or src.is_relative_to(out) or out.is_relative_to(src):raise ValueError('new independent destination required')
    d={}
    # Flat alias index zero was impossible with the configured 0.95 plateau.
    st=(src/ELEV).read_text()
    for a,b in [('highlandsThreshold, lowlandsThreshold)','highlandsThreshold, lowlandsThreshold, maxFlattening)'),('      lowlandsThreshold: $customization.yml:elevation-lowlands-threshold','      lowlandsThreshold: $customization.yml:elevation-lowlands-threshold\n        maxFlattening: $customization.yml:flatness-factor'),('            - lowlands\n','            - lowlands\n            - maximum\n'),('if(flatness < 1, -0.25, -0.75)','if(maximum > 0, if(flatness < maximum, -0.25, -0.75), -0.25)')]: st=one(st,a,b)
    selector=yaml.safe_load(st)['stages'][1]['sampler']
    if selector['variables'].get('maxFlattening')!='$customization.yml:flatness-factor' or 'maxFlattening' in selector or selector['functions']['segment']['arguments'][-1]!='maximum':raise ValueError('invalid native variable scope')
    # Preserve five-to-one rock/tidal weights, only upper intermediate shore.
    d[ELEV]=st+headland['ADDITION']; assert yaml.safe_load(d[ELEV])['stages'][:-1]==yaml.safe_load(st)['stages']
    # Preserve initial island admission, transform selection only inside admitted region.
    st=(src/ISLAND).read_text(); p=yaml.safe_load(st); p['stages'][0]['sampler']['expression']='min(1, max(-1, largeSpotSizePercent(x, z)*4-1))'
    st=one(st,'largeSpotSizePercent(x, z)*2-1',p['stages'][0]['sampler']['expression']); assert yaml.safe_load(st)==p; d[ISLAND]=st
    # Repair typo and restore climate-specific forest coasts against real ocean aliases.
    st=(src/SHORE).read_text(); p=yaml.safe_load(st); rows=p['stages']; assert len(rows)==16
    assert rows[8]['replace']=='temperate-shallow--ocean'
    rows[8]['replace']='temperate-shallow-ocean'; st=one(st,'temperate-shallow--ocean','temperate-shallow-ocean')
    oceans=[c+t for c in ('polar','boreal','temperate','hot') for t in ('-deep-ocean','-ocean','-shallow-ocean','-shallow-ocean-midlands')]
    for i,c in enumerate(('polar','boreal','temperate','tropical')):
        source=c+'-vast-forest'; target=source+'-coast'; row=rows[12+i]
        assert row=={'type':'BORDER','sampler':{'type':'CONSTANT'},'from':source,'replace':'ocean','to':target}
        original='  - type: BORDER\n    sampler:\n      type: CONSTANT\n    from: '+source+'\n    replace: ocean\n    to: '+target
        replacement='  - type: BORDER_LIST\n    sampler:\n      type: CONSTANT\n    from: '+source+'\n    default-replace: ALL\n    default-to: SELF\n    replace:\n'+'\n'.join('      '+k+': '+target for k in oceans)
        st=one(st,original,replacement)
        rows[12+i]={'type':'BORDER_LIST','sampler':{'type':'CONSTANT'},'from':source,'default-replace':'ALL','default-to':'SELF','replace':dict.fromkeys(oceans,target)}
    assert yaml.safe_load(st)==p; d[SHORE]=st
    # Protect the already selected BADLANDS_RIVER from a later generic red pass.
    st=(src/RIVER).read_text();p=yaml.safe_load(st); i=next(i for i,row in enumerate(p['stages']) if row.get('from')=='USE_RED_DESERT_RIVER'); row=p['stages'][i]
    assert row['type']=='REPLACE' and row['to']==[{'SELF':1},{'RED_GALLERY_FOREST':1},{'RED_DESERT_RIVER':2}]
    original='  - type: REPLACE\n    from: USE_RED_DESERT_RIVER\n    to:\n      - SELF: 1\n      - RED_GALLERY_FOREST: 1\n      - RED_DESERT_RIVER: 2\n    sampler: *riverSampler'
    edited=original.replace('type: REPLACE\n    from:', 'type: REPLACE_LIST\n    default-from:').replace('    to:','    default-to:').replace('    sampler:','    to:\n      BADLANDS_RIVER: SELF\n    sampler:')
    st=one(st,original,edited); p['stages'][i]={'type':'REPLACE_LIST','default-from':row['from'],'default-to':row['to'],'to':{'BADLANDS_RIVER':'SELF'},'sampler':row['sampler']}
    assert yaml.safe_load(st)==p;d[RIVER]=st
    shutil.copytree(src,out)
    for k,v in d.items(): (out/k).write_text(v)
    new=flat['hashes'](out)
    if new.keys()!=h.keys() or {k for k in h if h[k]!=new[k]}!=set(d) or flat['hashes'](src)!=h:raise ValueError('unexpected byte deltas')
    return {'baseline':BASE,'candidate':flat['tree'](new),'changed':{k:new[k].hex() for k in d},'unchangedFiles':1587,'scope':'isolated native fresh-world provider recovery; no previous validation of these exact outputs; not CI adoption'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args();print(json.dumps(compose(a.source,a.output),indent=2))
