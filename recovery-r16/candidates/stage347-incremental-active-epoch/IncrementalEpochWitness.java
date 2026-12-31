package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.*;
import java.io.IOException;
public final class IncrementalEpochWitness {
 static final String WORLD="test|20261231|dimension=0",RECEIPT="a".repeat(64);
 static final String[] BARRIERS={"new-page-root-forced","new-tail-forced","pointer-written","pointer-forced","pointer-renamed","pointer-directory-forced"};
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected refusal");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static byte[] frame(long sequence)throws IOException{
  int k=Math.toIntExact(sequence);var a=new ChunkPos(k,-k);
  if(k%3==0)return SyntheticTailInput.frame(new JournalEvent.AnchorStarted(sequence,WORLD,a));
  if(k%3==1)return SyntheticTailInput.frame(new JournalEvent.AnchorCompleted(sequence,WORLD,a));
  var key=new PlacementKey(WORLD,20261231L,a,"rollover_fixture","native_frame",k*16,66,-k*16,0,k);
  return SyntheticTailInput.frame(new JournalEvent.PlacementCommitted(sequence,new PlacementRecord(key,List.of(new BlockWrite(k*16,66,-k*16,0,new byte[]{1,2,3,(byte)k})))));
 }
 record Fingerprint(String sha,long bytes,Object fileKey){}
 static Fingerprint finger(Path f)throws IOException{return new Fingerprint(SealedRegionalWal.sha(f),Files.size(f),Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey());}
 static int child(Path root,String barrier)throws Exception{
  String java=Path.of(System.getProperty("java.home"),"bin","java").toString();
  return new ProcessBuilder(java,"-Xmx256m","-cp",System.getProperty("java.class.path"),IncrementalEpochWitness.class.getName(),"child",root.toString(),barrier).inheritIO().start().waitFor();
 }
 public static void main(String[]args)throws Exception{
  if(args[0].equals("child")){
   try(var s=new IncrementalEpoch.Session(Path.of(args[1]),WORLD,RECEIPT)){s.rollover(n->{if(n.equals(args[2]))Runtime.getRuntime().halt(96);});}
   throw new AssertionError("expected child halt");
  }
  Path root=Path.of(args[0]);IncrementalEpoch.initialize(root,WORLD,RECEIPT);long last=0;
  var preserved=new LinkedHashMap<String,Fingerprint>();
  for(int epoch=0;epoch<35;epoch++){
   try(var s=new IncrementalEpoch.Session(root,WORLD,RECEIPT)){
    must(s.epoch()==epoch&&s.last()==last&&s.historicalReads()==0,"bounded startup");
    if(epoch==0){refuse(()->{try(var other=new IncrementalEpoch.Session(root,WORLD,RECEIPT)){}});refuse(()->s.append(new byte[8*1024*1024+1]));refuse(()->s.append(frame(2)));}
    for(int k=0;k<128;k++)s.append(frame(++last));
    String name=s.tailName();var f=finger(root.resolve(name));s.rollover(IncrementalEpoch.NONE);preserved.put(name,f);
    must(f.equals(finger(root.resolve(name))),"rollover rewrote active bytes");
    long next=last+1;refuse(()->s.append(frame(next)));
   }
  }
  int crashes=0;for(String barrier:BARRIERS){
   long epoch;String before;Fingerprint sealed;
   try(var s=new IncrementalEpoch.Session(root,WORLD,RECEIPT)){
    epoch=s.epoch();before=s.tailName();for(int i=0;i<10;i++)s.append(frame(++last));sealed=finger(root.resolve(before));
   }
   must(child(root,barrier)==96,"halt "+barrier);boolean switched=barrier.equals("pointer-renamed")||barrier.equals("pointer-directory-forced");
   try(var s=new IncrementalEpoch.Session(root,WORLD,RECEIPT)){
    must(s.last()==last&&s.epoch()==epoch+(switched?1:0)&&s.historicalReads()==0,"exact current authority after "+barrier);
    must(sealed.equals(finger(root.resolve(before))),"pre-halt durable tail changed");
    if(switched){
     must(!s.tailName().equals(before),"old tail still writable after CURRENT switch");preserved.put(before,sealed);
    }else{
     must(s.tailName().equals(before),"orphan candidate selected");
     s.append(frame(++last));var f=finger(root.resolve(before));s.rollover(IncrementalEpoch.NONE);preserved.put(before,f);
    }
   }crashes++;
  }
  long start=System.nanoTime();try(var s=new IncrementalEpoch.Session(root,WORLD,RECEIPT)){
   double openMs=(System.nanoTime()-start)/1e6;must(s.pages()>=2&&s.last()==last&&s.historicalReads()==0,"multiple immutable page lookup");
   for(long q:new long[]{1,128,129,4096,4097,last-2,last})must(Arrays.equals(s.read(q),frame(q)),"historic sequence "+q);
   must(s.historicalReads()==7,"bounded selected history reads");
   System.out.printf(Locale.ROOT,"INCREMENTAL_EPOCH_OPEN pages=%d epochs=%d sequence=%d ms=%.3f selectedHistoricalReads=%d%n",s.pages(),s.epoch(),last,openMs,s.historicalReads());
  }
  for(var e:preserved.entrySet())must(e.getValue().equals(finger(root.resolve(e.getKey()))),"historic bytes/inode changed "+e.getKey());
  refuse(()->{try(var s=new IncrementalEpoch.Session(root,WORLD,"b".repeat(64))){}});
  String oldest=preserved.firstEntry().getKey();Path old=root.resolve(oldest);byte[] exact=Files.readAllBytes(old),bad=exact.clone();bad[bad.length/2]^=1;Files.write(old,bad,StandardOpenOption.TRUNCATE_EXISTING);
  try(var s=new IncrementalEpoch.Session(root,WORLD,RECEIPT)){must(s.historicalReads()==0,"boot touched historical payload");refuse(()->s.read(1));}
  Files.write(old,exact,StandardOpenOption.TRUNCATE_EXISTING);
  must(finger(old).equals(preserved.get(oldest)),"test history restoration");
  System.out.printf(Locale.ROOT,"INCREMENTAL_EPOCH_NATIVE_FRAME_PASS frames=%d historicSegments=%d haltedBoundaries=%d previousBytesAndInodesPreserved=true lazyCorruptionRefused=true%n",last,preserved.size(),crashes);
 }
}
