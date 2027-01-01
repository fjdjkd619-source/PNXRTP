package org.powernukkitx.terra.crosschunk.journal;
import java.util.concurrent.atomic.AtomicBoolean;
public final class SelectedLookupAttributionContracts {
    static void req(boolean value){if(!value)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        req(SelectedLookupAttribution.tick()==0L);
        try(var scope=SelectedLookupAttribution.begin()){
            req(scope!=null&&SelectedLookupAttribution.tick()==0L);
            boolean nested=false;
            try{SelectedLookupAttribution.begin();}catch(IllegalStateException expected){nested=true;}
            req(nested);
            long started=System.nanoTime();
            SelectedLookupAttribution.enterRead();
            long local=SelectedLookupAttribution.tick();
            req(local!=0);
            SelectedLookupAttribution.elapsed(SelectedLookupAttribution.LOCAL,local);
            long spool=SelectedLookupAttribution.tick();
            SelectedLookupAttribution.elapsed(SelectedLookupAttribution.SPOOL,spool);
            var rejected=new AtomicBoolean();
            Thread thread=new Thread(()->{
                req(SelectedLookupAttribution.tick()==0L);
                try{SelectedLookupAttribution.elapsed(SelectedLookupAttribution.LOCAL,local);}
                catch(IllegalStateException expected){rejected.set(true);}
            });
            thread.start();thread.join();req(rejected.get());
            boolean nestedRead=false;
            try{SelectedLookupAttribution.enterRead();}catch(IllegalStateException expected){nestedRead=true;}
            req(nestedRead);
            SelectedLookupAttribution.leaveRead();
            req(SelectedLookupAttribution.tick()==0L);
            scope.emit(1,1,-1,1,System.nanoTime()-started);
        }
        req(SelectedLookupAttribution.tick()==0L);
        try(var scope=SelectedLookupAttribution.begin()){
            req(scope!=null);
            scope.emit(2,0,0,0,0L);
        }
        req(SelectedLookupAttribution.tick()==0L);
        System.out.println("P121_STAGE667_TRACE_CONTRACT_PASS scope=true nativeCounts=true owner=true");
    }
}
