package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Receipt-bound fixture authority, not production migration or rollover.
 * Historical payloads use authenticated durable WAL locators; live overlay
 * retains the ordinary native ephemeral spool locations. */
final class BoundLocatorSeal {
 static final int MAGIC=0x5058424c,MAX=4096;
 record Seal(String world,GenerationPolicyReceipt.Identity policy,NativeShardCatalog.Trust metadata,
             DurablePlacementLocator.Trust locator,PlacementJournal.PrefixState state){}
 static void req(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static String hash(String s)throws IOException{return WritableTailSeal.hash(s);}
 static String sha(String value){return SealedRegionalWal.hex(SealedRegionalWal.digest().digest(value.getBytes(StandardCharsets.UTF_8)));}
 static Path wal(Path dir,GenerationPolicyReceipt.Identity p){return dir.resolve(p.worldKeySha256()+".pnxterra.wal");}
 static byte[] encode(Seal s)throws IOException{
  var p=s.state();var m=s.metadata();var l=s.locator();var id=m.identity();var seal=l.seal();
  req(s.policy().worldKeySha256().equals(sha(s.world()))&&s.world().equals(id.world())&&s.world().equals(l.world())&&
       p.sequence()==p.events()&&p.sequence()==id.frames()&&p.sequence()==seal.frames()&&p.placements()==l.count()&&
       id.walSha().equals(seal.sourceSha())&&id.walBytes()==seal.bytes()&&p.sequence()>0&&p.sequence()<=5_000_000L,"bound seal coverage/world/placement cardinality");
  req(p.placements()>=0&&p.owners()>=0&&p.started()>=0&&p.completed()>=0&&p.applied()>=0&&p.targetEntries()>=0&&p.identityBytes()>=0&&m.shardBytes()>0&&m.shardCount()>0,"bound seal counters");
  var b=new ByteArrayOutputStream();try(var o=new DataOutputStream(b)){
   o.writeInt(MAGIC);o.writeInt(1);o.writeUTF(s.world());var q=s.policy();
   for(String x:List.of(q.worldKeySha256(),q.packSha256(),q.addonsSha256(),q.configSha256(),q.engineSemanticsSha256(),m.rootSha(),id.walSha(),l.rootSha(),seal.manifestSha()))o.writeUTF(hash(x));
   o.writeLong(id.walBytes());o.writeLong(id.frames());o.writeLong(m.shardBytes());o.writeInt(m.shardCount());o.writeInt(l.count());
   o.writeLong(p.sequence());o.writeLong(p.events());o.writeInt(p.placements());o.writeInt(p.owners());o.writeInt(p.started());o.writeInt(p.completed());o.writeInt(p.applied());o.writeLong(p.targetEntries());o.writeLong(p.identityBytes());o.writeBoolean(p.dedup());
  }
  byte[] raw=b.toByteArray();req(raw.length+4<=MAX,"seal length");var crc=new CRC32C();crc.update(raw);return ByteBuffer.allocate(raw.length+4).put(raw).putInt((int)crc.getValue()).array();
 }
 static Seal decode(Path file)throws IOException{
  req(Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)&&Files.size(file)>4&&Files.size(file)<=MAX,"bound seal path");
  byte[] raw=Files.readAllBytes(file);req(raw.length>4&&raw.length<=MAX,"bound seal size");var crc=new CRC32C();crc.update(raw,0,raw.length-4);req((int)crc.getValue()==ByteBuffer.wrap(raw,raw.length-4,4).getInt(),"bound seal CRC");
  try(var in=new DataInputStream(new ByteArrayInputStream(raw,0,raw.length-4))){
   req(in.readInt()==MAGIC&&in.readInt()==1,"bound seal format");String world=in.readUTF();
   var policy=new GenerationPolicyReceipt.Identity(hash(in.readUTF()),hash(in.readUTF()),hash(in.readUTF()),hash(in.readUTF()),hash(in.readUTF()));
   String mroot=hash(in.readUTF()),prefix=hash(in.readUTF()),lroot=hash(in.readUTF()),manifest=hash(in.readUTF());
   long bytes=in.readLong(),frames=in.readLong(),shardBytes=in.readLong();int shards=in.readInt(),locations=in.readInt();
   var p=new PlacementJournal.PrefixState(in.readLong(),in.readLong(),in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readLong(),in.readLong(),in.readBoolean());
   req(in.read()==-1,"bound seal trailing bytes");
   var s=new Seal(world,policy,new NativeShardCatalog.Trust(mroot,new NativeShardCatalog.Identity(world,prefix,frames,bytes),shardBytes,shards),
       new DurablePlacementLocator.Trust(lroot,new SealedRegionalWal.Root(manifest,prefix,bytes,frames),world,locations),p);
   encode(s);return s;
  }
 }
 static void publish(Path root,Seal s)throws IOException{
  Path prefix=wal(root.resolve("prefix"),s.policy()),tail=wal(root.resolve("active"),s.policy()),file=root.resolve("BOUND_SEALED"),tmp=root.resolve("BOUND_SEALED.tmp");
  req(!Files.exists(file,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(prefix,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(tail,LinkOption.NOFOLLOW_LINKS),"fresh bound seal");
  GenerationPolicyReceipt.verifyBound(prefix,s.policy());GenerationPolicyReceipt.verifyBound(tail,s.policy());
  req(Files.size(prefix)==s.metadata().identity().walBytes()&&SealedRegionalWal.sha(prefix).equals(s.metadata().identity().walSha()),"prefix exact");
  NativeShardCatalog.open(root.resolve("catalog"),s.metadata());DurablePlacementLocator.open(root.resolve("locator"),s.locator());
  SealedRegionalWal.open(root.resolve("segments"),s.locator().seal());
  for(Path f:List.of(prefix,tail))try(var channel=FileChannel.open(f,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){channel.force(true);}
  Files.write(tmp,encode(s),StandardOpenOption.CREATE_NEW);try(var channel=FileChannel.open(tmp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){channel.force(true);}
  Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE);SealedRegionalWal.forceDirectory(root);
 }
 static PlacementJournal open(Path root,String world,String expectedPrefix,GenerationPolicyReceipt.Identity policy)throws IOException{
  var s=decode(root.resolve("BOUND_SEALED"));req(s.world().equals(world)&&s.policy().equals(policy)&&s.metadata().identity().walSha().equals(hash(expectedPrefix)),"bound fixture identity");
  Path prefix=wal(root.resolve("prefix"),policy),tail=wal(root.resolve("active"),policy);
  GenerationPolicyReceipt.verifyBound(prefix,policy);GenerationPolicyReceipt.verifyBound(tail,policy);
  req(Files.isRegularFile(prefix,LinkOption.NOFOLLOW_LINKS)&&Files.size(prefix)==s.metadata().identity().walBytes()&&Files.isRegularFile(tail,LinkOption.NOFOLLOW_LINKS),"bound files missing or changed");
  var catalog=root.resolve("catalog");var locator=root.resolve("locator");var base=NativeShardCatalog.open(catalog,s.metadata());var open=DurablePlacementLocator.open(locator,s.locator());
  var reader=new DurablePlacementLocator.Reader(root.resolve("segments"),locator,open);
  var mount=new PlacementJournal.ReadOnlyMount(catalog,base,s.state(),world,null,-1,-1,true,reader);
  return PlacementJournal.openBoundWritableTailForFixture(tail,policy,mount);
 }
}
