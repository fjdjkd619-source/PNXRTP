#!/usr/bin/env python3
"""Stage725 must not run on the static hypothesis alone. Require native Stage711c origin captures."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(sys.argv[1]);out=Path(sys.argv[2]);seed=int(sys.argv[3]);assert seed in (999,20261228)
for path,sha in [('stage711-output/PNX-Terra-Stage711b-CLOUD-TEST-ONLY.jar','2c4e62fb0a5560b2c52032ec3fc07c6ebb9b7714fdeac11396445f821fe09ce0'),('stage711-output/Terra-config-noise-function-Stage711-TEST.jar','e005aa8292ea7d1fa924494a0e236b842e5607cb0a59ba32fa0fd0676a3d6181')]:
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha
pinsBySeed={999:('1f2232151d998295d9d074720ae16433047a97c1f4e5b1ecabd295b46593cdf4','9583ae1938eeb54420365e403c35cca36ee6a2321f26dc51f1c7c0b3ad0a7308'),
20261228:('88208706414fe88e49cce1236f6a982c3b54ebc7d9155bdd7bd67d276ec56bde','d24994020d9905279585f335ce15d76462d21b2b948eb8fc74085accaa2c9f5d')}
for path,want in zip(('pair-evidence/stage711c-native-origins.json','pair-evidence/stage711-paired-proof.json'),pinsBySeed[seed]):
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==want
origin=json.loads((ROOT/'pair-evidence/stage711c-native-origins.json').read_text())
assert not origin['issues'] and not origin['productionAcceptance']
paired=json.loads((ROOT/'pair-evidence/stage711-paired-proof.json').read_text())
assert paired['arms']['on']['driver']['seed']==paired['arms']['off']['driver']['seed']==seed
assert paired['issues']==['off/fresh: actual native verified expression evaluator unavailable','on/fresh: actual native verified expression evaluator unavailable','on/fresh: actual native nested scratch reuse absent']
assert all(r['common']==12 and not r['mismatches'] for r in paired['fixedEquivalence'].values())
pins={'com/dfsek/paralithic/util/DynamicClassLoader':'9f12360ca7302a7aefcce36cde7b74df74b46292c3d3ba96f0351b7017923adb',
'com/dfsek/paralithic/eval/ExpressionBuilder':'f125ba4d741b1918bde103a70ba31507d3e819768a26f441a306e4235508af9c',
'com/dfsek/paralithic/eval/parser/Parser':'e640594421e897f2fc6bfc911fc24e19494e9c397bfd1eb66872922844e80361',
'com/dfsek/paralithic/Expression':'f88840c194717fd9fd51aa92cd8f8a9f9217b2d7be53090cf4179056989cad05'}
noise='com/dfsek/terra/addons/noise/samplers/noise/ExpressionFunction'
helper='com/dfsek/paralithic/util/ExpressionScratch711'
noiseSha='87d58bd6fc8d0b256723cc9acaa4a232d82cb16048bd657aab08b0bc7526cc77'
helperSha='8216872a309ee4ad0025cba22697284f2d5b555e380af97c6ea897cba6ad1835'
addon='Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar'
rows={}
for arm in ('off','on'):
    phase='fresh';caps=origin['observations'][arm][phase]['captures']
    def exact(name,sha,src):
        good=[r for r in caps if r['name']==name and r['sha256']==sha and r['source'].endswith('/'+src)]
        assert len(good)==1,(arm,name,good)
        r=good[0];assert r['captured']=='true'
        p=(ROOT/'pair-evidence'/r['file']).with_suffix('.class')
        assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==sha
        return r
    p={n:exact(n,h,'PNX-Terra-1.0.0.jar') for n,h in pins.items()}
    parent=p['com/dfsek/paralithic/util/DynamicClassLoader']['loader']
    assert all(r['loader']==parent for r in p.values())
    n=exact(noise,noiseSha,addon);h=exact(helper,helperSha,addon)
    assert n['loader']==h['loader'] and n['loader']!=parent and n['parent']==h['parent']==parent
    gen=[r for r in caps if r['name'].startswith('com/dfsek/paralithic/ExpressionIMPL_') and r['parent']==parent and
        r['loader'].startswith('com.dfsek.paralithic.util.DynamicClassLoader@') and
        any('com.dfsek.paralithic.util.DynamicClassLoader.defineClass' in s for s in r['stack']) and
        any('com.dfsek.paralithic.eval.ExpressionBuilder.get' in s for s in r['stack']) and
        any('com.dfsek.terra.addons.noise.samplers.noise.ExpressionFunction.<init>' in s for s in r['stack'])]
    assert gen,'actual native noise-generated class path not observed'
    for g in gen:
        pth=(ROOT/'pair-evidence'/g['file']).with_suffix('.class')
        assert g['captured']=='true' and hashlib.sha256(pth.read_bytes()).hexdigest()==g['sha256']
    rows[arm]={'parentLoader':parent,'childLoader':n['loader'],'parentDynamicClassLoaderSha':pins['com/dfsek/paralithic/util/DynamicClassLoader'],
               'noiseGeneratedWitnesses':len(gen),'firstGenerated':gen[0]}
report={'scope':'actual Stage711c observed parent-shadow cause, exact class bytes; no release claim','seed':seed,'run':53209371099,'origins':rows}
out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print('P121_STAGE725_NATIVE_PARENT_ORIGIN',json.dumps(report,sort_keys=True))
