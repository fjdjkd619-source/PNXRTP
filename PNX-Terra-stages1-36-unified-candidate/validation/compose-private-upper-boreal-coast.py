#!/usr/bin/env python3
"""Optional NEW-world content design: reuse the existing 5:1 rocky/tidal split on the upper half
of the intermediate boreal coast band. A bounded old search did not prove mathematical impossibility."""
from pathlib import Path
import argparse,runpy,shutil,json,yaml
m=runpy.run_path(str(Path(__file__).with_name('compose-private-flat-climate-candidate.py')))
KEY='biome-distribution/stages/climate/elevation.yml';KNOWN='13300b3109d1e15ed8ba33c117bce113d0034705284800c1048175303e24cb0b'
ADDITION="""

  # Use the authored rocky/tidal variant selector on elevated boreal headlands.
  # Flat coasts, the lower half of intermediate coasts and all other climates keep their selectors.
  - type: REPLACE
    from: boreal-coast
    to:
      - SELF: 1
      - boreal-coast-highlands: 1
    sampler:
      type: EXPRESSION
      expression: if(elevation(x, z) > (lowlands + highlands) / 2, 1, -1)
      variables:
        lowlands: $customization.yml:elevation-lowlands-threshold
        highlands: $customization.yml:elevation-highlands-threshold
"""
def compose(src,out):
 src=src.resolve(strict=True);out=out.resolve();old=m['hashes'](src)
 if m['tree'](old)!=KNOWN or len(old)!=1545:raise ValueError('unknown source tree')
 if out.exists() or out.is_relative_to(src) or src.is_relative_to(out):raise ValueError('need distinct new output')
 config=yaml.safe_load((src/'customization.yml').read_bytes());low=config['elevation-lowlands-threshold'];high=config['elevation-highlands-threshold']
 stage=yaml.safe_load((src/'biome-distribution/stages/set_biomes_in_climates.yml').read_bytes())['stages'][0]['to']
 if (low,high)!=(.15,.4) or stage['boreal-coast']!=[{'ROCKY_SEA_CAVES':1}] or stage['boreal-coast-highlands']!=[{'ROCKY_SEA_CAVES':5},{'TIDAL_GROTTO_CLIFFS':1}]:raise ValueError('existing rocky/tidal split changed')
 base=(src/KEY).read_bytes();oldStages=yaml.safe_load(base)['stages'];new=base+ADDITION.encode()
 parsed=yaml.safe_load(new)['stages']
 if parsed[:-1]!=oldStages or parsed[-1]['from']!='boreal-coast' or parsed[-1]['to']!=[{'SELF':1},{'boreal-coast-highlands':1}]:raise ValueError('changed another climate selector')
 shutil.copytree(src,out);(out/KEY).write_bytes(new);candidate=m['hashes'](out)
 if candidate.keys()!=old.keys() or [k for k in old if old[k]!=candidate[k]]!=[KEY]:raise ValueError('unexpected changes')
 return {'baseline':KNOWN,'candidate':m['tree'](candidate),'changed':KEY,'unchangedFiles':1544,'nativeHighlandsThreshold':high,'nativeLowlandsThreshold':low,'newHeadlandThreshold':(high+low)/2,'selector':'only previously intermediate boreal coast; use existing five Rocky Sea Caves:one Tidal Grotto Cliffs variants on upper half; no other rarity weights, terrain noise or biome files changed','newWorldOnly':True,'boundsCertificateInherited':False}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('new_output',type=Path);a=p.parse_args();print(json.dumps(compose(a.source,a.new_output),indent=2))
