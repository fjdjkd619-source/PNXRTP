from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage533 exact preimage "+a[:100]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('''    private static final boolean PRECISE=Boolean.getBoolean("pnxterra.fixture.preciseGridSources");''','''    private static final boolean PRECISE=Boolean.getBoolean("pnxterra.fixture.preciseGridSources");
    private static final boolean MEDIUM=PRECISE&&Boolean.getBoolean("pnxterra.fixture.preciseGridMedium");
    private long computeCalls,computeNanos,observedSamples,observedHits,observedComparisons;''')
once("if(max<=32&&(!PRECISE||max<=16))continue;","if(max<=32&&(!MEDIUM||max<=16))continue;")
once('''        var selected=compute(seed,cx,cz,info,PRECISE);''','''        long started=System.nanoTime(),priorSamples=samples,priorHits=hits,priorComparisons=comparisons;
        var selected=compute(seed,cx,cz,info,MEDIUM);
        computeCalls++;computeNanos+=System.nanoTime()-started;
        observedSamples+=samples-priorSamples;observedHits+=hits-priorHits;observedComparisons+=comparisons-priorComparisons;
        if(computeCalls<=8||(computeCalls&127L)==0)System.out.printf(java.util.Locale.ROOT,
            "P121_PRECISE_GRID_COST n=%d meanMs=%.3f samples=%d hits=%d comparisons=%d medium=%b%n",
            computeCalls,(double)computeNanos/computeCalls/1e6,observedSamples,observedHits,observedComparisons,MEDIUM);''')
p.write_text(s)
