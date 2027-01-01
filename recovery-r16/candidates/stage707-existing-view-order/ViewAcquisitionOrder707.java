package org.powernukkitx.level;

import it.unimi.dsi.fastutil.longs.LongArrays;
import it.unimi.dsi.fastutil.longs.LongIterator;
import it.unimi.dsi.fastutil.longs.LongIterators;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Reorders one already-built native view-acquisition set, never creates a key,
 * demand, reference, role, readiness claim or new scheduling callback.
 */
public final class ViewAcquisitionOrder707 {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage707.viewOrder");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.stage707.viewOrderTrace");
    static final int MAX_KEYS=4096,MAX_RADIUS=32,NEAR_CLOSURE_RING=4;
    private static final AtomicLong BATCHES=new AtomicLong();
    private static final ThreadLocal<Witness> ACTIVE=new ThreadLocal<>();
    private ViewAcquisitionOrder707(){}
    public static boolean enabled(){return ENABLED;}
    public static boolean traceEnabled(){return TRACE;}
    static int ring(long hash,int cx,int cz){
        return (int)Math.min(Integer.MAX_VALUE,Math.max(Math.abs((long)Level.getHashX(hash)-cx),Math.abs((long)Level.getHashZ(hash)-cz)));
    }
    static int compare(long a,long b,int cx,int cz,int dx,int dz){
        long ax=(long)Level.getHashX(a)-cx,az=(long)Level.getHashZ(a)-cz;
        long bx=(long)Level.getHashX(b)-cx,bz=(long)Level.getHashZ(b)-cz;
        long ar=Math.max(Math.abs(ax),Math.abs(az)),br=Math.max(Math.abs(bx),Math.abs(bz));
        int cmp=Long.compare(ar,br);
        if(cmp!=0)return cmp;
        // Never favor a distant forward cell over a closer dependency shell.
        cmp=Long.compare(bx*dx+bz*dz,ax*dx+az*dz);
        if(cmp!=0)return cmp;
        cmp=Long.compare(ax*ax+az*az,bx*bx+bz*bz);
        if(cmp!=0)return cmp;
        cmp=Long.compare(ax,bx);
        return cmp!=0?cmp:Long.compare(az,bz);
    }
    static int[] direction(int cx,int cz,int prevX,int prevZ,boolean force){
        long dx=(long)cx-prevX,dz=(long)cz-prevZ;
        if(force||prevX==Integer.MIN_VALUE||prevZ==Integer.MIN_VALUE||Math.max(Math.abs(dx),Math.abs(dz))!=1)
            return new int[]{0,0};
        return new int[]{(int)dx,(int)dz};
    }
    static long[] orderedSnapshot(LongOpenHashSet view,int cx,int cz,int dx,int dz){
        int n=view.size();if(n>MAX_KEYS)return null;
        long[] keys=new long[n];int i=0;
        var it=view.longIterator();
        while(it.hasNext()){
            long key=it.nextLong();
            if(i>=n||Math.abs((long)Level.getHashX(key)-cx)>MAX_RADIUS||Math.abs((long)Level.getHashZ(key)-cz)>MAX_RADIUS)return null;
            keys[i++]=key;
        }
        if(i!=n)return null;
        LongArrays.quickSort(keys,(a,b)->compare(a,b,cx,cz,dx,dz));
        return keys;
    }
    public static LongIterator ordered(LongOpenHashSet view,int cx,int cz,int prevX,int prevZ,boolean force){
        if(!ENABLED&&!TRACE)return view.longIterator();
        ACTIVE.remove(); // a failed preceding acquisition must never create a stale trace
        int[] direction=direction(cx,cz,prevX,prevZ,force);
        long[] ordered=ENABLED?orderedSnapshot(view,cx,cz,direction[0],direction[1]):null;
        boolean sorted=ordered!=null;
        LongIterator nativeOrder=sorted?LongIterators.wrap(ordered):view.longIterator();
        if(!TRACE)return nativeOrder;
        long batch=BATCHES.incrementAndGet();
        if(batch>32&&(batch&63)!=0)return nativeOrder;
        return new Witness(nativeOrder,view.size(),cx,cz,direction[0],direction[1],sorted,batch);
    }
    private static final class Witness implements LongIterator {
        final LongIterator source;final int cells,cx,cz,dx,dz;final boolean sorted;final long batch;
        int visited,firstRing=-1,closureSeen,closurePrefix,enqueueWitnesses,currentRing;
        long key;boolean finished;
        Witness(LongIterator source,int cells,int cx,int cz,int dx,int dz,boolean sorted,long batch){
            this.source=source;this.cells=cells;this.cx=cx;this.cz=cz;this.dx=dx;this.dz=dz;this.sorted=sorted;this.batch=batch;
        }
        @Override public boolean hasNext(){
            boolean next=source.hasNext();
            if(!next&&!finished){
                finished=true;if(ACTIVE.get()==this)ACTIVE.remove();
                System.out.println("P121_STAGE707_ORDER batch="+batch+" enabled="+ENABLED+" sorted="+sorted
                    +" moving="+(dx!=0||dz!=0)+" cells="+cells+" visited="+visited+" firstRing="+firstRing
                    +" closureSeen="+closureSeen+" closurePrefix="+closurePrefix+" atMs="+System.currentTimeMillis());
            }
            return next;
        }
        @Override public long nextLong(){
            key=source.nextLong();currentRing=ring(key,cx,cz);visited++;
            if(firstRing<0)firstRing=currentRing;
            if(currentRing<=NEAR_CLOSURE_RING){
                closureSeen++;
                if(closurePrefix==visited-1)closurePrefix++;
            }
            ACTIVE.set(this);
            return key;
        }
        @Override public void remove(){source.remove();}
    }
    /** Called AFTER the actual original native pending.offerLast returned;
     * its boolean remains on the original operand stack. Observation only. */
    public static void noteEnqueue(boolean appended,long hash){
        if(!TRACE||!appended)return;
        Witness w=ACTIVE.get();
        if(w==null||w.finished||w.key!=hash||w.enqueueWitnesses>=2)return;
        try{
            // Confirm actual synchronous acquisition call context. A stale local
            // trace after an exceptional callback cannot be counted elsewhere.
            boolean exact=StackWalker.getInstance().walk(frames->{
                int mask=0;
                for(var iter=frames.iterator();iter.hasNext();){
                    var f=iter.next();
                    String c=f.getClassName(),m=f.getMethodName();
                    if(c.equals("org.powernukkitx.level.generator.ChunkGenerationManager")&&m.equals("onChunkViewAcquired"))mask|=1;
                    if(c.equals("org.powernukkitx.level.Level")&&m.equals("acquireChunkView"))mask|=2;
                    if(c.equals("org.powernukkitx.level.PlayerChunkManager")&&m.equals("updateServerViewChunks"))mask|=4;
                }
                return mask==7;
            });
            if(!exact)return;
            w.enqueueWitnesses++;
            System.out.println("P121_STAGE707_ENQUEUE batch="+w.batch+" enabled="+ENABLED+" sorted="+w.sorted
                +" moving="+(w.dx!=0||w.dz!=0)+" rank="+w.visited+" ring="+w.currentRing
                +" sameKey=true exactContext=true atMs="+System.currentTimeMillis());
        }catch(RuntimeException refused){
            System.out.println("P121_STAGE707_TRACE_ERROR "+refused.getClass().getName());
        }
    }
}
