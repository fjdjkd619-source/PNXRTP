package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;
public final class ProjectionOverlayContracts {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String id(int i){var d=SealedRegionalWal.digest();return SealedRegionalWal.hex(d.digest(ByteBuffer.allocate(4).putInt(i).array()));}
 static Set<ChunkPos> targets(int i){var t=new TreeSet<ChunkPos>();t.add(new ChunkPos(i%16-8,(i/16)%8-4));t.add(new ChunkPos(i%16-7,(i/16)%8-4));return t;}
 static void apply(JournalShardedIndex index,List<JournalShardedIndex.Mutation> list)throws IOException{
  index.preflightBatch(list);for(var m:list){if(m.onlyIfAbsent())index.putIfAbsent(m.family(),m.key(),m.value());else index.put(m.family(),m.key(),m.value());}
 }
 static List<String> ids(JournalTargetIndex index,ChunkPos target)throws IOException{var result=new ArrayList<String>();index.forEach(target,result::add);must(result.size()==index.count(target),"directory count");return result;}
 static void copyTree(Path from,Path to)throws IOException{
  Files.createDirectory(to);try(var walk=Files.walk(from)){for(var it=walk.iterator();it.hasNext();){Path f=it.next();if(f.equals(from))continue;Path dst=to.resolve(from.relativize(f));if(Files.isDirectory(f))Files.createDirectory(dst);else Files.copy(f,dst);}}
 }
 static void mainProof(Path root)throws IOException{
  Files.createDirectory(root);JournalCommittedDiskUsage.registerRoot(root.toAbsolutePath().normalize());Path nativeBase=root.resolve("native-base"),catalog=root.resolve("catalog"),referencePath=root.resolve("native-reference");
  var allTargets=new TreeSet<ChunkPos>();
  try(var base=new JournalShardedIndex(nativeBase)){
   var planner=new JournalTargetIndex(base);
   for(int i=0;i<1000;i++){Set<ChunkPos> targets=targets(i);allTargets.addAll(targets);apply(base,planner.plan(id(i),targets));}
   base.put("entity-owners","owner-A",new byte[]{1});base.put("placements",id(0),new byte[]{5});
  }
  copyTree(nativeBase,referencePath);
  var built=NativeShardCatalog.build(nativeBase,catalog,new NativeShardCatalog.Identity("test|20261231|dimension=0","a".repeat(64),1000,1000));var opened=NativeShardCatalog.open(catalog,built.trust());
  int checked=0,mutations=0;
  try(var reference=new JournalShardedIndex(referencePath);var overlay=new ProjectionOverlay(catalog,opened,root.resolve("tail-overlay"))){
   var old=new JournalTargetIndex(reference);var changed=new JournalTargetIndex(overlay::get);
   for(var t:allTargets){must(ids(old,t).equals(ids(changed,t)),"immutable base target parity");checked++;}
   for(int i=800;i<1500;i++){
    Set<ChunkPos> targets=targets(i);allTargets.addAll(targets);var a=old.plan(id(i),targets);var b=changed.plan(id(i),targets);
    must(a.size()==b.size(),"exact target mutation count");
    for(int j=0;j<a.size();j++){var x=a.get(j);var y=b.get(j);must(x.family().equals(y.family())&&x.key().equals(y.key())&&Arrays.equals(x.value(),y.value()),"exact target planner mutation");mutations++;}
    apply(reference,a);overlay.apply(b);
   }
   var explicit=List.of(new JournalShardedIndex.Mutation("entity-owners","owner-A",new byte[]{2},true),new JournalShardedIndex.Mutation("entity-owners","owner-B",new byte[]{3},true),new JournalShardedIndex.Mutation("entity-owners","owner-B",new byte[]{4},true),new JournalShardedIndex.Mutation("placements",id(0),new byte[]{6},false));
   apply(reference,explicit);overlay.apply(explicit);
   for(String k:List.of("owner-A","owner-B","missing"))must(Arrays.equals(reference.get("entity-owners",k),overlay.get("entity-owners",k)),"conditional overlay semantics");
   must(Arrays.equals(reference.get("placements",id(0)),overlay.get("placements",id(0))),"overlay replacement");
   for(var t:allTargets){must(ids(old,t).equals(ids(changed,t)),"tail target parity");checked++;}
   must(Arrays.equals(NativeShardCatalog.get(catalog,opened,"entity-owners","owner-A"),new byte[]{1}),"immutable base owner changed");
   must(Arrays.equals(NativeShardCatalog.get(catalog,opened,"placements",id(0)),new byte[]{5}),"immutable base placement changed");
   // An invalid mutation poisons rather than serving partially published state.
   try{overlay.apply(List.of(new JournalShardedIndex.Mutation("Invalid Family","bad",new byte[]{1},false)));throw new AssertionError("invalid accepted");}catch(IOException expected){}
   must(overlay.poisoned(),"private overlay must fail closed");try{overlay.get("entity-owners","owner-A");throw new AssertionError("poisoned read accepted");}catch(IOException expected){}
  }
  System.out.printf("PROJECTION_OVERLAY_PASS basePlacements=1000 attemptedTail=700 exactMutationRows=%d targetChecks=%d immutableBaseUntouched=true poisonedRefused=true%n",mutations,checked);
 }
 public static void main(String[]args)throws IOException{mainProof(Path.of(args[0]));}
}
