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

/** Stage730 passive, bounded fixture-only compressed batch/native submission/client decode attribution.
 * Never retains or mutates a packet, ByteBuf, reader index, channel queue, promise or world.
 * Server methods execute only on the owning Netty event loop. Default OFF. */
public final class Stage730Delivery {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage730.delivery")&&fixture(true);
 private static final boolean CLIENT=Boolean.getBoolean("pnxterra.stage730.client")&&fixture(false);
 private static boolean fixture(boolean server){
  try{var root=java.nio.file.Path.of(".").toRealPath();String name=root.getFileName().toString();
   if(!root.getParent().getFileName().toString().equals("build730")||!(name.equals("paired-on")||!server&&name.equals("paired-off")))return false;
   var local=root.resolve(".pnxterra-local-protocol-fixture");var cloud=root.resolve(".pnxterra-stage695-cloud-test");
   return java.nio.file.Files.isRegularFile(local,java.nio.file.LinkOption.NOFOLLOW_LINKS)&&java.nio.file.Files.isRegularFile(cloud,java.nio.file.LinkOption.NOFOLLOW_LINKS)
    &&java.nio.file.Files.readString(local).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n")&&java.nio.file.Files.readString(cloud).equals("PNXRTP-STAGE695-CLOUD-TEST-v1\n"+root+"\n");
  }catch(java.io.IOException|RuntimeException e){return false;}
 }
 private static final int CAP_FRAMES=16,CAP_PACKETS=32,CAP_CLIENT=128,CAP_BYTES=1024*1024,CAP_WRAPPERS=1024;
 private static final java.util.concurrent.atomic.AtomicBoolean GLOBAL_ERROR=new java.util.concurrent.atomic.AtomicBoolean();
 private static final AttributeKey<State> KEY=AttributeKey.valueOf("pnxterra.stage730.delivery.state");
 private static final class State {
  final String sid=UUID.randomUUID().toString().replace("-","");
  final MessageDigest md;
  final byte[] scratch=new byte[8192];
  final ArrayList<Pending> pending=new ArrayList<>(CAP_FRAMES);
  int frames,chunks,clientRows;long nativeQueued=-1;boolean invalid;
  State(){try{md=MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
  String sha(ByteBuf b,String prefix){
   int start=b.readerIndex(),n=b.readableBytes();
   if(n<=0||n>CAP_BYTES)throw new IllegalArgumentException("size cap");
   md.reset();
   if(prefix!=null)md.update(prefix.getBytes(StandardCharsets.UTF_8));
   for(int offset=0;offset<n;){int len=Math.min(scratch.length,n-offset);b.getBytes(start+offset,scratch,0,len);md.update(scratch,0,len);offset+=len;}
   return HexFormat.of().formatHex(md.digest());
  }
 }
 private record Pending(int frame,String digest,int bytes,long frameNanos){}
 private static State state(Channel c,boolean create){
  if(!c.eventLoop().inEventLoop())return null;
  var attr=c.attr(KEY);State s=attr.get();
  if(s==null&&create){s=new State();attr.set(s);}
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
  if(s!=null&&!s.invalid){s.invalid=true;s.pending.clear();System.out.println("P121_STAGE730 ERROR sid="+s.sid+" reason="+why);}
  else if(s==null&&GLOBAL_ERROR.compareAndSet(false,true)){System.out.println("P121_STAGE730 ERROR sid=none reason="+why);}
 }
 /** Exact frame encoder successful-return hook; compressed batch is already constructed. */
 public static void frame(ChannelHandlerContext ctx,BedrockBatchWrapper b){
  if(!ENABLED||GLOBAL_ERROR.get())return;
  State s=null;
  try{
   Channel c=ctx.channel();
   if(!c.eventLoop().inEventLoop()){invalid(null,"unexpectedEventLoop");return;}
   var wrappers=b.getPackets();
   if(wrappers.isEmpty()||wrappers.size()>CAP_WRAPPERS)return;
   s=state(c,false);
   if(s!=null&&(s.invalid||s.frames>=CAP_FRAMES||s.chunks>=CAP_PACKETS))return;
   ByteBuf compressed=b.getCompressed();
   if(compressed==null||compressed.readableBytes()<=0||compressed.readableBytes()>CAP_BYTES)return;
   var plain=b.getUncompressed();
   if(plain==null||plain.readableBytes()<=0)return;
   boolean found=false;
   for(var w:wrappers)if(w.getPacket() instanceof LevelChunkPacket p&&eligible(p)){found=true;break;}
   if(!found)return;
   if(s==null)s=state(c,true);
   if(s==null)return;
   if(s.pending.size()>=CAP_FRAMES){invalid(s,"pendingCap");return;}
   int frame=++s.frames,bytes=compressed.readableBytes();
   long now=System.nanoTime();
   String hash=s.sha(compressed,null);
   for(Pending p:s.pending)if(p.bytes()==bytes&&p.digest().equals(hash)){invalid(s,"ambiguousPendingFrame");return;}
   s.pending.add(new Pending(frame,hash,bytes,now));
   int members=0;
   for(var w:wrappers){
    if(s.chunks>=CAP_PACKETS)break;
    if(w.getPacket() instanceof LevelChunkPacket p&&eligible(p)){
     String key=packetKey(s,p);s.chunks++;members++;
     System.out.println("P121_STAGE730 MEMBER sid="+s.sid+" frame="+frame+" key="+key+" sections="+p.getSubChunksCount()+" bytes="+p.getSerializedChunkData().readableBytes());
    }
   }
   if(members==0){invalid(s,"emptyMembers");return;}
   System.out.println("P121_STAGE730 FRAME sid="+s.sid+" frame="+frame+" digest="+hash+" bytes="+bytes+" uncompressed="+plain.readableBytes()+" members="+members+" at="+now+" observerCostNanos="+(System.nanoTime()-now));
  }catch(RuntimeException e){invalid(s,e.getClass().getSimpleName());}
 }
 /** Observe the existing exact native queuedBytes return; do not make a new native call. */
 public static void queued(long bytes,Channel c){
  if(!ENABLED)return;
  try{State s=state(c,false);if(s!=null&&!s.invalid&&!s.pending.isEmpty())s.nativeQueued=bytes;}catch(RuntimeException e){invalid(null,e.getClass().getSimpleName());}
 }
 /** Successful native segmentation/send and metrics, before ChannelOutboundBuffer.remove. */
 public static void submitted(Channel c,ByteBuf data){
  if(!ENABLED)return;
  State s=null;
  try{
   s=state(c,false);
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
   System.out.println("P121_STAGE730 SUBMIT sid="+s.sid+" frame="+chosen.frame()+" digest="+digest+" bytes="+size+" queuedBefore="+queued+" writable="+c.isWritable()+" at="+now+" frameToSubmitNanos="+(now-chosen.frameNanos()));
  }catch(RuntimeException e){invalid(s,e.getClass().getSimpleName());}
 }
 // Instrumented local fixture client only; separate state, no server hook or fake ACK.
 private static State clientState;
 public static void client(LevelChunkPacket p){
  if(!CLIENT)return;
  if(clientState==null)clientState=new State();
  State s=clientState;
  if(s.invalid||s.clientRows>=CAP_CLIENT)return;
  try{if(!eligible(p))return;String key=packetKey(s,p);int i=++s.clientRows;
   System.out.println("P121_STAGE730 DECODE seq="+i+" key="+key+" sections="+p.getSubChunksCount()+" bytes="+p.getSerializedChunkData().readableBytes());
  }catch(RuntimeException e){invalid(s,e.getClass().getSimpleName());}
 }
}
