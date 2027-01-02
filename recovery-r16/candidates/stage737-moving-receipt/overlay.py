from pathlib import Path
import hashlib,zipfile,sys
before,after,classes,original=map(Path,sys.argv[1:])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(original)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
base={'org/powernukkitx/network/nethernet/NetherNetFrameCodec.class','org/cloudburstmc/netty/channel/nethernet/NetherNetChannel.class'}
helpers={'org/powernukkitx/network/Stage737Delivery'+suffix+'.class' for suffix in ('','$State','$Pending','$Identity')}
items={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
assert set(items)==base|helpers,set(items)
with zipfile.ZipFile(before) as a,zipfile.ZipFile(original) as core,zipfile.ZipFile(after,'w') as b:
 assert len(a.namelist())==len(set(a.namelist())) and base<=set(a.namelist()) and not helpers&set(a.namelist())
 assert all(a.read(n)==core.read(n) for n in base)
 for e in a.infolist():b.writestr(e,items[e.filename] if e.filename in base else a.read(e))
 for n in sorted(helpers):b.writestr(n,items[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
 old=set(a.namelist());new=set(b.namelist())
 assert old<=new and new-old==helpers
 assert {n for n in old if a.read(n)!=b.read(n)}==base
 assert all(b.read(n)==items[n] for n in items)
print('P121_STAGE737_EXACT_OVERLAY only two native methods + passive helper classes; fixture only')
