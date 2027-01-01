package org.powernukkitx.block;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.lang.ref.WeakReference;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

/** Exact ordinary leaf marking deferred across a private publication boundary. No force-load. */
public final class LeafDecayBoundary {
    private static final boolean FIXTURE=fixture();
    private static final boolean ENABLED=!(FIXTURE&&Boolean.getBoolean("pnxterra.fixture.stage674.unsafe"));
    private static final Map<Level,Bag> BAGS=Collections.synchronizedMap(new WeakHashMap<>());
    private static final AtomicLong SEQ=new AtomicLong();
    private static boolean fixture(){
        if(!Boolean.getBoolean("pnxterra.fixture.stage674.trace"))return false;
        try{
            Path root=Path.of(".").toRealPath(), marker=root.resolve(".pnxterra-local-protocol-fixture");
            return Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n");
        }catch(Exception e){return false;}
    }
    private record Pos(int x,int y,int z){}
    private record Intent(Pos pos, WeakReference<Chunk> owner, BlockState expected,long sequence){}
    private static final class Bag {
        final ConcurrentHashMap<Pos,Intent> live=new ConcurrentHashMap<>();
        final ConcurrentLinkedQueue<Intent> ready=new ConcurrentLinkedQueue<>();
        final AtomicInteger count=new AtomicInteger();
        void add(Intent i){ready.add(i);count.incrementAndGet();}
    }
    public static boolean fixtureEnabled(){return FIXTURE;}
    public static boolean ready(Chunk c){
        return !c.isDiscarded()&&c.isGenerationComplete()&&!c.isGenerationPublicationPending()&&c.isAvailable();
    }
    static boolean deferExact(Level level,BlockLeaves leaf){
        if(!ENABLED||level.getGenerator()==null||!level.getGenerator().requiresDurableChunkPublication())return false;
        var pos=new Pos(leaf.getFloorX(),leaf.getFloorY(),leaf.getFloorZ());
        var raw=level.getPhysicalChunkIfLoaded(pos.x>>4,pos.z>>4);
        // No ordinary target owner means no mutation or invented future owner.
        if(!(raw instanceof Chunk owner)||owner.isDiscarded())return true;
        if(level.isScopedColdGenerationOwner(owner)||ready(owner))return false;
        // Exact storage identity from the observed leaf, not from stale arbitrary source.
        BlockState expected=leaf.getBlockState();
        if(owner.getBlockState(pos.x&15,pos.y,pos.z&15,0)!=expected)return true;
        Bag b;
        synchronized(BAGS){b=BAGS.computeIfAbsent(level,l->new Bag());}
        AtomicReference<Intent> installed=new AtomicReference<>();
        b.live.compute(pos,(key,old)->{
            if(old!=null&&old.owner.get()==owner&&old.expected==expected)return old;
            var intent=new Intent(pos,new WeakReference<>(owner),expected,SEQ.incrementAndGet());
            installed.set(intent);return intent;
        });
        Intent added=installed.get();if(added!=null){witness("defer",added,owner);b.add(added);}
        return true;
    }
    private static void witness(String kind,Intent i,Chunk c){
        if(FIXTURE) System.out.printf(Locale.ROOT,"P121_STAGE674_LEAF phase=%s seq=%d target=%d,%d leaf=%d,%d,%d stateHash=%d pending=%b available=%b%n",
                kind,i.sequence,c.getX(),c.getZ(),i.pos.x,i.pos.y,i.pos.z,i.expected.blockStateHash(),c.isGenerationPublicationPending(),c.isAvailable());
    }
    /** Called once on the real owning level tick, not by an off-thread timer. */
    public static void drain(Level level){
        if(!ENABLED||level.getProvider()==null)return;
        Bag b; synchronized(BAGS){b=BAGS.get(level);} if(b==null)return;
        int budget=Math.min(512,b.count.get());
        for(int n=0;n<budget;n++){
            Intent i=b.ready.poll();if(i==null)break;b.count.decrementAndGet();
            // Superseded, discarded or unloaded owners are never re-created.
            if(b.live.get(i.pos)!=i)continue;
            Chunk c=i.owner.get();Pos p=i.pos;
            if(c==null||c.isDiscarded()||level.getPhysicalChunkIfLoaded(p.x>>4,p.z>>4)!=c){
                b.live.remove(p,i);continue;
            }
            if(!ready(c)){b.add(i);continue;}
            if(!b.live.remove(p,i))continue;
            BlockState current=c.getBlockState(p.x&15,p.y,p.z&15,0);
            if(current!=i.expected){witness("superseded",i,c);continue;}
            Block actual=level.getBlock(p.x,p.y,p.z,0,false);
            if(!(actual instanceof BlockLeaves leaves)||actual.getBlockState()!=i.expected||leaves.isCheckDecay()){
                witness("superseded",i,c);continue;
            }
            // Exact original native mutation, only after successful publication.
            leaves.setCheckDecay(true);
            if(level.setBlock(leaves,leaves,false,false))witness("replay",i,c);
            else witness("superseded",i,c);
        }
    }
}
