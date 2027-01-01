package org.powernukkitx.terra.delegate;
import java.util.IdentityHashMap;
import java.util.Random;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

/** Independent reference map/eviction and thread-ownership contract. */
public final class OwnerStableViewsContracts {
    record K(int logical) {}
    record V(K base,K fluid,int serial) {}
    static void req(boolean x,String m){if(!x)throw new AssertionError(m);}
    public static void main(String[] args)throws Exception {
        AtomicInteger created=new AtomicInteger();
        var factory=(OwnerStableViews.Factory<K,V>)(b,f)->new V(b,f,created.incrementAndGet());
        var shadow=(OwnerStableViews.Shadow<K,V>)(b,f,v,w)->req(v.base()==b&&v.fluid()==f&&w.base()==b&&w.fluid()==f,"shadow semantic");
        var c=new OwnerStableViews<>(factory,shadow,false);
        K[] base=new K[80],fluid=new K[40];
        for(int i=0;i<base.length;i++)base[i]=new K(i%8);
        for(int i=0;i<fluid.length;i++)fluid[i]=new K(i%5);
        // Equal-value distinct native objects are not identity hits.
        req(base[0].equals(base[8])&&base[0]!=base[8],"test identity");
        IdentityHashMap<K,IdentityHashMap<K,V>> oracle=new IdentityHashMap<>();
        int count=0,hits=0,miss=0,clear=0;Random rng=new Random(676);
        K lastB=null,lastF=null;
        for(int n=0;n<200_000;n++){
            // Bias to actual hot repeated pairs but retain >512 unique identity pairs.
            K b=n%4==0&&lastB!=null?lastB:base[rng.nextInt(base.length)];
            K f=n%4==0&&lastF!=null?lastF:fluid[rng.nextInt(fluid.length)];
            var by=oracle.get(b);V expected=by==null?null:by.get(f);
            int before=created.get();
            V actual=c.lookup(b,f);
            req(actual.base()==b&&actual.fluid()==f,"wrong immutable identity pair");
            if(expected!=null){req(actual==expected&&created.get()==before,"wrong authoritative identity hit");hits++;}
            else {
                req(created.get()==before+1,"factory not called once for miss");miss++;
                if(count>=512){oracle.clear();count=0;by=null;clear++;}
                if(by==null){by=new IdentityHashMap<>();oracle.put(b,by);}
                by.put(f,actual);count++;
            }
            lastB=b;lastF=f;
        }
        req(clear>0&&hits>0&&miss>0,"positive nontrivial evidence");
        K testB=base[0],testF=fluid[0];V own=c.lookup(testB,testF);
        var other=new AtomicReference<V>();
        Thread t=new Thread(()->other.set(c.lookup(testB,testF)));t.start();t.join();
        req(other.get()!=own&&other.get().base()==testB,"non-owner must bypass map");
        req(c.lookup(testB,testF)==own,"non-owner changed owner hint");
        // Positive actual sampled hot shadow. First repeated hit and one periodic hit.
        AtomicInteger sampled=new AtomicInteger();
        var tr=new OwnerStableViews<>(factory,(K b,K f,V v,V w)->{shadow.verify(b,f,v,w);sampled.incrementAndGet();},true);
        V h=tr.lookup(testB,testF);
        for(int n=0;n<65536;n++)req(tr.lookup(testB,testF)==h,"sampled hot changed identity");
        req(sampled.get()==2,"first and periodic fresh-shadow witness");
        System.out.println("P121_STAGE676_OWNER_HOT_CONTRACT exact=true trials=200000 hits="+hits+" misses="+miss+" clears="+clear+" nonOwner=true sampled="+sampled.get());
    }
}
