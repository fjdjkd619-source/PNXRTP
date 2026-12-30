#!/usr/bin/env python3
"""Build a reproducible exact full author staging catalog over clean/verified
engine bytes; check native registry, compiler, voxel geometry, loot and biomes.
No natural/site/client/host acceptance claimed. All output is new and private."""
import argparse,hashlib,json,os,subprocess,sys,zipfile
from pathlib import Path
H=Path(__file__).resolve().parent
REPO=H.parents[1]
PIN='94366754702c88cdeea4a2f6316a6785c1099251'
CAT='org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(cmd,log,cwd=None):
 with log.open('xb') as f:
  subprocess.run([str(x) for x in cmd],cwd=cwd,stdout=f,stderr=subprocess.STDOUT,check=True)
 print(log.name, 'PASS',flush=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('core','adapter','pack','proof','author','pnx','jdk','output'):p.add_argument(name,type=Path)
 p.add_argument('--expected-tree',required=True);p.add_argument('--expected-count',required=True,type=int);p.add_argument('--expected-natural',required=True,type=int);p.add_argument('--expected-tables',required=True,type=int);p.add_argument('--expected-entries',required=True,type=int)
 p.add_argument('--expected-core',required=True);p.add_argument('--expected-adapter',required=True);p.add_argument('--native-site-panel',action='store_true')
 a=p.parse_args();core,adapter,pack,proof,author,pnx,jdk,out=(getattr(a,n).resolve() for n in ('core','adapter','pack','proof','author','pnx','jdk','output'))
 assert not out.exists() and sha(core)==a.expected_core and sha(adapter)==a.expected_adapter
 m=json.loads((proof/'manifest.json').read_text());assert not (proof/'INCOMPLETE').exists()
 assert m['output_tree']==a.expected_tree and m['new_aliases']==a.expected_count and m['attached_natural_candidates']==a.expected_natural and m['chests']==a.expected_tables and m['probabilistic_entries']==a.expected_entries
 assert len(m['records'])==a.expected_count and m['base_paths_retained']==m['base_files']
 for root,r in m['records'].items():
  assert sha(pack/r['script'])==r['script_sha256'],root
 out.mkdir();catalog=out/'OrigenBoundsCatalog.java';inv=out/'inventory.json';catclasses=out/'catalog-classes';catclasses.mkdir();cl=out/'classes';cl.mkdir()
 run([sys.executable,H/'audit-terra-pack.py','--root',pack,'--expected-tree-sha256',a.expected_tree,'--pnx-root',pnx,'--pnx-expected-head',PIN,'--output',inv],out/'inventory.log')
 run([sys.executable,H.parent/'tools/generate_bounds_profiles.py','--inventory',inv,'--source-root',pack,'--minimum-roots','391','--private-scoped-block-proofs','--output',catalog],out/'catalog.log')
 compile_cp=os.pathsep.join(map(str,(core,adapter)))
 run([jdk/'bin/javac','--release','21','-proc:none','-cp',compile_cp,'-d',catclasses,catalog],out/'catalog-compile.log')
 assert {x.relative_to(catclasses).as_posix() for x in catclasses.rglob('*.class')}=={CAT}
 new=out/'PNX-Terra-1.0.0.jar'
 with zipfile.ZipFile(adapter) as z,zipfile.ZipFile(new,'x') as q:
  q.comment=z.comment
  for i in z.infolist():q.writestr(i,(catclasses/CAT).read_bytes() if i.filename==CAT else z.read(i.filename))
 with zipfile.ZipFile(adapter) as z,zipfile.ZipFile(new) as q:
  assert q.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(q.namelist()) and set(z.namelist())==set(q.namelist())
  assert {i for i in z.namelist() if z.read(i)!=q.read(i)}=={CAT}
 run([sys.executable,H/'validate-exact-r16-input.py',pack,'--routed-art','--adapter',new],out/'input-validator.log')
 run([sys.executable,H/'verify-pinned-addon-bundle.py',new,'--require-full-author-compiler'],out/'addon-compiler.log')
 registry=out/'registry'
 run([sys.executable,H/'run-initial-author-overlay-registry.py',core,new,pack,proof,jdk,registry,'--require-catalog','--expected-tree',a.expected_tree,'--expected-count',a.expected_count,'--expected-natural',a.expected_natural],out/'registry.log')
 fixture=registry/'fixture';addon,=list((fixture/'terra/addons').glob('*structure-terrascript*jar'))
 cp=os.pathsep.join(map(str,(cl,core,new,addon)))
 compilers=['AuthorGuardCompactorContracts','AuthorCuboidCompactorContracts','AuthorNativePreflightContracts']
 native=['NativeTidalTerrain','NativeAuthorGeometryWitness','NativeBiomeChunkWitnesses','ExportAuthorNativePreviews']+(['NativeAuthorNaturalSitePanel','NativeAuthorDistributorPanel'] if a.native_site_panel else [])
 run([jdk/'bin/javac','--release','21','-proc:none','-cp',cp,'-d',cl,*[H/(x+'.java') for x in compilers+native]],out/'native-compile.log')
 for test in compilers:
  run([jdk/'bin/java','-Xmx1500m','-XX:ActiveProcessorCount=2','-cp',cp,'com.dfsek.terra.addons.terrascript.script.'+test,pack/'structures/fantasy',a.expected_count],out/(test+'.log'))
 inputs=out/'geometry-inputs'
 run([sys.executable,H/'prepare-author-geometry-witness.py',pack,proof,inputs],out/'geometry-inputs.log')
 def native_run(classname,args,logname):
  run([jdk/'bin/java','-Xmx2560m','-XX:ActiveProcessorCount=3','-cp',cp,'org.powernukkitx.terra.'+classname,*args],out/logname,fixture)
 geometry=out/'geometry.tsv'
 native_run('NativeAuthorGeometryWitness',[proof,inputs,geometry,a.expected_count],'geometry.log')
 sites=H/'evidence/exact-r16-biomes/sixty-natural-sites.tsv'
 native_run('NativeBiomeChunkWitnesses',[sites,out/'sixty-base.tsv'],'sixty-base.log')
 native_run('ExportAuthorNativePreviews',[proof,inputs,a.expected_tree,out/'PNXRTP-author-native-previews.zip',out/'preview-manifest.tsv'],'preview.log')
 run([sys.executable,REPO/'recovery-r16/art/run_initial_author_native_loot.py',core,new,pack,author,proof/'manifest.json',jdk,out/'loot','--expected-tree',a.expected_tree,'--expected-count',a.expected_count,'--expected-tables',a.expected_tables,'--expected-entries',a.expected_entries],out/'loot.log')
 run([sys.executable,REPO/'recovery-r16/art/audit-author-shape-distinctness.py',proof,out/'material-blind-distinctness.json','--expected',a.expected_count],out/'distinctness.log')
 if a.native_site_panel:
  native_run('NativeAuthorNaturalSitePanel',[registry/'author-routes.tsv',sites,geometry,a.expected_tree,out/'natural-site-panel.tsv'],'natural-site-panel.log')
  native_run('NativeAuthorDistributorPanel',[registry/'author-routes.tsv',geometry,a.expected_tree,2,out/'distributor-panel.tsv'],'distributor-panel.log')
 result={'scope':'native registry, compiler, synthetic voxel geometry/actor intents, loot oracle, 60 native base samples and NBT previews; not final natural site/art/client/host acceptance','tree':a.expected_tree,'files':m['output_files'],'authorCount':a.expected_count,'dryNaturalCandidates':a.expected_natural,'labAliases':a.expected_count-a.expected_natural,'nativeLootTables':a.expected_tables,'nativeLootEntries':a.expected_entries,'coreSHA256':sha(core),'baseAdapterSHA256':sha(adapter),'catalogAdapterSHA256':sha(new),'previewSHA256':sha(out/'PNXRTP-author-native-previews.zip'),'nativeSitePanelRequested':a.native_site_panel}
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
