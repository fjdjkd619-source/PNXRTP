package com.dfsek.terra.addons.terrascript.script;

import java.util.*;
import java.util.concurrent.*;

public final class GuardChainMemoContracts {
    static String item(String s){return "if(material==\"minecraft:"+s+"\")allowed=true;";}
    static Set<String> check(String chain){
        Set<String> exact=AuthorGuardCompactor.pnxStage622GuardNative(chain);
        Set<String> a=AuthorGuardChainMemo.parseGroup(chain);
        Set<String> b=AuthorGuardChainMemo.parseGroup(new String(chain));
        if(!a.equals(exact)||!b.equals(exact))throw new AssertionError("native mismatch");
        return a;
    }
    public static void main(String[]args)throws Exception{
        if(!AuthorGuardChainMemo.ENABLED)throw new AssertionError("memo must be enabled");
        String base=item("stone")+item("air");
        if(check(base).size()!=2)throw new AssertionError("fixture");
        try{check(base).add("minecraft:water");throw new AssertionError("mutable native set");}catch(UnsupportedOperationException expected){}
        for(String invalid:List.of("",item("stone"),item("stone")+item("stone"),base+" ",base+"junk",
                base.replace("minecraft:stone","minecraft:Stone"),base.replace("material==","material!="),
                base.replace("minecraft:stone","minecraft:stöne"),"\n"+base,base+"\r\n",
                base.replace("allowed=true;","allowed=false;"),base.replace("minecraft:stone","minecraft:"),base+"\0")){
            check(invalid);
        }
        StringBuilder max=new StringBuilder();
        for(int i=0;i<64;i++)max.append(item("test_"+i));
        if(check(max.toString()).size()!=64||!check(max+item("overflow")).isEmpty())throw new AssertionError("native max guard");
        check(item("x".repeat(17000))+item("air"));
        // Force actual direct-mapped collision of two valid keys. Exact full key
        // equality must prevent returning another key's value.
        var keys=new HashMap<Integer,String>();String left=null,right=null;
        for(int i=0;i<512;i++){
            String k=item("key_"+i)+item("air");
            String old=keys.putIfAbsent(AuthorGuardChainMemo.slot(k),k);
            if(old!=null&&!old.equals(k)){left=old;right=k;break;}
        }
        if(left==null)throw new AssertionError("collision absent");
        if(check(left).equals(check(right)))throw new AssertionError("different chain result aliased");
        check(left);check(right);check(left);
        var pool=Executors.newFixedThreadPool(3);
        try{
            var results=new ArrayList<Future<Integer>>();
            for(int t=0;t<3;t++){final int id=t;results.add(pool.submit(()->{
                Random r=new Random(622L+id);
                for(int i=0;i<3000;i++){
                    String a=item("key_"+r.nextInt(512))+item("air");
                    check(a);if((i&7)==0)check(a+"bad");
                }
                return 3000;
            }));}
            for(Future<Integer> f:results)if(f.get()!=3000)throw new AssertionError("concurrency");
        }finally{pool.shutdown();}
        System.out.println("P121_GUARD_CHAIN_DIRECT_CONTRACT exact=true collision=true immutable=true concurrency=9000 malformed=true oversized=true");
    }
}
