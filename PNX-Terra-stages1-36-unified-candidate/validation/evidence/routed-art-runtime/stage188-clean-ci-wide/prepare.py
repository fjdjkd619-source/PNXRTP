from pathlib import Path
import zipfile,hashlib,json,shutil
s=Path(__file__).resolve().parent; p=s.parent; source=p/'recovered/PNXRTP-Fantasy-R16-151-QUALITY32-WIDE-EARLY-FENCE-INITIAL-TEST.zip'; ci=p/'ci-artifact/result';root=s/'payload';root.mkdir()
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
assert sha(source)=='3a7faf2b70ae9fb0c2f27abb7954966d2e1d84b29d9e51b3018c811d4d5a924a'
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None and len(z.namelist())==1975 and len(set(z.namelist()))==1975 and all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist())
 z.extractall(root)
original={n:h for h,n in (l.split('  ',1) for l in (root/'SHA256SUMS').read_text().splitlines())};assert all(sha(root/n)==h for n,h in original.items())
# Check exact expanded CI pack vs owner-private preserved source -- never baseline Study11.
with zipfile.ZipFile(ci/'author-expanded/Fantasy-R16-author-expanded.zip') as z:
 pack=root/'plugins/PNX-Terra/packs/OVERWORLD';assert len(z.namelist())==1893
 assert set(z.namelist())=={f.relative_to(pack).as_posix() for f in pack.rglob('*') if f.is_file()}
 assert all(hashlib.sha256(z.read(n)).hexdigest()==sha(pack/n) for n in z.namelist())
m=json.loads((root/'MANIFEST.json').read_text());ciresult=json.loads((ci/'author-expanded/result.json').read_text())
for name,target in [('core','powernukkitx.jar'),('adapter','plugins/PNX-Terra-1.0.0.jar'),('registry','plugins/R16StructureRegistry.jar')]:
 src=ci/({'core':'pnx/powernukkitx.jar','adapter':'author-expanded/PNX-Terra-1.0.0.jar','registry':'structure-admin/R16StructureRegistry.jar'}[name])
 before=sha(src);shutil.copyfile(src,root/target);assert sha(root/target)==before;m[name]=before;original[target]=before
assert m['core']==ciresult['coreSHA256'] and m['adapter']==ciresult['catalogAdapterSHA256'] and ciresult['tree']==m['packTree']
m['status']='diagnostic-not-ready';m['technicalHead']='Clean GitHub CI f65ab8f8c814c583ede4e446c76ade10205d3c8a workflow52683993338 author-expanded artifact18214374392. Wide25 default mandatory projection readback no diagnostic verification property; acceptance pending.'
m['testEvidence']['latestCleanCiWide']='Pending. Earlier runtime proof in this manifest is historical prior exact runtime only.'
(root/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');original['MANIFEST.json']=sha(root/'MANIFEST.json')
plugin=root/'plugins/R16SpawnWarmup.jar';shutil.copyfile(s/'R16SpawnWarmup.jar',plugin);(root/'plugins/R16SpawnWarmup').mkdir();original['plugins/R16SpawnWarmup.jar']=sha(plugin)
(root/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(original.items())))
assert all(sha(root/n)==h for n,h in original.items());assert not (root/'worlds/world/db').exists()
print('EXACT_CI_EXPANDED_INPUT',m['core'],m['adapter'],m['packTree'],len(original),flush=True)
wrapper=s/'cloud-java-probe'
wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\njdk='+repr(str(p/'jdk25/bin/java'))+'\nargs=sys.argv[1:]\nif "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=["-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true"]+args\nos.execv(jdk,[jdk]+args)\n');wrapper.chmod(0o700)
