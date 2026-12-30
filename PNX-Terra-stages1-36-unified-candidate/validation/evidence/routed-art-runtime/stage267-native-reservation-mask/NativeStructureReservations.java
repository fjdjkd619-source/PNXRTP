package org.powernukkitx.level.generator.object.structures.utils;

import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.Generator;
import org.powernukkitx.level.generator.populator.normal.*;
import java.util.ArrayList;
import java.util.List;

/** Detached reservations of the five native plans whose geometry is deterministic
 * before native generation. Additional native populators need their own verified
 * detached planners, not guessed radius boxes. No stateful start or Level is retained. */
public final class NativeStructureReservations {
    private NativeStructureReservations(){}
    static final int MAX_TARGET_WEIGHT=32768;
    static final int MAX_GENERATORS=8;
    private static final Cache<Generator,Cache<Long,Target>> TARGETS=Caffeine.newBuilder()
            .weakKeys().maximumSize(MAX_GENERATORS).executor(Runnable::run).build();
    record Piece(String type,int x0,int y0,int z0,int x1,int y1,int z1){
        boolean contains(int x,int y,int z){return x>=x0&&x<=x1&&y>=y0&&y<=y1&&z>=z0&&z<=z1;}
    }
    private static final String[] TYPE_ORDER={
            "minecraft:trial_chambers","minecraft:ancient_city","minecraft:mineshaft","minecraft:stronghold","minecraft:monument"};
    private static final int LOW=-64,HIGH=319,WORDS=6,COLUMN_COUNT=256;
    private static int typeIndex(String type){
        for(int i=0;i<TYPE_ORDER.length;i++) if(TYPE_ORDER[i].equals(type)) return i;
        throw new IllegalArgumentException("unknown native reservation type "+type);
    }
    public static final class Target {
        private final List<Piece> pieces;
        private final int cx,cz;
        private final long[][] masks;
        private final int weight;
        Target(int cx,int cz,List<Piece> pieces){
            this.cx=cx;this.cz=cz;this.pieces=List.copyOf(pieces);
            // Few boxes are cheaper as direct comparisons. For a populated
            // city/shaft use exact per-column vertical bit coverage per type.
            int previous=-1;boolean ordered=true;
            for(var p:pieces){int t=typeIndex(p.type);if(t<previous)ordered=false;previous=t;}
            if(pieces.size()<=4||!ordered){masks=null;weight=8+pieces.size();return;}
            masks=new long[TYPE_ORDER.length][];int allocated=0;
            int baseX=cx<<4,baseZ=cz<<4;
            for(var p:pieces){
                int y0=Math.max(LOW,p.y0),y1=Math.min(HIGH,p.y1);
                int x0=Math.max(baseX,p.x0),x1=Math.min(baseX+15,p.x1);
                int z0=Math.max(baseZ,p.z0),z1=Math.min(baseZ+15,p.z1);
                if(y0>y1||x0>x1||z0>z1)continue;
                int type=typeIndex(p.type);
                if(masks[type]==null){masks[type]=new long[COLUMN_COUNT*WORDS];allocated+=COLUMN_COUNT*WORDS;}
                for(int z=z0-baseZ;z<=z1-baseZ;z++)for(int x=x0-baseX;x<=x1-baseX;x++){
                    int offset=(z*16+x)*WORDS;
                    fill(masks[type],offset,y0-LOW,y1-LOW);
                }
            }
            // Weight in approximately 64-byte slots includes each stored mask
            // long, list, target and native piece records. Oversized values
            // return complete; the cache evicts rather than clipping geometry.
            weight=(int)Math.min(Integer.MAX_VALUE,8L+pieces.size()+allocated/8L);
        }
        private static void fill(long[] m,int off,int y0,int y1){
            int a=y0>>6,b=y1>>6;
            long low=-1L<<(y0&63),high=-1L>>>(63-(y1&63));
            if(a==b){m[off+a]|=low&high;return;}
            m[off+a]|=low;for(int k=a+1;k<b;k++)m[off+k]=-1L;m[off+b]|=high;
        }
        public String firstHit(int x,int y,int z){
            if(masks==null||(x>>4)!=cx||(z>>4)!=cz||y<LOW||y>HIGH){
                for(var p:pieces)if(p.contains(x,y,z))return p.type;return null;
            }
            int q=y-LOW,i=((z&15)*16+(x&15))*WORDS+(q>>6);long bit=1L<<(q&63);
            for(int t=0;t<masks.length;t++)if(masks[t]!=null&&(masks[t][i]&bit)!=0)return TYPE_ORDER[t];
            return null;
        }
        public int pieceCount(){return pieces.size();}
        int weight(){return weight;}
    }
    private static void collect(List<Piece> dst,String type,List<BoundingBox> boxes){
        for(var b:boxes)dst.add(new Piece(type,b.x0,b.y0,b.z0,b.x1,b.y1,b.z1));
    }
    private static Target plan(Level level,Generator generator,int cx,int cz){
        var p=new ArrayList<Piece>();
        collect(p,"minecraft:trial_chambers",TrialChambersPopulator.protectedPieceBounds(level,generator,cx,cz));
        collect(p,"minecraft:ancient_city",AncientCityPopulator.protectedPieceBounds(level,generator,cx,cz));
        collect(p,"minecraft:mineshaft",MineshaftPopulator.protectedPieceBounds(level,generator,cx,cz));
        collect(p,"minecraft:stronghold",StrongholdPopulator.protectedPieceBounds(level,generator,cx,cz));
        collect(p,"minecraft:monument",OceanMonumentPopulator.protectedPieceBounds(level,generator,cx,cz));
        return new Target(cx,cz,p);
    }
    public static Target forChunk(Level level,Generator generator,int cx,int cz){
        if(level.getGenerator()!=generator)throw new IllegalArgumentException("native reservation generator/world mismatch");
        NativeReservationGeometry.requireSafeChunk(cx,cz,9);
        var perGenerator=TARGETS.get(generator,unused->Caffeine.newBuilder().maximumWeight(MAX_TARGET_WEIGHT)
                .weigher((Long key,Target value)->value.weight())
                .executor(Runnable::run).build());
        return perGenerator.get(Level.chunkHash(cx,cz),unused->plan(level,generator,cx,cz));
    }
}
