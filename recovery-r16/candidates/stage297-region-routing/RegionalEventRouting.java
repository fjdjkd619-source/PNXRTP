package org.powernukkitx.terra.crosschunk.journal;

import java.util.*;

/**
 * Candidate ONLY: exact spatial ownership for a future segmented authority.
 * One placement payload belongs to its source region; all distinct target regions
 * must retain a reference, even if the source is elsewhere. No journal deletion,
 * checkpoint reuse, actor UUID scoping, or production wiring is authorized here.
 */
final class RegionalEventRouting {
    static final int REGION_CHUNKS = 32;
    record Region(String worldKey, int x, int z) implements Comparable<Region> {
        Region {
            Objects.requireNonNull(worldKey, "world");
            if (worldKey.isBlank()) throw new IllegalArgumentException("Empty world");
        }
        @Override public int compareTo(Region r) {
            int w=worldKey.compareTo(r.worldKey);
            if(w!=0)return w;
            int a=Integer.compare(x,r.x);
            return a!=0?a:Integer.compare(z,r.z);
        }
    }
    record Route(long sequence, Region owner, SortedMap<Region, List<ChunkPos>> targets,
                 Set<UUID> globalActorOwners) {
        Route {
            if(sequence<=0)throw new IllegalArgumentException("Invalid authoritative sequence");
            Objects.requireNonNull(owner,"owner");
            var copy=new TreeMap<Region,List<ChunkPos>>();
            targets.forEach((region, chunks)->{
                if(!region.worldKey().equals(owner.worldKey())||chunks.isEmpty())
                    throw new IllegalArgumentException("Invalid target region");
                var canonical=new TreeSet<>(chunks);
                if(canonical.size()!=chunks.size())throw new IllegalArgumentException("Duplicate target chunk");
                for(var c:canonical)if(!region.equals(region(owner.worldKey(),c)))
                    throw new IllegalArgumentException("Foreign target chunk");
                copy.put(region,List.copyOf(canonical));
            });
            targets=Collections.unmodifiableSortedMap(copy);
            globalActorOwners=Set.copyOf(globalActorOwners);
        }
        Set<Region> requiredRegions(){
            var out=new TreeSet<>(targets.keySet());out.add(owner);
            return Collections.unmodifiableSet(out);
        }
    }
    static Region region(String worldKey, ChunkPos chunk){
        Objects.requireNonNull(chunk,"chunk");
        return new Region(worldKey,Math.floorDiv(chunk.x(),REGION_CHUNKS),
                Math.floorDiv(chunk.z(),REGION_CHUNKS));
    }
    static Route route(JournalEvent event){
        Objects.requireNonNull(event,"event");
        return switch(event){
            case JournalEvent.AnchorStarted e -> point(e.sequence(),e.worldKey(),e.anchor());
            case JournalEvent.AnchorCompleted e -> point(e.sequence(),e.worldKey(),e.anchor());
            case JournalEvent.ChunkApplied e -> point(e.sequence(),e.worldKey(),e.target());
            case JournalEvent.PlacementCommitted e -> {
                var record=e.record();var key=record.key();
                var targets=new TreeMap<Region,List<ChunkPos>>();
                // The canonical existing implementation includes writes on both layers, NBT,
                // deferred physics and fractional entity coordinates, with fan-out bound.
                for(var target:record.targetChunks())
                    targets.computeIfAbsent(region(key.worldKey(),target),r->new ArrayList<>()).add(target);
                var globalActors=new HashSet<UUID>();
                for(var actor:record.entitySpawns())globalActors.add(actor.stableUuid());
                yield new Route(e.sequence(),region(key.worldKey(),key.anchor()),targets,globalActors);
            }
        };
    }
    private static Route point(long seq,String world,ChunkPos pos){
        var r=region(world,pos);var targets=new TreeMap<Region,List<ChunkPos>>();
        targets.put(r,List.of(pos));
        return new Route(seq,r,targets,Set.of());
    }
    private RegionalEventRouting(){}
}
