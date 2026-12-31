package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.util.*;
/** Exact target-local slice of large current block-only WAL records.
 * All non-target framing/layer/state lengths and unique chunk fan-out are
 * validated before any object is materialized. Complex or legacy use full decoder. */
final class TargetBlockSlice{
 record Slice(PlacementRecord record,int totalWrites,int localWrites){}
 static Slice select(byte[] raw,ChunkPos target)throws IOException{
  if(raw.length<10||raw[0]!=4||raw[1]!=1)return null;
  var header=PlacementJournal.currentPlacementHeader(raw);var b=ByteBuffer.wrap(raw);b.position(header.writesOffset());
  try{
   int count=b.getInt();if(count<0||count>2_000_000)throw new IOException("Invalid write count");
   int start=b.position(),local=0;
   var targets=new it.unimi.dsi.fastutil.longs.LongOpenHashSet(16);long previous=0;boolean seen=false;
   for(int i=0;i<count;i++){
    int x=b.getInt();b.getInt();int z=b.getInt();int layer=Byte.toUnsignedInt(b.get()),len=b.getInt();
    if(layer>1||len<1||len>65536||len>b.remaining())throw new IOException("Invalid raw target layer/state");
    long chunk=((long)(x>>4)<<32)|((z>>4)&0xffffffffL);
    if(!seen||previous!=chunk){targets.add(chunk);if(targets.size()>256)throw new IOException("Raw target fan-out");previous=chunk;seen=true;}
    if((x>>4)==target.x()&&(z>>4)==target.z())local++;
    b.position(b.position()+len);
   }
   int tiles=b.getInt();if(tiles<0||tiles>65536)throw new IOException("Invalid tile count");if(tiles!=0)return null;
   int physics=b.getInt();if(physics<0||physics>2_000_000)throw new IOException("Invalid physics count");if(physics!=0)return null;
   int spawns=b.getInt();if(spawns<0||spawns>65536)throw new IOException("Invalid spawn count");if(spawns!=0)return null;
   if(count==0||b.hasRemaining())throw new IOException("Invalid block-only target tail");
   if(local==0||local==count)return null; // original semantics for absent/full target
   b.position(start);var writes=new ArrayList<BlockWrite>(local);
   for(int i=0;i<count;i++){
    int x=b.getInt(),y=b.getInt(),z=b.getInt(),layer=Byte.toUnsignedInt(b.get()),len=b.getInt();
    int off=b.position();
    if((x>>4)==target.x()&&(z>>4)==target.z())writes.add(new BlockWrite(x,y,z,layer,Arrays.copyOfRange(raw,off,off+len)));
    b.position(off+len);
   }
   if(writes.size()!=local)throw new IOException("Raw target count drift");
   return new Slice(new PlacementRecord(header.key(),writes),count,local);
  }catch(BufferUnderflowException|IllegalArgumentException bad){throw new IOException("Malformed raw target slice",bad);}
 }
 static PlacementRecord shadow(PlacementRecord all,ChunkPos target){
  return new PlacementRecord(all.key(),all.writes().stream().filter(w->(w.x()>>4)==target.x()&&(w.z()>>4)==target.z()).toList());
 }
}
