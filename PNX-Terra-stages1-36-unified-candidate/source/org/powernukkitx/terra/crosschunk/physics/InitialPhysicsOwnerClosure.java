package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;

import java.util.*;

/**
 * Pure bounded planning of all direct normal-update participants, following
 * their own complete generation projections until a fixed point. No force
 * loads, publication, native mutations, storage claims or physics settlement.
 * Unknown participant projections are not empty and must be obtained by a
 * separately authorized private generation protocol. Cascading fluid/entity/
 * scheduled effects still need an independent bounded ownership protocol.
 */
public final class InitialPhysicsOwnerClosure {
    public static final int MAX_OWNERS=8, MAX_ACTIVE_ROOTS=4096;
    private static final int MIN_Y=-64, MAX_Y=319;
    private InitialPhysicsOwnerClosure() {}

    public enum Status { DIRECT_CLOSURE_COMPLETE, MISSING_PROJECTION, OWNER_LIMIT, ROOT_LIMIT }
    public record Projection(ChunkPos target, String projectionSha256, List<PhysicsIntent> intents) {
        public Projection {
            Objects.requireNonNull(target,"target");
            if(projectionSha256==null||!projectionSha256.matches("[0-9a-f]{64}"))
                throw new IllegalArgumentException("Invalid projection identity");
            intents=List.copyOf(intents);
            if(intents.size()>16*16*384)throw new IllegalArgumentException("Projection physics input limit");
            for(PhysicsIntent intent:intents){
                if(!target.equals(intent.chunk()))throw new IllegalArgumentException("Foreign target root");
                if(intent.y()<MIN_Y||intent.y()>MAX_Y)throw new IllegalArgumentException("Root outside dimension");
            }
            intents=intents.stream().sorted(Comparator.comparingInt(PhysicsIntent::x)
                    .thenComparingInt(PhysicsIntent::y).thenComparingInt(PhysicsIntent::z)
                    .thenComparing(PhysicsIntent::applyPhysics)).toList();
        }
    }

    public record Plan(Status status, List<ChunkPos> owners, List<ChunkPos> missing,
                       Map<ChunkPos,String> examinedProjectionSha256, List<PhysicsIntent> activeRoots) {
        public Plan {
            Objects.requireNonNull(status,"status");
            owners=List.copyOf(owners);missing=List.copyOf(missing);
            examinedProjectionSha256=Map.copyOf(examinedProjectionSha256);
            activeRoots=List.copyOf(activeRoots);
        }
        /** This is a geometric direct-closure result, never permission to dispatch. */
        public boolean hasCompleteDirectClosure(){return status==Status.DIRECT_CLOSURE_COMPLETE;}
    }

    private record Root(int x,int y,int z) implements Comparable<Root>{
        @Override public int compareTo(Root other){
            int c=Integer.compare(x,other.x);if(c==0)c=Integer.compare(y,other.y);
            return c==0?Integer.compare(z,other.z):c;
        }
    }

    public static Plan plan(Collection<ChunkPos> requested, Map<ChunkPos,Projection> available) {
        Objects.requireNonNull(requested,"requested"); available=Map.copyOf(available);
        if(requested.isEmpty()||requested.size()>64||available.size()>64)
            throw new IllegalArgumentException("Bounded participant projection inputs required");
        for(var e:available.entrySet())if(!e.getKey().equals(e.getValue().target()))
            throw new IllegalArgumentException("Projection key/target mismatch");
        TreeSet<ChunkPos> owners=new TreeSet<>(),pending=new TreeSet<>(),missing=new TreeSet<>();
        TreeMap<ChunkPos,String> examined=new TreeMap<>();
        TreeSet<Root> roots=new TreeSet<>();
        // Refuse rather than silently dropping the extra participant.
        for(ChunkPos p:new TreeSet<>(requested)){owners.add(Objects.requireNonNull(p));if(owners.size()>MAX_OWNERS)
            return result(Status.OWNER_LIMIT,owners,missing,examined,roots);}
        pending.addAll(owners);
        while(!pending.isEmpty()){
            ChunkPos owner=pending.pollFirst();
            Projection projection=available.get(owner);
            if(projection==null){missing.add(owner);continue;}
            examined.put(owner,projection.projectionSha256());
            for(PhysicsIntent i:projection.intents()){
                if(!i.applyPhysics())continue;
                if(!roots.add(new Root(i.x(),i.y(),i.z())))continue;
                if(roots.size()>MAX_ACTIVE_ROOTS)return result(Status.ROOT_LIMIT,owners,missing,examined,roots);
                // Horizontal direct neighbors can cross chunk borders. Vertical
                // neighbors have the same owner; layer1 shares the owner too.
                // Math.addExact avoids wrapping world coordinates into a foreign owner.
                for(ChunkPos direct:List.of(
                        ChunkPos.fromBlock(Math.subtractExact(i.x(),1),i.z()),
                        ChunkPos.fromBlock(Math.addExact(i.x(),1),i.z()),
                        ChunkPos.fromBlock(i.x(),Math.subtractExact(i.z(),1)),
                        ChunkPos.fromBlock(i.x(),Math.addExact(i.z(),1)))){
                    if(owners.add(direct)){
                        if(owners.size()>MAX_OWNERS)return result(Status.OWNER_LIMIT,owners,missing,examined,roots);
                        pending.add(direct);
                    }
                }
            }
        }
        return result(missing.isEmpty()?Status.DIRECT_CLOSURE_COMPLETE:Status.MISSING_PROJECTION,owners,missing,examined,roots);
    }

