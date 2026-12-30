from pathlib import Path
import zipfile,hashlib,json,shutil,sys
s=Path(__file__).resolve().parent;p=s.parent;name=sys.argv[1];assert name in ('stage216',)
source,=p.glob('library-read-*/PNXRTP-Fantasy-R16-151-QUALITY32-WIDE-EARLY-FENCE-INITIAL-TEST.zip');ci=p/'ci-artifact';root=s/'payload';root.mkdir()
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
assert sha(source)=='3a7faf2b70ae9fb0c2f27abb7954966d2e1d84b29d9e51b3018c811d4d5a924a'
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None and len(z.namelist())==1975 and len(set(z.namelist()))==1975 and all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(root)
original={n:h for h,n in (l.split('  ',1) for l in (root/'SHA256SUMS').read_text().splitlines())};assert all(sha(root/n)==h for n,h in original.items())
with zipfile.ZipFile(ci/'author-expanded/Fantasy-R16-author-expanded.zip') as z:
 pack=root/'plugins/PNX-Terra/packs/OVERWORLD';assert len(z.namelist())==1893 and set(z.namelist())=={f.relative_to(pack).as_posix() for f in pack.rglob('*') if f.is_file()};assert all(hashlib.sha256(z.read(n)).hexdigest()==sha(pack/n) for n in z.namelist())
m=json.loads((root/'MANIFEST.json').read_text());d=json.loads((s/(name+'-delta.json')).read_text());assert m['packTree']=='137642f6c24a8a4c551092b05d15e4f1d5012b829f267b398d0dbcff5f01345b'
for key,target,src in [('core','powernukkitx.jar',ci/'pnx/powernukkitx.jar'),('adapter','plugins/PNX-Terra-1.0.0.jar',s/(name+'-adapter.jar')),('registry','plugins/R16StructureRegistry.jar',ci/'structure-admin/R16StructureRegistry.jar')]:
 before=sha(src);shutil.copyfile(src,root/target);assert sha(root/target)==before;m[key]=before;original[target]=before
assert m['core']=='edbed75c448874b09939c5aebeffa36e65f98f0c161fd86e613861bd6b11c5c4' and m['adapter']==d['candidate']
addonPath='plugins/PNX-Terra/'+d['nestedAddon']
addon=root/addonPath;sourceAddon=p/'stage209-air-biome-skip/noise-candidate.jar'
assert sha(sourceAddon)==d['nestedAddonSHA256']
shutil.copyfile(sourceAddon,addon);assert sha(addon)==d['nestedAddonSHA256'];original[addonPath]=sha(addon)
packPrefix='plugins/PNX-Terra/packs/OVERWORLD/'
targetPack=root/packPrefix
with zipfile.ZipFile(p/'pass30-native/canonical.zip') as z:
    actual={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}
    h=hashlib.sha256()
    for n,v in sorted(actual.items()):h.update(n.encode()+b"\0"+bytes.fromhex(v))
    assert h.hexdigest()==d['packTree'] and len(actual)==1893
    assert set(actual)=={f.relative_to(targetPack).as_posix() for f in targetPack.rglob('*') if f.is_file()}
    for n,v in actual.items():
        dest=targetPack/n
        if sha(dest)!=v:dest.write_bytes(z.read(n))
        assert sha(dest)==v;original[packPrefix+n]=v
m['packTree']=d['packTree'];m['contentHead']='bd099adc07ed1c12956c57f9804259ae8757bc34'


m['status']='diagnostic-not-ready';m['technicalHead']=name+' isolated storage derivative, exact clean CI base, Pass30 canonical exact, candidate catalog verified. Actual fresh/cold pending, no target host/client claims.'
m['testEvidence']['latestCleanCiWide']='Pending. Earlier runtime proof in this manifest is historical prior exact runtime only.'
(root/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');original['MANIFEST.json']=sha(root/'MANIFEST.json')
plugin=root/'plugins/R16SpawnWarmup.jar';shutil.copyfile(s/'R16SpawnWarmup.jar',plugin);(root/'plugins/R16SpawnWarmup').mkdir();original['plugins/R16SpawnWarmup.jar']=sha(plugin)
(root/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(original.items())));assert all(sha(root/n)==h for n,h in original.items()) and not (root/'worlds/world/db').exists()
print('EXACT_STORAGE_RUNTIME_INPUT',name,m['core'],m['adapter'],m['packTree'],len(original),flush=True)
wrapper=s/'cloud-java-probe';wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\njdk='+repr(str(p/'jdk25/bin/java'))+'\nargs=sys.argv[1:]\nif "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=["-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true"]+args\nos.execv(jdk,[jdk]+args)\n');wrapper.chmod(0o700)
