#!/usr/bin/env python3
"""Run actual TerraScript on a disposable flat recorder, no server process."""
from pathlib import Path
import argparse,hashlib,subprocess,shutil,zipfile,json,os
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('pack','proof','core','adapter','jdk','output'):p.add_argument(n,type=Path)
 p.add_argument('--verify-routed-features',action='store_true')
 p.add_argument('--verify-provider-recovery',action='store_true')
 p.add_argument('--verify-current-route-sites',action='store_true')
 a=p.parse_args();pack,proof,core,adapter,jdk,out=[getattr(a,n).resolve() for n in ('pack','proof','core','adapter','jdk','output')];out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,adapter)));w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
 with zipfile.ZipFile(adapter) as z:
  names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
  for n in names:
   assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
 subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(VALID/'ExactGeometryProbe.java'),str(HERE/'ArtGeometryWitness.java')],check=True)
 if a.verify_routed_features:
  subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(HERE/'FeatureRouteWitness.java')],check=True)
  with (out/'feature-routes.log').open('wb') as l:
   subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx1g','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.FeatureRouteWitness','routed'],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=120)
  assert 'FEATURE_ROUTE_NATIVE_COMPLETE mode=routed roots=169 repaired=4/4' in (out/'feature-routes.log').read_text(errors='replace')
 if a.verify_provider_recovery:
  subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(VALID/'NativeTidalTerrain.java'),str(HERE/'biomes/CurrentBiomeWitnessAudit.java')],check=True)
  with (out/'provider-recovery.log').open('wb') as l:
   subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx1500m','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.CurrentBiomeWitnessAudit',str(VALID/'evidence/exact-r16-biomes/sixty-natural-sites.tsv'),str(out/'provider-recovery.tsv')],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=240)
  assert 'CURRENT_NATIVE_BIOME_WITNESS declared=60/60 matchedOldSites=60/60 ordinary=30/30 rare=30/30 generatedBase=60' in (out/'provider-recovery.log').read_text(errors='replace')
 if a.verify_current_route_sites:
  subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(VALID/'NativeTidalTerrain.java'),str(HERE/'NaturalArchitectureRouteWitness.java'),str(HERE/'NaturalClearanceReplayWitness.java')],check=True)
  model_manifest=json.loads((proof/'manifest.json').read_text())
  ids=('fantasy_coastal_beacon','fantasy_frost_throne','fantasy_glasswind_wayhouse','fantasy_gatehouse','fantasy_bell_tower')
  goals=out/'natural-route-goals.tsv'
  goals.write_text(''.join('\t'.join(map(str,(sid,*g)))+'\n' for sid in ids for g in model_manifest['structures'][sid]['goals']))
  src=HERE/'evidence/clearance-draft/study08-recovery-natural-sites.tsv'
  with (out/'natural-route-gate.log').open('wb') as l:
   subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx1500m','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.NaturalClearanceReplayWitness',str(proof),str(proof),str(src),str(goals),str(out/'natural-route-gate.tsv'),'--current-gate'],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=240)
  assert 'NATURAL_CLEARANCE_REPLAY sites=9 old=60/60 new=60/60' in (out/'natural-route-gate.log').read_text(errors='replace')
 with (out/'native.log').open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx1500m','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.ArtGeometryWitness',str(proof),str(out/'native.tsv')],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
 log=(out/'native.log').read_text(errors='replace');assert 'ART_NATIVE_COMPLETE' in log and 'Failed to place block at location' not in log and 'Failed to generate structure at' not in log
 (out/'inputs.json').write_text(json.dumps({'core_sha256':sha(core),'adapter_sha256':sha(adapter),'candidate_tree_sha256':json.loads((proof/'manifest.json').read_text())['candidate_tree_sha256'],'scope':'real compiled scripts, guarded flat native recorder; no client or natural world'},indent=2)+'\n')
 print('\n'.join(l for l in log.splitlines() if 'ART_NATIVE_' in l)[-2600:])
if __name__=='__main__':main()
