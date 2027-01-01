package org.powernukkitx.terra;

import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

public final class LazyColumnPagesContracts {
    static final int H=385, WORDS=49280, PAGE_WORDS=3080, PAGES=16;
    static final boolean LAZY=Boolean.getBoolean("pnxterra.fixture.lazyColumnPages");
    static final Class<?> G;
    static final Constructor<?> NEW;
    static final Method CELLS,SLOT;
    static final Field EAGER,LAZY_PAGES;
    static {
        try {
            G=Class.forName("org.powernukkitx.terra.SharedColumnMemo$Group");
            NEW=G.getDeclaredConstructor();NEW.setAccessible(true);
            CELLS=G.getDeclaredMethod("cellsFor",int.class);CELLS.setAccessible(true);
            SLOT=G.getDeclaredMethod("slotInPage",int.class);SLOT.setAccessible(true);
            EAGER=G.getDeclaredField("cells");EAGER.setAccessible(true);
            LAZY_PAGES=G.getDeclaredField("pages");LAZY_PAGES.setAccessible(true);
        }catch(Exception e){throw new ExceptionInInitializerError(e);}
    }
    static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
    static Object group()throws Exception{return NEW.newInstance();}
    static AtomicIntegerArray cells(Object g,int slot)throws Exception{return (AtomicIntegerArray)CELLS.invoke(g,slot);}
    static int slot(Object g,int word)throws Exception{return (int)SLOT.invoke(g,word);}
    static int pages(Object g)throws Exception{
        if(!LAZY){req(LAZY_PAGES.get(g)==null,"eager must not create page table");return PAGES;}
        req(EAGER.get(g)==null,"lazy must not allocate eager words");
        var a=(AtomicReferenceArray<?>)LAZY_PAGES.get(g);req(a.length()==PAGES,"page table length");
        int n=0;
        for(int i=0;i<a.length();i++){if(a.get(i)!=null){req(((AtomicIntegerArray)a.get(i)).length()==PAGE_WORDS,"page allocation size");n++;}}
        return n;
    }
    static void put(Object g,int index,int encoded)throws Exception{
        int word=index>>>1,shift=(index&1)*16,mask=0xffff<<shift;
        var a=cells(g,word);int slot=slot(g,word);
        for(;;){
            int w=a.get(slot),prior=(w>>>shift)&0xffff;
            if(prior!=0){req(prior==encoded,"conflicting duplicate");return;}
            if(a.compareAndSet(slot,w,(w&~mask)|(encoded<<shift)))return;
        }
    }
    static int get(Object g,int index)throws Exception{
        int word=index>>>1;return (cells(g,word).get(slot(g,word))>>>((index&1)*16))&0xffff;
    }
    static int code(int i){return 1+Math.floorMod(i*7919,65535);}
    static void mapping()throws Exception{
        Object g=group();req(pages(g)==(LAZY?0:PAGES),"initial words");
        var a=cells(g,0);req(pages(g)==(LAZY?1:PAGES),"single lazy page");
        req(a.length()==(LAZY?PAGE_WORDS:WORDS),"physical words");
        // Verify all signed coordinate floor groups and local indexing before
        // writing all 98560 half words through the actual transformed class.
        int[] signed={Integer.MIN_VALUE,Integer.MIN_VALUE+15,-257,-256,-17,-16,-15,-1,0,1,15,16,17,255,256,Integer.MAX_VALUE};
        for(int x:signed)for(int z:signed){
            req((x>>4)==Math.floorDiv(x,16)&&(z>>4)==Math.floorDiv(z,16),"signed group");
            req((x&15)==Math.floorMod(x,16)&&(z&15)==Math.floorMod(z,16),"signed local");
            int offset=((x&15)*16+(z&15))*H;
            req(offset>=0&&offset+H-1<WORDS*2,"signed column range");
        }
        AtomicIntegerArray[] pageRefs=new AtomicIntegerArray[PAGES];
        for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=-64;y<=320;y++){
            int i=(x*16+z)*H+y+64,w=i>>>1;
            var pg=cells(g,w);req(slot(g,w)==(LAZY?w%PAGE_WORDS:w),"slot map");
            if(pageRefs[x]==null)pageRefs[x]=pg;else req(pageRefs[x]==pg,"x-plane page identity");
            put(g,i,code(i));
        }
        req(pages(g)==PAGES,"full page capacity");
        for(int i=0;i<WORDS*2;i++)req(get(g,i)==code(i),"packed half word "+i);
        if(LAZY)req(new HashSet<>(Arrays.asList(pageRefs)).size()==PAGES,"nonoverlapping pages");
        else req(new HashSet<>(Arrays.asList(pageRefs)).size()==1,"single eager backing");
    }
    static void race()throws Exception{
        Object g=group();int index=PAGE_WORDS*7*2;
        CountDownLatch ready=new CountDownLatch(2),go=new CountDownLatch(1);
        ExecutorService ex=Executors.newFixedThreadPool(2);
        try{
            var low=ex.submit(()->{ready.countDown();go.await();var a=cells(g,index/2);put(g,index,65535);put(g,index+2,1234);return a;});
            var high=ex.submit(()->{ready.countDown();go.await();var a=cells(g,index/2);put(g,index+1,32768);put(g,index+2,1234);return a;});
            req(ready.await(5,TimeUnit.SECONDS),"race workers");go.countDown();
            req(low.get(5,TimeUnit.SECONDS)==high.get(5,TimeUnit.SECONDS),"atomic single page publication");
            req(get(g,index)==65535&&get(g,index+1)==32768&&get(g,index+2)==1234,"both halves and duplicate survived");
            req(pages(g)==(LAZY?1:PAGES),"no duplicate/lost page");
        }finally{go.countDown();ex.shutdownNow();}
    }
    static void eviction()throws Exception{
        Class<?> memo=Class.forName("org.powernukkitx.terra.SharedColumnMemo"),
            key=Class.forName("org.powernukkitx.terra.SharedColumnMemo$Key");
        Constructor<?> mc=memo.getDeclaredConstructor(BiomeProvider.class);mc.setAccessible(true);
        Constructor<?> kc=key.getDeclaredConstructor(long.class,int.class,int.class);kc.setAccessible(true);
        BiomeProvider delegate=(BiomeProvider)Proxy.newProxyInstance(BiomeProvider.class.getClassLoader(),
            new Class<?>[]{BiomeProvider.class},(p,m,a)-> {
                if(m.getName().equals("getBiomes"))return List.of();
                throw new UnsupportedOperationException(m.toString());
            });
        Object owner=mc.newInstance(delegate);
        Method gg=memo.getDeclaredMethod("getGroup",key);gg.setAccessible(true);
        Field map=memo.getDeclaredField("groups");map.setAccessible(true);
        Object k=kc.newInstance(999L,-17,-2),old=gg.invoke(owner,k);
        put(old,0,77);
        req(gg.invoke(owner,k)==old,"same seed and signed group identity");
        req(gg.invoke(owner,kc.newInstance(20261228L,-17,-2))!=old,"seed separated");
        for(int i=0;i<256;i++)gg.invoke(owner,kc.newInstance(999L,i,0));
        req(((Map<?,?>)map.get(owner)).size()==256,"unchanged LRU group cap");
        Object again=gg.invoke(owner,k);
        req(again!=old&&get(again,0)==0&&get(old,0)==77,"eviction does not reuse or alter live old backing");
        req(((Map<?,?>)map.get(owner)).size()==256,"cap after re-admission");
    }
    static void completeTraceRecord()throws Exception{
        Class<?> memo=Class.forName("org.powernukkitx.terra.SharedColumnMemo");
        Method emit=memo.getDeclaredMethod("traceRecord",String.class,Object[].class);emit.setAccessible(true);
        var writes=new ArrayList<String>();
        java.io.OutputStream sink=new java.io.OutputStream(){
            @Override public void write(int b){throw new AssertionError("fragmented marker byte");}
            @Override public void write(byte[] b,int offset,int len){
                writes.add(new String(b,offset,len,java.nio.charset.StandardCharsets.UTF_8));
            }
        };
        java.io.PrintStream original=System.out;
        try(var capture=new java.io.PrintStream(sink,true,java.nio.charset.StandardCharsets.UTF_8)){
            System.setOut(capture);
            emit.invoke(null,"P121_SHARED_COLUMN_EVICT n=%d group=%d allocatedPages=%d%n",new Object[]{2496L,1529L,16});
        }finally{System.setOut(original);}
        String expected="P121_SHARED_COLUMN_EVICT n=2496 group=1529 allocatedPages=16"+System.lineSeparator();
        req(writes.equals(List.of(expected)),"one complete materialized byte-array marker write");
        System.out.println("P121_SHARED_COLUMN_RECORD_CONTRACT_PASS writes=1");
    }
    public static void main(String[] args)throws Exception{
        completeTraceRecord();mapping();race();eviction();
        System.out.printf("P121_SHARED_COLUMN_PAGE_CONTRACT_PASS lazy=%b words=%d cells=%d%n",LAZY,WORDS,WORDS*2);
    }
}
