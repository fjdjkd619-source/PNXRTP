package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.channels.*;import java.nio.file.*;import java.util.*;

public final class ValidatedTailIndexWitness {
 static void must(boolean v,String msg){if(!v)throw new AssertionError(msg);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected fail closed");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static void synthetic(Path root)throws IOException{
  Files.createDirectory(root);String w="test|7|dimension=0";Path prefix=root.resolve("prefix.wal"),tail=root.resolve("tail.wal");
  try(var out=Files.newOutputStream(prefix)){for(int i=1;i<=16000;i++)out.write(SealedRegionalWalWitness.anchor(i,w,(i-8000)*32,-1));}
  try(var out=Files.newOutputStream(tail)){for(int i=16001;i<=20000;i++)out.write(SealedRegionalWalWitness.anchor(i,w,(i==20000?-7999:i-8000)*32,-1));}
  Path sealed=root.resolve("sealed"),cat=root.resolve("catalog");var seal=SealedRegionalWal.copyStoppedWal(prefix,sealed,w);
  var trust=LazyRegionalTail.build(sealed,seal,cat,w);var open=LazyRegionalTail.open(cat,trust);
  var wanted=RegionalEventRouting.region(w,new ChunkPos(-7999*32,-1));var got=new ArrayList<Long>();
  var stats=LazyRegionalTail.scan(sealed,cat,open,tail,wanted,f->got.add(f.seq()));
  must(got.equals(List.of(1L,20000L))&&stats.historicSegments()==1&&stats.pages()==1&&stats.tailFrames()==4000,"selected exact prefix plus tail");
  try(var idx=ValidatedTailIndex.open(tail,open)){
   var selected=new ArrayList<Long>();must(idx.scan(open,wanted,f->selected.add(f.seq()))==1&&selected.equals(List.of(20000L)),"tail selected exact");
   must(idx.frames()==4000&&idx.bytes()==Files.size(tail)&&idx.sha().equals(SealedRegionalWal.sha(tail)),"once-validated tail identity");
   refuse(()->ValidatedTailIndex.open(tail,open));
   refuse(()->idx.scan(new LazyRegionalTail.Open(new LazyRegionalTail.Trust("0".repeat(64),seal,w),open.pages()),wanted,f->{}));
   selected.clear();idx.scan(open,wanted,f->{selected.add(f.seq());Arrays.fill(f.raw(),(byte)0);});
   selected.clear();idx.scan(open,wanted,f->selected.add(f.seq()));must(selected.equals(List.of(20000L)),"consumer cannot mutate retained bytes");
   System.out.printf("VALIDATED_TAIL_SYNTHETIC_PASS frames=%d bytes=%d regions=%d exact selected replay, lock/root/mutation tests%n",idx.frames(),idx.bytes(),idx.regions());
  }
  var manifest=SealedRegionalWal.open(sealed,seal);
  var other=manifest.segments().getLast().regions().first();must(!other.equals(wanted),"unrelated region");
  Path unrelated=SealedRegionalWal.segmentPath(sealed,manifest.segments().size()-1),backup=root.resolve("unrelated.backup");
  Files.move(unrelated,backup);
  var lazy=LazyRegionalTail.open(cat,trust);must(lazy.pages().size()==256,"root opens without historical directory checks");
  got.clear();LazyRegionalTail.scan(sealed,cat,lazy,tail,wanted,f->got.add(f.seq()));must(got.equals(List.of(1L,20000L)),"unrelated missing segment is never scanned");
  refuse(()->LazyRegionalTail.scan(sealed,cat,lazy,tail,other,f->{}));Files.move(backup,unrelated);
  refuse(()->LazyRegionalTail.open(cat,new LazyRegionalTail.Trust("0".repeat(64),seal,w)));
  refuse(()->LazyRegionalTail.scan(sealed,cat,lazy,tail,new RegionalEventRouting.Region("other",0,0),f->{}));
  byte[] data=Files.readAllBytes(tail);Path torn=root.resolve("torn.wal");Files.write(torn,Arrays.copyOf(data,data.length-1));
  refuse(()->LazyRegionalTail.scan(sealed,cat,lazy,torn,wanted,f->{}));refuse(()->ValidatedTailIndex.open(torn,lazy));
  Path gap=root.resolve("gap.wal");Files.write(gap,SealedRegionalWalWitness.anchor(16002,w,0,0));
  refuse(()->LazyRegionalTail.scan(sealed,cat,lazy,gap,wanted,f->{}));refuse(()->ValidatedTailIndex.open(gap,lazy));
  Path oversize=root.resolve("oversize.wal");try(var channel=FileChannel.open(oversize,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE)){channel.position(LazyRegionalTail.MAX_TAIL);channel.write(ByteBuffer.wrap(new byte[]{1}));}
  refuse(()->LazyRegionalTail.scan(sealed,cat,lazy,oversize,wanted,f->{}));refuse(()->ValidatedTailIndex.open(oversize,lazy));
  Path page=LazyRegionalTail.page(cat,LazyRegionalTail.bucket(wanted.x(),wanted.z()));
  try(var ch=FileChannel.open(page,StandardOpenOption.WRITE)){ch.write(ByteBuffer.wrap(new byte[]{0}),0);}
  refuse(()->LazyRegionalTail.scan(sealed,cat,lazy,tail,wanted,f->{}));
  must(SealedRegionalWal.sha(prefix).equals(seal.sourceSha()),"original sealed prefix changed");
  System.out.printf("LAZY_TAIL_SYNTHETIC_PASS prefixFrames=16000 tailFrames=4000 rootBytes=%d selectedSegments=%d pages=%d selectedFrames=%d missing/corrupt/gap/torn/oversize negatives%n",Files.size(cat.resolve("root.bin")),stats.historicSegments(),stats.pages(),stats.selected());
 }
 static void actual(Path source,Path root,String world)throws IOException{
  Files.createDirectory(root);String original=SealedRegionalWal.sha(source);long size=Files.size(source);must(size>1048576,"native witness too small");
  Path prefix=root.resolve("prefix.wal"),tail=root.resolve("tail.wal");long seq=0,bytes=0,pre=0,tailFrames=0,placements=0;
  var expected=new TreeMap<RegionalEventRouting.Region,Long>();var expectedTail=new TreeMap<RegionalEventRouting.Region,List<Long>>();
  try(var guard=FileChannel.open(source,StandardOpenOption.READ,StandardOpenOption.WRITE);var lock=guard.tryLock()){
   must(lock!=null&&lock.isValid()&&!lock.isShared(),"stopped input lock");
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(source)));var a=Files.newOutputStream(prefix);var b=Files.newOutputStream(tail)){
    for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,seq+1,world))!=null;){
     seq++;if(f.raw()[9]==1)placements++;
     if(bytes+f.raw().length<=size-1048576){a.write(f.raw());pre++;}else{b.write(f.raw());tailFrames++;for(var reg:f.route().requiredRegions())expectedTail.computeIfAbsent(reg,k->new ArrayList<>()).add(f.seq());}
     bytes+=f.raw().length;for(var region:f.route().requiredRegions())expected.merge(region,1L,Long::sum);
    }
   }
  }
  must(bytes==size&&pre>0&&tailFrames>0&&placements>0,"complete native split");
  var reconstructed=SealedRegionalWal.digest();
  for(Path p:List.of(prefix,tail))try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)reconstructed.update(b,0,n);}
  must(SealedRegionalWal.hex(reconstructed.digest()).equals(original),"prefix+tail bytes differ");
  Path sealed=root.resolve("sealed"),catalog=root.resolve("catalog");var id=SealedRegionalWal.copyStoppedWal(prefix,sealed,world);
  var trust=LazyRegionalTail.build(sealed,id,catalog,world);long time=System.nanoTime();
  var lazy=LazyRegionalTail.open(catalog,trust);double ms=(System.nanoTime()-time)/1e6;
  int checked=0;long opened=0;for(var e:expected.entrySet()){
    if(checked==8)break;long[] got={0};var stats=LazyRegionalTail.scan(sealed,catalog,lazy,tail,e.getKey(),f->got[0]++);
    must(got[0]==e.getValue()&&stats.tailFrames()==tailFrames,"native region coverage");opened+=stats.historicSegments();checked++;
  }
  long t=System.nanoTime();
  try(var idx=ValidatedTailIndex.open(tail,lazy)){
   double loadMs=(System.nanoTime()-t)/1e6;
   must(idx.frames()==tailFrames&&idx.regions()==expectedTail.size()&&idx.sha().equals(SealedRegionalWal.sha(tail)),"native tail identity");
   for(var region:expected.keySet()){
    var got=new ArrayList<Long>();long count=idx.scan(lazy,region,f->got.add(f.seq()));var want=expectedTail.getOrDefault(region,List.of());
    must(count==want.size()&&got.equals(want),"native tail exact regional sequence");
   }
   System.out.printf(Locale.ROOT,"VALIDATED_TAIL_ACTUAL_PASS frames=%d bytes=%d regions=%d loadMs=%.3f checkedRegions=%d exact chronological reuse%n",idx.frames(),idx.bytes(),idx.regions(),loadMs,expected.size());
  }
  must(SealedRegionalWal.sha(source).equals(original),"native authority changed");
  System.out.printf(Locale.ROOT,"LAZY_TAIL_ACTUAL_PASS frames=%d placements=%d prefix=%d tail=%d tailBytes=%d rootBytes=%d openMs=%.3f checkedRegions=%d selectedSegmentOpens=%d sourceSHA=%s rootSHA=%s%n",seq,placements,pre,tailFrames,Files.size(tail),Files.size(catalog.resolve("root.bin")),ms,checked,opened,original,trust.catalogSha());
 }
 public static void main(String[] args)throws Exception{synthetic(Path.of(args[0]));if(args.length==4)actual(Path.of(args[1]),Path.of(args[2]),args[3]);}
}
