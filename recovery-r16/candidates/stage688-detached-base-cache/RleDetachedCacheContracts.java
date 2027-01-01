package org.powernukkitx.terra;

import org.cloudburstmc.nbt.NbtMap;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.block.BlockStateImpl;
import org.powernukkitx.block.property.type.BlockPropertyType;

/** Pure native BlockStateImpl identity, both layers, negative-height and budget contracts. */
public final class RleDetachedCacheContracts{
    static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
    static BlockState nativeState(int hash){
        return new BlockStateImpl("minecraft:air",hash,(short)0,new BlockPropertyType.BlockPropertyValue[0],NbtMap.EMPTY);
    }
    public static void main(String[] args){
        BlockState a=nativeState(11),a2=nativeState(11),b=nativeState(12),c=nativeState(13);
        need(a!=a2&&a.equals(a2),"native equal-value distinct references required");
        RleDetachedCache.Reader source=(x,y,z,layer)->layer==1?(y==-64||y==319?c:a):
                (y<0?((x+z)%2==0?a:a2):y<63?b:(y<65?a2:c));
        var s=RleDetachedCache.Snapshot.capture(-64,319,source);
        need(s!=null,"native capture refused");
        long count=s.verify(source);
        need(count==196608,"exact full native two-layer cells");
        need(s.get(0,-1,0,0)==a&&s.get(0,-1,1,0)==a2,"native identity merged incorrectly");
        need(s.get(15,-64,15,1)==c&&s.get(15,319,15,1)==c&&s.get(15,318,15,1)==a,"boundary layers");
        need(RleDetachedCache.Snapshot.capture(-63,319,source)==null,"unaligned bounds accepted");
        need(RleDetachedCache.Snapshot.capture(-64,319,(x,y,z,l)->null)==null,"unknown state accepted");
        boolean mismatch=false;
        try{s.verify((x,y,z,l)->x==0&&y==-64&&z==0&&l==0?a2:source.get(x,y,z,l));}
        catch(IllegalStateException expected){mismatch=true;}
        need(mismatch,"distinct state identity mismatch missed");
        var store=new RleDetachedCache.Store();
        for(int i=0;i<RleDetachedCache.ENTRY_CAP;i++)need(store.put(i,s)==s,"sparse insertion");
        need(store.size()==2048&&store.bytes<=RleDetachedCache.BYTE_CAP,"entry cap");
        need(store.get(0)==s,"touch oldest");
        store.put(2048,s);
        need(store.size()==2048&&store.get(0)==s&&store.get(1)==null&&store.evictions==1,"LRU cap/ordering");
        need(store.put(0,s)==s&&store.size()==2048,"idempotent key");
        store.clear();need(store.size()==0&&store.bytes==0,"clear");
        var dense=RleDetachedCache.Snapshot.capture(-64,319,(x,y,z,l)->((y&1)==0?a:a2));
        need(dense!=null,"dense capture");
        for(int i=0;i<128;i++){need(store.put(i,dense)==dense,"dense insertion");need(store.bytes<=RleDetachedCache.BYTE_CAP,"byte cap exceeded");}
        need(store.size()<128&&store.size()>0&&store.evictions>1,"byte eviction absent");
        store.clear();need(store.size()==0&&store.bytes==0,"dense clear");
        System.out.printf("P121_STAGE688_CONTRACTS exactCells=%d denseBytes=%d entryCap=%d byteCap=%d%n",count,dense.retainedBytes(),RleDetachedCache.ENTRY_CAP,RleDetachedCache.BYTE_CAP);
    }
}
