from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text()
a='closeResources(()->{if(!closed&&!poisoned&&nativeResourcesOpen&&channel.size()>0)rolloverCompositeInPlaceForFixture();},'
b='''closeResources(()->{
                if(closed||poisoned||!nativeResourcesOpen||channel.size()==0)return;
                // Sealing is an optional optimization on close. The mounted
                // active WAL is authoritative and closeNative forces it. Never
                // suppress a failure after any rollover mutation or non-heap error.
                Path oldPath=path;long oldSequence=nextSequence,oldBytes=channel.size();
                var oldCurrent=session.current();
                try{rolloverCompositeInPlaceForFixture();}
                catch(JournalHeapBudget.HeapAdmissionDeniedException pressure){
                    if(!ROLL_HEAP_RELIEF||poisoned||!nativeResourcesOpen||!channel.isOpen()
                       ||!path.equals(oldPath)||nextSequence!=oldSequence||channel.size()!=oldBytes
                       ||!Objects.equals(oldCurrent,session.current())||!session.nativeLeaseValid())throw pressure;
                    System.out.printf("P121_CLOSE_ROLL_DEFER tail=%d seq=%d%n",oldBytes,oldSequence-1);
                }
            },'''
assert s.count(a)==1, "exact close rollover preimage"
p.write_text(s.replace(a,b))
