package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
public final class RegionalEventRoutingContracts {
    static int checks;
    static void must(boolean v,String m){checks++;if(!v)throw new AssertionError(m);}
    static void rejected(Runnable fn){try{fn.run();throw new AssertionError("accepted invalid");}catch(IllegalArgumentException expected){checks++;}}
    static PlacementKey key(String w,int x,int z,long seq){return new PlacementKey(w,42,ChunkPos.fromBlock(x,z),"test","root",x,64,z,0,seq);}
    public static void main(String[] args){
        var w="world|42|dimension=0";var other="world|42|dimension=1";
        for(int x:new int[]{Integer.MIN_VALUE,-1025,-1024,-33,-32,-31,-1,0,1,31,32,33,1023,1024,Integer.MAX_VALUE})
          for(int z:new int[]{Integer.MIN_VALUE,-33,-32,-1,0,31,32,33,Integer.MAX_VALUE}){
            var c=new ChunkPos(x,z);var r=RegionalEventRouting.region(w,c);
            must((long)r.x()*32<=x&&x<(long)r.x()*32+32,"signed x");
            must((long)r.z()*32<=z&&z<(long)r.z()*32+32,"signed z");
            must(!r.equals(RegionalEventRouting.region(other,c)),"world segregation");
            must(RegionalEventRouting.route(new JournalEvent.AnchorStarted(1,w,c)).owner().equals(r),"start");
            must(RegionalEventRouting.route(new JournalEvent.AnchorCompleted(2,w,c)).owner().equals(r),"complete");
            must(RegionalEventRouting.route(new JournalEvent.ChunkApplied(3,w,c,"abc")).owner().equals(r),"ack");
          }
        byte[] b={1};var k=key(w,-1,-1,0);
        var uuid=EntitySpawnIntent.deterministicUuid(k.stableId(),0);
        var record=new PlacementRecord(k,List.of(new BlockWrite(0,64,-1,0,b),new BlockWrite(0,64,-1,1,b)),
            List.of(new BlockEntityIntent(-513,64,0,"Chest",b)),List.of(new PhysicsIntent(512,64,512,true)),
            List.of(new EntitySpawnIntent(uuid,"minecraft:zombie",-0.1,64,0.1,0,0,b)));
        var route=RegionalEventRouting.route(new JournalEvent.PlacementCommitted(4,record));
        must(route.requiredRegions().size()==5,"owner and four cross-region targets");
        must(route.globalActorOwners().equals(Set.of(uuid)),"global UUID responsibility");
        must(route.targets().values().stream().flatMap(List::stream).collect(java.util.stream.Collectors.toSet()).equals(record.targetChunks()),"all targets");
        must(route.targets().values().stream().mapToInt(List::size).sum()==record.targetChunks().size(),"no duplicate references");
        must(!route.targets().containsKey(route.owner()),"owner cannot disappear when no local target");
        try{route.targets().clear();throw new AssertionError("mutable targets");}catch(UnsupportedOperationException ok){checks++;}
        rejected(()->RegionalEventRouting.route(new JournalEvent.AnchorStarted(0,w,new ChunkPos(0,0))));
        var wrong=new TreeMap<RegionalEventRouting.Region,List<ChunkPos>>();
        wrong.put(RegionalEventRouting.region(w,new ChunkPos(0,0)),List.of(new ChunkPos(32,0)));
        rejected(()->new RegionalEventRouting.Route(1,RegionalEventRouting.region(w,new ChunkPos(0,0)),wrong,Set.of()));
        var rng=new Random(297);
        for(int i=1;i<=10_000;i++){
            int x=rng.nextInt(2_000_000)-1_000_000,z=rng.nextInt(2_000_000)-1_000_000;
            var key=key(w,x,z,i);var writes=new ArrayList<BlockWrite>();
            for(int j=0;j<20;j++)writes.add(new BlockWrite(x+rng.nextInt(513)-256,64,z+rng.nextInt(513)-256,j%2,b));
            var rec=new PlacementRecord(key,writes);
            var r=RegionalEventRouting.route(new JournalEvent.PlacementCommitted(i,rec));
            var projected=new TreeSet<ChunkPos>();
            for(var e:r.targets().entrySet())for(var c:e.getValue()){
                must(projected.add(c),"duplicate");
                must(RegionalEventRouting.region(w,c).equals(e.getKey()),"target region");
            }
            must(projected.equals(rec.targetChunks()),"no target lost");
            must(r.requiredRegions().contains(RegionalEventRouting.region(w,key.anchor())),"source owner");
            must(r.equals(RegionalEventRouting.route(new JournalEvent.PlacementCommitted(i,rec))),"deterministic");
        }
        System.out.println("REGIONAL_EVENT_ROUTING_CONTRACTS_PASS checks="+checks+" seededPlacements=10000");
    }
}
