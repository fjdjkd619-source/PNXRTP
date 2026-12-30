package org.powernukkitx.terra.crosschunk.finalize;

import io.netty.buffer.Unpooled;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.format.bitarray.BitArrayVersion;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;
import java.util.function.IntFunction;

/** Exact raw projected-cell hash with a bounded retained position mask. Used for bound immutable-base-v1 and explicit isolated diagnostics.
 * Verify synchronously after durable save and BEFORE any native physics dispatch. */
public final class PnxDurableProjectionReadback {
    private PnxDurableProjectionReadback() {}
    public static final class Proof {
        private final ChunkPos chunk;
        private final int low,high;
        private final BitSet cells;
        private final byte[] expected;
        private Proof(ChunkPos chunk,int low,int high,BitSet cells,byte[] expected){
            this.chunk=chunk;this.low=low;this.high=high;this.cells=(BitSet)cells.clone();this.expected=expected.clone();
        }
        public int cells(){return cells.cardinality();}
        public String sha256(){return HexFormat.of().formatHex(expected);}
    }
    private static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}}
    private static void field(MessageDigest m,int index,byte[] value){
        m.update(ByteBuffer.allocate(8).putInt(index).putInt(value.length).array());m.update(value);
    }
    public static Proof capture(ChunkPos chunk,int low,int high,NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> winners){
        if(high<low||high-low+1>384||low<-64||high>319)throw new IllegalArgumentException("unchecked native height");
        var sorted=new TreeMap<Integer,byte[]>();
        for(var e:winners.entrySet()){
            var p=e.getKey();if(!ChunkPos.fromBlock(p.x(),p.z()).equals(chunk)||p.y()<low||p.y()>high||p.layer()<0||p.layer()>1)
                throw new IllegalArgumentException("projected cell outside target");
            int index=(((p.y()-low)*256+(p.x()&15)*16+(p.z()&15))*2)+p.layer();
            if(sorted.put(index,e.getValue().write().canonicalState())!=null)throw new IllegalArgumentException("duplicate projected cell");
        }
        var md=sha();BitSet mask=new BitSet();
        for(var e:sorted.entrySet()){mask.set(e.getKey());field(md,e.getKey(),e.getValue());}
        return new Proof(chunk,low,high,mask,md.digest());
    }
    /** The section callback receives section Y and returns raw native Bedrock-v9 bytes or null for air. */
    public static void verify(Proof proof,IntFunction<byte[]> source)throws IOException{
        var md=sha();int currentY=Integer.MIN_VALUE;ChunkSection section=null;
        IdentityHashMap<BlockState,byte[]> canonical=new IdentityHashMap<>();
        for(int i=proof.cells.nextSetBit(0);i>=0;i=proof.cells.nextSetBit(i+1)){
            int block=i>>>1,y=proof.low+block/256,x=(block%256)>>>4,z=block&15,layer=i&1,sectionY=Math.floorDiv(y,16);
            if(y>proof.high)throw new IOException("invalid proof position");
            if(currentY!=sectionY){currentY=sectionY;byte[] raw=source.apply(sectionY);section=raw==null?null:decode(raw,sectionY);}
            BlockState b=section==null?BlockAir.STATE:section.getBlockState(x,y&15,z,layer);
            byte[] data=canonical.get(b);if(data==null){data=PnxBlockStateCodec.encode(b);canonical.put(b,data);}
            field(md,i,data);
        }
        if(!MessageDigest.isEqual(md.digest(),proof.expected))throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());
    }
    private static void validateStoredPalettes(io.netty.buffer.ByteBuf raw,int layers)throws IOException{
        for(int layer=0;layer<layers;layer++){
            int header=raw.readUnsignedByte(),bits=header>>>1;
            if((header&1)!=0||!Set.of(0,1,2,3,4,5,6,8,16).contains(bits))throw new IOException("invalid persistent palette header "+header);
            var format=BitArrayVersion.get(bits,true);int count=1;
            if(bits!=0){int[] words=new int[format.getWordsForSize(4096)];
                for(int i=0;i<words.length;i++)words[i]=raw.readIntLE();count=raw.readIntLE();
                if(count<1||count>format.maxEntryValue+1||count>65536)throw new IOException("invalid persistent palette count");
                var indexes=format.createArray(4096,words);for(int i=0;i<4096;i++)if(indexes.get(i)>=count)throw new IOException("out-of-range palette slot "+i);
            }
            try(var nbt=NbtUtils.createReaderLE(new io.netty.buffer.ByteBufInputStream(raw))){
                for(int i=0;i<count;i++){Object tag=nbt.readTag();if(!(tag instanceof NbtMap m)||m.getString("name").isEmpty()||!m.containsKey("states"))throw new IOException("missing palette state");}
            }
        }
        if(raw.isReadable())throw new IOException("trailing bytes in persistent palettes");
    }
    static ChunkSection decode(byte[] value,int y)throws IOException{
        var buf=Unpooled.wrappedBuffer(value);
        try{
            int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),storedY=buf.readByte();
            if(version!=9||layers<1||layers>2||storedY!=y)throw new IOException("unexpected subchunk header at "+y);
            validateStoredPalettes(buf.duplicate(),layers);
            var section=new ChunkSection((byte)y);
            for(int layer=0;layer<layers;layer++)section.blockLayer()[layer].readFromStoragePersistent(buf,hash->{
                BlockState state=Registries.BLOCKSTATE.get(hash);
                if(state==null||state.getIdentifier().equals("minecraft:unknown"))throw new IllegalStateException("unknown persisted palette block state "+hash);
                return state;
            });
            if(buf.isReadable())throw new IOException("trailing bytes in subchunk");
            return section;
        }catch(RuntimeException failure){throw new IOException("cannot decode subchunk "+y,failure);}finally{buf.release();}
    }
}
