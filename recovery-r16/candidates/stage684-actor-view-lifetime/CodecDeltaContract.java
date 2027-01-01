import io.netty.buffer.Unpooled;
import org.cloudburstmc.protocol.bedrock.codec.BedrockPacketSerializer;
import org.cloudburstmc.protocol.bedrock.codec.v2225.Bedrock_v2225;
import org.cloudburstmc.protocol.bedrock.data.EncodingSettings;
import org.cloudburstmc.protocol.bedrock.data.payload.move.MoveActorDeltaData;
import org.cloudburstmc.protocol.bedrock.packet.MoveActorDeltaPacket;
/** Actual protocol codec contract; no native server, world or packet semantics changed. */
public final class CodecDeltaContract {
 static void require(boolean good,String why){if(!good)throw new IllegalStateException(why);}
 @SuppressWarnings("unchecked")
 public static void main(String[] args){
  var codec=Bedrock_v2225.CODEC;
  var def=codec.getPacketDefinition(MoveActorDeltaPacket.class);
  var serializer=(BedrockPacketSerializer<MoveActorDeltaPacket>)def.getSerializer();
  require(serializer.getClass().getName().equals("org.cloudburstmc.protocol.bedrock.codec.v2192.serializer.MoveActorDeltaSerializer_v2192"),"unexpected v2225 movement codec");
  var writer=codec.createHelper();writer.setEncodingSettings(EncodingSettings.SERVER);
  var reader=codec.createHelper();reader.setEncodingSettings(EncodingSettings.CLIENT);
  for(boolean presence:new boolean[]{true,false}){
   var p=new MoveActorDeltaPacket();var data=new MoveActorDeltaData();
   data.setActorRuntimeID(1234);data.setNewPositionX(presence?Float.valueOf(-8.375f):null);
   data.setNewPositionY(null);data.setNewPositionZ(7.5f);data.setTicks(42);
   // Contradict old flags deliberately in second case: modern payload presence is authoritative.
   p.getFlags().add(MoveActorDeltaPacket.Flag.HAS_X);p.getFlags().add(MoveActorDeltaPacket.Flag.HAS_Z);p.setMoveData(data);
   var b=Unpooled.buffer();try{
    serializer.serialize(b,writer,p);
    var out=new MoveActorDeltaPacket();serializer.deserialize(b,reader,out);
    require(!b.isReadable()&&out.getMoveData().getActorRuntimeID()==1234&&out.getMoveData().getTicks()==42,"round-trip framing or identity");
    require(!out.getFlags().contains(MoveActorDeltaPacket.Flag.HAS_X),"legacy flag unexpectedly reconstructed");
    require((out.getMoveData().getNewPositionX()!=null)==presence,"modern optional X presence");
    require(!presence||Float.valueOf(-8.375f).equals(out.getMoveData().getNewPositionX()),"X value drift");
    require(Float.valueOf(7.5f).equals(out.getMoveData().getNewPositionZ())&&out.getMoveData().getNewPositionY()==null,"other coordinate option drift");
    System.out.println("P121_STAGE684_CODEC_DELTA presence="+presence+" oldHasX=false exact=true");
   }finally{b.release();}
  }
 }
}
