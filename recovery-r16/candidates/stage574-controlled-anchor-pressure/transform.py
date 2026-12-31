from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage574 exact preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,'    private static final java.util.concurrent.atomic.AtomicLong STAGING_WAITS=new java.util.concurrent.atomic.AtomicLong();','''    private static final java.util.concurrent.atomic.AtomicLong STAGING_WAITS=new java.util.concurrent.atomic.AtomicLong();
    private static final java.util.concurrent.atomic.AtomicBoolean CONTROLLED_STAGE_PRESSURE=new java.util.concurrent.atomic.AtomicBoolean();
    /** Test-only controlled conservative headroom cap around one REAL staging
     * lease in a disposable self-signed native fixture. The cap may only
     * restrict actual sampled headroom, never grant more or change the floor.
     * Separate from the normal wait candidate source; never ship this hook. */
    static Lease controlledNativeStageLease(long bytes,ChunkPos anchor)throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.controlledAnchorStagingPressure")||anchor.x()!=0||anchor.z()!=0)return reserveAnchorStaging(bytes);
        var root=java.nio.file.Path.of(".").toRealPath();var marker=root.resolve(".pnxterra-local-protocol-fixture");
        if(!java.nio.file.Files.isRegularFile(marker,java.nio.file.LinkOption.NOFOLLOW_LINKS)||java.nio.file.Files.size(marker)>8192||
           !java.nio.file.Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n"))
            throw new IllegalStateException("controlled staging pressure outside isolated native fixture");
        if(!CONTROLLED_STAGE_PRESSURE.compareAndSet(false,true))return reserveAnchorStaging(bytes);
        final long heldBytes=8L*1024*1024;
        final Lease held;
        synchronized(MONITOR){
            held=tryReserveUnsafe(heldBytes,checkedSample(JournalHeapBudget::availableBeforeReservations));
            if(held==null)throw new IOException("controlled staging competitor not admitted");
        }
        var released=new java.util.concurrent.atomic.AtomicBoolean();
        HeadroomSampler constrained=()->{
            long real=availableBeforeReservations();
            return released.get()?real:Math.min(real,Math.addExact(heldBytes,bytes-1));
        };
        Thread release=null;
        try {
            try(Lease impossible=reserveWithSamples(bytes,constrained,System::gc)){
                throw new AssertionError("controlled pre-stage admission did not refuse");
            }catch(HeapAdmissionDeniedException exact){
                System.out.println("P121_FIXTURE_ANCHOR_PRESSURE_REFUSED anchor="+anchor.x()+","+anchor.z()+" requested="+bytes+" held="+heldBytes);
                release=new Thread(()->{
                    try{Thread.sleep(100L);}catch(InterruptedException x){Thread.currentThread().interrupt();}
                    finally{held.close();released.set(true);}
                },"P121-fixture-pressure-release");
                release.start();
                Lease lease=waitForIndependentStaging(bytes,constrained,exact,1_500_000_000L);
                if(!released.get()){lease.close();throw new AssertionError("staging admission before controlled release");}
                System.out.println("P121_FIXTURE_ANCHOR_PRESSURE_RESUMED anchor="+anchor.x()+","+anchor.z()+" requested="+bytes);
                return lease;
            }
        }finally{
            held.close();released.set(true);
            if(release!=null)try{release.join(2000L);}catch(InterruptedException e){Thread.currentThread().interrupt();}
        }
    }''')
p.write_text(s)
p=S/"DiagnosticAnchorPlacementBuffer.java";s=p.read_text()
s=once(s,'                var lease=JournalHeapBudget.reserveAnchorStaging(n);','                var lease=JournalHeapBudget.controlledNativeStageLease(n,anchor);')
p.write_text(s)
