#!/usr/bin/env python3
"""Private fresh-candidate edit only. Preserve island/spot placement and weights; change the choice within admitted cells."""
import argparse,hashlib,importlib.util,json,shutil
from pathlib import Path
import yaml
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('pack',D/'audit-terra-pack.py');mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod)
OLD='efeb3ca48dc62d84fd2c36fd9787cc70fbb02156fabf9e17975873c6cdafd170'
ROUTE=Path('biome-distribution/stages/add_islands.yml'); dig=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
OLD_EXPR='largeSpotSizePercent(x, z)*2-1'
NEW_EXPR='min(1, max(-1, largeSpotSizePercent(x, z)*4-1))'
def compose(source,dest):
 source=source.resolve();dest=dest.resolve()
 if dest.exists() or dest==source or source in dest.parents or not source.is_dir():raise ValueError('new independent destination required')
 if mod.archive_tree_sha256(source)!=OLD or dig(source/ROUTE)!='e683b663e8fbd21979745bacf5b09f04301973c06f1dc922ae4f1add452e7f0a':raise ValueError('not the known prior pack')
 old=(source/ROUTE).read_text();p=yaml.safe_load(old);a=p['stages'][0]
 if len(p['stages'])!=1 or a['type']!='REPLACE_LIST' or a['sampler']['expression']!=OLD_EXPR or old.count(OLD_EXPR)!=1:raise ValueError('unexpected selector')
 initial=yaml.safe_load((source/'biome-distribution/stages/add_large_spots.yml').read_bytes())['stages'][1]
 if initial['sampler']['expression']!=OLD_EXPR or initial['to']['ocean-large-spot']!=[{'island':1},{'ocean':1}]:raise ValueError('unexpected prior island admission')
 q=old.replace(OLD_EXPR,NEW_EXPR);a['sampler']['expression']=NEW_EXPR
 if yaml.safe_load(q)!=p:raise ValueError('unintended config changes')
 shutil.copytree(source,dest);(dest/ROUTE).write_text(q)
 differ=[f.relative_to(source).as_posix() for f in source.rglob('*') if f.is_file() and dig(f)!=dig(dest/f.relative_to(source))]
 if differ!=[ROUTE.as_posix()]:raise ValueError(differ)
 return {'prior':OLD,'candidate':mod.archive_tree_sha256(dest),'oneChangedResource':str(ROUTE),'priorFileSHA256':dig(source/ROUTE),'newFileSHA256':dig(dest/ROUTE),'placementAndAuthoredWeightsUnchanged':True,'previousCertNotApplicable':True,'scope':'New worlds only. Changes type within already-admitted large islands; proportions by area are not equal by definition. Not a terrain/visual/client guarantee.'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('new_output',type=Path);a=p.parse_args();print(json.dumps(compose(a.source,a.new_output),indent=2))
