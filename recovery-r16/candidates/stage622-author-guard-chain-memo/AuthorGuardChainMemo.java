package com.dfsek.terra.addons.terrascript.script;

import java.nio.charset.StandardCharsets;
import java.util.Set;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReferenceArray;

/** Exact memo of the frozen native pure parseGroup(String). No grammar or world
 * logic changes. Complete string equality is required, a hash selects only a
 * bounded slot. Native parser is authoritative on every miss and invalid input.
 * The native result is immutable (Set.copyOf or Set.of). No negative cache. */
final class AuthorGuardChainMemo {
    static final int CAPACITY=128, MAX_KEY_CHARS=16384;
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.authorGuardChainMemo");
    static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.authorGuardChainMemoTrace");
    private record Entry(String chain,Set<String> values){}
    private static final AtomicReferenceArray<Entry> slots=ENABLED?new AtomicReferenceArray<>(CAPACITY):null;
    private static final AtomicLong calls=new AtomicLong(),hits=new AtomicLong(),bypass=new AtomicLong(),shadows=new AtomicLong();
    private AuthorGuardChainMemo(){}
    static int slot(String chain){int h=chain.hashCode();return (h^(h>>>16))&(CAPACITY-1);}
    static Set<String> parseGroup(String chain){
        long n=TRACE?calls.incrementAndGet():0L;
        if(!ENABLED||chain==null||chain.length()>MAX_KEY_CHARS){
            Set<String> exact=AuthorGuardCompactor.pnxStage622GuardNative(chain);
            if(TRACE&&(n==1||n%4096==0))report();
            return exact;
        }
        int index=slot(chain);
        Entry current=slots.get(index);
        if(current!=null&&chain.equals(current.chain())){
            if(TRACE){
                long h=hits.incrementAndGet();
                // Real native shadow on first hit and every 8192th; fail rather
                // than accept a corrupted optimization result.
                if(h==1||h%8192==0){
                    Set<String> exact=AuthorGuardCompactor.pnxStage622GuardNative(chain);
                    if(!exact.equals(current.values()))throw new IllegalStateException("Stage622 guard memo exact mismatch");
                    shadows.incrementAndGet();report();
                }else{
                    long s=bypass.incrementAndGet();
                    if(s==1||n%4096==0)report();
                }
            }
            return current.values();
        }
        Set<String> exact=AuthorGuardCompactor.pnxStage622GuardNative(chain);
        // Positive only; bound both key length and weight as the native grammar
        // does. Publishing races can replace an entry but cannot alias keys.
        if(exact.size()>=2&&exact.size()<=64)slots.set(index,new Entry(chain,exact));
        if(TRACE&&(n==1||n%4096==0))report();
        return exact;
    }
    private static void report(){
        String line="P121_GUARD_CHAIN_MEMO enabled="+ENABLED+" calls="+calls.get()+" hits="+hits.get()+
                " bypass="+bypass.get()+" shadows="+shadows.get()+" slots="+CAPACITY+" maxChars="+MAX_KEY_CHARS+"\n";
        System.out.writeBytes(line.getBytes(StandardCharsets.UTF_8));
    }
}
