"""BENCH diagnostic: inspect EXISTING runtime, no generator or journal opening."""
from pathlib import Path

out = Path("/workspace/bench152/history-v2")
path = out / "Probe.java"
source = path.read_text()
assert 'case "pjournal"' not in source
source = source.replace('case "psnap"->',
    'case "pjournal"->journalProof(level(a,1),a[0]);\n      case "psnap"->', 1)
method = r'''
  void journalProof(Level lv,String phase)throws Exception{
    if(!phase.matches("[a-zA-Z0-9_-]+"))throw new IllegalArgumentException("phase");
    Object runtime=field(lv.getGenerator(),"journalRuntime");
    if(runtime==null)throw new IllegalStateException("No existing journal runtime; diagnostic never opens it");
    Object journal=runtime.getClass().getMethod("journal").invoke(runtime);
    Class<?> jc=journal.getClass();ClassLoader cl=jc.getClassLoader();
    long sequence=((Number)jc.getMethod("lastSequence").invoke(journal)).longValue();
    var properties=new java.util.Properties();
    properties.setProperty("worldKey",(String)runtime.getClass().getMethod("worldKey").invoke(runtime));
    properties.setProperty("primaryPath",jc.getMethod("path").invoke(journal).toString());
    Object stats=jc.getMethod("stats").invoke(journal);
    for(var component:stats.getClass().getRecordComponents())
      properties.setProperty("stats."+component.getName(),String.valueOf(component.getAccessor().invoke(stats)));
    try{properties.setProperty("retainedTargetIndexEntries",String.valueOf(field(journal,"retainedTargetIndexEntries")));}
    catch(NoSuchFieldException missing){properties.setProperty("retainedTargetIndexEntries","not-exposed");}
    Class<?> cp=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",true,cl);
    Object firstTarget=null;
    for(int[] target:new int[][]{{0,0},{2,2},{-3,-3}}){
      Object position=cp.getConstructor(int.class,int.class).newInstance(target[0],target[1]);
      if(firstTarget==null)firstTarget=position;
      String digest=(String)jc.getMethod("placementDigestFor",cp).invoke(journal,position);
      boolean applied=(Boolean)jc.getMethod("isChunkApplied",String.class,cp,String.class)
        .invoke(journal,properties.getProperty("worldKey"),position,digest);
      properties.setProperty("digest."+target[0]+"."+target[1],digest);
      properties.setProperty("ack."+target[0]+"."+target[1],Boolean.toString(applied));
      if(!applied)throw new IllegalStateException("Current canonical digest has no durable ack at "+position);
    }
    // Only ONE target's records, never events() or the entire retained history.
    var known=(java.util.List<?>)jc.getMethod("placementsFor",cp).invoke(journal,firstTarget);
    if(known.isEmpty())throw new IllegalStateException("No known placement");
    Object record=known.get(0);
    Object key=record.getClass().getMethod("key").invoke(record);
    String id=(String)key.getClass().getMethod("stableId").invoke(key);
    var getSequence=jc.getDeclaredMethod("sequenceOfPlacement",String.class);getSequence.setAccessible(true);
    long recordSequence=((Number)getSequence.invoke(journal,id)).longValue();
    Class<?> rc=Class.forName("org.powernukkitx.terra.crosschunk.journal.PlacementRecord",true,cl);
    Class<?> ec=Class.forName("org.powernukkitx.terra.crosschunk.journal.JournalEvent$PlacementCommitted",true,cl);
    Object event=ec.getConstructor(long.class,rc).newInstance(recordSequence,record);
    Class<?> sc=Class.forName("org.powernukkitx.terra.crosschunk.journal.JournalCheckpoint$Snapshot",true,cl);
    Object snapshot=sc.getConstructor(long.class,java.util.List.class).newInstance(sequence,java.util.List.of(event));
    Class<?> checkpoint=Class.forName("org.powernukkitx.terra.crosschunk.journal.JournalCheckpoint",true,cl);
    var directory=java.nio.file.Path.of("../bench152/history-v2");
    checkpoint.getMethod("writeAtomically",java.nio.file.Path.class,sc)
      .invoke(null,directory.resolve("known-placement.checkpoint"),snapshot);
    properties.setProperty("knownPlacementId",id);
    properties.setProperty("knownPlacementSequence",Long.toString(recordSequence));
    if(((Number)jc.getMethod("lastSequence").invoke(journal)).longValue()!=sequence)
      throw new IllegalStateException("Journal changed during pre-stop proof");
    var destination=directory.resolve("journal-proof-"+phase+".properties");
    try(var output=java.nio.file.Files.newOutputStream(destination)){properties.store(output,"Existing runtime read-only proof; separate diagnostic checkpoint");}
    log("journal "+phase+" saved "+destination);
  }
'''
source = source[:source.rfind("}")] + method + "}\n"
path.write_text(source)
with (out / "plugin.yml").open("a") as plugin:
    plugin.write("  pjournal: {description: existing runtime journal read only proof}\n")
print("Added existing-runtime snapshot; no primary append/open/generation")
