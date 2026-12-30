#!/usr/bin/env python3
"""Materialize a reviewed author-only source snapshot without overwriting the
technical checkout. The exact branch commit must already be fetched locally.
Base and output are independently exact; no existing project/world changes."""
import argparse,hashlib,json,subprocess,sys,tarfile
from pathlib import Path
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('repo','base','pin','output'):p.add_argument(name,type=Path)
 a=p.parse_args();repo,base,pin,out=(getattr(a,n).resolve() for n in ('repo','base','pin','output'));assert not out.exists()
 j=json.loads(pin.read_text());head=j['contentHead'];assert len(head)==40 and all(c in '0123456789abcdef' for c in head)
 assert subprocess.check_output(['git','-C',str(repo),'rev-parse',head+'^{commit}'],text=True).strip()==head
 out.mkdir();source=out/'source';source.mkdir()
 wanted=['recovery-r16/art','src/main/java/org/powernukkitx/block/BlockID.java','PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java']
 with (out/'source.tar').open('xb') as f:subprocess.run(['git','-C',str(repo),'archive',head,*wanted],stdout=f,check=True)
 with tarfile.open(out/'source.tar') as z:
  members=z.getmembers();assert len({m.name for m in members})==len(members) and all(m.isfile() or m.isdir() for m in members)
  z.extractall(source,filter='data')
 c=source/'recovery-r16/art'/j['composer'];assert c.parent==source/'recovery-r16/art' and sha(c)==j['composerSHA256']
 subprocess.run([sys.executable,c,'--check-registry'],check=True)
 subprocess.run([sys.executable,c,base,out/'pack',out/'proof','--archive',out/'Fantasy-R16-author-expanded.zip'],check=True)
 m=json.loads((out/'proof/manifest.json').read_text())
 assert m['base_tree']==j['baseTree'] and m['output_tree']==j['packTree'] and m['output_files']==j['packFiles']
 assert m['new_aliases']==j['authorCount'] and m['chests']==j['chestTables'] and m['probabilistic_entries']==j['lootEntries'] and m['attached_natural_candidates']==j['dryNaturalCandidates'] and m['base_paths_retained']==m['base_files']
 print('EXACT_AUTHOR_SOURCE_COMPOSITION_PASS',head,m['output_tree'],m['new_aliases'],m['output_files'])
if __name__=='__main__':main()
