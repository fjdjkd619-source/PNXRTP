import io.netty.buffer.ByteBuf;
import org.cloudburstmc.protocol.common.util.VarInts;
import org.cloudburstmc.protocol.bedrock.packet.LevelChunkPacket;
/** Independent client-side validation of actual received v9 block/biome/border structure, not renderer. */
public final class Stage684WireShape {
 static void need(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 static void palette(ByteBuf b,boolean allowCopy){
  int header=b.readUnsignedByte();
  if(header==255){need(allowCopy,"palette copy with no predecessor");return;}
  need((header&1)==1,"non-runtime palette");int bits=header>>1;
  if(bits==0){VarInts.readInt(b);return;}
  need(bits==1||bits==2||bits==3||bits==4||bits==5||bits==6||bits==8||bits==16,"palette bit width");
  int slots=32/bits,words=(4096+slots-1)/slots;
  int[] data=new int[words];for(int i=0;i<words;i++)data[i]=b.readIntLE();
  int size=VarInts.readInt(b);need(size>=1&&size<=(1<<bits),"palette size");
  for(int i=0;i<size;i++)VarInts.readInt(b);
  int mask=(1<<bits)-1;
  for(int i=0;i<4096;i++)need(((data[i/slots]>>>(bits*(i%slots)))&mask)<size,"palette index out of bounds");
 }
 static void check(LevelChunkPacket p){
  need(!p.isClientNeedsToRequestSubChunks()&&!p.isCacheEnabled(),"not full inline non-cache arm");
  int n=p.getSubChunksCount();need(n>=1&&n<=24,"overworld subchunk count");
  ByteBuf b=p.getSerializedChunkData().duplicate();
  for(int i=0;i<n;i++){need(b.readUnsignedByte()==9,"section format");need(b.readUnsignedByte()==2,"layers");need(b.readByte()==i-4,"section Y");palette(b,false);palette(b,false);}
  for(int i=0;i<24;i++)palette(b,i>0);
  int border=b.readUnsignedByte();b.skipBytes(border);
  // Network NBT tail contents not decoded here: preserve explicit scope.
  need(b.isReadable(),"native block entity tail absent");
  System.out.println("LOCAL684_WIRE x="+p.getChunkX()+" z="+p.getChunkZ()+" sections="+n+" blockBiomeBorderExact=true nbtTailUnparsedBytes="+b.readableBytes());
 }
}
