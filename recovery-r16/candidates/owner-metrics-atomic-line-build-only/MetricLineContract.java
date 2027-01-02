import java.io.*;
import java.util.*;
import java.nio.charset.*;
import java.util.concurrent.*;
import java.util.logging.*;
import org.powernukkitx.terra.probe.AtomicMetricLine;

public final class MetricLineContract {
    static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
    record Row(boolean root,String format,Object[] args){
        PrintStream legacy(PrintStream out){return root?out.printf(Locale.ROOT,format,args):out.printf(format,args);}
        PrintStream whole(PrintStream out){return root?AtomicMetricLine.printf(out,Locale.ROOT,format,args):AtomicMetricLine.printf(out,format,args);}
        byte[] expected(Charset cs){return (root?String.format(Locale.ROOT,format,args):String.format(format,args)).getBytes(cs);}
    }
    static Row r(boolean root,String f,Object...a){return new Row(root,f,a);}
    static final UUID ID=UUID.fromString("88dea874-4338-360c-bfa1-74cc12ed8faa");
    static final Row[] ROWS={
        r(false,"P121_LOCAL_IDENTITY name=%s uuid=%s%n","R16FixtureA",ID),
        r(true,"P121_TICK_SAMPLE intervalMs=%.2f tps=%.2f compute=%d active=%d queued=%d atMs=%d heapUsed=%d heapMax=%d%n",999.0,17.21,2,2,123L,1798890000000L,101L,300L),
        r(false,"P121_LOCAL_DUAL connected=%d distinct=%d online=%d%n",2,2,2),
        r(false,"P121_LOCAL_NAME_INDEX name=%s uuid=%s matched=%s%n","R16FixtureA",ID,true),
        r(false,"P121_LOCAL_INVENTORY name=%s id=%s count=%d%n","R16FixtureB","minecraft:bread",5),
        r(false,"P121_STAGE705_CACHE_MODE enabled=%s shadow=%s header=%s closeOwner=%s%n",true,false,true,true),
        r(true,"P121_ACTUAL_LEVEL_CADENCE auto=%s threaded=%s base=%d limit=%d serverTick=%d schedulerTick=%d rate=%d counter=%d lastMs=%.3f levelTps=%.3f atMs=%d%n",true,false,1,20,123,123,1,0,0.159,17.21,1798890000000L),
        r(true,"R16_MOTION_POS name=%s x=%.3f y=%.3f z=%.3f flying=%s%n","R16FixtureA",-12.355,65.0,4.125,false),
        r(true,"P121_SURVIVAL_STATE name=%s x=%.3f y=%.3f z=%.3f survival=%s flying=%s grounded=%s sprint=%s nearReady=%d nearUsed=%d atMs=%d health=%.3f%n","R16FixtureA",-12.355,65.0,4.125,true,false,true,false,8,7,1798890000000L,19.5),
        r(true,"P121_NEAR_SAMPLE center=%d,%d ready=%d sent=%d demand=%d holes=%s%n",-1,3,8,7,9,List.of("(-2,3)","(-1,4)")),
        r(false,"R16_NETWORK_READINESS center=%d,%d view=%d visible=%d physical=%d states=%s physicalStates=%s complete=%d light=%d available=%d publicationPending=%d ready=%d sendQueue=%d readyQueue=%d loading=%d inFlight=%d sentSet=%d sent=%d threshold=%s chunkLoadCount=%s respawnReady=%s spawned=%s%n",-1,3,6,165,621,Map.of("COMPLETE",100),Map.of("COMPLETE",100),100,100,100,0,100,0,3,0,40,90,90,95,100,true,true)
    };
    static class Count extends OutputStream{
        final ByteArrayOutputStream bytes=new ByteArrayOutputStream();int writes;final byte[] intrusion;boolean injected;
        Count(byte[] intrusion){this.intrusion=intrusion;}
        public void write(int b){write(new byte[]{(byte)b},0,1);}
        public void write(byte[] b,int off,int n){
            writes++;bytes.write(b,off,n);
            if(intrusion!=null&&!injected&&n>0&&b[off+n-1]!='\n'){bytes.writeBytes(intrusion);injected=true;}
        }
    }
    static boolean strictRow(byte[] bytes,int row){
        String marker=row==1?"P121_TICK_SAMPLE ":"P121_ACTUAL_LEVEL_CADENCE ";
        String regex=row==1?"P121_TICK_SAMPLE intervalMs=([0-9.]+) tps=([0-9.]+) compute=([0-9]+) active=([0-9]+) queued=([0-9]+) atMs=([0-9]+) heapUsed=([0-9]+) heapMax=([0-9]+)":"levelTps=([0-9.]+) atMs=([0-9]+)";
        int n=0;
        for(String line:new String(bytes,StandardCharsets.UTF_8).split("\\R")){
            if(!line.contains(marker))continue;
            if(!java.util.regex.Pattern.compile(regex).matcher(line).find())return false;
            n++;
        }
        return n==1;
    }
    static void unit(){
        Locale former=Locale.getDefault(Locale.Category.FORMAT);int count=0;
        try{
            for(Locale locale:List.of(Locale.ROOT,Locale.GERMANY,Locale.forLanguageTag("ar-EG"))){
                Locale.setDefault(Locale.Category.FORMAT,locale);
                for(Charset cs:List.of(StandardCharsets.UTF_8,StandardCharsets.ISO_8859_1))
                    for(Row row:ROWS){
                        Count old=new Count(null),whole=new Count(null);
                        PrintStream a=new PrintStream(old,true,cs),b=new PrintStream(whole,true,cs);
                        need(row.legacy(a)==a&&row.whole(b)==b,"receiver changed");
                        need(Arrays.equals(old.bytes.toByteArray(),whole.bytes.toByteArray()),"old formatter byte drift "+row.format);
                        need(Arrays.equals(whole.bytes.toByteArray(),row.expected(cs))&&whole.writes==1,"one delegate write "+row.format);
                        count++;
                    }
            }
        }finally{Locale.setDefault(Locale.Category.FORMAT,former);}
        byte[] intrusion="Jan 02, 2027 synthetic JUL interleave\nWARNING: exact negative\n".getBytes(StandardCharsets.UTF_8);
        for(int i:new int[]{1,6}){
            Row row=ROWS[i];Count old=new Count(intrusion),whole=new Count(intrusion);
            row.legacy(new PrintStream(old,true,StandardCharsets.UTF_8));row.whole(new PrintStream(whole,true,StandardCharsets.UTF_8));
            need(old.writes>1&&old.injected&&!Arrays.equals(old.bytes.toByteArray(),row.expected(StandardCharsets.UTF_8))&&!strictRow(old.bytes.toByteArray(),i),"old fragmented strict-row negative");
            need(whole.writes==1&&!whole.injected&&Arrays.equals(whole.bytes.toByteArray(),row.expected(StandardCharsets.UTF_8))&&strictRow(whole.bytes.toByteArray(),i),"whole strict-row positive");
        }
        System.out.println("P121_METRIC_LINE_UNIT exactCases="+count+" splitNegatives=2 wholePositive=2 delegateWrites=1");
    }
    static final int CYCLES=100;
    static void expected(){
        for(int i=0;i<CYCLES*ROWS.length;i++)ROWS[i%ROWS.length].legacy(System.out);
        System.out.flush();
    }
    static void merged()throws Exception{
        need(System.out.getClass()==PrintStream.class&&System.err.getClass()==PrintStream.class,"standard streams");
        CyclicBarrier barrier=new CyclicBarrier(2);
        Logger log=Logger.getLogger("MetricLineContract");log.setUseParentHandlers(false);log.setLevel(java.util.logging.Level.ALL);
        ConsoleHandler ch=new ConsoleHandler();ch.setLevel(java.util.logging.Level.ALL);log.addHandler(ch);
        var failure=new java.util.concurrent.atomic.AtomicReference<Throwable>();
        Thread writer=new Thread(()->{
            try{
                for(int i=0;i<CYCLES*ROWS.length;i++){
                    barrier.await(10,TimeUnit.SECONDS);
                    log.warning(String.format(Locale.ROOT,"P121_CAPTURE_JUL_WARNING_%04d",i));
                    barrier.await(10,TimeUnit.SECONDS);
                }
            }catch(Throwable e){failure.set(e);barrier.reset();}
        },"actual-JUL-stderr-writer");
        writer.start();
        try{
            for(int i=0;i<CYCLES*ROWS.length;i++){
                barrier.await(10,TimeUnit.SECONDS);
                ROWS[i%ROWS.length].whole(System.out);
                barrier.await(10,TimeUnit.SECONDS);
            }
        }finally{writer.join(15000);}
        need(!writer.isAlive()&&failure.get()==null,"concurrent writer failed");
        ch.flush();System.out.flush();System.err.flush();
    }
    static void link(String expected)throws Exception{
        ClassLoader cl=MetricLineContract.class.getClassLoader();
        Class<?> main=Class.forName("org.powernukkitx.terra.probe.R16NetworkReadinessProbe",false,cl);
        Class<?> h=Class.forName("org.powernukkitx.terra.probe.AtomicMetricLine",false,cl);
        need(main.getClassLoader()==cl&&h.getClassLoader()==cl,"class loader");
        var p=java.nio.file.Path.of(main.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
        need(p.equals(java.nio.file.Path.of(expected).toRealPath())&&p.equals(java.nio.file.Path.of(h.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath()),"actual candidate jar");
        need(h.getMethod("printf",PrintStream.class,String.class,Object[].class).getReturnType()==PrintStream.class&&h.getMethod("printf",PrintStream.class,Locale.class,String.class,Object[].class).getReturnType()==PrintStream.class,"helper linkage");
        main.getDeclaredMethods();System.out.println("P121_METRIC_LINE_LINK noServerStarted=true");
    }
    public static void main(String[] args)throws Exception{
        switch(args[0]){
            case "unit"->unit();case "expected"->expected();case "merged"->merged();case "link"->link(args[1]);default->throw new IllegalArgumentException();
        }
    }
}
