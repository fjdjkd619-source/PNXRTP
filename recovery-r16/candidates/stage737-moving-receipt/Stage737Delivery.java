package org.powernukkitx.network;

import io.netty.buffer.ByteBuf;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.util.AttributeKey;
import org.cloudburstmc.protocol.bedrock.netty.BedrockBatchWrapper;
import org.cloudburstmc.protocol.bedrock.packet.LevelChunkPacket;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

/** Stage737: bounded, fixture-only observed B/T/C during real grounded co-travel.
 * No packet, reference count, reader index, queue, promise, world or gameplay mutation.
 * Immutable fixture-name/arm marker attaches only to the actual player's native channel.
 * All mutable per-channel State is created/accessed on its own Netty event loop. */
public final class Stage737Delivery {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage737.delivery")&&fixture();
 private static final boolean CLIENT=Boolean.getBoolean("pnxterra.stage737.client")&&fixture();
 private static boolean fixture(){
  try{
   var root=java.nio.file.Path.of(".").toRealPath();String name=root.getFileName().toString();
   if(!root.getParent().getFileName().toString().equals("build705")||!(name.equals("paired-on")||name.equals("paired-off")))return false;
   var local=root.resolve(".pnxterra-local-protocol-fixture");var cloud=root.resolve(".pnxterra-stage695-cloud-test");
   var receipt=root.resolve(".pnxterra-stage737-receipt");
   return java.nio.file.Files.isRegularFile(local,java.nio.file.LinkOption.NOFOLLOW_LINKS)&&java.nio.file.Files.isRegularFile(cloud,java.nio.file.LinkOption.NOFOLLOW_LINKS)
    &&java.nio.file.Files.isRegularFile(receipt,java.nio.file.LinkOption.NOFOLLOW_LINKS)
    &&java.nio.file.Files.readString(local).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n")
    &&java.nio.file.Files.readString(cloud).equals("PNXRTP-STAGE695-CLOUD-TEST-v1\n"+root+"\n")
    &&java.nio.file.Files.readString(receipt).equals("PNXRTP-STAGE737-MOVING-RECEIPT-v1\n"+root+"\n");
  }catch(java.io.IOException|RuntimeException e){return false;}
 }
 private static boolean fixtureName(String name){return "R16FixtureA".equals(name)||"R16FixtureB".equals(name);}
 private static final int CAP_BUCKETS=12,CAP_BUCKET_FRAMES=2,CAP_BUCKET_MEMBERS=4;
 private static final int CAP_FRAMES=CAP_BUCKETS*CAP_BUCKET_FRAMES,CAP_PACKETS=CAP_BUCKETS*CAP_BUCKET_MEMBERS;
 private static final int CAP_CLIENT=512,CAP_BYTES=1024*1024,CAP_WRAPPERS=1024;
 private static final long BUCKET_NANOS=6_000_000_000L;
 private static final java.util.concurrent.atomic.AtomicBoolean GLOBAL_ERROR=new java.util.concurrent.atomic.AtomicBoolean();
 private static final AttributeKey<Identity> ID_KEY=AttributeKey.valueOf("pnxterra.stage737.delivery.identity");
 private static final AttributeKey<State> KEY=AttributeKey.valueOf("pnxterra.stage737.delivery.state");
 private record Identity(String name,long armNanos,long armMs){}
 private static final class State {
  final String sid=UUID.randomUUID().toString().replace("-","");
  final String name;
  final MessageDigest md;
  final byte[] scratch=new byte[8192];
  final ArrayList<Pending> pending=new ArrayList<>(CAP_FRAMES);
  int frames,chunks,clientRows,bucket=-1,bucketFrames,bucketMembers;long nativeQueued=-1;boolean invalid;
  State(String name){this.name=name;try{md=MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
  String sha(ByteBuf b,String prefix){
   int start=b.readerIndex(),n=b.readableBytes();
   if(n<=0||n>CAP_BYTES)throw new IllegalArgumentException("size cap");
   md.reset();
   if(prefix!=null)md.update(prefix.getBytes(StandardCharsets.UTF_8));
   for(int offset=0;offset<n;){int len=Math.min(scratch.length,n-offset);b.getBytes(start+offset,scratch,0,len);md.update(scratch,0,len);offset+=len;}
   return HexFormat.of().formatHex(md.digest());
  }
 }
 private record Pending(int frame,int bucket,String digest,int bytes,long frameNanos){}
 /** Called from the existing 20-tick fixture sampler, only after the actual player is spawned
  * and Stage735's unchanged motion marker is armed. Netty Attribute.setIfAbsent is thread-safe;
  * no event-loop job is queued and State is not touched here. Returns true only for bound name. */
 public static boolean arm(Channel c,String name){
  if(!ENABLED||GLOBAL_ERROR.get())return false;
  try{
   if(c==null||!fixtureName(name)){invalid(null,"badFixtureIdentity");return false;}
   var a=c.attr(ID_KEY);Identity id=a.get();
   if(id==null){
    Identity candidate=new Identity(name,System.nanoTime(),System.currentTimeMillis());
    Identity prior=a.setIfAbsent(candidate);
    if(prior==null){
     System.out.println("P121_STAGE737 ARM name="+name+" armNanos="+candidate.armNanos()+" armMs="+candidate.armMs());
     id=candidate;
    }else id=prior;
   }
   if(!id.name().equals(name)){invalid(null,"conflictingChannelIdentity");return false;}
   long elapsed=System.nanoTime()-id.armNanos();
   return elapsed>=0&&elapsed<CAP_BUCKETS*BUCKET_NANOS;
  }catch(RuntimeException e){invalid(null,e.getClass().getSimpleName());return false;}
 }
 private static State state(Channel c,Identity id,boolean create){
  if(!c.eventLoop().inEventLoop())return null;
  var attr=c.attr(KEY);State s=attr.get();
  if(s==null&&create){s=new State(id.name());attr.set(s);}
  if(s!=null&&!s.name.equals(id.name())){invalid(s,"changedIdentity");return null;}
  return s;
 }
 private static boolean eligible(LevelChunkPacket p){
  var b=p.getSerializedChunkData();
  return !p.isClientNeedsToRequestSubChunks()&&!p.isCacheEnabled()&&p.getSubChunksCount()>0&&p.getDimension()!=null&&b!=null&&b.readableBytes()>0&&b.readableBytes()<=CAP_BYTES;
 }
 private static String packetKey(State s,LevelChunkPacket p){
  var b=p.getSerializedChunkData();
  String hdr="stage730-v1:"+p.getDimension().getValue()+":"+p.getChunkX()+":"+p.getChunkZ()+":"+p.getSubChunksCount()+":"+b.readableBytes()+":";
  return s.sha(b,hdr);
 }
 private static void invalid(State s,String why){
  if(s!=null&&!s.invalid){s.invalid=true;s.pending.clear();System.out.println("P121_STAGE737 ERROR sid="+s.sid+" reason="+why);}
  else if(s==null&&GLOBAL_ERROR.compareAndSet(false,true)){System.out.println("P121_STAGE737 ERROR sid=none reason="+why);}
 }
 /** Exact Stage730 successful-return compressed-frame hook with bounded moving buckets. */
 public static void frame(ChannelHandlerContext ctx,BedrockBatchWrapper b){
  if(!ENABLED||GLOBAL_ERROR.get())return;
  State s=null;
  try{
   Channel c=ctx.channel();
   if(!c.eventLoop().inEventLoop()){invalid(null,"unexpectedEventLoop");return;}
   Identity id=c.attr(ID_KEY).get();if(id==null)return;
   long now=System.nanoTime();long delta=now-id.armNanos();
   if(delta<0||delta>=CAP_BUCKETS*BUCKET_NANOS)return;
   int bucket=(int)(delta/BUCKET_NANOS);
   s=state(c,id,false);
   if(s!=null){
    if(s.invalid||s.frames>=CAP_FRAMES||s.chunks>=CAP_PACKETS||bucket<s.bucket)return;
    if(bucket==s.bucket&&(s.bucketFrames>=CAP_BUCKET_FRAMES||s.bucketMembers>=CAP_BUCKET_MEMBERS))return;
   }
   var wrappers=b.getPackets();
   if(wrappers.isEmpty()||wrappers.size()>CAP_WRAPPERS)return;
   ByteBuf compressed=b.getCompressed();
   if(compressed==null||compressed.readableBytes()<=0||compressed.readableBytes()>CAP_BYTES)return;
   var plain=b.getUncompressed();
   if(plain==null||plain.readableBytes()<=0)return;
   boolean found=false;
   for(var w:wrappers)if(w.getPacket() instanceof LevelChunkPacket p&&eligible(p)){found=true;break;}
   if(!found)return;
   if(s==null)s=state(c,id,true);
   if(s==null)return;
   if(s.pending.size()>=CAP_FRAMES){invalid(s,"pendingCap");return;}
   if(bucket!=s.bucket){s.bucket=bucket;s.bucketFrames=0;s.bucketMembers=0;}
   int frame=++s.frames,bytes=compressed.readableBytes();s.bucketFrames++;
   long wall=System.currentTimeMillis();
   String hash=s.sha(compressed,null);
   for(Pending p:s.pending)if(p.bytes()==bytes&&p.digest().equals(hash)){invalid(s,"ambiguousPendingFrame");return;}
   s.pending.add(new Pending(frame,bucket,hash,bytes,now));
   int members=0;
   for(var w:wrappers){
    if(s.chunks>=CAP_PACKETS||s.bucketMembers>=CAP_BUCKET_MEMBERS)break;
    if(w.getPacket() instanceof LevelChunkPacket p&&eligible(p)){
     String key=packetKey(s,p);s.chunks++;s.bucketMembers++;members++;
     System.out.println("P121_STAGE737 MEMBER name="+s.name+" sid="+s.sid+" frame="+frame+" bucket="+bucket+" key="+key+" dim="+p.getDimension().getValue()+" x="+p.getChunkX()+" z="+p.getChunkZ()+" sections="+p.getSubChunksCount()+" bytes="+p.getSerializedChunkData().readableBytes());
    }
   }
   if(members==0){invalid(s,"emptyMembers");return;}
   System.out.println("P121_STAGE737 FRAME name="+s.name+" sid="+s.sid+" frame="+frame+" bucket="+bucket+" digest="+hash+" bytes="+bytes+" uncompressed="+plain.readableBytes()+" members="+members+" at="+now+" wallMs="+wall+" observerCostNanos="+(System.nanoTime()-now));
  }catch(RuntimeException e){invalid(s,e.getClass().getSimpleName());}
 }
 /** Observe the existing exact native queuedBytes return, no extra native JNI call. */
 public static void queued(long bytes,Channel c){
  if(!ENABLED||GLOBAL_ERROR.get())return;
  try{
   Identity id=c.attr(ID_KEY).get();if(id==null)return;
   State s=state(c,id,false);
   if(s!=null&&!s.invalid&&!s.pending.isEmpty())s.nativeQueued=bytes;
  }catch(RuntimeException e){invalid(null,e.getClass().getSimpleName());}
 }
 /** Existing native segmentation/send and metrics succeeded, before outbound buffer removal. */
 public static void submitted(Channel c,ByteBuf data){
  if(!ENABLED||GLOBAL_ERROR.get())return;
  State s=null;
  try{
   Identity id=c.attr(ID_KEY).get();if(id==null)return;
   s=state(c,id,false);
   if(s==null||s.invalid||s.pending.isEmpty())return;
   int size=data.readableBytes();
   boolean candidate=false;
   for(Pending p:s.pending)if(p.bytes()==size){candidate=true;break;}
   long queued=s.nativeQueued;s.nativeQueued=-1;
   if(!candidate)return;
   String digest=s.sha(data,null);Pending chosen=null;
   for(Pending p:s.pending)if(p.bytes()==size&&p.digest().equals(digest)){if(chosen!=null){invalid(s,"ambiguousSubmission");return;}chosen=p;}
   if(chosen==null)return;
   if(queued<0){invalid(s,"missingNativeQueueSample");return;}
   s.pending.remove(chosen);
   long now=System.nanoTime();
   System.out.println("P121_STAGE737 SUBMIT name="+s.name+" sid="+s.sid+" frame="+chosen.frame()+" bucket="+chosen.bucket()+" digest="+digest+" bytes="+size+" queuedBefore="+queued+" writable="+c.isWritable()+" at="+now+" wallMs="+System.currentTimeMillis()+" frameToSubmitNanos="+(now-chosen.frameNanos()));
  }catch(RuntimeException e){invalid(s,e.getClass().getSimpleName());}
 }
 // Separate native client process; event-loop state and phase-start volatile binding.
 private static volatile String clientName;
 private static State clientState;
 public static void armClient(String name){
  if(!CLIENT)return;
  if(!fixtureName(name)||clientName!=null&&!clientName.equals(name)){invalid(null,"badClientIdentity");return;}
  if(clientName==null){
   System.out.println("P121_STAGE737 CLIENT_ARM name="+name+" at="+System.nanoTime()+" wallMs="+System.currentTimeMillis());
   clientName=name;
  }
 }
 public static void client(LevelChunkPacket p){
  if(!CLIENT||GLOBAL_ERROR.get())return;
  String name=clientName;if(name==null)return;
  if(clientState==null)clientState=new State(name);
  State s=clientState;
  if(s.invalid||s.clientRows>=CAP_CLIENT)return;
  try{
   if(!eligible(p))return;
   long now=System.nanoTime(),wall=System.currentTimeMillis();String key=packetKey(s,p);int i=++s.clientRows;
   System.out.println("P121_STAGE737 DECODE name="+s.name+" seq="+i+" key="+key+" dim="+p.getDimension().getValue()+" x="+p.getChunkX()+" z="+p.getChunkZ()+" sections="+p.getSubChunksCount()+" bytes="+p.getSerializedChunkData().readableBytes()+" at="+now+" wallMs="+wall);
  }catch(RuntimeException e){invalid(s,e.getClass().getSimpleName());}
 }
}
