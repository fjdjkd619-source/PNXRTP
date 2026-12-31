package org.powernukkitx.terra.crosschunk.finalize;

import io.netty.buffer.Unpooled;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.bitarray.BitArrayVersion;
import org.powernukkitx.level.format.bitarray.BitArray;
import org.powernukkitx.network.NetworkConstants;
import org.powernukkitx.utils.HashUtils;
import java.util.concurrent.atomic.AtomicLong;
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
        private final NavigableMap<Integer,byte[]> details;
        private Proof(ChunkPos chunk,int low,int high,BitSet cells,byte[] expected,NavigableMap<Integer,byte[]> details){
            this.chunk=chunk;this.low=low;this.high=high;this.cells=(BitSet)cells.clone();this.expected=expected.clone();this.details=details==null?null:Collections.unmodifiableNavigableMap(details);
        }
        public int cells(){return cells.cardinality();}
        public String sha256(){return HexFormat.of().formatHex(expected);}
    }
    private static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}}
    private static void field(MessageDigest m,int index,byte[] value,byte[] header){
        int n=value.length;header[0]=(byte)(index>>>24);header[1]=(byte)(index>>>16);header[2]=(byte)(index>>>8);header[3]=(byte)index;
        header[4]=(byte)(n>>>24);header[5]=(byte)(n>>>16);header[6]=(byte)(n>>>8);header[7]=(byte)n;m.update(header);m.update(value);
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
        var md=sha();BitSet mask=new BitSet();byte[] header=new byte[8];
        for(var e:sorted.entrySet()){mask.set(e.getKey());field(md,e.getKey(),e.getValue(),header);}
        boolean target=DETAILS&&chunk.x()==17&&chunk.z()==4;
        long bytes=0;if(target)for(byte[] v:sorted.values())bytes+=v.length;
        if(target)System.out.printf("P121_TARGET_PROJECTION_CAPTURE chunk=17,4 cells=%d bytes=%d%n",mask.cardinality(),bytes);
        return new Proof(chunk,low,high,mask,md.digest(),target&&bytes<=4L*1024*1024?sorted:null);
    }
    /** The section callback receives section Y and returns raw native Bedrock-v9 bytes or null for air. */
    private static final boolean DETAILS=Boolean.getBoolean("pnxterra.fixture.projectionDetails");
    private static final boolean SINGLE_PASS=Boolean.getBoolean("pnxterra.readback.singlePass");
    private static final boolean SHADOW=Boolean.getBoolean("pnxterra.readback.singlePass.shadow");
    private static final AtomicLong VERIFIED=new AtomicLong(),DIRECT=new AtomicLong(),MATCH=new AtomicLong(),FALLBACK=new AtomicLong();
    private static String encoded(byte[] state)throws IOException{
        return PnxBlockStateCodec.decode(state).getIdentifier()+"/"+HexFormat.of().formatHex(sha().digest(state)).substring(0,12);
    }
    private static void printCell(Proof proof,int i,byte[] actual,String kind)throws IOException{
        int block=i>>>1,y=proof.low+block/256,x=(block%256)>>>4,z=block&15;
        byte[] want=proof.details.get(i);
        System.out.printf("P121_PROJECTION_CELL phase=%s chunk=%d,%d local=%d,%d,%d layer=%d expected=%s actual=%s%n",kind,proof.chunk.x(),proof.chunk.z(),x,y,z,i&1,encoded(want),encoded(actual));
    }
    /** Fixture-only observation; original raw durable hash gate still authoritative. */
    public static void inspectMemory(Proof proof,IChunk chunk,String phase){
        if(!DETAILS||proof==null||proof.details==null)return;
        try{
            var md=sha();byte[] header=new byte[8];int miss=0;
            var canonical=new IdentityHashMap<BlockState,byte[]>();
            for(int i=proof.cells.nextSetBit(0);i>=0;i=proof.cells.nextSetBit(i+1)){
                int block=i>>>1,y=proof.low+block/256,x=(block%256)>>>4,z=block&15;
                BlockState state=chunk.getBlockState(x,y,z,i&1);byte[] data=canonical.get(state);
                if(data==null){data=PnxBlockStateCodec.encode(state);canonical.put(state,data);}
                field(md,i,data,header);
                if(!Arrays.equals(proof.details.get(i),data)){if(miss<8)printCell(proof,i,data,phase);miss++;}
            }
            boolean exact=MessageDigest.isEqual(md.digest(),proof.expected);
            System.out.printf("P121_TARGET_PROJECTION_MEMORY phase=%s chunk=17,4 cells=%d exact=%b%n",phase,proof.cells(),exact);
            if(miss>0||!exact)System.out.printf("P121_PROJECTION_MEMORY_MISMATCH phase=%s chunk=%d,%d cells=%d mismatches=%d%n",phase,proof.chunk.x(),proof.chunk.z(),proof.cells(),miss);
        }catch(IOException|RuntimeException problem){System.out.printf("P121_PROJECTION_DIAGNOSTIC_ERROR phase=%s reason=%s%n",phase,problem);}
    }
    public static void verify(Proof proof,IntFunction<byte[]> source)throws IOException{
        long start=System.nanoTime();var md=sha();byte[] header=new byte[8];int currentY=Integer.MIN_VALUE;ChunkSection section=null;RawSection direct=null;int mismatch=0;
        IdentityHashMap<BlockState,byte[]> canonical=new IdentityHashMap<>();
        for(int i=proof.cells.nextSetBit(0);i>=0;i=proof.cells.nextSetBit(i+1)){
            int block=i>>>1,y=proof.low+block/256,x=(block%256)>>>4,z=block&15,layer=i&1,sectionY=Math.floorDiv(y,16);
            if(y>proof.high)throw new IOException("invalid proof position");
            if(currentY!=sectionY){
                currentY=sectionY;byte[] raw=source.apply(sectionY);section=null;direct=null;
                if(raw!=null){
                    if(SINGLE_PASS){
                        direct=decodeCurrent(raw,sectionY);
                        if(direct!=null){
                            DIRECT.incrementAndGet();
                            if(SHADOW||proof.details!=null){section=decode(raw,sectionY);
                                for(int xx=0;xx<16;xx++)for(int zz=0;zz<16;zz++)for(int yy=0;yy<16;yy++)for(int ll=0;ll<2;ll++)
                                    if(direct.get(xx,yy,zz,ll)!=section.getBlockState(xx,yy,zz,ll))throw new IOException("Direct raw readback native block identity mismatch "+sectionY);
                                MATCH.incrementAndGet();
                            }
                        }else{FALLBACK.incrementAndGet();section=decode(raw,sectionY);}
                    }else section=decode(raw,sectionY);
                }
            }
            BlockState state=direct!=null?direct.get(x,y&15,z,layer):section==null?BlockAir.STATE:section.getBlockState(x,y&15,z,layer);
            byte[] data=canonical.get(state);if(data==null){data=PnxBlockStateCodec.encode(state);canonical.put(state,data);}
            field(md,i,data,header);
            if(proof.details!=null&&!Arrays.equals(proof.details.get(i),data)){if(mismatch<8)printCell(proof,i,data,"raw");mismatch++;}
        }
        boolean exact=MessageDigest.isEqual(md.digest(),proof.expected);if(proof.details!=null)System.out.printf("P121_TARGET_PROJECTION_RAW chunk=17,4 cells=%d exact=%b direct=%b%n",proof.cells(),exact,SINGLE_PASS);
        if(!exact){if(proof.details!=null)System.out.printf("P121_PROJECTION_RAW_MISMATCH chunk=%d,%d cells=%d mismatches=%d%n",proof.chunk.x(),proof.chunk.z(),proof.cells(),mismatch);throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());}
        long n=VERIFIED.incrementAndGet();if(n<=8||(n&31L)==0)
            System.out.printf(Locale.ROOT,"P121_RAW_READBACK n=%d directSections=%d shadowMatches=%d legacyFallback=%d cells=%d verifyMs=%.3f%n",n,DIRECT.get(),MATCH.get(),FALLBACK.get(),proof.cells(),(System.nanoTime()-start)/1e6);
    }
    private record RawLayer(BitArray indexes,BlockState[] palette){
        BlockState get(int index){return palette[indexes==null?0:indexes.get(index)];}
    }
    private record RawSection(RawLayer[] layers){
        BlockState get(int x,int y,int z,int l){return l>=layers.length?BlockAir.STATE:layers[l].get((x<<8)+(z<<4)+y);}
    }
    /** Current immutable generation checkpoint only. Every native validity
     * check remains: v9 header, persistent palette widths/counts/all 4096
     * indices, each complete compound with name+states, exact native state
     * hash/registry identity, all layers and no trailing bytes. Older/unknown
     * version uses the original two-pass decoder, never a permissive fallback. */
    private static RawSection decodeCurrent(byte[] value,int y)throws IOException{
        var buf=Unpooled.wrappedBuffer(value);
        try{
            int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),storedY=buf.readByte();
            if(version!=9||layers<1||layers>2||storedY!=y)throw new IOException("unexpected subchunk header at "+y);
            var out=new RawLayer[layers];
            for(int layer=0;layer<layers;layer++){
                int header=buf.readUnsignedByte(),bits=header>>>1;
                if((header&1)!=0||!Set.of(0,1,2,3,4,5,6,8,16).contains(bits))throw new IOException("invalid persistent palette header "+header);
                var format=BitArrayVersion.get(bits,true);int count=1;BitArray indexes=null;
                if(bits!=0){
                    int[] words=new int[format.getWordsForSize(4096)];
                    for(int i=0;i<words.length;i++)words[i]=buf.readIntLE();
                    count=buf.readIntLE();
                    if(count<1||count>format.maxEntryValue+1||count>65536)throw new IOException("invalid persistent palette count");
                    indexes=format.createArray(4096,words);
                    for(int i=0;i<4096;i++)if(indexes.get(i)>=count)throw new IOException("out-of-range palette slot "+i);
                }
                var palette=new BlockState[count];
                try(var nbt=NbtUtils.createReaderLE(new io.netty.buffer.ByteBufInputStream(buf))){
                    for(int i=0;i<count;i++){
                        Object obj=nbt.readTag();
                        if(!(obj instanceof NbtMap tag)||tag.getString("name").isEmpty()||!tag.containsKey("states"))throw new IOException("missing palette state");
                        int storedVersion=tag.getInt("version");
                        if(storedVersion<NetworkConstants.BLOCK_STATE_VERSION_NO_REVISION)return null;
                        var builder=tag.toBuilder();builder.remove("version");
                        int hash=HashUtils.fnv1a_32_nbt(builder.build());
                        BlockState state=Registries.BLOCKSTATE.get(hash);
                        if(state==null||state.getIdentifier().equals("minecraft:unknown"))throw new IOException("unknown persisted palette block state "+hash);
                        palette[i]=state;
                    }
                }
                out[layer]=new RawLayer(indexes,palette);
            }
            if(buf.isReadable())throw new IOException("trailing bytes in persistent palettes");
            return new RawSection(out);
        }catch(RuntimeException failure){throw new IOException("cannot directly decode subchunk "+y,failure);}finally{buf.release();}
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
