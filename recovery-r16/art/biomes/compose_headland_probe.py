#!/usr/bin/env python3
"""Separate Study08 provider experiment, never a deployment. Reuses the
previous upper-boreal design with an explicit new baseline and exact delta."""
import argparse, json, runpy, shutil
from pathlib import Path
import yaml

BASE='d4607f34ccc5cfb75152c027779505e995041294d6f68ea29911fd175acdd9d0'
VALIDATION=Path(__file__).resolve().parents[3]/'PNX-Terra-stages1-36-unified-candidate/validation'
old_probe=runpy.run_path(str(VALIDATION/'compose-private-upper-boreal-coast.py'))
helper=old_probe['m']; KEY=old_probe['KEY']; ADDITION=old_probe['ADDITION']

def compose(source, output):
    source=source.resolve(strict=True); output=output.resolve()
    old=helper['hashes'](source)
    if len(old)!=1591 or helper['tree'](old)!=BASE: raise ValueError('unknown Study08 baseline')
    if output.exists() or output.is_relative_to(source) or source.is_relative_to(output): raise ValueError('need isolated new trees')
    config=yaml.safe_load((source/'customization.yml').read_bytes())
    low,high=config['elevation-lowlands-threshold'],config['elevation-highlands-threshold']
    selectors=yaml.safe_load((source/'biome-distribution/stages/set_biomes_in_climates.yml').read_bytes())['stages'][0]['to']
    if (low,high)!=(.15,.4) or selectors['boreal-coast']!=[{'ROCKY_SEA_CAVES':1}] or selectors['boreal-coast-highlands']!=[{'ROCKY_SEA_CAVES':5},{'TIDAL_GROTTO_CLIFFS':1}]: raise ValueError('original split changed')
    base=(source/KEY).read_bytes(); candidate=base+ADDITION.encode()
    previous=yaml.safe_load(base)['stages']; stages=yaml.safe_load(candidate)['stages']
    if stages[:-1]!=previous or stages[-1]['from']!='boreal-coast' or stages[-1]['to']!=[{'SELF':1},{'boreal-coast-highlands':1}]:raise ValueError('unexpected selector delta')
    shutil.copytree(source,output); (output/KEY).write_bytes(candidate); new=helper['hashes'](output)
    if new.keys()!=old.keys() or [k for k in old if old[k]!=new[k]]!=[KEY]:raise ValueError('unexpected file delta')
    return {'baseline':BASE,'candidate':helper['tree'](new),'changed':KEY,'unchangedFiles':1590,'threshold':(low+high)/2,'scope':'isolated new-world native provider experiment; not adopted; no inherited bounds certificate'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args();print(json.dumps(compose(a.source,a.output),indent=2))
