package ru.leshaxarisha.pnxrtp;

import java.io.IOException;
import java.nio.file.*;
import java.util.Comparator;
import java.util.concurrent.TimeUnit;

final class Stage786Contracts {
    private static void require(boolean value,String what){if(!value)throw new AssertionError(what);}
    private static void reason(String got,String expected){require(java.util.Objects.equals(got,expected),"reason "+got+" != "+expected);}
    static void verify(){
        Path temp=null;
        try{
            temp=Files.createTempDirectory("stage786-contract").toRealPath();
            Path root=Files.createDirectory(temp.resolve("root"));
            Path runtime=Files.createDirectory(root.resolve("runtime"));
            Files.write(runtime.resolve("world.wal"),new byte[8192]);
            Path outside=Files.write(temp.resolve("outside.wal"),new byte[1_048_576]);
            Path outsideDir=Files.createDirectory(temp.resolve("outside-dir"));
            Files.write(outsideDir.resolve("must-not-scan"),new byte[1_048_576]);
            Files.createSymbolicLink(root.resolve("outside-file"),outside);
            Files.createSymbolicLink(root.resolve("outside-dir"),outsideDir);
            var cfg=new NightlyGuard786.Config(root,runtime,20_000_000_000L,2_000_000_000L);
            long now=System.nanoTime(),reserve=cfg.reserve(),limit=cfg.budget()-reserve;
            var good=new NightlyGuard786.Sample(now,limit-1,reserve,1,null);
            reason(NightlyGuard786.evaluate(good,cfg,now),null);
            reason(NightlyGuard786.evaluate(null,cfg,now),"nightly-disk-awaiting");
            reason(NightlyGuard786.evaluate(good,cfg,now-1),"nightly-disk-stale");
            reason(NightlyGuard786.evaluate(good,cfg,now+NightlyGuard786.MAX_AGE-1),null);
            reason(NightlyGuard786.evaluate(good,cfg,now+NightlyGuard786.MAX_AGE),"nightly-disk-stale");
            reason(NightlyGuard786.evaluate(new NightlyGuard786.Sample(now,limit,reserve,1,null),cfg,now),"nightly-soft-budget");
            reason(NightlyGuard786.evaluate(new NightlyGuard786.Sample(now,0,reserve-1,1,null),cfg,now),"nightly-physical-reserve");
            reason(NightlyGuard786.evaluate(new NightlyGuard786.Sample(now,-1,reserve,1,null),cfg,now),"nightly-disk-invalid");
            reason(NightlyGuard786.evaluate(new NightlyGuard786.Sample(now,0,0,1,"scan-error"),cfg,now),"nightly-disk-scan-error");
            // Deterministic join between producer admission and owner recheck.
            // One earlier native request is still outstanding; release only the
            // unused reservation, never cancel or count the accepted request.
            var onlineEmpty=new java.util.concurrent.atomic.AtomicBoolean(true);
            var outstanding=new java.util.concurrent.atomic.AtomicInteger(1);
            reason(NightlyGuard786.admission(good,cfg,true,onlineEmpty.get(),now),null);
            require(PrefetchAdmission.reserve(outstanding,2),"reserve unused owner slot");
            Thread join=new Thread(()->onlineEmpty.set(false),"stage786-contract-join");
            join.start();join.join();
            reason(NightlyGuard786.admission(good,cfg,true,onlineEmpty.get(),now),"nightly-players-online");
            PrefetchAdmission.release(outstanding);
            require(outstanding.get()==1,"prior accepted request retained");
            onlineEmpty.set(true);
            reason(NightlyGuard786.admission(good,cfg,true,onlineEmpty.get(),now),null);
            reason(NightlyGuard786.admission(good,cfg,true,onlineEmpty.get(),now+NightlyGuard786.MAX_AGE),"nightly-disk-stale");
            var actual=NightlyGuard786.scan(cfg);
            require(actual.error()==null,"actual secure scan "+actual);
            require(actual.entries()==4&&actual.used()>=8192&&actual.used()<1_048_576,"no symlinks followed "+actual);
            Path link=Files.createSymbolicLink(temp.resolve("root-link"),root);
            var alias=new NightlyGuard786.Config(link,link.resolve("runtime"),cfg.budget(),reserve);
            require(NightlyGuard786.scan(alias).error()!=null,"root symlink refused");
            boolean bad=false;
            try{new NightlyGuard786.Config(root,temp,cfg.budget(),reserve);}catch(IllegalArgumentException ex){bad=true;}
            require(bad,"outside runtime refused");
            try(var guard=new NightlyGuard786(cfg)){
                reason(guard.reason(false,true,now),"nightly-spawn-only");
                reason(guard.reason(true,false,now),"nightly-players-online");
                reason(guard.reason(true,true,now),"nightly-disk-awaiting");
                guard.poll(System.nanoTime());guard.reset();
                // Old scan may have completed, but has not been consumed. The reset
                // invalidates its epoch even if completion wins either side of reset.
                reason(guard.reason(true,true,System.nanoTime()),"nightly-disk-awaiting");
                guard.poll(System.nanoTime());
                long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(15);
                while(guard.status(System.nanoTime()).equals("без снимка")&&System.nanoTime()-deadline<0){
                    Thread.sleep(10);guard.poll(System.nanoTime());
                }
                require(guard.status(System.nanoTime()).contains("error=null"),"fresh asynchronous evidence "+guard.status(System.nanoTime()));
                guard.reset();
                reason(guard.reason(true,true,System.nanoTime()),"nightly-disk-awaiting");
            }
            System.out.println("P121_STAGE786_CONTRACTS_PASS secureNoFollow=true boundary=true stale=true epochReset=true ownerRecheckModel=true noNative=true");
        }catch(IOException|InterruptedException ex){throw new AssertionError(ex);}
        finally{
            if(temp!=null)try(var files=Files.walk(temp)){
                for(Path p:files.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);
            }catch(IOException ex){throw new AssertionError(ex);}
        }
    }
}
