package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.nio.channels.*;
import java.nio.*;
import java.util.*;
public final class EpochPointerWitness {
 static final String W="test|20261231|dimension=0",R="a".repeat(64);
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected refusal");}catch(IOException expected){System.out.println("REFUSED "+expected.getMessage());}}
 static EpochPointer.Current prepare(Path root,int epoch,int cut,int total,String fullSha,long fullBytes)throws IOException{
   Path dir=Files.createDirectory(EpochPointer.epochDir(root,epoch));Path prefix=dir.resolve("prefix.wal"),tail=dir.resolve("tail.wal");
   try(var a=Files.newOutputStream(prefix);var b=Files.newOutputStream(tail)){
    for(int i=1;i<=total;i++){byte[] f=SealedRegionalWalWitness.anchor(i,W,(i%32)*32,-(i%11)*32);(i<=cut?a:b).write(f);}
   }
   var seal=SealedRegionalWal.copyStoppedWal(prefix,dir.resolve("sealed"),W);
   var trust=LazyRegionalTail.build(dir.resolve("sealed"),seal,dir.resolve("catalog"),W);
   return new EpochPointer.Current(epoch,W,R,fullSha,total,fullBytes,trust,SealedRegionalWal.sha(tail),total-cut,Files.size(tail));
 }
 static long verify(Path root,String sha,int epoch,int total)throws IOException{
   try(var opened=EpochPointer.open(root,W,R,sha)){
     must(opened.current().epoch()==epoch&&opened.current().totalFrames()==total,"wrong epoch or count");
     var wanted=RegionalEventRouting.region(W,new ChunkPos(32,-32));var observed=new ArrayList<Long>();
     // This existing scanner locks tail itself, so independently reconstruct the selected history using the authenticated catalog.
     var routes=LazyRegionalTail.routes(EpochPointer.epochDir(root,epoch).resolve("catalog"),opened.root(),wanted);
     var manifest=SealedRegionalWal.open(EpochPointer.epochDir(root,epoch).resolve("sealed"),opened.current().trust().seal());
     for(var route:routes)SealedRegionalWal.scanSegment(EpochPointer.epochDir(root,epoch).resolve("sealed"),manifest,route.index(),f->{if(f.route().requiredRegions().contains(wanted))observed.add(f.seq());});
     opened.tail().scan(opened.root(),wanted,f->observed.add(f.seq()));
     var want=new ArrayList<Long>();for(int i=1;i<=total;i++)if(i%32==1&&i%11==1)want.add((long)i);
     must(observed.equals(want),"exact selected sequence across epoch");
     return observed.size();
   }
 }
 static void child(Path root,Path prepared,String boundary)throws IOException{
   var c=EpochPointer.decode(prepared);
   EpochPointer.publish(root,c,name->{if(name.equals(boundary))Runtime.getRuntime().halt(73);});
 }
 public static void main(String[]args)throws Exception{
   if(args.length==4&&args[0].equals("child")){child(Path.of(args[1]),Path.of(args[2]),args[3]);return;}
   Path work=Files.createDirectory(Path.of(args[0]));int total=4000;Path source=work.resolve("original.wal");
   try(var out=Files.newOutputStream(source)){for(int i=1;i<=total;i++)out.write(SealedRegionalWalWitness.anchor(i,W,(i%32)*32,-(i%11)*32));}
   String sha=SealedRegionalWal.sha(source);long size=Files.size(source);int tested=0;
   for(String phase:new String[]{"epoch-forced","pointer-written","pointer-forced","pointer-renamed","pointer-directory-forced","normal"}){
     Path root=Files.createDirectory(work.resolve(phase));var old=prepare(root,1,1000,total,sha,size);var next=prepare(root,2,3000,total,sha,size);
     EpochPointer.publish(root,old,EpochPointer.NONE);long before=verify(root,sha,1,total);
     Path prepared=root.resolve("prepared");Files.write(prepared,EpochPointer.encode(next));
     String java=Path.of(System.getProperty("java.home"),"bin","java").toString();
     var proc=new ProcessBuilder(java,"-cp",System.getProperty("java.class.path"),EpochPointerWitness.class.getName(),"child",root.toString(),prepared.toString(),phase).inheritIO().start();
     must(proc.waitFor()==(phase.equals("normal")?0:73),"child exit barrier");
     int result=phase.equals("pointer-renamed")||phase.equals("pointer-directory-forced")||phase.equals("normal")?2:1;
     must(verify(root,sha,result,total)==before,"epoch lost selected frames");
     must(Files.exists(EpochPointer.epochDir(root,1).resolve("sealed/manifest.bin")),"prior epoch retired");
     tested++;
     if(phase.equals("normal")){
       refuse(()->EpochPointer.open(root,W,"b".repeat(64),sha));refuse(()->EpochPointer.open(root,W,R,"c".repeat(64)));
       refuse(()->EpochPointer.publish(root,old,EpochPointer.NONE));
       Path c=root.resolve("CURRENT");try(var f=FileChannel.open(c,StandardOpenOption.WRITE)){f.write(ByteBuffer.wrap(new byte[]{0}),0);}
       refuse(()->EpochPointer.open(root,W,R,sha));
     }
   }
   Path corrupt=Files.createDirectory(work.resolve("corrupt-candidate"));var old=prepare(corrupt,1,1000,total,sha,size);var successor=prepare(corrupt,2,3000,total,sha,size);
   EpochPointer.publish(corrupt,old,EpochPointer.NONE);
   Path selected=EpochPointer.epochDir(corrupt,2).resolve("tail.wal");
   try(var f=FileChannel.open(selected,StandardOpenOption.WRITE)){f.write(ByteBuffer.wrap(new byte[]{0}),0);}
   refuse(()->EpochPointer.publish(corrupt,successor,EpochPointer.NONE));verify(corrupt,sha,1,total);
   must(SealedRegionalWal.sha(source).equals(sha),"original unchanged");
   System.out.printf("EPOCH_POINTER_PASS barriers=%d frames=%d bytes=%d sourceSHA=%s priorRetained=true corruptedCandidateRefused=true%n",tested,total,size,sha);
 }
}
