package org.powernukkitx.terra;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicReference;

/** Pure actual cache data structure contracts. Native biome identities are tested by every-hit shadow in runtime. */
public final class OriginalColumnMemoContracts {
    static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
    public static void main(String[] args)throws Exception{
        var store=new OriginalColumnMemo.Store();
        var k=new OriginalColumnMemo.Key(1L,-1,0,-64,320);
        var otherSeed=new OriginalColumnMemo.Key(1L+(1L<<32),-1,0,-64,320);
        var otherX=new OriginalColumnMemo.Key(1L,0,0,-64,320);
        var otherZ=new OriginalColumnMemo.Key(1L,-1,-1,-64,320);
        var otherRange=new OriginalColumnMemo.Key(1L,-1,0,-64,319);
        var a=store.getOrCreate(k);
        need(a==store.getOrCreate(k),"exact same full key");
        for(var key:new OriginalColumnMemo.Key[]{otherSeed,otherX,otherZ,otherRange}){
            var b=store.getOrCreate(key);need(a!=b&&b.code(0)==0,"seed/coordinate/range isolation");
        }
        need(a.install(0,1)==0&&a.install(1,65535)==0,"unsigned packed cells");
        need(a.code(0)==1&&a.code(1)==65535&&a.install(0,19)==1,"identity code does not overwrite");
        var fail=new AtomicReference<Throwable>();
        var ready=new CountDownLatch(2);var begin=new CountDownLatch(1);
        Thread[] threads=new Thread[2];
        for(int t=0;t<2;t++){
            final int half=t;threads[t]=new Thread(()->{
                try{
                    ready.countDown();begin.await();
                    for(int i=1;i<20000;i++){
                        int index=i*2+half,val=(half==0?201:65534);
                        need(a.install(index,val)==0,"unexpected preexisting packed code");
                        need(a.code(index)==val,"packed concurrent own half");
                    }
                }catch(Throwable e){fail.compareAndSet(null,e);}
            });
            threads[t].start();
        }
        ready.await();begin.countDown();
        for(Thread t:threads)t.join();
        need(fail.get()==null,"packed concurrent race "+fail.get());
        for(int i=1;i<20000;i++)need(a.code(i*2)==201&&a.code(i*2+1)==65534,"lost adjacent concurrent half");
        // Fresh isolated store: touch first group, then exceed cap. No group identity may be retained by store.
        var b=new OriginalColumnMemo.Store();
        var first=new OriginalColumnMemo.Key(2L,0,0,-64,320);
        var second=new OriginalColumnMemo.Key(2L,1,0,-64,320);
        var firstGroup=b.getOrCreate(first);var secondGroup=b.getOrCreate(second);
        for(int i=2;i<OriginalColumnMemo.GROUP_CAP;i++)b.getOrCreate(new OriginalColumnMemo.Key(2L,i,0,-64,320));
        need(b.size()==OriginalColumnMemo.GROUP_CAP&&b.bytes()<=OriginalColumnMemo.BYTE_CAP,"full bounds");
        need(b.getOrCreate(first)==firstGroup,"retouch first");
        b.getOrCreate(new OriginalColumnMemo.Key(2L,OriginalColumnMemo.GROUP_CAP,0,-64,320));
        need(b.size()==OriginalColumnMemo.GROUP_CAP&&b.bytes()<=OriginalColumnMemo.BYTE_CAP&&b.evictions()==1,"bounded eviction");
        need(b.getOrCreate(first)==firstGroup&&b.getOrCreate(second)!=secondGroup,"LRU ordering");
        b.retire();need(b.size()==0&&b.bytes()==0&&!b.activeFast(),"retired store clear");
        System.out.printf("P121_STAGE692_CONTRACTS exactKeys=5 packedConcurrent=39998 groupCap=%d byteCap=%d%n",
                OriginalColumnMemo.GROUP_CAP,OriginalColumnMemo.BYTE_CAP);
    }
}
