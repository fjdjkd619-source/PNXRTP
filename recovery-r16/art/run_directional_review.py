#!/usr/bin/env python3
"""Actual TerraScript red/green, exact source trees and candidate interval guard."""
import csv,hashlib,json,os,shutil,subprocess,sys,zipfile
from pathlib import Path
from compose_directional_literal_review import compose
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
VALID=REPO/'PNX-Terra-stages1-36-unified-candidate/validation'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def main():
    source,core,adapter,jdk,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
    assert sha(core)=='3d0f64b689c315845e44fb9ca307f2e8dc527a476acf56a1f9964466c8ab39a4'
    assert sha(adapter)=='966ee83b70513143b66735488d75c75297e304ec2126455e52f603a88b4b9c7a'
    out.mkdir();cl=out/'classes';cl.mkdir();catalog=out/'catalog';catalog.mkdir()
    base=out/'base/terra/packs/OVERWORLD';base.parent.mkdir(parents=True)
    fixed=out/'fixed/terra/packs/OVERWORLD';fixed.parent.mkdir(parents=True)
    shutil.copytree(source,base);compose(source,fixed,out/'manifest.json')
    for root in (base,fixed):
        with zipfile.ZipFile(adapter) as z:
            names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')]
            assert len(names)==len(set(names))==37
            for n in names:
                assert not Path(n).is_absolute() and '..' not in Path(n).parts
                dst=root.parents[1]/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(z.read(n))
    head=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()
    identity=json.loads((out/'manifest.json').read_text())['candidate_tree_sha256']
    subprocess.run([sys.executable,str(VALID/'audit-terra-pack.py'),'--root',str(fixed),'--expected-tree-sha256',identity,
                    '--pnx-root',str(REPO),'--pnx-expected-head',head,'--output',str(out/'inventory.json')],check=True)
    with (out/'bounds-summary.json').open('wb') as log:
        subprocess.run([sys.executable,str(VALID.parent/'tools/generate_bounds_profiles.py'),'--inventory',str(out/'inventory.json'),
                        '--source-root',str(fixed),'--minimum-roots','391','--private-scoped-block-proofs',
                        '--output',str(out/'OrigenBoundsCatalog.java')],stdout=log,check=True)
    summary=json.loads((out/'bounds-summary.json').read_text())
    assert summary['profiles_generated']==summary['feature_roots']==391 and summary['unverified_deny_all_profiles']==0
    cp=os.pathsep.join(map(str,(core,adapter)))
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-cp',cp,'-d',str(catalog),
                    str(out/'OrigenBoundsCatalog.java')],check=True)
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-cp',cp,'-d',str(cl),
                    str(VALID/'ExactGeometryProbe.java'),str(VALID/'NativeDirectionalStructureProbe.java')],check=True)
    for name,root,guard in [('red',base,False),('green',fixed,True)]:
        classpath=os.pathsep.join(([str(catalog)] if guard else [])+[str(cl),cp])
        with (out/(name+'.log')).open('wb') as log:
            subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx1g','-cp',classpath,
                'org.powernukkitx.terra.NativeDirectionalStructureProbe',str(out/(name+'.tsv'))]+(['--guard'] if guard else []),
                cwd=root.parents[2],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=120)
    red,green=[list(csv.DictReader((out/(x+'.tsv')).open(),delimiter='\t')) for x in ('red','green')]
    assert len(red)==len(green)==72
    for a,b in zip(red,green):
        assert all(a[k]==b[k] for k in ('id','seed','rotation','base_cells','final_cells','directional_cells','base_full_digest','attempts','reads'))
        assert b['guard']=='COMPLETED'
    assert sum(int(x['directional_cells']) for x in green)==1664
    assert sum(int(x['mismatch']) for x in red)==874 and sum(int(x['mismatch']) for x in green)==0
    print('DIRECTIONAL_REVIEW_PASS 72/72 guarded, 874 red -> 0 green, 1664 exact state observations; no novel geometry or art acceptance')
if __name__=='__main__':main()
