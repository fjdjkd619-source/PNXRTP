package org.powernukkitx.terra.crosschunk.journal;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

/** Versioned independent loot rolls for a named structure chest. No global
 * Random, time, chunk scheduling or iteration order. Roll ONCE before the
 * winning BlockEntityIntent enters the WAL; persisted Items are authoritative.
 * This is selection only; native NBT and authored table integration follow. */
public final class DeterministicStructureLoot {
    private DeterministicStructureLoot(){}
    public record Entry(String id,int slot,int chanceBasisPoints,int minCount,int maxCount){
        public Entry{validateId(id);if(slot<0||slot>=27||chanceBasisPoints<0||chanceBasisPoints>10000||minCount<1||maxCount<minCount||maxCount>64)throw new IllegalArgumentException("Invalid bounded chest loot entry");}
    }
    public record Roll(String id,int slot,int count){}
    private static void validateId(String id){if(id==null||!id.matches("[a-z0-9_.:-]{1,96}"))throw new IllegalArgumentException("invalid stable loot identity");}
    public static List<Roll> select(PlacementKey placement,int chestX,int chestY,int chestZ,String table,List<Entry> entries){
        Objects.requireNonNull(placement);validateId(table);entries=List.copyOf(entries);
        if(entries.size()>27)throw new IllegalArgumentException("Too many unique chest slot entries");
        var ids=new HashSet<String>();var slots=new HashSet<Integer>();var out=new ArrayList<Roll>();
        for(var e:entries){if(!ids.add(e.id)||!slots.add(e.slot))throw new IllegalArgumentException("Duplicate stable loot entry or chest slot");
            if(roll(placement,chestX,chestY,chestZ,table,e.id,"chance",10000)>=e.chanceBasisPoints)continue;
            int count=e.minCount+roll(placement,chestX,chestY,chestZ,table,e.id,"count",e.maxCount-e.minCount+1);out.add(new Roll(e.id,e.slot,count));}
        return out.stream().sorted(Comparator.comparingInt(Roll::slot)).toList();
    }
    private static MessageDigest hash(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static void string(MessageDigest h,String s){byte[] b=s.getBytes(StandardCharsets.UTF_8);h.update(ByteBuffer.allocate(4).putInt(b.length).array());h.update(b);}
    private static int roll(PlacementKey p,int x,int y,int z,String table,String entry,String purpose,int bound){
        // Independent, unbiased uniform integer. World name and volatile
        // placement order are deliberately excluded; seed+root origin+chest
        // identity make distinct instances differ without changing a replay.
        long limit=(1L<<32)/bound*bound;
        for(int counter=0;counter<Integer.MAX_VALUE;counter++){
            var h=hash();string(h,"pnxterra-structure-loot-v1");string(h,p.featureId());string(h,p.structureId());string(h,table);string(h,entry);string(h,purpose);
            h.update(ByteBuffer.allocate(40).putLong(p.worldSeed()).putInt(p.originX()).putInt(p.originY()).putInt(p.originZ()).putInt(p.rotationQuarterTurns()).putInt(x).putInt(y).putInt(z).putInt(counter).array());
            var b=ByteBuffer.wrap(h.digest());while(b.remaining()>=4){long n=Integer.toUnsignedLong(b.getInt());if(n<limit)return (int)(n%bound);}
        }
        throw new IllegalStateException("Loot entropy rejection budget exhausted");
    }
}