    /** A geometric two-way proof, separate from direct fixture admission. Every
     * external face-neighbor projection must be known, even when it contains
     * no reverse root. Unknown is never empty. This is not a storage permit:
     * the caller must pin immutable identity and arbitrate overlapping claims. */
    public record BoundaryPlan(Plan direct,List<ChunkPos> missingBoundary,
                               Map<ChunkPos,String> examinedBoundarySha256) {
        public BoundaryPlan {
            Objects.requireNonNull(direct);missingBoundary=List.copyOf(missingBoundary);
            examinedBoundarySha256=Map.copyOf(examinedBoundarySha256);
        }
        public boolean complete(){return direct.hasCompleteDirectClosure()&&missingBoundary.isEmpty();}
    }

    public static BoundaryPlan planWithInboundBoundary(Collection<ChunkPos> requested,
                                                        Map<ChunkPos,Projection> available) {
        Objects.requireNonNull(requested);available=Map.copyOf(available);
        // Validate the same bounded input before constructing any envelope.
        Plan direct=plan(requested,available);
        var seeds=new TreeSet<>(requested);
        for(int pass=0;pass<=MAX_OWNERS;pass++) {
            if(!direct.hasCompleteDirectClosure())return new BoundaryPlan(direct,List.of(),Map.of());
            Set<ChunkPos> owners=Set.copyOf(direct.owners());
            var boundary=new TreeSet<ChunkPos>();
            for(var owner:owners) {
                // A chunk within integer block coordinates has no exterior
                // world neighbor beyond the representable horizontal limit.
                int min=Math.floorDiv(Integer.MIN_VALUE,16),max=Math.floorDiv(Integer.MAX_VALUE,16);
                if(owner.x()<min||owner.x()>max||owner.z()<min||owner.z()>max)
                    throw new IllegalArgumentException("Owner outside representable block coordinates");
                if(owner.x()>min)boundary.add(new ChunkPos(owner.x()-1,owner.z()));
                if(owner.x()<max)boundary.add(new ChunkPos(owner.x()+1,owner.z()));
                if(owner.z()>min)boundary.add(new ChunkPos(owner.x(),owner.z()-1));
                if(owner.z()<max)boundary.add(new ChunkPos(owner.x(),owner.z()+1));
            }
            boundary.removeAll(owners);
            var missing=new TreeSet<ChunkPos>();var checked=new TreeMap<ChunkPos,String>();
            var inbound=new TreeSet<ChunkPos>();
            for(var exterior:boundary) {
                var projection=available.get(exterior);
                if(projection==null){missing.add(exterior);continue;}
                checked.put(exterior,projection.projectionSha256());
                for(var root:projection.intents())if(root.applyPhysics()) {
                    // Only roots on an exterior chunk face can enter an
                    // owner. Chunk arithmetic cannot wrap: exterior was
                    // constructed inside the representable world envelope.
                    int x=Math.floorMod(root.x(),16),z=Math.floorMod(root.z(),16);
                    if((x==0&&owners.contains(new ChunkPos(exterior.x()-1,exterior.z())))
                            ||(x==15&&owners.contains(new ChunkPos(exterior.x()+1,exterior.z())))
                            ||(z==0&&owners.contains(new ChunkPos(exterior.x(),exterior.z()-1)))
                            ||(z==15&&owners.contains(new ChunkPos(exterior.x(),exterior.z()+1)))) {
                        inbound.add(exterior);break;
                    }
                }
            }
            if(inbound.isEmpty())return new BoundaryPlan(direct,List.copyOf(missing),checked);
            // Every inbound root becomes a participant, and its own outgoing
            // closure can add additional owners before recomputing boundary.
            seeds.addAll(inbound);direct=plan(seeds,available);
        }
        throw new IllegalStateException("Bidirectional owner closure exceeded bounded convergence");
    }

    private static Plan result(Status status, SortedSet<ChunkPos> owners, SortedSet<ChunkPos> missing,
                               Map<ChunkPos,String> examined, SortedSet<Root> roots){
        return new Plan(status,List.copyOf(owners),List.copyOf(missing),examined,
                roots.stream().map(p->new PhysicsIntent(p.x,p.y,p.z,true)).toList());
    }
}
