package org.powernukkitx.terra.crosschunk.journal;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;
/** Native selected locator rows only. Exact immutable content authentication,
 * fresh Unix identity per read, bounded independent retained memory. No
 * mutable overlay, arbitrary missing-path, quota, or WAL payload cache. */
final class ImmutableLocatorRows implements AutoCloseable{
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.immutableLocatorRows");
 private static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.immutableLocatorRowsShadow");
 static final long CAP=4L*1024*1024,MAX_RAW=16L*1024;
 private static final int MAX_ENTRIES=128;
 private record CacheKey(Path root,String sha,CowNativeIndex.Key route){}
 private record Stamp(Path file,long offset,long length,long fileBytes,Object dev,Object ino,Object ctime,Object mtime){}
 private record Entry(Stamp stamp,NavigableMap<String,byte[]> rows,long weight){}
 private final LinkedHashMap<CacheKey,Entry> cache=new LinkedHashMap<>(128,.75f,true);
 private final JournalHeapBudget.Lease lease;
 private long weight,hits,misses,shadows;private boolean closed;
 private ImmutableLocatorRows(JournalHeapBudget.Lease lease){this.lease=lease;}
 static ImmutableLocatorRows open()throws IOException{
  try{return new ImmutableLocatorRows(JournalHeapBudget.tryRetainThinEnvelope(CAP));}
  catch(JournalHeapBudget.HeapAdmissionDeniedException denied){return null;}
 }
 static Stamp stamp(Path root,CowNativeIndex.Ref r)throws IOException{
  Path standalone=CowNativeIndex.object(root,r.sha());Path file;long offset,length,fileBytes;
  if(Files.exists(standalone,LinkOption.NOFOLLOW_LINKS)){
   file=standalone;offset=0;length=r.bytes();fileBytes=r.bytes();
  }else{
   var loc=PackedCowObjects.committedLocation(root,r.sha(),r.bytes());if(loc==null)return null;
   file=loc.path();offset=loc.offset();length=loc.length();fileBytes=loc.fileBytes();
  }
  try{
   var a=Files.readAttributes(file,"unix:ino,dev,ctime,lastModifiedTime,size,isRegularFile",LinkOption.NOFOLLOW_LINKS);
   CowNativeIndex.req(Boolean.TRUE.equals(a.get("isRegularFile"))&&a.get("ino")!=null&&a.get("dev")!=null&&a.get("ctime")!=null
       &&((Number)a.get("size")).longValue()==fileBytes&&length==r.bytes()&&offset>=0&&offset<=fileBytes-length,"immutable locator object identity");
   return new Stamp(file.toAbsolutePath().normalize(),offset,length,fileBytes,a.get("dev"),a.get("ino"),a.get("ctime"),a.get("lastModifiedTime"));
  }catch(UnsupportedOperationException unsupported){return null;}
 }
 private byte[] exact(Path root,CowNativeIndex.Ref r,CowNativeIndex.Key k,String wanted)throws IOException{
  byte[] raw=CowNativeIndex.read(root,r.sha(),r.bytes());CowNativeIndex.req(raw.length==r.bytes(),"selected immutable locator shard length");
  return CowNativeIndex.selectedRow(raw,k,wanted);
 }
 synchronized byte[] select(Path root,CowNativeIndex.Ref r,CowNativeIndex.Key k,String wanted)throws IOException{
  if(closed||r.bytes()>MAX_RAW)return exact(root,r,k,wanted);
  CowNativeIndex.req(r.key().equals(k),"immutable selected route");
  CacheKey key=new CacheKey(root.toAbsolutePath().normalize(),r.sha(),k);
  Stamp before=stamp(root,r);if(before==null)return exact(root,r,k,wanted);
  Entry entry=cache.get(key);
  if(entry==null||!entry.stamp().equals(before)){
   if(entry!=null){cache.remove(key);weight-=entry.weight();}
   byte[] raw=CowNativeIndex.read(root,r.sha(),r.bytes());CowNativeIndex.req(raw.length==r.bytes(),"immutable locator bytes");
   var rows=CowNativeIndex.rows(raw,k); // exact full CRC, ordered canonical route, SHA above
   CowNativeIndex.req(before.equals(stamp(root,r)),"locator object changed during authentication");
   long charge=Math.addExact(JournalHeapBudget.estimateWeight(raw.length,4L,32L*1024),Math.multiplyExact((long)rows.size(),256L));
   while(!cache.isEmpty()&&(cache.size()>=MAX_ENTRIES||weight+charge>CAP)){
    var evicted=cache.remove(cache.keySet().iterator().next());weight-=evicted.weight();
   }
   CowNativeIndex.req(charge<=CAP&&weight<=CAP-charge,"immutable locator cache cap");
   entry=new Entry(before,Collections.unmodifiableNavigableMap(rows),charge);cache.put(key,entry);weight+=charge;misses++;
  }else hits++;
  byte[] value=entry.rows().get(wanted),out=value==null?null:value.clone();
  if(!before.equals(stamp(root,r))){var old=cache.remove(key);if(old!=null)weight-=old.weight();throw new IOException("locator object changed during cached selected read");}
  if(SHADOW&&shadows<128){
   CowNativeIndex.req(Arrays.equals(out,exact(root,r,k,wanted)),"immutable locator rows exact shadow mismatch");shadows++;
  }
  long n=hits+misses;if(n<=8||(n&4095)==0||(SHADOW&&n==128))System.out.printf("P121_IMMUTABLE_LOCATOR_ROWS n=%d hits=%d misses=%d entries=%d weight=%d shadows=%d%n",n,hits,misses,cache.size(),weight,shadows);
  return out;
 }
 synchronized long hits(){return hits;}synchronized long misses(){return misses;}
 synchronized int entries(){return cache.size();}
 @Override public synchronized void close(){if(!closed){closed=true;cache.clear();weight=0;lease.close();}}
}
