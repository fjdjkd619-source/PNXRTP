package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;

public final class WritableTailWitness {
 static final String WORLD="test|20261231|dimension=0";
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected refusal");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static Path index(Path wal){Path r=Path.of(wal+".indexes");return Files.isDirectory(r.resolve(".ready"))?r.resolve(".ready"):r;}
 static PlacementRecord record(int n){
  int x=n==2?1600:15,z=n==2?1600:0;
  var anchor=ChunkPos.fromBlock(x,z);var k=new PlacementKey(WORLD,20261231L,anchor,"fixture_write","sealed_tail",x,66,z,0,n);
  byte[] b=new byte[32];Arrays.fill(b,(byte)n);
  return new PlacementRecord(k,List.of(new BlockWrite(x,66,z,0,b),new BlockWrite(x+1,67,z,0,b)));
 }
 static void concat(Path prefix,Path tail,Path dest)throws IOException{
  try(var out=Files.newOutputStream(dest,StandardOpenOption.CREATE_NEW)){Files.copy(prefix,out);Files.copy(tail,out);}
 }
 static void mainChild(Path root,String sha)throws IOException{
  try(var j=WritableTailSeal.open(root,WORLD,sha)){
   j.appendPlacement(record(3));throw new AssertionError("expected forced halt after WAL");
  }
 }
 static void parity(PlacementJournal a,PlacementJournal b,Set<ChunkPos> targets)throws IOException{
  var x=a.stats();var y=b.stats();
  must(x.walBytes()==y.walBytes()&&x.eventCount()==y.eventCount()&&x.placementCount()==y.placementCount()&&x.startedAnchorCount()==y.startedAnchorCount()&&x.completedAnchorCount()==y.completedAnchorCount()&&x.appliedChunkCount()==y.appliedChunkCount()&&x.lastSequence()==y.lastSequence(),"exact mounted native counters");
  for(var t:targets){
   must(a.placementsFor(t).equals(b.placementsFor(t)),"placement list "+t);
   String d=a.placementDigestFor(t);must(d.equals(b.placementDigestFor(t)),"digest "+t);
   must(a.isChunkApplied(WORLD,t,d)==b.isChunkApplied(WORLD,t,d),"ACK "+t);
   must(a.isAnchorStarted(WORLD,t)==b.isAnchorStarted(WORLD,t)&&a.isAnchorCompleted(WORLD,t)==b.isAnchorCompleted(WORLD,t),"anchor "+t);
  }
 }
 public static void main(String[]args)throws Exception{
  if(args[0].equals("child")){mainChild(Path.of(args[1]),args[2]);return;}
  Path original=Path.of(args[0]),root=Files.createDirectory(Path.of(args[1])),prefix=root.resolve("prefix.wal"),tail=root.resolve("tail.wal");
  String originalSha=SealedRegionalWal.sha(original);long size=Files.size(original),off=0,seq=0,cut=0;PlacementRecord first=null;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(original)));var a=Files.newOutputStream(prefix);var b=Files.newOutputStream(tail)){
   for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,seq+1,WORLD))!=null;){
    seq++;byte[] raw=f.raw();
    if(off+raw.length<=size-1048576){
     a.write(raw);cut++;
     if(first==null&&PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4)) instanceof JournalEvent.PlacementCommitted p)first=p.record();
    }else b.write(raw);
    off+=raw.length;
   }
  }
  must(cut>0&&cut<seq&&first!=null,"split and prefix record");
  Path split=root.resolve("initial-check.wal");concat(prefix,tail,split);must(SealedRegionalWal.sha(split).equals(originalSha),"exact initial authority");Files.delete(split);
  String prefixSha=SealedRegionalWal.sha(prefix);
  PlacementJournal.PrefixState state;try(var j=new PlacementJournal(prefix)){state=j.readOnlyPrefixStateForTest();must(state.sequence()==cut,"prefix state");}
  var catalog=NativeShardCatalog.build(index(prefix),root.resolve("catalog"),new NativeShardCatalog.Identity(WORLD,prefixSha,cut,Files.size(prefix)));
  var t=catalog.trust();WritableTailSeal.publish(root,new WritableTailSeal.Seal(WORLD,t.rootSha(),prefixSha,Files.size(prefix),t.shardBytes(),t.shardCount(),state));
  String sealSha=SealedRegionalWal.sha(root.resolve("SEALED"));
  var targets=new TreeSet<ChunkPos>();targets.addAll(first.targetChunks());targets.addAll(record(1).targetChunks());targets.addAll(record(2).targetChunks());targets.addAll(record(3).targetChunks());
  long initialTail=Files.size(tail);long last;
  try(var j=WritableTailSeal.open(root,WORLD,prefixSha)){
   long originalSequence=j.lastSequence();must(originalSequence==seq,"mounted starting watermark");
   long old=j.appendPlacement(first);must(old<=cut&&j.lastSequence()==seq&&Files.size(tail)==initialTail,"cross-prefix duplicate idempotence");
   for(int k=1;k<=2;k++){
    var p=record(k);j.appendAnchorStarted(WORLD,p.key().anchor());long s=j.appendPlacement(p);must(s>seq&&j.appendPlacement(p)==s,"fresh tail and duplicate");
    j.appendAnchorCompleted(WORLD,p.key().anchor());
    for(var target:p.targetChunks())j.appendChunkApplied(WORLD,target,j.placementDigestFor(target));
   }
   refuse(()->j.compact());refuse(()->j.writeCheckpoint(root.resolve("denied.checkpoint")));refuse(()->j.checkpointSnapshot());last=j.lastSequence();
  }
  long beforeCrash=Files.size(tail);String java=Path.of(System.getProperty("java.home"),"bin","java").toString();
  var child=new ProcessBuilder(java,"-XX:ActiveProcessorCount=3","-Xms512m","-Xmx2560m","-Dpnxterra.fixture.haltAfterTailForce=true","-cp",System.getProperty("java.class.path"),WritableTailWitness.class.getName(),"child",root.toString(),prefixSha).inheritIO().start();
  must(child.waitFor()==97&&Files.size(tail)>beforeCrash,"child halt after native force");
  long goodSize=Files.size(tail);byte[] good=Files.readAllBytes(tail);
  try(var j=WritableTailSeal.open(root,WORLD,prefixSha)){
   must(j.lastSequence()==last+1&&j.placementsFor(record(3).key().anchor()).contains(record(3)),"forced frame survived before derived publication");
   must(j.appendPlacement(record(3))==last+1&&Files.size(tail)==goodSize,"crash retry duplicate");
  }
  // Model a physically incomplete frame, not a valid frame with a corrupt checksum.
  try(var f=FileChannel.open(tail,StandardOpenOption.WRITE,StandardOpenOption.APPEND)){f.write(ByteBuffer.allocate(4).putInt(0x50584a31).flip());f.force(true);}
  try(var j=WritableTailSeal.open(root,WORLD,prefixSha)){must(j.stats().recoveredTailBytes()==4&&j.lastSequence()==last+1,"torn suffix recovered");}
  must(Arrays.equals(good,Files.readAllBytes(tail)),"only torn suffix removed");
  Path full=root.resolve("reference.wal");concat(prefix,tail,full);
  try(var j=WritableTailSeal.open(root,WORLD,prefixSha);var reference=new PlacementJournal(full)){parity(j,reference,targets);}
  byte[] bad=SyntheticTailInput.frame(new JournalEvent.AnchorStarted(last+2,WORLD,new ChunkPos(101,101)));bad[bad.length-1]^=1;
  Files.write(tail,bad,StandardOpenOption.APPEND);String badSha=SealedRegionalWal.sha(tail);
  refuse(()->{try(var j=WritableTailSeal.open(root,WORLD,prefixSha)){}});must(SealedRegionalWal.sha(tail).equals(badSha),"complete corruption not silently removed");
  Files.write(tail,good,StandardOpenOption.TRUNCATE_EXISTING);
  refuse(()->{try(var j=WritableTailSeal.open(root,WORLD,"0".repeat(64))){}});
  byte[] seal=Files.readAllBytes(root.resolve("SEALED"));byte[] changed=seal.clone();changed[changed.length-1]^=1;Files.write(root.resolve("SEALED"),changed,StandardOpenOption.TRUNCATE_EXISTING);
  refuse(()->{try(var j=WritableTailSeal.open(root,WORLD,prefixSha)){}});
  Files.write(root.resolve("SEALED"),seal,StandardOpenOption.TRUNCATE_EXISTING);
  must(SealedRegionalWal.sha(original).equals(originalSha)&&SealedRegionalWal.sha(prefix).equals(prefixSha)&&SealedRegionalWal.sha(root.resolve("SEALED")).equals(sealSha),"immutable prefix and identity preserved");
  System.out.printf(Locale.ROOT,"NATIVE_WRITABLE_TAIL_FIXTURE_PASS prefix=%d initial=%d final=%d exactTargets=%d crashAfterForce=true tornBytes=4 crcRefused=true wrongSealRefused=true prefixUnchanged=true%n",cut,seq,last+1,targets.size());
 }
}
