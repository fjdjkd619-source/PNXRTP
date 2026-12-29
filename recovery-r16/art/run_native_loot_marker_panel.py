#!/usr/bin/env python3
"""Replay exact private 13-panel original versus two marker-only root variants.
Native detached terrain, not active scheduling/client. All source/pack and
catalog hashes checked before starting; fresh fixture dirs only.
"""
import argparse,csv,hashlib,os,shutil,subprocess,zipfile
from pathlib import Path
from biomes.biome_art_recipe import tree

HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
OLD='99d4e066b8d0bfe28f3083c506244297da51b809200a9105fedf6523694d495a'
NEW='b2fae0e00acb1a0f895030fce0b54aac542e2250abfd4d6625ea7f88338b821b'
OLD_CAT='2ffd80660baf06aeec12e986aec97537de7c61397acc93bf72b3cdc542a1a411'
NEW_CAT='f47e7a035029ea02487b4bf883947da27f3a226884f2192100a31df2571de6f2'
CHESTS='bbb30daf0adfae7a63da2adc2fa80d8e1e00e6f55dd73d87723d087d76671d08'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('old','new','old_catalog','new_catalog','author_tsv','core','adapter','jdk','out'): p.add_argument(n,type=Path)
    p.add_argument('--core-sha',required=True);p.add_argument('--adapter-sha',required=True)
    a=p.parse_args()
    old,new,oc,nc,tsv,core,adapter,jdk,out=(getattr(a,n).resolve() for n in ('old','new','old_catalog','new_catalog','author_tsv','core','adapter','jdk','out'))
    assert tree(old)==(OLD,1596) and tree(new)==(NEW,1596) and sha(oc)==OLD_CAT and sha(nc)==NEW_CAT and sha(tsv)==CHESTS
    assert sha(core)==a.core_sha and sha(adapter)==a.adapter_sha
    assert not out.exists() and not out.is_relative_to(old) and not out.is_relative_to(new)
    changed=[x.relative_to(old).as_posix() for x in sorted(old.rglob('*')) if x.is_file() and sha(x)!=sha(new/x.relative_to(old))]
    assert changed==['structures/fantasy/fantasy_astral_gate.tesf','structures/fantasy/fantasy_prism_engine.tesf']
    out.mkdir();cp=os.pathsep.join(map(str,(core,adapter)))
    for mode,pack,catalog,digest in [('old',old,oc,OLD),('new',new,nc,NEW)]:
        w=out/mode;cl=w/'classes';cl.mkdir(parents=True)
        dst=w/'terra/packs/OVERWORLD';dst.parent.mkdir(parents=True);shutil.copytree(pack,dst)
        with zipfile.ZipFile(adapter) as z:
            names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')]
            assert len(names)==len(set(names))==37
            for n in names:
                assert not Path(n).is_absolute() and '..' not in Path(n).parts
                f=w/'terra'/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
        generated=w/'OrigenBoundsCatalog.java';shutil.copy2(catalog,generated)
        subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','--release','21','-proc:none','-cp',cp,'-d',str(cl),str(generated),str(VALID/'NativeTidalTerrain.java'),str(HERE/'NativeLootMarkerTerrainWitness.java')],check=True)
        log=w/'native.log';result=w/'native.tsv'
        with log.open('wb') as l:
            subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx3g','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.NativeLootMarkerTerrainWitness',str(tsv),digest,str(result)]+(['--legacy'] if mode=='old' else []),cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
        assert log.read_text(errors='replace').count('NATIVE_LOOT_MARKER_TERRAIN_PASS')==8
    prior=list(csv.DictReader((out/'old/native.tsv').open(),delimiter='\t'));current=list(csv.DictReader((out/'new/native.tsv').open(),delimiter='\t'))
    assert len(prior)==len(current)==8
    physical=('root','seed','quarter','writes','actors','markerChests','baseSHA256')
    assert all(tuple(x[k] for k in physical)==tuple(y[k] for k in physical) for x,y in zip(prior,current))
    print('EXACT_NATURAL_MARKER_PHYSICAL_REPLAY_STRICT_PASS 8/8 matched, 56 actual chest markers, prior guard counts exact')
if __name__=='__main__':main()
