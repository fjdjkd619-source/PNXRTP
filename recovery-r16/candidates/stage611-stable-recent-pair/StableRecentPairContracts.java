package org.powernukkitx.terra.delegate;
import java.util.*;

public final class StableRecentPairContracts {
    static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
    public static void main(String[] args) {
        StableRecentPair<Object> pair=new StableRecentPair<>();
        Object a=new String("a"),a2=new String("a"),f=new String("f"),f2=new String("f"),v=new Object();
        req(pair.find(a,f)==null,"initial miss");
        pair.remember(a,f,v);req(pair.find(a,f)==v,"same reference returns exact original view");
        req(pair.find(a2,f)==null&&pair.find(a,f2)==null,"identities, not equals");
        pair.remember(null,f,v);req(pair.find(null,f)==v&&pair.find(a,f)==null,"null identity");
        pair.clear();req(pair.find(null,f)==null,"reset");
        try{pair.remember(a,f,null);throw new AssertionError("null value accepted");}
        catch(NullPointerException expected){}
        Random rng=new Random(611);Object[] keys=new Object[73];
        for(int i=0;i<keys.length;i++)keys[i]=new String("equal");
        var authoritative=new IdentityHashMap<Object,IdentityHashMap<Object,Object>>();
        int size=0,hits=0,clears=0;Object prevA=null,prevF=null;
        for(int i=0;i<500000;i++){
            Object b=(i>0&&i%3!=0)?prevA:keys[rng.nextInt(keys.length)];
            Object g=(i>0&&i%3!=0)?prevF:keys[rng.nextInt(keys.length)];
            Object recent=pair.find(b,g);
            var map=authoritative.get(b);Object expected=map==null?null:map.get(g);
            if(recent!=null){req(recent==expected,"exact object on hit");hits++;}
            if(expected==null){
                if(size>=512){pair.clear();authoritative.clear();size=0;map=null;clears++;}
                if(map==null){map=new IdentityHashMap<>();authoritative.put(b,map);}
                expected=new Object();map.put(g,expected);size++;
            }
            pair.remember(b,g,expected);
            req(pair.find(b,g)==expected,"remember exact view");
            prevA=b;prevF=g;
        }
        req(hits>300000&&clears>100,"test locality and reset coverage");
        System.out.println("P121_STABLE_RECENT_CONTRACT_PASS cells=500000 hits="+hits+" resets="+clears);
    }
}
