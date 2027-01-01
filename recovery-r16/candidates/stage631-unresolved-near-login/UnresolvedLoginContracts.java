package org.powernukkitx.level.generator;
import java.util.*;
public final class UnresolvedLoginContracts {
    static void require(boolean good){if(!good)throw new AssertionError();}
    public static void main(String[] args){
        for(int state=0;state<=11;state++)for(int base=0;base<=40;base++)for(int mask=0;mask<64;mask++){
            boolean c=(mask&1)!=0,r=(mask&2)!=0,i=(mask&4)!=0,p=(mask&8)!=0,d=(mask&16)!=0,j=(mask&32)!=0;
            boolean ok=UnresolvedLoginPriority.eligible(state,base,c,r,i,p,d,j);
            require(ok==(state==0&&base>21&&mask==63));
            require(UnresolvedLoginPriority.rank(ok,base,false)==base);
            require(UnresolvedLoginPriority.rank(ok,base,true)==(ok?21:base));
        }
        require(UnresolvedLoginPriority.rank(true,Integer.MAX_VALUE,true)==21);
        var preferred=new ArrayList<Integer>();var oldest=new ArrayList<Integer>();
        for(int n=0;n<16;n++){preferred.add(n);oldest.add(15-n);}
        var p=UnresolvedLoginPriority.interleave(preferred,oldest,0,8);
        require(p.get(7)==15&&new HashSet<>(p).size()==16);
        System.out.println("P121_UNRESOLVED_LOGIN_CONTRACT exact_state_rank=true partition=true no_storage_inference=true");
    }
}
