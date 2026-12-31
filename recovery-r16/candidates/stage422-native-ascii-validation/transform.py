from pathlib import Path
P=Path("recovery-r16/candidates")
def edit(path,old,new):
 p=P/path;s=p.read_text()
 if s.count(old)!=1:raise SystemExit("Stage422 preimage "+path+" "+str(s.count(old))+" "+old)
 p.write_text(s.replace(old,new))
edit("stage364-packed-cow/CowNativeIndex.java",'v!=null&&v.matches("[0-9a-f]{64}")','NativeAsciiValidation.validHash(v)')
edit("stage364-packed-cow/CowNativeIndex.java",'s!=null&&s.matches("[a-z][a-z0-9_-]{0,31}")','NativeAsciiValidation.validFamily(s)')
edit("stage398-atomic-capacity-boundary/IncrementalEpoch.java",'s!=null&&s.matches("[0-9a-f]{64}")','NativeAsciiValidation.validHash(s)')
edit("stage398-atomic-capacity-boundary/IncrementalEpoch.java",'s!=null&&s.matches(kind+"-[0-9a-f]{32}\\\\."+(kind.equals("tail")?"wal":"bin"))','NativeAsciiValidation.validName(s,kind)')
edit("stage325-native-shard-catalog/NativeShardCatalog.java",'s!=null&&s.matches("[0-9a-f]{64}")','NativeAsciiValidation.validHash(s)')
# Keep original precompiled FAMILY for baseline rather than introduce regex recompilation.
edit("stage325-native-shard-catalog/NativeShardCatalog.java",'s!=null&&FAMILY.matcher(s).matches()','NativeAsciiValidation.ENABLED?NativeAsciiValidation.validFamily(s):s!=null&&FAMILY.matcher(s).matches()')
edit("stage386-selected-cow-retire/PackedCowObjects.java",'digest.matches("[0-9a-f]{64}")','NativeAsciiValidation.validHash(digest)')
