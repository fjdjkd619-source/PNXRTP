package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public final class CompositeEpochWitness {
 static final String W="test|20261231|dimension=0",R="a".repeat(64);
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static int child(Path dir,Path metadata,String barrier)throws Exception{
  var cmd=List.of(Path.of(System.getProperty("java.home"),"bin","java").toString(),"-XX:ActiveProcessorCount=3","-Xmx2560m","-cp",System.getProperty("java.class.path"),CompositeEpochWitness.class.getName(),"child",dir.toString(),metadata.toString(),barrier);
  return new ProcessBuilder(cmd).inheritIO().start().waitFor();
 }
 static void append(IncrementalEpoch.Session session,Path source)throws IOException{
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(source)))){
   for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,session.last()+1,W))!=null;)session.append(f.raw());
  }
 }
 static int metadata(Path dir,CompositeEpoch.Roots r,Path index)throws IOException{
  var refs=CowNativeIndex.all(dir.resolve("metadata"),r.metadata());var nativeFiles=CowNativeIndex.files(index);nativeFiles.keySet().removeIf(k->k.family().equals("placements"));
  must(refs.keySet().equals(nativeFiles.keySet()),"native metadata routes exact, no ephemeral placement values");
  for(var e:nativeFiles.entrySet()){var ref=refs.get(e.getKey());must(Files.size(e.getValue())==ref.bytes()&&SealedRegionalWal.sha(e.getValue()).equals(ref.sha()),"native metadata exact byte parity");}
  return refs.size();
 }
 static int locators(Path dir,IncrementalEpoch.Session s,CompositeEpoch.Roots roots,List<String> segments)throws IOException{
  var expected=new TreeMap<String,CompositeEpoch.Locator>();long sequence=0;
  for(String file:segments){
   Path src=dir.resolve(file);String sha=SealedRegionalWal.sha(src);long offset=0;
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(src)))){
    for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,sequence+1,W))!=null;){
     sequence=f.seq();byte[] raw=f.raw();if(raw[9]==1){var p=(JournalEvent.PlacementCommitted)PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));String id=p.record().key().stableId();
      var value=new CompositeEpoch.Locator(sequence,offset,raw.length,file,sha,CompositeEpoch.semantic(raw));var old=expected.putIfAbsent(id,value);must(old==null||old.semanticSha().equals(value.semanticSha()),"reference stable conflict");}
     offset+=raw.length;
    }
   }
  }
  int count=0;for(var e:CowNativeIndex.all(dir.resolve("locator"),roots.locator()).entrySet()){
   var rows=CowNativeIndex.rows(CowNativeIndex.read(dir.resolve("locator"),e.getValue().sha(),CowNativeIndex.MAX_SHARD),e.getKey());
   for(var row:rows.entrySet()){var want=expected.get(row.getKey());must(want!=null&&want.equals(CompositeEpoch.decode(row.getValue())),"all stable locator rows exact");count++;}
  }
  must(count==expected.size(),"no missing locator");int checked=0;
  for(String key:expected.keySet())if(checked++<12){var p=CompositeEpoch.readStable(dir,s,roots,key);must(p!=null&&p.sequence()==expected.get(key).sequence()&&p.record().key().stableId().equals(key),"actual stable raw frame");}else break;
  return count;
 }
 public static void main(String[]args)throws Exception{
  if(args[0].equals("child")){
   Path dir=Path.of(args[1]),metadata=Path.of(args[2]);try(var s=new IncrementalEpoch.Session(dir,W,R)){s.rollover(n->{if(n.equals(args[3]))Runtime.getRuntime().halt(96);},(p,seg,sha)->CompositeEpoch.prepare(dir,p,seg,sha,metadata));}
   throw new AssertionError("expected halt");
  }
  Path actual=Path.of(args[0]),dir=Path.of(args[1]);Path prefix=actual.resolve("prefix.wal"),tail=actual.resolve("tail.wal"),full=actual.resolve("reference.wal");
  String prefixSha=SealedRegionalWal.sha(prefix),tailSha=SealedRegionalWal.sha(tail),fullSha=SealedRegionalWal.sha(full);
  try(var j=WritableTailSeal.open(actual,W,prefixSha)){must(j.lastSequence()>0,"private active overlay recreated");}
  Path prefixMeta=WritableTailWitness.index(prefix),delta=WritableTailWitness.index(tail),fullMeta=WritableTailWitness.index(full);
  IncrementalEpoch.initialize(dir,W,R);String first,second;long cut,last;
  try(var s=new IncrementalEpoch.Session(dir,W,R)){first=s.tailName();append(s,prefix);cut=s.last();s.rollover(IncrementalEpoch.NONE,(p,seg,sha)->CompositeEpoch.prepare(dir,p,seg,sha,prefixMeta));}
  IncrementalEpoch.Current before;int baseRows,baseIds;try(var s=new IncrementalEpoch.Session(dir,W,R)){
   before=s.current();must(before.sealedFrames()==cut&&s.historicalReads()==0,"initial composite root");
   var r=CompositeEpoch.open(dir,before);baseRows=metadata(dir,r,prefixMeta);baseIds=locators(dir,s,r,List.of(first));second=s.tailName();append(s,tail);last=s.last();
  }
  must(child(dir,delta,"projection-roots-forced")==96,"halt before composite pointer");
  try(var s=new IncrementalEpoch.Session(dir,W,R)){
   must(s.current().equals(before)&&s.tailName().equals(second)&&s.last()==last,"old CURRENT and exact mutable active tail after crash");
   var r=CompositeEpoch.open(dir,s.current());must(metadata(dir,r,prefixMeta)==baseRows&&locators(dir,s,r,List.of(first))==baseIds,"orphan COW roots not selected");
  }
  must(child(dir,delta,"pointer-renamed")==96,"halt after atomic composite switch");
  int allRows,allIds;try(var s=new IncrementalEpoch.Session(dir,W,R)){
   must(s.current().sealedFrames()==last&&s.current().epoch()==2&&s.last()==last&&!s.tailName().equals(second)&&s.historicalReads()==0,"current binds exact new history, metadata and locator");
   var r=CompositeEpoch.open(dir,s.current());allRows=metadata(dir,r,fullMeta);allIds=locators(dir,s,r,List.of(first,second));
   // Old roots remain authenticated and unchanged, independent of newest CURRENT.
   var old=CompositeEpoch.open(dir,before);must(metadata(dir,old,prefixMeta)==baseRows,"old projection root retained");
  }
  must(SealedRegionalWal.sha(dir.resolve(first)).equals(prefixSha)&&SealedRegionalWal.sha(dir.resolve(second)).equals(tailSha)&&SealedRegionalWal.sha(full).equals(fullSha),"original immutable bytes not rewritten");
  System.out.printf(Locale.ROOT,"COMPOSITE_EPOCH_NATIVE_COW_PASS prefix=%d final=%d baseMetadataShards=%d finalMetadataShards=%d baseStableIds=%d finalStableIds=%d oldAndNewRootCrash=true exactNativeMetadata=true exactStableOffsets=true%n",cut,last,baseRows,allRows,baseIds,allIds);
 }
}
