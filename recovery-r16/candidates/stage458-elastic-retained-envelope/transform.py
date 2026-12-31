from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage458 exact preimage "+a[:150]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,"        void shrinkIndependentTo(long next){","""        /** Increase an independent retained envelope only against a fresh
         * global heap/cgroup sample. No child scope, no cached headroom, no
         * forced GC for optional memory index growth. */
        boolean tryGrowIndependentTo(long next)throws IOException{
            synchronized(MONITOR){
                if(closed||borrowedFrom!=null||activeScope!=null||next<bytes)
                    throw new IllegalStateException("Cannot grow shared or shrink retained heap lease");
                long delta=next-bytes;if(delta==0)return true;
                long available=availableBeforeReservations();
                if(activeReservations>available||delta>available-activeReservations)return false;
                try{activeReservations=Math.addExact(activeReservations,delta);bytes=next;return true;}
                catch(ArithmeticException overflow){throw new IOException("retained heap growth accounting overflow",overflow);}
            }
        }
        void shrinkIndependentTo(long next){""")
p.write_text(s)
p=S/"JournalShardedIndex.java";s=p.read_text()
s=once(s,"    private long thinWeight,thinBytes,thinLimit;","    private long thinWeight,thinBytes,thinLimit,thinMaximum;\n    private final boolean elasticThinEnvelope=Boolean.getBoolean(\"pnxterra.fixture.elasticThinEnvelope\");\n    private static final java.util.concurrent.atomic.AtomicLong ENVELOPE_GROWTH=new java.util.concurrent.atomic.AtomicLong();")
s=once(s,'''            thinLimit=fullTailMemory?64L*1024*1024:THIN_CAP;
            // Small limit only for explicit isolated spill contract.
            if(Boolean.getBoolean("pnxterra.fixture.thinPlacementSpillUnit"))thinLimit=16L*1024;''','''            thinMaximum=fullTailMemory?64L*1024*1024:THIN_CAP;
            thinLimit=elasticThinEnvelope?Math.min(thinMaximum,8L*1024*1024):thinMaximum;
            // Small limit only for explicit isolated spill contract.
            if(Boolean.getBoolean("pnxterra.fixture.thinPlacementSpillUnit"))thinMaximum=thinLimit=16L*1024;
            if(elasticThinEnvelope&&Boolean.getBoolean("pnxterra.fixture.elasticEnvelopeUnit")){thinMaximum=64L*1024;thinLimit=16L*1024;}''')
s=once(s,"    private boolean publishThinPlacement(Path path,TreeMap<String,byte[]> rows,long size,long oldSize)throws IOException{","""    private boolean growThinEnvelope(long required)throws IOException{
        if(!elasticThinEnvelope||required>thinMaximum||thinLease==null)return false;
        long step=Boolean.getBoolean("pnxterra.fixture.elasticEnvelopeUnit")?16L*1024:4L*1024*1024;
        long next=Math.min(thinMaximum,Math.max(required,Math.addExact(thinLimit,step)));
        if(!thinLease.tryGrowIndependentTo(Math.addExact(next,THIN_HEADROOM)))return false;
        long old=thinLimit;thinLimit=next;
        long n=ENVELOPE_GROWTH.incrementAndGet();if(n<=16||(n&127)==0)System.out.printf("P121_MEM_ENVELOPE_GROW n=%d old=%d new=%d required=%d%n",n,old,next,required);
        return true;
    }
    private boolean publishThinPlacement(Path path,TreeMap<String,byte[]> rows,long size,long oldSize)throws IOException{""")
s=once(s,"        if(projected>thinLimit){spillThinPlacements();return false;}","        if(projected>thinLimit&&!growThinEnvelope(projected)){spillThinPlacements();return false;}")
p.write_text(s)
