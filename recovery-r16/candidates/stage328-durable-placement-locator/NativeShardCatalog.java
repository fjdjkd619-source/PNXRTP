package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.regex.Pattern;
import java.util.zip.*;

/** Immutable copy-only native derived shard catalog. Does not make the
 * derived state authoritative, and does not resolve ephemeral spool pointers. */
final class NativeShardCatalog {
 private static final int MAGIC=0x50584a49, ROOT=0x50584952, PAGE=0x50584950, BUCKETS=256, MAX_PAGE=8*1024*1024;
 private static final long MAX_TOTAL=320L*1024*1024,MAX_SHARD=80L*1024*1024;
 private static final Pattern FAMILY=Pattern.compile("[a-z][a-z0-9_-]{0,31}");
 record Identity(String world,String walSha,long frames,long walBytes){}
 record Trust(String rootSha,Identity identity,long shardBytes,int shardCount){}
 record Open(Trust trust,List<String> pages){}
 record Ref(String family,int shard,long bytes,String sha)implements Comparable<Ref>{
  @Override public int compareTo(Ref other){int n=family.compareTo(other.family);return n==0?Integer.compare(shard,other.shard):n;}
 }
 record Sample(String family,String key,int shard){}
 record Built(Trust trust,List<Sample> samples){}
 private record Read(String first,byte[] selected,String sha,long bytes){}
 static void req(boolean b,String m)throws IOException{SealedRegionalWal.require(b,m);}
 private static String hash(String s)throws IOException{req(s!=null&&s.matches("[0-9a-f]{64}"),"invalid digest");return s;}
 private static void family(String s)throws IOException{req(s!=null&&FAMILY.matcher(s).matches(),"invalid family");}
 static int shard(String family,String key)throws IOException{
  family(family);byte[] k=key.getBytes(StandardCharsets.UTF_8);req(k.length>0&&k.length<=4096,"key bytes");
  var d=SealedRegionalWal.digest();d.update(family.getBytes(StandardCharsets.UTF_8));d.update((byte)0);byte[] h=d.digest(k);
  return ((h[0]&255)<<4)|((h[1]&240)>>>4);
 }
 static Path path(Path base,String family,int shard)throws IOException{
  family(family);req(shard>=0&&shard<4096,"invalid shard");
  return base.resolve(family).resolve(String.format(Locale.ROOT,"%02x",shard>>>8)).resolve(String.format(Locale.ROOT,"%02x.idx",shard&255));
 }
 private static Path page(Path root,int b){return root.resolve(String.format(Locale.ROOT,"page-%03d.bin",b));}
 private static void dir(Path p)throws IOException{req(Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS),"missing or linked directory");}
 private static void regular(Path p,long size,long max)throws IOException{req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&size>=0&&size<=max&&Files.size(p)==size,"missing, linked or changed file "+p.getFileName());}
 private static String utf(byte[] b)throws IOException{
  return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(b)).toString();
 }
 private static Read read(Path p,String family,int id,String wanted,long expectedBytes,String expectedSha)throws IOException{
  dir(p.getParent());dir(p.getParent().getParent());regular(p,expectedBytes,MAX_SHARD);req(expectedBytes>=20,"native shard too small");
  var digest=SealedRegionalWal.digest();var crc=new CRC32C();String first=null,prior=null;byte[] selected=null;
  try(var raw=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS);var dig=new DigestInputStream(new BufferedInputStream(raw),digest);var checked=new CheckedInputStream(dig,crc);var in=new DataInputStream(checked)){
   req(in.readInt()==MAGIC&&in.readInt()==1,"native shard header");int n=in.readInt(),payload=in.readInt();
   req(n>=0&&n<=4096&&payload>=0&&expectedBytes==20L+payload,"native shard bounds");
   long consumed=0;byte[] scratch=new byte[65536];
   for(int i=0;i<n;i++){
    req(payload-consumed>=8,"truncated lengths");int kl=in.readInt(),vl=in.readInt();consumed+=8;
    req(kl>0&&kl<=4096&&vl>=0&&vl<=64*1024*1024&&kl+(long)vl<=payload-consumed,"native row bounds");
    byte[] kb=new byte[kl];in.readFully(kb);String key=utf(kb);
    req(shard(family,key)==id&&(prior==null||prior.compareTo(key)<0),"native shard key route/order");
    if(first==null)first=key;prior=key;
    if(key.equals(wanted)){selected=new byte[vl];in.readFully(selected);}else for(int left=vl;left>0;){int q=Math.min(left,scratch.length);in.readFully(scratch,0,q);left-=q;}
    consumed+=kl+(long)vl;
   }
   req(consumed==payload,"native shard payload length");
   int actual=(int)crc.getValue(),expected=in.readInt();req(actual==expected&&in.read()==-1,"native shard CRC/trailing bytes");
  }
  String got=SealedRegionalWal.hex(digest.digest());req(expectedSha==null||got.equals(expectedSha),"native shard SHA");
  regular(p,expectedBytes,MAX_SHARD);return new Read(first,selected,got,expectedBytes);
 }
 private static void publish(Path temp,Path dest)throws IOException{
  try(var f=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){f.force(true);}
  Files.move(temp,dest,StandardCopyOption.ATOMIC_MOVE);SealedRegionalWal.forceDirectory(dest.getParent());
 }
 static Built build(Path source,Path output,Identity identity)throws IOException{
  dir(source);hash(identity.walSha);req(identity.frames>=0&&identity.walBytes>=0,"authority bounds");
  Files.createDirectory(output);Path shards=Files.createDirectory(output.resolve("shards"));
  var buckets=new ArrayList<TreeSet<Ref>>(BUCKETS);for(int i=0;i<BUCKETS;i++)buckets.add(new TreeSet<>());
  var samples=new ArrayList<Sample>();var sampled=new HashMap<String,Integer>();
  long total=0;int count=0;
  try(var stream=Files.walk(source)){
   for(var it=stream.iterator();it.hasNext();){
    Path f=it.next();if(f.equals(source))continue;Path rel=source.relativize(f);
    if(Files.isDirectory(f,LinkOption.NOFOLLOW_LINKS)){
     req(rel.getNameCount()==1||rel.getNameCount()==2,"unexpected directory depth");family(rel.getName(0).toString());
     if(rel.getNameCount()==2)req(rel.getName(1).toString().matches("0[0-9a-f]"),"native shard high byte");
     continue;
    }
    req(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)&&rel.getNameCount()==3,"unexpected shard path");
    String fam=rel.getName(0).toString(),hi=rel.getName(1).toString(),lo=rel.getName(2).toString();family(fam);
    req(hi.matches("0[0-9a-f]")&&lo.matches("[0-9a-f]{2}\\.idx"),"native shard path encoding");
    int id=(Integer.parseInt(hi,16)<<8)|Integer.parseInt(lo.substring(0,2),16);long size=Files.size(f);
    req(++count<=65536&&size<=MAX_TOTAL-total,"catalog native shard quota");total+=size;
    var verified=read(f,fam,id,null,size,null);
    Path dest=path(shards,fam,id);Files.createDirectories(dest.getParent());Files.copy(f,dest);
    req(SealedRegionalWal.sha(dest).equals(verified.sha),"shard copy identity");
    try(var channel=FileChannel.open(dest,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){channel.force(true);}
    req(buckets.get(id&255).add(new Ref(fam,id,size,verified.sha)),"duplicate shard route");
    if(verified.first!=null&&sampled.getOrDefault(fam,0)<4){samples.add(new Sample(fam,verified.first,id));sampled.merge(fam,1,Integer::sum);}
   }
  }
  req(count>0,"empty native shard tree");
  try(var stream=Files.walk(shards)){
   for(Path d:stream.filter(x->Files.isDirectory(x,LinkOption.NOFOLLOW_LINKS)).sorted(Comparator.reverseOrder()).toList())SealedRegionalWal.forceDirectory(d);
  }
  var pageHashes=new ArrayList<String>(BUCKETS);
  for(int b=0;b<BUCKETS;b++){
   var entries=buckets.get(b);if(entries.isEmpty()){pageHashes.add("");continue;}
   Path dest=page(output,b),tmp=output.resolve(dest.getFileName()+".tmp");
   try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp,StandardOpenOption.CREATE_NEW)))){
    out.writeInt(PAGE);out.writeInt(1);out.writeInt(b);out.writeInt(entries.size());
    for(var r:entries){out.writeUTF(r.family);out.writeInt(r.shard);out.writeLong(r.bytes);out.writeUTF(r.sha);}
   }
   req(Files.size(tmp)<=MAX_PAGE,"page too large");publish(tmp,dest);pageHashes.add(SealedRegionalWal.sha(dest));
  }
  Path tmp=output.resolve("root.tmp"),dest=output.resolve("root.bin");
  try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp,StandardOpenOption.CREATE_NEW)))){
   out.writeInt(ROOT);out.writeInt(1);out.writeUTF(identity.world);out.writeUTF(identity.walSha);out.writeLong(identity.frames);out.writeLong(identity.walBytes);
   out.writeLong(total);out.writeInt(count);out.writeInt(BUCKETS);for(String h:pageHashes)out.writeUTF(h);
  }
  publish(tmp,dest);SealedRegionalWal.forceDirectory(output.toAbsolutePath().normalize().getParent());
  return new Built(new Trust(SealedRegionalWal.sha(dest),identity,total,count),List.copyOf(samples));
 }
 static Open open(Path output,Trust trust)throws IOException{
  dir(output);Path p=output.resolve("root.bin");regular(p,Files.size(p),32768);req(SealedRegionalWal.sha(p).equals(hash(trust.rootSha)),"projection root SHA");
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)))){
   req(in.readInt()==ROOT&&in.readInt()==1,"projection root format");var id=new Identity(in.readUTF(),in.readUTF(),in.readLong(),in.readLong());
   req(id.equals(trust.identity)&&in.readLong()==trust.shardBytes&&in.readInt()==trust.shardCount&&in.readInt()==BUCKETS,"projection authority binding");
   var pages=new ArrayList<String>(BUCKETS);for(int i=0;i<BUCKETS;i++){String h=in.readUTF();if(!h.isEmpty())hash(h);pages.add(h);}
   req(in.read()==-1,"projection root trailing bytes");return new Open(trust,List.copyOf(pages));
  }
 }
 static byte[] getDirectReadOnly(Path root,String family,String key)throws IOException{
  int id=shard(family,key);Path p=path(root,family,id);
  if(!Files.exists(p,LinkOption.NOFOLLOW_LINKS))return null;
  return read(p,family,id,key,Files.size(p),null).selected;
 }
 static byte[] get(Path root,Open open,String family,String key)throws IOException{
  int id=shard(family,key),b=id&255;String expected=open.pages.get(b);if(expected.isEmpty())return null;
  Path p=page(root,b);regular(p,Files.size(p),MAX_PAGE);req(SealedRegionalWal.sha(p).equals(expected),"projection page SHA");Ref wanted=null,prior=null;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)))){
   req(in.readInt()==PAGE&&in.readInt()==1&&in.readInt()==b,"projection page binding");int count=in.readInt();
   req(count>0&&count<=65536,"projection page count");
   for(int i=0;i<count;i++){
    var r=new Ref(in.readUTF(),in.readInt(),in.readLong(),hash(in.readUTF()));family(r.family);
    req(r.shard>=0&&r.shard<4096&&(r.shard&255)==b&&r.bytes>=20&&r.bytes<=MAX_SHARD&&(prior==null||prior.compareTo(r)<0),"projection page route/order");
    prior=r;if(r.family.equals(family)&&r.shard==id)wanted=r;
   }
   req(in.read()==-1,"projection page trailing bytes");
  }
  if(wanted==null)return null;
  return read(path(root.resolve("shards"),family,id),family,id,key,wanted.bytes,wanted.sha).selected;
 }
}
