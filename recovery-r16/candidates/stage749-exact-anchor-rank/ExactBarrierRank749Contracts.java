package org.powernukkitx.level.generator;

import java.util.*;

final class ExactBarrierRank749Contracts {
    static void req(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args){
        var empty=List.of();
        // Default OFF outside bound cloud fixture: no Level/queue touch.
        req(ExactBarrierRank749.choose(empty,null,null,null,0,0)==empty);
        Random r=new Random(749);
        for(int t=0;t<100_000;t++){
            int n=2+r.nextInt(128),limit=1+r.nextInt(n-1);
            long opportunity=r.nextLong();int old=limit+r.nextInt(n-limit);
            var original=new ArrayList<Integer>();for(int i=0;i<n;i++)original.add(i);
            var ordered=new ArrayList<>(original);
            int slot=ExactBarrierRank749.replaceSlot(limit,opportunity);
            if(slot<0){req(limit==1&&((opportunity&7)==7));continue;}
            req(slot<limit&&slot>=0&&((opportunity+slot)&7)!=7&&old>=limit);
            for(int i=slot+1;i<limit;i++)req(((opportunity+i)&7)==7);
            ExactBarrierRank749.swap(ordered,slot,old);
            req(ordered.size()==n&&new HashSet<>(ordered).size()==n);
            req(ordered.get(slot)==old&&ordered.get(old)==slot);
            for(int i=0;i<n;i++){
                if(i!=slot&&i!=old)req(Objects.equals(ordered.get(i),original.get(i)));
                if(i<limit&&((opportunity+i)&7)==7)req(Objects.equals(ordered.get(i),original.get(i)));
            }
        }
        System.out.println("P121_STAGE749_RANK_CONTRACT 100000 exact permutation/fairness/budget tests; not native runtime evidence");
    }
}
