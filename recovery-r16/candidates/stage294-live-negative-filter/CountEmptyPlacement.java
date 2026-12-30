package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.util.zip.CRC32C;
public final class CountEmptyPlacement{
 public static void main(String[] args)throws Exception{
 for(String path:args){long frames=0,placements=0,empty=0,emptyBytes=0,nonemptyBytes=0,targets=0;var crc=new CRC32C();
 try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(Path.of(path))))){
 for(int first;(first=in.read())!=-1;){if(first!=0x50||in.readUnsignedByte()!=0x58||in.readUnsignedShort()!=0x4a31)throw new IOException("magic");int len=in.readInt();if(len<10||len>64*1024*1024)throw new IOException("length");byte[] b=in.readNBytes(len);crc.reset();crc.update(b);if(b.length!=len||(int)crc.getValue()!=in.readInt()||ByteBuffer.wrap(b,2,8).getLong()!=++frames)throw new IOException("frame");if(b[1]==1){placements++;var p=((JournalEvent.PlacementCommitted)PlacementJournal.decode(b)).record();if(p.writes().isEmpty()&&p.blockEntities().isEmpty()&&p.physics().isEmpty()&&p.entitySpawns().isEmpty()){empty++;emptyBytes+=len+12L;}else {nonemptyBytes+=len+12L;targets+=p.targetChunks().size();}}}}
 System.out.printf("WAL %s frames=%d placements=%d noEffects=%d noEffectBytes=%d effectBytes=%d targetRefs=%d%n",Path.of(path).getParent().getParent().getParent().getParent().getFileName(),frames,placements,empty,emptyBytes,nonemptyBytes,targets);
 }
 }
}
