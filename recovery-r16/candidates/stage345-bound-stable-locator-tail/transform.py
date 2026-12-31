from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
B=Path("recovery-r16/candidates")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage345 exact preimage mismatch: "+a[:150])
    return s.replace(a,b)
f=S/"JournalShardedIndex.java";s=f.read_text()
s=once(s,"    byte[] get(String family, String key) throws IOException {\n        validateIdentity(family, key);","""    byte[] get(String family, String key) throws IOException {
        byte[] local=getLocalForMountedFixture(family,key);
        return local!=null||mountedBase==null?local:mountedBase.get(family,key);
    }
    byte[] getLocalForMountedFixture(String family, String key) throws IOException {
        validateIdentity(family, key);""")
s=once(s,"        return local!=null||mountedBase==null?local:mountedBase.get(family,key);\n    }\n\n    boolean contains","        return local;\n    }\n\n    boolean contains")
f.write_text(s)
f=S/"PlacementJournal.java";s=f.read_text()
s=once(s,"String world,String tailSha,long tailFrames,long tailBytes,boolean writable){","""String world,String tailSha,long tailFrames,long tailBytes,boolean writable,DurablePlacementLocator.Reader stablePlacements){
        ReadOnlyMount(Path catalog,NativeShardCatalog.Open base,PrefixState prefix,String world,String tailSha,long tailFrames,long tailBytes,boolean writable){
            this(catalog,base,prefix,world,tailSha,tailFrames,tailBytes,writable,null);
        }""")
s=once(s,"        byte[] get(String family,String key)throws IOException{\n            int id=NativeShardCatalog.shard(family,key);","""        byte[] get(String family,String key)throws IOException{
            if(stablePlacements!=null&&family.equals("placements")){
                // The immutable historical location resolves the original native WAL event
                // rather than trusting an ephemeral bound-history spool pointer.
                try(var lease=JournalHeapBudget.reserve(144L*1024L*1024L)){
                    Objects.requireNonNull(lease);
                    var found=stablePlacements.get(key);if(found==null)return null;
                    byte[] frame=found.frame();
                    return Arrays.copyOfRange(frame,8,frame.length-4);
                }
            }
            int id=NativeShardCatalog.shard(family,key);""")
s=once(s,"if(readOnlyMount!=null||boundPolicy!=null||checkpointWatermark!=0||history.eventCount()!=nextSequence-1)","if(readOnlyMount!=null||(boundPolicy!=null&&!useRebuildableWalLive)||checkpointWatermark!=0||history.eventCount()!=nextSequence-1)")
s=once(s,"    private boolean writableMountedTail(){","""    static PlacementJournal openBoundWritableTailForFixture(Path path,GenerationPolicyReceipt.Identity policy,ReadOnlyMount mount)throws IOException{
        if(!mount.writable()||mount.stablePlacements()==null)throw new IOException("fixture needs exact stable-source locator");
        return new PlacementJournal(path,false,JournalShardedIndex.RecoveryBarrierObserver.NONE,false,Objects.requireNonNull(policy),true,mount);
    }
    private boolean writableMountedTail(){""")
s=once(s,"        byte[] value=recoveryPlacementBatch == null ? placementStore.get(\"placements\",id)\n                : recoveryPlacementBatch.get(id);\n        if(value==null||!spoolLocations())return value;","""        if(readOnlyMount!=null&&spoolLocations()){
            byte[] local=placementStore.getLocalForMountedFixture("placements",id);
            return local==null?readOnlyMount.get("placements",id):history.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(local));
        }
        byte[] value=recoveryPlacementBatch == null ? placementStore.get("placements",id)
                : recoveryPlacementBatch.get(id);
        if(value==null||!spoolLocations())return value;""")
f.write_text(s)
f=B/"stage325-native-shard-catalog"/"NativeShardCatalog.java";s=f.read_text()
s=once(s," static Built build(Path source,Path output,Identity identity)throws IOException{",""" static Built build(Path source,Path output,Identity identity)throws IOException{return build(source,output,identity,false);}
 static Built build(Path source,Path output,Identity identity,boolean omitPlacements)throws IOException{""")
s=once(s,"Path f=it.next();if(f.equals(source))continue;Path rel=source.relativize(f);","Path f=it.next();if(f.equals(source))continue;Path rel=source.relativize(f);\n    if(omitPlacements&&rel.getName(0).toString().equals(\"placements\"))continue;")
f.write_text(s)
