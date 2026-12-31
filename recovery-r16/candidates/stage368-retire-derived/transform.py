from pathlib import Path
import sys
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage368 exact preimage mismatch: "+a[:120])
 s=s.replace(a,b)
once("    private Path logicalWalForReceiptAndInventory(){","""    // Only derived caches of exact sealed, root-selected native tails are
    // retired. All authoritative WAL, receipt and COW roots remain. The
    // caller owns the native epoch session and global maintenance gate.
    static int retireVerifiedSealedDerivedForFixture(Path authority,IncrementalEpoch.Session session)throws IOException{
        authority=authority.toAbsolutePath().normalize();
        if(!session.nativeLeaseValid()||!session.activePath().toAbsolutePath().normalize().getParent().equals(authority))
            throw new IOException("no selected native authority for derived retirement");
        int count=0;
        for(var segment:session.sealedSegments())count+=retireOneDerived(authority,session,segment);
        if(count>0){SealedRegionalWal.forceDirectory(authority);JournalCommittedDiskUsage.reconcileRoot();}
        return count;
    }
    private static int retireOneDerived(Path authority,IncrementalEpoch.Session session,IncrementalEpoch.Segment segment)throws IOException{
        Path sealed=authority.resolve(segment.file()).toAbsolutePath().normalize();
        if(!sealed.getParent().equals(authority)||sealed.equals(session.activePath().toAbsolutePath().normalize())||
            !Files.isRegularFile(sealed,LinkOption.NOFOLLOW_LINKS)||Files.size(sealed)!=segment.bytes())
            throw new IOException("derived retirement requires exact immutable sealed segment");
        boolean any=Files.exists(Path.of(sealed+".indexes"),LinkOption.NOFOLLOW_LINKS)||Files.exists(Path.of(sealed+".scratch"),LinkOption.NOFOLLOW_LINKS);
        if(!any)return 0;
        if(!SealedRegionalWal.sha(sealed).equals(segment.sha()))throw new IOException("sealed source SHA changed before derived retirement");
        int count=0;
        for(String suffix:List.of(".indexes",".scratch")){
            Path candidate=sealed.resolveSibling(sealed.getFileName()+suffix);
            if(!Files.exists(candidate,LinkOption.NOFOLLOW_LINKS))continue;
            clearOwnedDirectory(candidate); // validates type, symlinks, and same FileStore before deletion
            Files.delete(candidate);JournalDiskBudget.releaseRetainedUnder(candidate);count++;
        }
        return count;
    }
    private Path logicalWalForReceiptAndInventory(){""")
# Current pointer must be atomically forced and exact next roots already opened.
once("                    var roots=CompositeEpoch.open(c.authority(),next);\n                    var prefix=","""                    var roots=CompositeEpoch.open(c.authority(),next);
                    if(Boolean.getBoolean("pnxterra.fixture.retireDerived")){
                        var segment=c.session().segmentFor(state.sequence());
                        if(!path.toAbsolutePath().normalize().equals(c.authority().resolve(segment.file()).toAbsolutePath().normalize()))
                            throw new IOException("retirement does not name replaced native tail");
                        int retired=retireOneDerived(c.authority(),c.session(),segment);
                        if(retired>0){SealedRegionalWal.forceDirectory(c.authority());JournalCommittedDiskUsage.reconcileRoot();}
                        System.out.printf("COMPOSITE_DERIVED_RETIRE epoch=%d dirs=%d%n",next.epoch(),retired);
                    }
                    var prefix=""")
if len(sys.argv)>1 and sys.argv[1]=="runtime":
 once("            long begin=System.nanoTime();\n            var journal=openCompositeBoundTailForFixture","""            if(Boolean.getBoolean("pnxterra.fixture.retireDerived"))try(var maintenance=JournalMaintenanceGate.acquire(logicalWal)){
                Objects.requireNonNull(maintenance);
                int retired=retireVerifiedSealedDerivedForFixture(authority,session);
                if(retired>0)System.out.printf("COMPOSITE_DERIVED_STARTUP_CLEANUP dirs=%d%n",retired);
            }
            long begin=System.nanoTime();
            var journal=openCompositeBoundTailForFixture""")
p.write_text(s)
