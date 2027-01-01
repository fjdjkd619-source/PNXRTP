package org.powernukkitx.terra.delegate;

import java.util.IdentityHashMap;
import java.util.Objects;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Bounded per-anchor adapter-view reuse. Never caches coordinates or layer reads.
 * Keys are an exact immutable native base/fluid identity pair; the map is authoritative.
 * Only the creating thread accesses retained views. An off-thread caller gets a fresh view.
 */
final class OwnerStableViews<B,V> {
    interface Factory<B,V> { V create(B base,B fluid); }
    interface Shadow<B,V> { void verify(B base,B fluid,V view,V fresh); }
    private static final int CAP=512;
    private static final long SAMPLE_MASK=65535L;
    private static final AtomicLong IDS=new AtomicLong();
    private final Thread owner=Thread.currentThread();
    private final Factory<B,V> factory;
    private final Shadow<B,V> shadow;
    private final boolean trace;
    private final long id;
    private final IdentityHashMap<B,IdentityHashMap<B,V>> views=new IdentityHashMap<>();
    private int pairs;
    private B lastBase,lastFluid;
    private V lastView;
    private long hotHits,shadows;
    OwnerStableViews(Factory<B,V> factory, Shadow<B,V> shadow,boolean trace) {
        this.factory=Objects.requireNonNull(factory);
        this.shadow=Objects.requireNonNull(shadow);
        this.trace=trace;
        this.id=trace?IDS.incrementAndGet():0L;
    }
    V lookup(B base,B fluid) {
        Objects.requireNonNull(base); Objects.requireNonNull(fluid);
        if(Thread.currentThread()!=owner)return factory.create(base,fluid);
        if(lastView!=null&&lastBase==base&&lastFluid==fluid){
            if(trace){
                long n=++hotHits;
                if(n==1||(n&SAMPLE_MASK)==0){
                    var by=views.get(base);
                    if(by==null||by.get(fluid)!=lastView)throw new IllegalStateException("Stage676 authoritative hot identity changed");
                    shadow.verify(base,fluid,lastView,factory.create(base,fluid));
                    shadows++;
                    System.out.println("P121_STAGE676_STABLE_HOT id="+id+" n="+n+" shadows="+shadows+" skippedMapGets="+(2*(n-shadows))+" exact=true");
                }
            }
            return lastView;
        }
        var by=views.get(base);
        V value=by==null?null:by.get(fluid);
        if(value!=null)return remember(base,fluid,value);
        if(pairs>=CAP){
            // The one-pair hint must never outlive its authoritative map.
            lastBase=null;lastFluid=null;lastView=null;
            views.clear();pairs=0;by=null;
        }
        if(by==null){by=new IdentityHashMap<>();views.put(base,by);}
        value=Objects.requireNonNull(factory.create(base,fluid));
        by.put(fluid,value);pairs++;
        return remember(base,fluid,value);
    }
    private V remember(B b,B f,V v){lastBase=b;lastFluid=f;lastView=v;return v;}
}
