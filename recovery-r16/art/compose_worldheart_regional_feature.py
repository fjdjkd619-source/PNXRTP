#!/usr/bin/env python3
"""Separate registered feature candidate for the suspended forge.
Preserve existing coastal furnace; add a distinct rare regional landmark.
Guarded source exact, localization/frequency and active pack remain open."""
from pathlib import Path
import argparse,hashlib,shutil,json,re,yaml
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
GUARD='7e361fd5f2295ca06f58e6ff4c39f1c6643af2946e6f75d35665f50bb71ef218'
OLD='fantasy_basalt_furnace';ROOT='fantasy_worldheart_suspended_forge'
FEATURE='FANTASY_WORLDHEART_SUSPENDED_FORGES'
REGIONS={'WRAITHBONE_STEPPE','GLASSWIND_BADLANDS','FROSTFIRE_CALDERA','OBSIDIAN_CROWN_RANGE'}
def compose(base,guard,oldproof,output,proof):
    assert tree(base)==(BASE,1591) and tree(guard)==(GUARD,1591)
    assert not output.exists() and not proof.exists()
    shutil.copytree(base,output);shutil.copytree(oldproof,proof)
    source=guard/'structures/fantasy'/f'{OLD}.tesf'
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='fb4076573695c39d5a1f7121868229dbaa536f47d48bbdd1f9a315c7edfb199b'
    shutil.copyfile(source,output/'structures/fantasy'/f'{ROOT}.tesf')
    feature=output/'features/fantasy/worldheart_suspended_forges.yml'
    feature.write_text(f'''id: {FEATURE}
type: FEATURE
distributor:
  type: PADDED_GRID
  width: 2432
  padding: 256
  salt: 55109
locator:
  type: AND
  locators:
    - type: SURFACE
      range: &surface_range
        min: 72
        max: 197
    - type: ADJACENT_PATTERN
      range: *surface_range
      match-all: true
      pattern:
        type: MATCH_SOLID
        offset: -1
structures:
  distribution:
    type: CONSTANT
  structures: {ROOT}
''')
    changed=[]
    for f in (output/'biomes').rglob('*.yml'):
        s=f.read_text();obj=yaml.safe_load(s)
        if not isinstance(obj,dict) or obj.get('id') not in REGIONS:continue
        regex=r'(?m)^  structures:\n( +)- '
        m=re.search(regex,s);assert m
        new=s[:m.start(1)]+m[1]+f'- {FEATURE}\n'+s[m.start(1):]
        check=yaml.safe_load(new);assert check['features']['structures'][0]==FEATURE
        check['features']['structures'].pop(0);assert check==obj
        f.write_text(new);changed.append(f.relative_to(output).as_posix())
    assert len(changed)==len(REGIONS)
    assert (base/'structures/fantasy'/f'{OLD}.tesf').read_bytes()==(output/'structures/fantasy'/f'{OLD}.tesf').read_bytes()
    (proof/f'{OLD}.tsv.gz').rename(proof/f'{ROOT}.tsv.gz')
    (proof/'profiles.tsv').write_text((proof/'profiles.tsv').read_text().replace(OLD,ROOT))
    m=json.load(open(proof/'manifest.json'))
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in m['structures'][OLD]['goals']))
    result={'scope':'separate actual registered region/locator candidate, no active integration or frequency claim','base':BASE,'guard':GUARD,'candidate':tree(output)[0],'files':tree(output)[1],'new_root':ROOT,'feature':FEATURE,'regions':sorted(REGIONS),'changed_biomes':sorted(changed),'coastal_original_preserved':True}
    (proof/'regional-manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base','guard','oldproof','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.base,a.guard,a.oldproof,a.output,a.proof)
