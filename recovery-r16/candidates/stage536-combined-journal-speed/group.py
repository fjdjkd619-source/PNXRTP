from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage536 exact preimage "+a[:140]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,"    private static final int TEST_GROUP_EVENTS = 32;","    private static final int TEST_GROUP_EVENTS = Boolean.getBoolean(\"pnxterra.fixture.anchorGroup64\")?64:32;\n    static int groupEventLimit(){return TEST_GROUP_EVENTS;}")
p.write_text(s)
p=S/"DiagnosticAnchorPlacementBuffer.java";s=p.read_text()
s=once(s,"if(pending.size()==32||n>CAP-weight)drain();","if(pending.size()>=PlacementJournal.groupEventLimit()||n>CAP-weight)drain();")
s=once(s,"            if(journal.appendPlacementGroupForTest(records).size()!=records.size())throw new IOException(\"incomplete group result\");",'''            if(journal.appendPlacementGroupForTest(records).size()!=records.size())throw new IOException("incomplete group result");
            if(records.size()>=32){long n=GROUPS.incrementAndGet();if(n<=8||(n&255L)==0||records.size()==64&&GROUP64.getAndIncrement()<8)System.out.printf("P121_ANCHOR_GROUP_PUBLISHED n=%d size=%d limit=%d%n",n,records.size(),PlacementJournal.groupEventLimit());}''')
s=once(s,"    private static final long CAP=8L*1024L*1024L;","    private static final long CAP=8L*1024L*1024L;\n    private static final java.util.concurrent.atomic.AtomicLong GROUPS=new java.util.concurrent.atomic.AtomicLong(),GROUP64=new java.util.concurrent.atomic.AtomicLong();")
p.write_text(s)
