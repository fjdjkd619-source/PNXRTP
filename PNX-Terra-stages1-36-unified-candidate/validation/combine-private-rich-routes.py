#!/usr/bin/env python3
"""Transfer two validated native provider route repairs onto a known separate rich input; do not graft any other resource."""
import argparse,hashlib,importlib.util,json,shutil
from pathlib import Path
H=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('tree',H/'compose-private-flat-climate-candidate.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
SRC='6a95527657ed73620ef144807eebc0f919931dd8dd624a733ddcaeb9c332f73f'
PATCHED='ce2143d0925acd653c5c6a4b5d9dea5bf4c0de965b9a9751681342551adaa0ce'
pairs={'biome-distribution/stages/climate/elevation.yml':('0989b1e16603772753d2edd850ce97baaa4a5650ffa8fd8c2ca61e3e9795f2c1','9628392acef5b7bc256119fd91730a9b805ec4cbcee052056ba11bb1f737f21a'), 'biome-distribution/stages/add_islands.yml':('e683b663e8fbd21979745bacf5b09f04301973c06f1dc922ae4f1add452e7f0a','99d693865f9662f7e47b0e4b360c83c9c9be3f680d6e792f2d60000a49961e9f')}
def combine(src,validated,out):
 src=src.resolve(strict=True);validated=validated.resolve(strict=True);out=out.resolve()
 if out.exists() or any(out.is_relative_to(x) or x.is_relative_to(out) for x in (src,validated)):raise ValueError('fresh independent destination required')
 old=m.hashes(src);control=m.hashes(validated)
 if m.tree(old)!=SRC or m.tree(control)!=PATCHED or old.keys()!=control.keys() or len(old)!=1545:raise ValueError('unexpected input')
 for key,(a,b) in pairs.items():
  if old[key].hex()!=a or control[key].hex()!=b:raise ValueError('unexpected route identity')
 provider_config=[k for k in old if k.startswith(('biome-distribution/','biomes/','math/')) or k in ('pack.yml','meta.yml','customization.yml')]
 if sorted(k for k in provider_config if old[k]!=control[k])!=sorted(pairs):raise ValueError('other provider changes must be reviewed')
 shutil.copytree(src,out)
 for key in pairs:shutil.copyfile(validated/key,out/key)
 result=m.hashes(out)
 if result.keys()!=old.keys() or sorted(k for k in old if old[k]!=result[k])!=sorted(pairs):raise ValueError('unexpected output')
 return {'base':SRC,'validatedRouteSource':PATCHED,'result':m.tree(result),'unchanged':1543,'unchangedBiomeDefinitionFiles':sum(k.startswith('biomes/') and old[k]==result[k] for k in old),'providerDependenciesIdenticalAfterEdits':len(provider_config),'routeHashes':{k:result[k].hex() for k in pairs},'previousPhysicalReachNotTransferred':True}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('validated_route_source',type=Path);p.add_argument('new_output',type=Path);a=p.parse_args();print(json.dumps(combine(a.source,a.validated_route_source,a.new_output),indent=2))
