package ru.leshaxarisha.pnxrtp;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

final class Stage762Contracts {
    enum R { PERSISTED, MISSING, INCOMPLETE, HOLD, INVALID }
    static void req(boolean value,String what){if(!value)throw new AssertionError(what);}
    static void verify() {
        int cases=0,eligible=0;
        for(boolean spawn:new boolean[]{false,true})for(boolean online:new boolean[]{false,true})
        for(boolean busy:new boolean[]{false,true})for(boolean near:new boolean[]{false,true})for(boolean issued:new boolean[]{false,true})
        for(int speed=-1;speed<=5;speed++)for(int memory:new int[]{-1,0,64,65,74,75,100,101})
        for(int interval=0;interval<=4;interval++)for(int cap=0;cap<=3;cap++)
        for(int pending=-1;pending<=3;pending++)for(int outstanding=-1;outstanding<=3;outstanding++){
            boolean got=Stage762BatchPipeline.eligible(spawn,speed,memory,interval,cap,near,pending,outstanding,busy,!online,!issued);
            boolean expected=spawn&&!online&&!busy&&!near&&!issued&&speed==4&&(memory==0||memory==64)
                    &&interval==1&&cap==2&&pending==0&&outstanding==0;
            req(got==expected,"exact isolated offline gate");
            cases++;if(got)eligible++;
        }
        req(cases==896000&&eligible==2,"truth table counts");
        int idleCases=0,idlePass=0;
        for(int queued=-1;queued<=2;queued++)for(int suspended=-1;suspended<=2;suspended++)for(int inFlight=-1;inFlight<=2;inFlight++){
            boolean got=Stage762BatchPipeline.nativeIdle(queued,suspended,inFlight);
            req(got==(queued==0&&suspended==0&&inFlight==0),"observed native idle only");
            idleCases++;if(got)idlePass++;
        }
        req(idleCases==64&&idlePass==1,"native idle truth table");
        var wanted=new ArrayList<Integer>();
        var ready=new LinkedHashMap<Integer,R>();
        for(int i=0;i<24;i++){wanted.add(i);ready.put(i,R.PERSISTED);}
        req(Stage762BatchPipeline.exactBatch(wanted,ready),"full exact batch");
        req(Stage762BatchPipeline.fullPersisted(wanted,ready,R.PERSISTED),"persisted only");
        int negatives=0;
        for(int i=0;i<24;i++){
            for(var bad:R.values()){
                if(bad==R.PERSISTED)continue;
                var mixed=new LinkedHashMap<>(ready);mixed.put(i,bad);
                req(Stage762BatchPipeline.exactBatch(wanted,mixed),"mixed exact keys");
                req(!Stage762BatchPipeline.fullPersisted(wanted,mixed,R.PERSISTED),"never use mixed speculative batch");
                negatives++;
            }
            var missing=new LinkedHashMap<>(ready);missing.remove(i);
            req(!Stage762BatchPipeline.exactBatch(wanted,missing),"partial rejected");negatives++;
            missing.put(999,R.PERSISTED);
            req(!Stage762BatchPipeline.exactBatch(wanted,missing),"wrong coord rejected");negatives++;
            var duplicate=new ArrayList<>(wanted);duplicate.set(i,(i+1)%24);
            req(!Stage762BatchPipeline.exactBatch(duplicate,ready),"duplicates rejected");negatives++;
        }
        var over=new ArrayList<>(wanted);over.add(99);
        var overRows=new LinkedHashMap<>(ready);overRows.put(99,R.PERSISTED);
        req(!Stage762BatchPipeline.exactBatch(over,overRows),"bounded 24");negatives++;
        req(!Stage762BatchPipeline.exactBatch(List.of(),Map.of()),"empty");negatives++;
        req(!Stage762BatchPipeline.exactBatch(Arrays.asList(0,null),Map.of(0,R.PERSISTED,1,R.PERSISTED)),"null coord");negatives++;
        req(!Stage762BatchPipeline.fullPersisted(wanted,ready,null),"unknown persisted enum");negatives++;
        req(negatives==172,"negative rows");
        System.out.println("P121_STAGE762_CONTRACTS_PASS cases="+cases+" eligible="+eligible+" negatives="+negatives+" nativeIdleCases="+idleCases+" nativeIdlePass="+idlePass+" fullPersistedOnly=true");
    }
}
