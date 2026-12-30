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
    private record Piece(String type,int x0,int y0,int z0,int x1,int y1,int z1){
        boolean contains(int x,int y,int z){return x>=x0&&x<=x1&&y>=y0&&y<=y1&&z>=z0&&z<=z1;}
    }
    public static final class Target {
        private final List<Piece> pieces;
        private Target(List<Piece> pieces){this.pieces=List.copyOf(pieces);}
        public String firstHit(int x,int y,int z){for(var p:pieces)if(p.contains(x,y,z))return p.type;return null;}
        public int pieceCount(){return pieces.size();}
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
        return new Target(p);
    }
    public static Target forChunk(Level level,Generator generator,int cx,int cz){
        if(level.getGenerator()!=generator)throw new IllegalArgumentException("native reservation generator/world mismatch");
        NativeReservationGeometry.requireSafeChunk(cx,cz,9);
        var perGenerator=TARGETS.get(generator,unused->Caffeine.newBuilder().maximumWeight(MAX_TARGET_WEIGHT)
                .weigher((Long key,Target value)->(int)Math.min(Integer.MAX_VALUE,8L+value.pieceCount()))
                .executor(Runnable::run).build());
        return perGenerator.get(Level.chunkHash(cx,cz),unused->plan(level,generator,cx,cz));
    }
}
