#!/usr/bin/env python3
"""Compile/load the exact full composed author test pack in actual native Terra. No player or world mutations."""
import argparse,hashlib,json,shutil,subprocess,zipfile,os
from pathlib import Path
HERE=Path(__file__).resolve().parent

def tree(p):
 h=hashlib.sha256();n=0
 for f in sorted(p.rglob('*'),key=lambda f:f.relative_to(p).as_posix()):
  assert not f.is_symlink()
  if f.is_file():h.update(f.relative_to(p).as_posix().encode()+b'\0'+hashlib.file_digest(f.open('rb'),'sha256').digest());n+=1
 return h.hexdigest(),n

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('core','adapter','pack','proof','jdk','output'):p.add_argument(n,type=Path)
 p.add_argument('--require-catalog',action='store_true')
 p.add_argument('--expected-tree',default='ea1f9efa6ad05c2d49340bf9db14a05feaaa257055b0a85b03d30906f0d738e2')
 p.add_argument('--expected-count',type=int,default=59);p.add_argument('--expected-natural',type=int,default=31)
 a=p.parse_args();core,adapter,pack,proof,jdk,out=(getattr(a,n).resolve() for n in ('core','adapter','pack','proof','jdk','output'));assert not out.exists() and not (proof/'INCOMPLETE').exists()
 m=json.loads((proof/'manifest.json').read_text());assert tree(pack)==(a.expected_tree,m['output_files']) and m['output_tree']==a.expected_tree and m['new_aliases']==a.expected_count and m['attached_natural_candidates']==a.expected_natural and m['unreferenced_lab_aliases']==a.expected_count-a.expected_natural
 out.mkdir();cl=out/'classes';cl.mkdir();w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
 with zipfile.ZipFile(adapter) as z:
  names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
  for n in names:
   assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
 rows=[]
 for alias,r in sorted(m['records'].items()):
  pid=alias.removeprefix('fantasy_r16_author_');feature='R16_AUTHOR_'+pid.upper();rows.append('\t'.join((alias,feature,r['mode'],r.get('biome') or r.get('biome_id') or r.get('natural_biome') or '')))
 paths=out/'author-routes.tsv';paths.write_text('\n'.join(rows)+'\n')
 cp=str(core)+os.pathsep+str(adapter)
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-Xlint:all,-classfile','-cp',cp,'-d',str(cl),str(HERE/'InitialAuthorOverlayRegistryWitness.java')],check=True)
 with (out/'native.log').open('wb') as log:
  code=subprocess.run([str(jdk/'bin/java'),'-Xms256m','-Xmx2560m','-XX:ActiveProcessorCount=3','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.InitialAuthorOverlayRegistryWitness',str(paths),str(HERE/'evidence/exact-r16-biomes/sixty-natural-sites.tsv'),str(out/'native-routes.tsv'),m['output_tree'] if a.require_catalog else '-',str(a.expected_count),str(a.expected_natural)],cwd=w,stdout=log,stderr=subprocess.STDOUT,timeout=420).returncode
 data=(out/'native.log').read_text(errors='replace');ok=code==0 and 'ACTUAL_AUTHOR_OVERLAY_REGISTRY_PASS' in data
 (out/'result.json').write_text(json.dumps({'verdict':'PASS' if ok else 'FAIL','exit':code,'tree':m['output_tree'],'exactCatalog':a.require_catalog,'scope':'actual native compile/registry/biome witness only, no host/player/placement'},indent=2));print(data[-2500:]);assert ok
if __name__=='__main__':main()
