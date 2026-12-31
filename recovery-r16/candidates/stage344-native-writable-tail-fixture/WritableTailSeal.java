package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Isolated native writable-tail experiment. This descriptor is sealed once by
 * a trusted offline builder. It is not a migration, does not retire prefix bytes,
 * and is never accepted by the production server. */
final class WritableTailSeal {
 static final int MAGIC=0x50585754,MAX=4096;
 record Seal(String world,String rootSha,String prefixSha,long prefixBytes,long shardBytes,int shards,PlacementJournal.PrefixState state){}
 static void must(boolean value,String m)throws IOException{if(!value)throw new IOException(m);}
 static String hash(String x)throws IOException{must(x!=null&&x.matches("[0-9a-f]{64}"),"invalid SHA");return x;}
 static byte[] encode(Seal x)throws IOException{
  var p=x.state();must(p.sequence()>0&&p.events()==p.sequence()&&p.sequence()<=5_000_000L&&x.prefixBytes()>0&&x.shardBytes()>0&&x.shards()>0,"seal bounds");
  must(p.placements()>=0&&p.owners()>=0&&p.started()>=0&&p.completed()>=0&&p.applied()>=0&&p.targetEntries()>=0&&p.identityBytes()>=0,"prefix counters");
  var b=new ByteArrayOutputStream();try(var o=new DataOutputStream(b)){
   o.writeInt(MAGIC);o.writeInt(1);o.writeUTF(x.world());o.writeUTF(hash(x.rootSha()));o.writeUTF(hash(x.prefixSha()));o.writeLong(x.prefixBytes());o.writeLong(x.shardBytes());o.writeInt(x.shards());
   o.writeLong(p.sequence());o.writeLong(p.events());o.writeInt(p.placements());o.writeInt(p.owners());o.writeInt(p.started());o.writeInt(p.completed());o.writeInt(p.applied());o.writeLong(p.targetEntries());o.writeLong(p.identityBytes());o.writeBoolean(p.dedup());
  }
  byte[] body=b.toByteArray();must(body.length+4<=MAX,"seal length");var crc=new CRC32C();crc.update(body);return ByteBuffer.allocate(body.length+4).put(body).putInt((int)crc.getValue()).array();
 }
 static Seal decode(Path p)throws IOException{
  must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)>4&&Files.size(p)<=MAX,"seal path/size");
  byte[] raw=Files.readAllBytes(p);must(raw.length>4&&raw.length<=MAX,"seal size changed");var crc=new CRC32C();crc.update(raw,0,raw.length-4);must((int)crc.getValue()==ByteBuffer.wrap(raw,raw.length-4,4).getInt(),"seal CRC");
  try(var in=new DataInputStream(new ByteArrayInputStream(raw,0,raw.length-4))){
   must(in.readInt()==MAGIC&&in.readInt()==1,"seal format");
   String world=in.readUTF(),root=hash(in.readUTF()),prefix=hash(in.readUTF());long pb=in.readLong(),sb=in.readLong();int shards=in.readInt();
   var state=new PlacementJournal.PrefixState(in.readLong(),in.readLong(),in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readLong(),in.readLong(),in.readBoolean());
   must(in.read()==-1,"seal trailing");var x=new Seal(world,root,prefix,pb,sb,shards,state);encode(x);return x;
  }
 }
 static void publish(Path root,Seal seal)throws IOException{
  Path p=root.resolve("SEALED"),tmp=root.resolve("SEALED.tmp"),prefix=root.resolve("prefix.wal"),tail=root.resolve("tail.wal");
  must(!Files.exists(p,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(prefix,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(tail,LinkOption.NOFOLLOW_LINKS),"seal input");
  must(Files.size(prefix)==seal.prefixBytes()&&SealedRegionalWal.sha(prefix).equals(seal.prefixSha()),"seal prefix exact");
  var id=new NativeShardCatalog.Identity(seal.world(),seal.prefixSha(),seal.state().sequence(),seal.prefixBytes());
  NativeShardCatalog.open(root.resolve("catalog"),new NativeShardCatalog.Trust(seal.rootSha(),id,seal.shardBytes(),seal.shards()));
  for(Path f:List.of(prefix,tail))try(var c=FileChannel.open(f,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){c.force(true);}
  Files.write(tmp,encode(seal),StandardOpenOption.CREATE_NEW);try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){c.force(true);}
  Files.move(tmp,p,StandardCopyOption.ATOMIC_MOVE);SealedRegionalWal.forceDirectory(root);
 }
 static PlacementJournal open(Path root,String world,String expectedPrefixSha)throws IOException{
  must(Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS),"fixture root");
  var x=decode(root.resolve("SEALED"));must(x.world().equals(world)&&x.prefixSha().equals(hash(expectedPrefixSha)),"seal world/prefix identity mismatch");
  Path prefix=root.resolve("prefix.wal"),tail=root.resolve("tail.wal");
  must(Files.isRegularFile(prefix,LinkOption.NOFOLLOW_LINKS)&&Files.size(prefix)==x.prefixBytes()&&Files.isRegularFile(tail,LinkOption.NOFOLLOW_LINKS),"sealed prefix or active tail missing");
  var id=new NativeShardCatalog.Identity(world,x.prefixSha(),x.state().sequence(),x.prefixBytes());
  var catalog=root.resolve("catalog");var trust=new NativeShardCatalog.Trust(x.rootSha(),id,x.shardBytes(),x.shards());var base=NativeShardCatalog.open(catalog,trust);
  return PlacementJournal.openReadOnlyTailForTest(tail,new PlacementJournal.ReadOnlyMount(catalog,base,x.state(),world,null,-1,-1,true));
 }
}
