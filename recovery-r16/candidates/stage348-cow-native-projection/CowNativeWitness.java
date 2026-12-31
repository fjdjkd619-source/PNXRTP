package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.util.*;
public final class CowNativeWitness {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected rejection");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static void concat(Path a,Path b,Path dest)throws IOException{try(var out=Files.newOutputStream(dest,StandardOpenOption.CREATE_NEW)){Files.copy(a,out);Files.copy(b,out);}}
 static long parity(Path root,CowNativeIndex.Open c,Path nativeIndex)throws IOException{
  var refs=CowNativeIndex.all(root,c);var files=CowNativeIndex.files(nativeIndex);must(refs.keySet().equals(files.keySet()),"all native shard routes");
  long bytes=0;var seen=new HashSet<String>();int samples=0;
  for(var e:files.entrySet()){
   var ref=refs.get(e.getKey());long size=Files.size(e.getValue());must(size==ref.bytes()&&SealedRegionalWal.sha(e.getValue()).equals(ref.sha()),"exact native shard bytes "+e.getKey());bytes+=size;
   if(seen.add(e.getKey().family())){
    var rows=CowNativeIndex.rows(Files.readAllBytes(e.getValue()),e.getKey());
    if(!rows.isEmpty()){var row=rows.firstEntry();must(Arrays.equals(row.getValue(),CowNativeIndex.get(root,c,e.getKey().family(),row.getKey())),"selected native row");samples++;}
   }
  }
  System.out.println("COW_EXACT_NATIVE_SHARDS count="+files.size()+" bytes="+bytes+" families="+seen.size()+" selectedRows="+samples);return bytes;
 }
 public static void main(String[]args)throws Exception{
  Path actual=Path.of(args[0]),root=Path.of(args[1]),prefix=actual.resolve("prefix.wal"),tail=actual.resolve("tail.wal"),reference=actual.resolve("reference.wal");
  String world="test|20261231|dimension=0",receipt="a".repeat(64),prefixSha=SealedRegionalWal.sha(prefix);
  var seal=WritableTailSeal.decode(actual.resolve("SEALED"));long seq;
  try(var j=WritableTailSeal.open(actual,world,prefixSha)){seq=j.lastSequence();}
  var base=CowNativeIndex.build(WritableTailWitness.index(prefix),root,new CowNativeIndex.Identity(world,receipt,seal.state().sequence(),prefixSha));
  var initial=CowNativeIndex.open(root,base);long oldBytes=parity(root,initial,WritableTailWitness.index(prefix));
  var merged=CowNativeIndex.merge(root,initial,WritableTailWitness.index(tail),new CowNativeIndex.Identity(world,receipt,seq,SealedRegionalWal.sha(reference)));
  var current=CowNativeIndex.open(root,merged.trust());long firstFull=parity(root,current,WritableTailWitness.index(reference));
  must(parity(root,CowNativeIndex.open(root,base),WritableTailWitness.index(prefix))==oldBytes,"old base retained");
  // Native append to already-mounted tail, then merge the private derived
  // overlay AGAIN. Unchanged rows must not rewrite their historical objects.
  long nextSeq;try(var j=WritableTailSeal.open(actual,world,prefixSha)){
   var p=WritableTailWitness.record(1004);j.appendPlacement(p);for(var t:p.targetChunks())j.appendChunkApplied(world,t,j.placementDigestFor(t));nextSeq=j.lastSequence();
  }
  Path latest=actual.resolve("reference2.wal");concat(prefix,tail,latest);try(var j=new PlacementJournal(latest)){must(j.lastSequence()==nextSeq,"full replay sequence");}
  var next=CowNativeIndex.merge(root,current,WritableTailWitness.index(tail),new CowNativeIndex.Identity(world,receipt,nextSeq,SealedRegionalWal.sha(latest)));
  var n=CowNativeIndex.open(root,next.trust());long finalBytes=parity(root,n,WritableTailWitness.index(latest));
  must(next.changedShards()>0&&next.changedShards()<50&&next.changedPages()>0&&next.reusedPages()>200,"bounded dirty COW update");
  must(parity(root,CowNativeIndex.open(root,merged.trust()),WritableTailWitness.index(reference))==firstFull,"old merged root retained");
  // A different payload for an existing stable key must not silently replace identity.
  var old=CowNativeIndex.files(WritableTailWitness.index(prefix)).entrySet().stream().filter(e->e.getKey().family().equals("placements")).findFirst().orElseThrow();
  var rows=CowNativeIndex.rows(Files.readAllBytes(old.getValue()),old.getKey());var x=rows.firstEntry();byte[] bad=x.getValue().clone();bad[bad.length-1]^=1;
  var corrupt=new TreeMap<String,byte[]>();corrupt.put(x.getKey(),bad);
  Path invalid=Files.createDirectory(actual.resolve("identity-conflict"));Path dest=NativeShardCatalog.path(invalid,old.getKey().family(),old.getKey().shard());Files.createDirectories(dest.getParent());Files.write(dest,CowNativeIndex.encodeRows(corrupt,old.getKey()));
  refuse(()->CowNativeIndex.merge(root,n,invalid,new CowNativeIndex.Identity(world,receipt,nextSeq+1,"0".repeat(64))));
  System.out.printf(Locale.ROOT,"COW_NATIVE_INDEX_PASS initialShards=%d initialBytes=%d mergedShards=%d mergedBytes=%d nextDirtyShards=%d nextDirtyPages=%d reusedPages=%d finalBytes=%d oldRootsExact=true identityConflictRefused=true%n",base.shards(),oldBytes,merged.trust().shards(),firstFull,next.changedShards(),next.changedPages(),next.reusedPages(),finalBytes);
 }
}
