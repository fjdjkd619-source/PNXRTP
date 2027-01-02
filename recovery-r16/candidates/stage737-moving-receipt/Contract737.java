import io.netty.buffer.*;
import io.netty.channel.*;
import io.netty.channel.embedded.EmbeddedChannel;
import org.cloudburstmc.protocol.bedrock.netty.*;
import org.cloudburstmc.protocol.bedrock.packet.LevelChunkPacket;
import org.cloudburstmc.protocol.bedrock.data.payload.common.DimensionType;
import org.powernukkitx.network.Stage737Delivery;
import java.util.Arrays;

/** Synthetic no-mutation contract only. Never native transport or remote receipt proof. */
public final class Contract737 {
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 static byte[] read(ByteBuf b){byte[] a=new byte[b.readableBytes()];b.getBytes(b.readerIndex(),a);return a;}
 public static void main(String[] args){
  var ch=new EmbeddedChannel();
  ch.pipeline().addLast("contract",new ChannelInboundHandlerAdapter());
  var ctx=ch.pipeline().context("contract");
  var payload=Unpooled.buffer().writeInt(0x00112233).writeByte(0x55);payload.readerIndex(1);
  var compressed=Unpooled.buffer().writeLong(0x1122334455667788L).writeByte(0x99);compressed.readerIndex(1);
  var uncompressed=Unpooled.buffer().writeLong(0x2233445566778899L);
  var p=new LevelChunkPacket();p.setDimension(DimensionType.from(0));p.setChunkX(1);p.setChunkZ(-2);
  p.setSubChunksCount(8);p.setClientNeedsToRequestSubChunks(false);p.setCacheEnabled(false);p.setSerializedChunkData(payload);
  var w=BedrockPacketWrapper.create(0,0,0,p,null);
  var batch=BedrockBatchWrapper.newInstance();batch.addPacket(w);
  batch.setCompressed(compressed,org.cloudburstmc.protocol.bedrock.data.PacketCompressionAlgorithm.ZLIB);
  batch.setUncompressed(uncompressed);
  int pi=payload.readerIndex(),ci=compressed.readerIndex(),ui=uncompressed.readerIndex();
  int pr=payload.refCnt(),cr=compressed.refCnt(),ur=uncompressed.refCnt(),wr=w.refCnt(),br=batch.refCnt();
  byte[] pb=read(payload),cb=read(compressed),ub=read(uncompressed);
  Stage737Delivery.frame(ctx,batch); // no native identity bound yet: no sample
  Stage737Delivery.client(p); // no real motion arm yet: no sample
  boolean armed=Stage737Delivery.arm(ch,"R16FixtureA");
  req(armed==Boolean.getBoolean("pnxterra.stage737.delivery"),"guard/arm mismatch");
  Stage737Delivery.armClient("R16FixtureA");
  Stage737Delivery.frame(ctx,batch);
  Stage737Delivery.queued(99L,ch);
  Stage737Delivery.submitted(ch,compressed);
  Stage737Delivery.client(p);
  req(payload.readerIndex()==pi&&compressed.readerIndex()==ci&&uncompressed.readerIndex()==ui,"reader index changed");
  req(payload.refCnt()==pr&&compressed.refCnt()==cr&&uncompressed.refCnt()==ur&&w.refCnt()==wr&&batch.refCnt()==br,"reference retention/release changed");
  req(Arrays.equals(pb,read(payload))&&Arrays.equals(cb,read(compressed))&&Arrays.equals(ub,read(uncompressed)),"bytes changed");
  req(batch.getPackets().size()==1&&batch.getPackets().getFirst()==w&&w.getPacket()==p,"batch mutated");
  req(!ch.finish(),"observer enqueued message");
  batch.release();
  System.out.println("P121_STAGE737_SYNTHETIC_NO_MUTATION_PASS");
 }
}
