"""Apply narrowly scoped Stage675 to a separately verified Stage671 production core."""
import argparse,hashlib,pathlib,zipfile
p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('overlay');p.add_argument('output');a=p.parse_args()
root=pathlib.Path(a.overlay); prefix='org/powernukkitx/level/generator/'
native=prefix+'ChunkGenerationManager.class'
new={prefix+'NearHolePriority'+x+'.class' for x in ('','$Hole','$Selection')}
changes={f.relative_to(root).as_posix():f.read_bytes() for f in root.rglob('*.class')}
assert set(changes)==new|{native},set(changes)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(changes[native])=='af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35'
assert pathlib.Path(a.base).resolve()!=pathlib.Path(a.output).resolve()
with zipfile.ZipFile(a.base) as src,zipfile.ZipFile(a.output,'w') as dst:
 assert len(src.namelist())==len(set(src.namelist())) and not new.intersection(src.namelist())
 assert sha(src.read(native))=='5c5db3273999cd00ab9309082ca6972a9b12101396e245f5423a226a91742f6c'
 for e in src.infolist():dst.writestr(e,changes[native] if e.filename==native else src.read(e))
 for n in sorted(new):dst.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(a.base) as src,zipfile.ZipFile(a.output) as dst:
 left={n:sha(src.read(n)) for n in src.namelist()};right={n:sha(dst.read(n)) for n in dst.namelist()}
 assert set(left)<=set(right) and set(right)-set(left)==new
 assert {n for n in left if left[n]!=right[n]}=={native}
 assert all(right[n]==sha(changes[n]) for n in changes)
print('STAGE675_EXACT_JAR_DELTA changed=1 added=3 other entries identical')
