package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
/** Exact v4 block-only target digest writer. Two bounded passes over authentic
 * bytes; no BlockWrite/BlockState object graph. Complex records use the old
 * validated decoder before any canonical digest bytes are written. */
final class RawBlockOnlyDigest {
 static int tryWrite(DataOutputStream out,byte[] raw,PlacementJournal.CurrentPlacementHeader header,ChunkPos target)throws IOException{
  var b=ByteBuffer.wrap(raw);b.position(header.writesOffset());
  try{
   int count=b.getInt();if(count<0||count>2_000_000)throw new IOException("Invalid write count");
   int selected=0;
   for(int i=0;i<count;i++){
    int x=b.getInt();b.getInt();int z=b.getInt();int layer=Byte.toUnsignedInt(b.get()),n=b.getInt();
    if(layer>1||n<1||n>65536||n>b.remaining())throw new IOException("Invalid raw block layer/state payload");
    if((x>>4)==target.x()&&(z>>4)==target.z())selected++;
    b.position(b.position()+n);
   }
   int tiles=b.getInt();if(tiles<0||tiles>65536)throw new IOException("Invalid block entity intent count");if(tiles!=0)return -1;
   int physics=b.getInt();if(physics<0||physics>2_000_000)throw new IOException("Invalid physics intent count");if(physics!=0)return -1;
   int spawns=b.getInt();if(spawns<0||spawns>65536)throw new IOException("Invalid entity spawn intent count");if(spawns!=0)return -1;
   if(b.hasRemaining()||count==0)throw new IOException("Invalid block-only record tail or empty payload");
   if(selected==0)throw new IOException("Target placement index record does not affect "+target);
   out.writeUTF(header.key().stableId());out.writeInt(selected);
   b.position(header.writesOffset()+Integer.BYTES);
   for(int i=0;i<count;i++){
    int start=b.position(),x=b.getInt();b.getInt();int z=b.getInt();b.get();int n=b.getInt();
    b.position(b.position()+n);
    if((x>>4)==target.x()&&(z>>4)==target.z())out.write(raw,start,b.position()-start);
   }
   out.writeInt(0);out.writeInt(0);out.writeInt(0);return selected;
  }catch(BufferUnderflowException|IllegalArgumentException invalid){throw new IOException("Truncated or malformed block-only event",invalid);}
 }
 private RawBlockOnlyDigest(){}
}
