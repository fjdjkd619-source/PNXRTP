package org.powernukkitx.terra.delegate;
import java.util.IdentityHashMap;
import java.util.Random;
public final class StableViewHotPairContracts {
    private record State(int value){}
    public static void main(String[] args) {
        var hint=new StableViewHotPair<State,Object>();
        var random=new Random(91234);
        State[] values=new State[33];
        for(int i=0;i<values.length;i++)values[i]=new State(i%3); // equals != identity
        var map=new IdentityHashMap<State,IdentityHashMap<State,Object>>();
        int pairs=0,hits=0,misses=0,clears=0;
        State lastB=null,lastF=null;
        for(int i=0;i<200000;i++){
            State b=i%5==1?lastB:values[random.nextInt(values.length)];
            State f=i%5==1?lastF:values[random.nextInt(values.length)];
            var by=map.get(b);Object authoritative=by==null?null:by.get(f);
            Object shortcut=hint.find(b,f);
            if(shortcut!=null){
                if(shortcut!=authoritative)throw new AssertionError("identity mismatch");
                hits++;
            }else misses++;
            if(authoritative==null) {
                if(pairs>=512){map.clear();hint.clear();pairs=0;by=null;clears++;}
                if(by==null){by=new IdentityHashMap<>();map.put(b,by);}
                authoritative=new Object(); by.put(f,authoritative);pairs++;
            }
            hint.remember(b,f,authoritative);
            if(hint.find(b,f)!=authoritative)throw new AssertionError("remember identity");
            lastB=b;lastF=f;
        }
        hint.clear();if(hint.find(lastB,lastF)!=null)throw new AssertionError("clear failed");
        if(hits==0||misses==0||clears==0)throw new AssertionError("insufficient coverage");
        System.out.printf("P121_STABLE_HOT_PAIR_CONTRACT exact=true cases=%d hits=%d misses=%d clears=%d%n",200000,hits,misses,clears);
    }
}
