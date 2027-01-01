package org.powernukkitx.terra.delegate;
import java.util.IdentityHashMap;
import java.util.Random;
public final class StableViewSecondaryContracts {
    private record State(int value){}
    public static void main(String[] args) {
        State a=new State(1),b=new State(1),f=new State(2),g=new State(2);
        Object av=new Object(),bv=new Object(),cv=new Object();
        for(boolean enabled:new boolean[]{false,true}){
            var hint=new StableViewHotPair<State,Object>(enabled);
            hint.remember(a,f,av);hint.remember(b,f,bv);
            if(hint.find(b,f)!=bv||hint.wasSecondary())throw new AssertionError("primary");
            Object old=hint.find(a,f);
            if(enabled?(old!=av||!hint.wasSecondary()):(old!=null||hint.wasSecondary()))throw new AssertionError("secondary");
            if(hint.find(a,g)!=null||hint.wasSecondary())throw new AssertionError("both identity layers required");
            hint.remember(a,g,cv);hint.clear();
            if(hint.find(a,g)!=null||hint.find(b,f)!=null||hint.find(a,f)!=null)throw new AssertionError("clear both");
            State[] pool=new State[33];
            for(int i=0;i<pool.length;i++)pool[i]=new State(i%3);
            var map=new IdentityHashMap<State,IdentityHashMap<State,Object>>();
            Random random=new Random(91234);
            int pairs=0,clears=0,secondary=0,hits=0;
            State priorB=null,priorF=null,olderB=null,olderF=null;
            for(int i=0;i<300000;i++){
                State x=i%7==1?priorB:i%7==2?olderB:pool[random.nextInt(pool.length)];
                State y=i%7==1?priorF:i%7==2?olderF:pool[random.nextInt(pool.length)];
                var by=map.get(x);Object expected=by==null?null:by.get(y);
                Object actual=hint.find(x,y);
                if(actual!=null){if(actual!=expected)throw new AssertionError("returned nonauthoritative object");hits++;if(hint.wasSecondary())secondary++;}
                else {
                    if(hint.wasSecondary())throw new AssertionError("stale secondary marker");
                    if(expected==null){
                        if(pairs>=512){map.clear();hint.clear();pairs=0;by=null;clears++;}
                        if(by==null){by=new IdentityHashMap<>();map.put(x,by);}
                        expected=new Object();by.put(y,expected);pairs++;
                    }
                    hint.remember(x,y,expected);
                }
                olderB=priorB;olderF=priorF;priorB=x;priorF=y;
            }
            if(hits==0||clears==0||(!enabled&&secondary!=0)||(enabled&&secondary==0))throw new AssertionError("coverage");
            System.out.printf("P121_STAGE662_SECONDARY_CONTRACT enabled=%s exact=true cases=%d hits=%d secondary=%d clears=%d%n",enabled,300000,hits,secondary,clears);
        }
    }
}
