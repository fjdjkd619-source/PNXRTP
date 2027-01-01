package org.powernukkitx.terra.crosschunk.finalize;

import io.netty.buffer.Unpooled;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.powernukkitx.block.*;
import org.powernukkitx.block.property.CommonBlockProperties;
import org.powernukkitx.level.format.bitarray.BitArrayVersion;
import org.powernukkitx.network.NetworkConstants;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.util.*;

public final class RawReadbackContracts687 {
    static final ChunkPos TARGET=new ChunkPos(5,12);
    static BlockState AIR,STONE,LEAF_OFF,LEAF_ON;
    static int VERSION;
    static int n;
    record Data(byte[] raw,PnxDurableProjectionReadback.Proof proof,int sy) {}
    static void ensure(boolean b,String m){if(!b)throw new AssertionError(m);}
    static void init()throws Exception{
        AIR=BlockAir.STATE;STONE=BlockStone.PROPERTIES.getDefaultState();
        LEAF_OFF=BlockSpruceLeaves.PROPERTIES.getDefaultState()
            .setPropertyValue(BlockSpruceLeaves.PROPERTIES,CommonBlockProperties.PERSISTENT_BIT,false)
            .setPropertyValue(BlockSpruceLeaves.PROPERTIES,CommonBlockProperties.UPDATE_BIT,false);
        LEAF_ON=LEAF_OFF.setPropertyValue(BlockSpruceLeaves.PROPERTIES,CommonBlockProperties.UPDATE_BIT,true);
        VERSION=NetworkConstants.BLOCK_STATE_VERSION_NO_REVISION;
        ensure(VERSION!=0,"current block version");
        for(var state:List.of(AIR,STONE,LEAF_OFF,LEAF_ON)){
            var old=Registries.BLOCKSTATE.get(state.blockStateHash());
            if(old==null)Registries.BLOCKSTATE.register(state.blockStateHash(),state);
            ensure(Registries.BLOCKSTATE.get(state.blockStateHash())==state,"canonical native state");
            ensure(state.getBlockStateTag().getInt("version")==VERSION,"native tag version");
        }
    }
    static int slot(int index,int layer,int count){ return Math.floorMod((index^(index>>>4))+layer*5,count); }
    static BlockState[] states(int bits,int layer,boolean changed){
        if(bits==0)return new BlockState[]{layer==0?STONE:AIR};
        return layer==0?new BlockState[]{changed?LEAF_ON:LEAF_OFF,STONE}:new BlockState[]{AIR,LEAF_OFF};
    }
    static NbtMap[] tags(BlockState[] states,boolean legacy) {
        NbtMap[] tags=new NbtMap[states.length];
        for(int i=0;i<tags.length;i++)tags[i]=legacy?states[i].getBlockStateTag().toBuilder().putInt("version",VERSION-256).build():states[i].getBlockStateTag();
        return tags;
    }
    // This writes the exact persistent native v9 layout, using native BitArray implementations/NBT writer.
    static byte[] raw(int bits,int sy,NbtMap[][] tags,boolean badUnprojectedSlot)throws Exception{
        var buf=Unpooled.buffer();
        try{
            buf.writeByte(9).writeByte(tags.length).writeByte(sy);
            for(int layer=0;layer<tags.length;layer++){
                buf.writeByte(bits<<1);var palette=tags[layer];
                if(bits!=0){
                    var a=BitArrayVersion.get(bits,true).createArray(4096);
                    for(int i=0;i<4096;i++)a.set(i,slot(i,layer,palette.length));
                    if(badUnprojectedSlot && layer==0)a.set(4095,palette.length);
                    for(int word:a.words())buf.writeIntLE(word);
                    buf.writeIntLE(palette.length);
                }
                try(var out=NbtUtils.createWriterLE(new io.netty.buffer.ByteBufOutputStream(buf))){
                    for(NbtMap tag:palette)out.writeTag(tag);
                }
            }
            byte[] data=new byte[buf.readableBytes()];buf.readBytes(data);return data;
        }finally{buf.release();}
    }
    static NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> winners(int bits,int sy,int layers,int count)throws Exception{
        var out=new TreeMap<PlacementProjection.Position,PlacementProjection.Winner>();
        for(int j=0;j<count;j++){
            int index=(j*17)&4095,layer=j&1;
            int x=80+((index>>>8)&15),z=192+((index>>>4)&15),y=sy*16+(index&15);
            var p=new PlacementProjection.Position(x,y,z,layer);
            var palette=states(bits,layer,false);
            var state=layer>=layers?AIR:palette[slot(index,layer,palette.length)];
            var prev=out.put(p,new PlacementProjection.Winner("contract",new BlockWrite(x,y,z,layer,PnxBlockStateCodec.encode(state))));
            ensure(prev==null,"fixture unique cell");
        }
        return out;
    }
    static Data data(int bits,int sy,int layers,boolean legacy,int count)throws Exception{
        var t=new NbtMap[layers][];
        for(int l=0;l<layers;l++)t[l]=tags(states(bits,l,false),legacy);
        var p=PnxDurableProjectionReadback.capture(TARGET,-64,319,winners(bits,sy,layers,count));
        return new Data(raw(bits,sy,t,false),p,sy);
    }
    static void verify(Data d)throws IOException{
        PnxDurableProjectionReadback.verify(d.proof,y->{ensure(y==d.sy,"single exact section callback");return d.raw;});
    }
    static void positive(String name,Data d)throws Exception{
        verify(d);System.out.println("CONTRACT "+name+" "+d.proof.cells()+" "+d.proof.sha256());n++;
    }
    static void negative(String name,Data d,byte[] bad)throws Exception{
        try{verify(new Data(bad,d.proof,d.sy));throw new AssertionError("accepted "+name);}
        catch(IOException expected){System.out.println("CONTRACT rejects-"+name);n++;}
    }
    static void suite()throws Exception{
        for(int bits:new int[]{0,1,2,3,4,5,6,8,16}){
            positive("width-"+bits+"-two-layers",data(bits,-1,2,false,844));
            positive("width-"+bits+"-one-layer",data(bits,19,1,false,844));
        }
        positive("legacy-known-fallback",data(2,4,2,true,844));
        // A missing second layer is native AIR. A missing raw section is also native AIR.
        var airW=new TreeMap<PlacementProjection.Position,PlacementProjection.Winner>();
        var airKey=new PlacementProjection.Position(80,-64,192,1);
        airW.put(airKey,new PlacementProjection.Winner("contract",new BlockWrite(80,-64,192,1,PnxBlockStateCodec.encode(AIR))));
        var airProof=PnxDurableProjectionReadback.capture(TARGET,-64,319,airW);
        positive("missing-section-air",new Data(null,airProof,-4));
        var b=data(2,4,2,false,844);
        byte[] bad=b.raw.clone();bad[0]=8;negative("wrong-version",b,bad);
        bad=b.raw.clone();bad[1]=0;negative("zero-layers",b,bad);
        bad=b.raw.clone();bad[1]=3;negative("extra-layers",b,bad);
        bad=b.raw.clone();bad[2]=5;negative("wrong-y",b,bad);
        bad=b.raw.clone();bad[3]|=1;negative("runtime-palette-header",b,bad);
        bad=b.raw.clone();bad[3]=14;negative("invalid-width",b,bad);
        bad=Arrays.copyOf(b.raw,b.raw.length+1);negative("trailing-byte",b,bad);
        bad=Arrays.copyOf(b.raw,b.raw.length-1);negative("truncated-nbt",b,bad);
        bad=Arrays.copyOf(b.raw,17);negative("truncated-words",b,bad);
        var palette=new NbtMap[][]{tags(states(2,0,false),false),tags(states(2,1,false),false)};
        // Cell 4095 is absent from the 844 projected winners yet must fail validation.
        ensure(winners(2,4,2,844).keySet().stream().noneMatch(p->(p.x()&15)==15 && (p.z()&15)==15 && (p.y()&15)==15),"bad slot not projected");
        negative("unprojected-slot-out-of-range",b,raw(2,4,palette,true));
        var missing=palette[0][1].toBuilder();missing.remove("states");
        palette[0][1]=missing.build();negative("missing-states",b,raw(2,4,palette,false));
        palette[0][1]=NbtMap.builder().putString("name","r16test:unregistered").putCompound("states",NbtMap.EMPTY).putInt("version",VERSION).build();
        negative("unknown-state",b,raw(2,4,palette,false));
        palette[0]=tags(states(2,0,true),false);
        negative("same-block-different-leaf-bit",b,raw(2,4,palette,false));
        // Full digest mismatch for the same valid palette, but a different state per proof cell.
        var swapped=palette[0][0];palette[0][0]=palette[0][1];palette[0][1]=swapped;
        negative("changed-projected-state",b,raw(2,4,palette,false));
        ensure(n==34,"contract count "+n);
        System.out.println("CONTRACT PASS "+n);
    }
    static void bench()throws Exception{
        // Multi-section real native raw bytes and one 844-cell projection; no SHADOW in timing.
        var all=new TreeMap<PlacementProjection.Position,PlacementProjection.Winner>();
        var raws=new TreeMap<Integer,byte[]>();
        for(int j=0;j<10;j++){
            int sy=j-3,bits=new int[]{1,2,3,4,5,6,8,16,2,3}[j];
            all.putAll(winners(bits,sy,2,j<4?85:84));
            raws.put(sy,raw(bits,sy,new NbtMap[][]{tags(states(bits,0,false),false),tags(states(bits,1,false),false)},false));
        }
        var proof=PnxDurableProjectionReadback.capture(TARGET,-64,319,all);
        ensure(proof.cells()==844,"owner-sized proof");
        var mx=(com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();
        ensure(mx.isThreadAllocatedMemorySupported()&&mx.isCurrentThreadCpuTimeSupported(),"HotSpot allocation/cpu accounting");
        if(!mx.isThreadAllocatedMemoryEnabled())mx.setThreadAllocatedMemoryEnabled(true);
        if(!mx.isThreadCpuTimeEnabled())mx.setThreadCpuTimeEnabled(true);
        long tidal=Thread.currentThread().threadId();
        for(int i=0;i<160;i++)PnxDurableProjectionReadback.verify(proof,raws::get);
        long[] ticks=new long[5],alloc=new long[5],wall=new long[5];
        for(int trial=0;trial<5;trial++){
            long c=mx.getCurrentThreadCpuTime(),a=mx.getThreadAllocatedBytes(tidal),w=System.nanoTime();
            for(int i=0;i<96;i++)PnxDurableProjectionReadback.verify(proof,raws::get);
            ticks[trial]=(mx.getCurrentThreadCpuTime()-c)/96;
            alloc[trial]=(mx.getThreadAllocatedBytes(tidal)-a)/96;
            wall[trial]=(System.nanoTime()-w)/96;
        }
        Arrays.sort(ticks);Arrays.sort(alloc);Arrays.sort(wall);
        System.out.println("P121_STAGE687_BENCH proof="+proof.sha256()+" cells="+proof.cells()+" sections="+raws.size()
            +" cpuNsMedian="+ticks[2]+" allocatedBytesMedian="+alloc[2]+" wallNsMedian="+wall[2]);
    }
    public static void main(String[] args)throws Exception{
        init();if(args.length==1 && "bench".equals(args[0]))bench();else suite();
    }
}
