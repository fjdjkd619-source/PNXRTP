package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Native snapshot metadata in content-addressed shard objects and fixed
 * hash-bucket pages. Only overlay-touched shards/pages are republished.
 * No authoritative WAL retirement, no production migration. */
final class CowNativeIndex {
 static final int MAGIC=0x50584a49,ROOT=0x50584352,PAGE=0x50584350,BUCKETS=256;
 static final long MAX_SHARD=80L*1024*1024,MAX_TOTAL=320L*1024*1024;
 static final int MAX_PAGE=8*1024*1024;
 record Identity(String world,String receipt,long sequence,String walRoot){}
 record Key(String family,int shard)implements Comparable<Key>{public int compareTo(Key b){int n=family.compareTo(b.family);return n==0?Integer.compare(shard,b.shard):n;}}
 record Ref(Key key,long bytes,String sha,byte[] filter){
  Ref(Key key,long bytes,String sha){this(key,bytes,sha,null);}
  Ref{if(filter!=null&&(filter.length!=LocatorBloom.BYTES||!key.family().equals("stable-locators")))throw new IllegalArgumentException("native locator filter size/family");filter=filter==null?null:filter.clone();}
  public byte[] filter(){return filter==null?null:filter.clone();}
 }
 static final boolean BLOOM=Boolean.getBoolean("pnxterra.fixture.locatorBloom"),BLOOM_SHADOW=Boolean.getBoolean("pnxterra.fixture.locatorBloomShadow");
 private static final java.util.concurrent.atomic.AtomicLong BLOOM_NEGATIVES=new java.util.concurrent.atomic.AtomicLong(),BLOOM_MATCHES=new java.util.concurrent.atomic.AtomicLong();
 static Ref reference(Key key,long bytes,String sha,Collection<String> keys){return new Ref(key,bytes,sha,BLOOM&&key.family().equals("stable-locators")?LocatorBloom.build(keys):null);}
 record Trust(String sha,Identity id,int shards,long bytes){}
 record Open(Trust trust,List<String> pages){}
 record Result(Trust trust,int changedShards,int changedPages,int reusedPages){}
 static void req(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static String sha(byte[] b){return SealedRegionalWal.hex(SealedRegionalWal.digest().digest(b));}
 static String hash(String v)throws IOException{req(v!=null&&v.matches("[0-9a-f]{64}"),"digest");return v;}
 static String family(String s)throws IOException{req(s!=null&&s.matches("[a-z][a-z0-9_-]{0,31}"),"family");return s;}
 static Path object(Path root,String h)throws IOException{return root.resolve("objects").resolve(hash(h).substring(0,2)).resolve(h+".bin");}
 static String publish(Path root,byte[] raw)throws IOException{
  String h=sha(raw);Path dest=object(root,h);
  if(Files.exists(dest,LinkOption.NOFOLLOW_LINKS)){req(Files.isRegularFile(dest,LinkOption.NOFOLLOW_LINKS)&&Files.size(dest)==raw.length&&SealedRegionalWal.sha(dest).equals(h),"content-address collision");return h;}
  if(PackedCowObjects.canPack(raw))return PackedCowObjects.publish(root,h,raw);
  Files.createDirectories(dest.getParent());
  Path tmp=Files.createTempFile(dest.getParent(),"object-",".tmp");
  try(var budget=EpochPublicationBudget.reserve(dest,raw.length,true)){Files.write(tmp,raw,StandardOpenOption.TRUNCATE_EXISTING);try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){c.force(true);}
   Files.move(tmp,dest,StandardCopyOption.ATOMIC_MOVE);SealedRegionalWal.forceDirectory(dest.getParent());SealedRegionalWal.forceDirectory(dest.getParent().getParent());budget.commit();
  }finally{Files.deleteIfExists(tmp);}return h;
 }
 static byte[] read(Path root,String h,long limit)throws IOException{
  Path p=object(root,h);
  if(!Files.exists(p,LinkOption.NOFOLLOW_LINKS)){byte[] raw=PackedCowObjects.read(root,h,limit);req(raw!=null,"object missing from packed store");return raw;}
  req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)<=limit,"object missing or bound");
  byte[] raw=Files.readAllBytes(p);req(raw.length<=limit&&sha(raw).equals(h),"object SHA");return raw;
 }
 static String utf(byte[] b)throws IOException{return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(b)).toString();}
 static TreeMap<String,byte[]> rows(byte[] raw,Key key)throws IOException{
  req(raw.length>=20&&raw.length<=MAX_SHARD,"native shard bounds");var crc=new CRC32C();crc.update(raw,0,raw.length-4);
  req((int)crc.getValue()==ByteBuffer.wrap(raw,raw.length-4,4).getInt(),"native shard CRC");
  var map=new TreeMap<String,byte[]>();
  try(var in=new DataInputStream(new ByteArrayInputStream(raw,0,raw.length-4))){
   req(in.readInt()==MAGIC&&in.readInt()==1,"native shard header");int n=in.readInt(),payload=in.readInt();req(n>=0&&n<=4096&&payload==raw.length-20,"native shard counts");
   String prior=null;for(int i=0;i<n;i++){
    int kl=in.readInt(),vl=in.readInt();req(kl>0&&kl<=4096&&vl>=0&&vl<=64*1024*1024&&kl+(long)vl<=in.available(),"native row bounds");
    String k=utf(in.readNBytes(kl));req(NativeShardCatalog.shard(key.family(),k)==key.shard()&&(prior==null||prior.compareTo(k)<0),"native row sorted route");
    map.put(k,in.readNBytes(vl));prior=k;
   }req(in.read()==-1,"native shard trailing");
  }return map;
 }
 static byte[] encodeRows(TreeMap<String,byte[]> rows,Key key)throws IOException{
  req(rows.size()<=4096,"combined shard entry quota");long size=20;
  for(var e:rows.entrySet()){byte[] k=e.getKey().getBytes(StandardCharsets.UTF_8);req(NativeShardCatalog.shard(key.family(),e.getKey())==key.shard()&&k.length>0&&k.length<=4096&&e.getValue().length<=64*1024*1024,"combined row bounds");size+=8L+k.length+e.getValue().length;}
  req(size<=MAX_SHARD,"combined shard byte quota");var b=ByteBuffer.allocate((int)size);
  b.putInt(MAGIC).putInt(1).putInt(rows.size()).putInt((int)size-20);
  for(var e:rows.entrySet()){byte[] k=e.getKey().getBytes(StandardCharsets.UTF_8);b.putInt(k.length).putInt(e.getValue().length).put(k).put(e.getValue());}
  var crc=new CRC32C();crc.update(b.array(),0,b.position());b.putInt((int)crc.getValue());return b.array();
 }
 static Map<Key,Path> files(Path dir)throws IOException{
  req(Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS),"native index directory");var result=new TreeMap<Key,Path>();
  try(var stream=Files.walk(dir)){for(var it=stream.iterator();it.hasNext();){
   Path p=it.next();if(p.equals(dir))continue;Path r=dir.relativize(p);
   if(Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)){req(r.getNameCount()<=2,"native directory depth");continue;}
   req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&r.getNameCount()==3,"native shard path");
   String f=family(r.getName(0).toString()),hi=r.getName(1).toString(),lo=r.getName(2).toString();
   req(hi.matches("0[0-9a-f]")&&lo.matches("[0-9a-f]{2}\\.idx"),"shard filename");
   Key key=new Key(f,(Integer.parseInt(hi,16)<<8)+Integer.parseInt(lo.substring(0,2),16));req(result.put(key,p)==null,"duplicate shard");
  }}return result;
 }
 static byte[] rootBytes(Identity id,int n,long bytes,List<String> pages)throws IOException{
  req(n>=0&&n<=65536&&bytes>=0&&bytes<=MAX_TOTAL&&id.sequence()>=0&&pages.size()==BUCKETS,"root quota");var b=new ByteArrayOutputStream();
  try(var o=new DataOutputStream(b)){o.writeInt(ROOT);o.writeInt(1);o.writeUTF(id.world());o.writeUTF(hash(id.receipt()));o.writeLong(id.sequence());o.writeUTF(hash(id.walRoot()));o.writeInt(n);o.writeLong(bytes);o.writeInt(BUCKETS);for(String h:pages)o.writeUTF(h.isEmpty()?"":hash(h));}return b.toByteArray();
 }
 static Open open(Path root,Trust t)throws IOException{
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,t.sha(),32768)))){
   req(in.readInt()==ROOT&&in.readInt()==1,"COW root format");var id=new Identity(in.readUTF(),hash(in.readUTF()),in.readLong(),hash(in.readUTF()));int n=in.readInt();long bytes=in.readLong();req(in.readInt()==BUCKETS&&id.equals(t.id())&&n==t.shards()&&bytes==t.bytes(),"COW root binding");
   var pages=new ArrayList<String>();for(int i=0;i<BUCKETS;i++){String s=in.readUTF();pages.add(s.isEmpty()?"":hash(s));}req(in.read()==-1,"root trailing");rootBytes(id,n,bytes,pages);return new Open(t,List.copyOf(pages));
  }
 }
 static TreeMap<Key,Ref> loadPage(Path root,String h,int bucket)throws IOException{
  var m=new TreeMap<Key,Ref>();if(h.isEmpty())return m;
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,h,MAX_PAGE)))){
   req(in.readInt()==PAGE,"COW page magic");int version=in.readInt();req((version==1||version==2)&&in.readInt()==bucket,"COW page format");int n=in.readInt();req(n>0&&n<=65536,"COW page count");Key prior=null;
   for(int i=0;i<n;i++){Key k=new Key(family(in.readUTF()),in.readInt());long bytes=in.readLong();String sha=hash(in.readUTF());req(k.shard()>=0&&k.shard()<4096&&(k.shard()&255)==bucket&&bytes>=20&&bytes<=MAX_SHARD&&(prior==null||prior.compareTo(k)<0),"COW page index route");byte[] filter=null;if(version==2){int len=in.readInt();req(len==0||(len==LocatorBloom.BYTES&&k.family().equals("stable-locators")),"COW locator filter format");if(len>0){filter=in.readNBytes(len);req(filter.length==len,"truncated locator filter");}}m.put(k,new Ref(k,bytes,sha,filter));prior=k;}
   req(in.read()==-1,"page trailing");
  }return m;
 }
 static String page(Path root,int bucket,TreeMap<Key,Ref> m)throws IOException{
  if(m.isEmpty())return "";var b=new ByteArrayOutputStream();try(var o=new DataOutputStream(b)){boolean filters=m.values().stream().anyMatch(r->r.filter!=null);o.writeInt(PAGE);o.writeInt(filters?2:1);o.writeInt(bucket);o.writeInt(m.size());for(var r:m.values()){o.writeUTF(r.key().family());o.writeInt(r.key().shard());o.writeLong(r.bytes());o.writeUTF(hash(r.sha()));if(filters){o.writeInt(r.filter==null?0:r.filter.length);if(r.filter!=null)o.write(r.filter);}}}
  req(b.size()<=MAX_PAGE,"page bound");return publish(root,b.toByteArray());
 }
 static Trust build(Path nativeRoot,Path root,Identity id)throws IOException{return build(nativeRoot,root,id,false);}
 static Trust build(Path nativeRoot,Path root,Identity id,boolean omitPlacements)throws IOException{
  Files.createDirectories(root);req(Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS),"COW root directory");Files.createDirectories(root.resolve("objects"));req(Files.isDirectory(root.resolve("objects"),LinkOption.NOFOLLOW_LINKS),"object directory");var buckets=new ArrayList<TreeMap<Key,Ref>>();for(int i=0;i<BUCKETS;i++)buckets.add(new TreeMap<>());int n=0;long bytes=0;
  for(var e:files(nativeRoot).entrySet()){
   if(omitPlacements&&e.getKey().family().equals("placements"))continue;
   req(Files.size(e.getValue())<=MAX_SHARD,"source shard bound");byte[] raw=Files.readAllBytes(e.getValue());var exactRows=rows(raw,e.getKey());bytes+=raw.length;req(++n<=65536&&bytes<=MAX_TOTAL,"base quota");
   buckets.get(e.getKey().shard()&255).put(e.getKey(),reference(e.getKey(),raw.length,publish(root,raw),exactRows.keySet()));
  }
  var pages=new ArrayList<String>();for(int i=0;i<BUCKETS;i++)pages.add(page(root,i,buckets.get(i)));return new Trust(publish(root,rootBytes(id,n,bytes,pages)),id,n,bytes);
 }
 static boolean fixed(String f){return Set.of("placements","entity-owners","started-anchors","completed-anchors","stable-locators").contains(f);}
 static Result merge(Path root,Open base,Path delta,Identity id)throws IOException{return merge(root,base,delta,id,false);}
 static Result merge(Path root,Open base,Path delta,Identity id,boolean omitPlacements)throws IOException{
  var old=base.trust().id();req(id.world().equals(old.world())&&id.receipt().equals(old.receipt())&&id.sequence()>old.sequence(),"non-successor authority");
  var pages=new ArrayList<>(base.pages());var changed=new TreeMap<Integer,TreeMap<Key,Ref>>();int n=base.trust().shards(),dirty=0;long bytes=base.trust().bytes();
  for(var e:files(delta).entrySet()){
   if(omitPlacements&&e.getKey().family().equals("placements"))continue;
   Key key=e.getKey();int b=key.shard()&255;var m=changed.get(b);if(m==null){m=loadPage(root,pages.get(b),b);changed.put(b,m);}
   Ref ref=m.get(key);var combined=ref==null?new TreeMap<String,byte[]>():rows(read(root,ref.sha(),MAX_SHARD),key);
   req(Files.size(e.getValue())<=MAX_SHARD,"overlay bound");var patch=rows(Files.readAllBytes(e.getValue()),key);
   for(var row:patch.entrySet()){byte[] prev=combined.get(row.getKey());if(prev!=null&&fixed(key.family()))req(Arrays.equals(prev,row.getValue()),"immutable identity conflict "+key.family());combined.put(row.getKey(),row.getValue());}
   byte[] raw=encodeRows(combined,key);if(ref!=null&&sha(raw).equals(ref.sha()))continue;
   bytes+=raw.length-(ref==null?0:ref.bytes());if(ref==null)n++;req(n<=65536&&bytes<=MAX_TOTAL,"merged fixed quota");m.put(key,reference(key,raw.length,publish(root,raw),combined.keySet()));dirty++;
  }
  int changedPages=0;for(var e:changed.entrySet()){String h=page(root,e.getKey(),e.getValue());if(!h.equals(pages.get(e.getKey()))){changedPages++;pages.set(e.getKey(),h);}}
  return new Result(new Trust(publish(root,rootBytes(id,n,bytes,pages)),id,n,bytes),dirty,changedPages,BUCKETS-changedPages);
 }
 static Trust buildRows(Map<Key,TreeMap<String,byte[]>> delta,Path root,Identity id)throws IOException{
  Files.createDirectories(root);req(Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS),"COW root directory");
  Files.createDirectories(root.resolve("objects"));req(Files.isDirectory(root.resolve("objects"),LinkOption.NOFOLLOW_LINKS),"object directory");
  var buckets=new ArrayList<TreeMap<Key,Ref>>();for(int i=0;i<BUCKETS;i++)buckets.add(new TreeMap<>());
  int n=0;long bytes=0;
  for(var e:new TreeMap<>(delta).entrySet()){
   if(e.getValue().isEmpty())continue;
   Key key=e.getKey();byte[] raw=encodeRows(e.getValue(),key);rows(raw,key);
   bytes+=raw.length;req(++n<=65536&&bytes<=MAX_TOTAL,"base quota");
   buckets.get(key.shard()&255).put(key,reference(key,raw.length,publish(root,raw),e.getValue().keySet()));
  }
  var pages=new ArrayList<String>();for(int i=0;i<BUCKETS;i++)pages.add(page(root,i,buckets.get(i)));
  return new Trust(publish(root,rootBytes(id,n,bytes,pages)),id,n,bytes);
 }
 static Result mergeRows(Path root,Open base,Map<Key,TreeMap<String,byte[]>> delta,Identity id)throws IOException{
  var old=base.trust().id();req(id.world().equals(old.world())&&id.receipt().equals(old.receipt())&&id.sequence()>old.sequence(),"non-successor authority");
  var pages=new ArrayList<>(base.pages());var changed=new TreeMap<Integer,TreeMap<Key,Ref>>();int n=base.trust().shards(),dirty=0;long bytes=base.trust().bytes();
  for(var e:new TreeMap<>(delta).entrySet()){
   if(e.getValue().isEmpty())continue;
   Key key=e.getKey();int b=key.shard()&255;var m=changed.get(b);if(m==null){m=loadPage(root,pages.get(b),b);changed.put(b,m);}
   Ref ref=m.get(key);var combined=ref==null?new TreeMap<String,byte[]>():rows(read(root,ref.sha(),MAX_SHARD),key);
   // This overlay is computed only from the newly CRC-checked native sealed
   // frames, not an untrusted index file. Encode validates every exact route.
   for(var row:e.getValue().entrySet()){byte[] prev=combined.get(row.getKey());if(prev!=null&&fixed(key.family()))req(Arrays.equals(prev,row.getValue()),"immutable identity conflict "+key.family());combined.put(row.getKey(),row.getValue());}
   byte[] raw=encodeRows(combined,key);rows(raw,key);
   if(ref!=null&&sha(raw).equals(ref.sha()))continue;
   bytes+=raw.length-(ref==null?0:ref.bytes());if(ref==null)n++;req(n<=65536&&bytes<=MAX_TOTAL,"merged fixed quota");
   m.put(key,reference(key,raw.length,publish(root,raw),combined.keySet()));dirty++;
  }
  int changedPages=0;for(var e:changed.entrySet()){String h=page(root,e.getKey(),e.getValue());if(!h.equals(pages.get(e.getKey()))){changedPages++;pages.set(e.getKey(),h);}}
  return new Result(new Trust(publish(root,rootBytes(id,n,bytes,pages)),id,n,bytes),dirty,changedPages,BUCKETS-changedPages);
 }
 static SortedMap<Key,Ref> all(Path root,Open o)throws IOException{
  var all=new TreeMap<Key,Ref>();long bytes=0;for(int b=0;b<BUCKETS;b++)for(var e:loadPage(root,o.pages().get(b),b).entrySet()){req(all.put(e.getKey(),e.getValue())==null,"duplicate ref");bytes+=e.getValue().bytes();}
  req(all.size()==o.trust().shards()&&bytes==o.trust().bytes(),"full metadata counts");return all;
 }
 static byte[] get(Path root,Open o,String family,String key)throws IOException{
  int id=NativeShardCatalog.shard(family,key);var k=new Key(family,id);var r=loadPage(root,o.pages().get(id&255),id&255).get(k);if(r==null)return null;
  if(BLOOM&&r.filter!=null&&!LocatorBloom.might(r.filter,key)&&LocatorBloomProof.verify(root,r,r.filter)){
   if(BLOOM_SHADOW){req(rows(read(root,r.sha(),MAX_SHARD),k).get(key)==null,"locator bloom shadow false negative");BLOOM_MATCHES.incrementAndGet();}
   long n=BLOOM_NEGATIVES.incrementAndGet();if(n==1||(n&8191L)==0)System.out.printf("P121_LOCATOR_BLOOM_NEGATIVE n=%d exactShadow=%d%n",n,BLOOM_MATCHES.get());return null;
  }
  return rows(read(root,r.sha(),MAX_SHARD),k).get(key);
 }
}
