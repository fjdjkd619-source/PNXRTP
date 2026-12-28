#!/usr/bin/env python3
"""Compare distinct actual adapters on the identical exact art input, no world mutation."""
import argparse,hashlib,shutil,subprocess,zipfile,os,json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def sha(path):return hashlib.file_digest(path.open('rb'),'sha256').hexdigest()

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('pack','core','baseline_adapter','candidate_adapter','jdk','output'):p.add_argument(n,type=Path)
 a=p.parse_args();pack,core,base,candidate,jdk,out=[getattr(a,n).resolve() for n in ('pack','core','baseline_adapter','candidate_adapter','jdk','output')];out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,base)))
 subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=1','-proc:none','-d',str(cl),'-cp',cp,str(HERE/'NativeTidalTerrain.java'),str(HERE/'BiomeTagCacheWitness.java')],check=True)
 for mode,adapter in [('baseline',base),('cached',candidate)]:
  w=out/mode;(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
  with zipfile.ZipFile(adapter) as z:
   names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
   for n in names:
    assert '..' not in Path(n).parts and not Path(n).is_absolute();d=w/'terra'/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(z.read(n))
  with (out/(mode+'.log')).open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=1','-Xmx1200m','-cp',os.pathsep.join(map(str,(cl,core,adapter))),'org.powernukkitx.terra.BiomeTagCacheWitness',str(out/(mode+'.tsv'))],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=240)
  assert 'BIOME_CACHE_WITNESS_PASS provider_coordinates=51200 terrain_chunks=16' in (out/(mode+'.log')).read_text(errors='replace')
 assert (out/'baseline.tsv').read_bytes()==(out/'cached.tsv').read_bytes(), 'actual provider or terrain state changed'
 result={'scope':'native final biome coordinate digests and terrain-only block state hashes, not decorated placement or host','baseline_adapter':sha(base),'candidate_adapter':sha(candidate),'core':sha(core),'provider_coordinates':51200,'terrain_chunks':16,'identical_output_sha256':sha(out/'cached.tsv')};(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
