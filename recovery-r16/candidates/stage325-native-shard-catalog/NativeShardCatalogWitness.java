package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;
public final class NativeShardCatalogWitness {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected refusal");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 public static void main(String[]args)throws Exception{
  Path wal=Path.of(args[0]),source=Path.of(args[1]),root=Path.of(args[2]);String world=args[3];String sha=SealedRegionalWal.sha(wal);long bytes=Files.size(wal),frames=0;
  try(var authority=FileChannel.open(wal,StandardOpenOption.READ,StandardOpenOption.WRITE);var lock=authority.tryLock()){
   must(lock!=null&&lock.isValid()&&!lock.isShared(),"exclusive stopped source lock");
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){while(SealedRegionalWal.next(in,frames+1,world)!=null)frames++;}
   var identity=new NativeShardCatalog.Identity(world,sha,frames,bytes);long start=System.nanoTime();var built=NativeShardCatalog.build(source,root,identity);double buildMs=(System.nanoTime()-start)/1e6;
   start=System.nanoTime();var opened=NativeShardCatalog.open(root,built.trust());double rootMs=(System.nanoTime()-start)/1e6;
   var samples=built.samples();must(samples.size()>=2,"actual native shard samples");
   int count=0;
   try(var nativeIndex=new JournalShardedIndex(root.resolve("shards"))){
    for(var s:samples){
     byte[] nativeValue=nativeIndex.get(s.family(),s.key()),lazy=NativeShardCatalog.get(root,opened,s.family(),s.key());
     must(nativeValue!=null&&Arrays.equals(nativeValue,lazy),"derived native shard bytes differ");
     String missing=s.key()+"/absent-explicit-20261231";must(Arrays.equals(nativeIndex.get(s.family(),missing),NativeShardCatalog.get(root,opened,s.family(),missing)),"missing key behavior");count+=2;
    }
   }
   refuse(()->NativeShardCatalog.open(root,new NativeShardCatalog.Trust("0".repeat(64),identity,built.trust().shardBytes(),built.trust().shardCount())));
   var a=samples.getFirst();var b=samples.stream().filter(x->!x.family().equals(a.family())||x.shard()!=a.shard()).findFirst().orElseThrow();
   Path moved=NativeShardCatalog.path(root.resolve("shards"),b.family(),b.shard()),bak=root.resolve("unrelated.bak");
   Files.move(moved,bak);
   try{var lazy=NativeShardCatalog.open(root,built.trust());must(NativeShardCatalog.get(root,lazy,a.family(),a.key())!=null,"unrelated missing shard touched");refuse(()->NativeShardCatalog.get(root,lazy,b.family(),b.key()));}
   finally{Files.move(bak,moved);}
   Path corrupt=NativeShardCatalog.path(root.resolve("shards"),a.family(),a.shard());
   try(var f=FileChannel.open(corrupt,StandardOpenOption.WRITE)){f.write(ByteBuffer.wrap(new byte[]{0}),0);}
   refuse(()->NativeShardCatalog.get(root,opened,a.family(),a.key()));
   // Original native files and WAL remain untouched.
   must(SealedRegionalWal.sha(wal).equals(sha)&&authority.size()==bytes,"native source WAL changed");
   must(Files.isRegularFile(NativeShardCatalog.path(source,a.family(),a.shard())),"source shard removed");
   System.out.printf(Locale.ROOT,"NATIVE_SHARD_CATALOG_PASS walFrames=%d shardCount=%d shardBytes=%d rootBytes=%d rootOpenMs=%.3f offlineBuildMs=%.3f exactQueries=%d missing/corruption/root refused sourceSHA=%s%n",frames,built.trust().shardCount(),built.trust().shardBytes(),Files.size(root.resolve("root.bin")),rootMs,buildMs,count,sha);
  }
 }
}
