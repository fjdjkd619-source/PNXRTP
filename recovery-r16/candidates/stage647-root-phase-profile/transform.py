from pathlib import Path
from hashlib import sha256
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
PROFILE=Path("recovery-r16/candidates/stage645-source-stage-profile/SourceStageProfile.java")
def edit(path,changes):
 p=Path(path);s=p.read_text();before=sha256(s.encode()).hexdigest()
 for old,new in changes:
  assert s.count(old)==1,(str(p),"exact source anchor",s.count(old),old[:100])
  s=s.replace(old,new)
 p.write_text(s)
 print("P121_ROOT_PHASE_TRANSFORM",path,before,sha256(s.encode()).hexdigest())
# Apply AFTER stage645 source-stage-profile/transform.py. No native/addon changes.
edit(S/"delegate/PNXServerWorld.java",[
 ("""                                                             Vector3Int origin, Rotation rotation) {
        org.powernukkitx.terra.SourceStageProfile.rootAttempt();""","""                                                             Vector3Int origin, Rotation rotation) {
        var phaseMeasure=org.powernukkitx.terra.SourceStageProfile.measure(0);
        try {
        org.powernukkitx.terra.SourceStageProfile.rootAttempt();"""),
 ("""        if ("blank".equals(structureId)) {\n            return PlacementGuardHost.PlacementScope.rejected();""","""        if ("blank".equals(structureId)) {\n            org.powernukkitx.terra.SourceStageProfile.rootRejected(true);\n            return PlacementGuardHost.PlacementScope.rejected();"""),
 ("""            if (profile == OrigenBoundsCatalog.boundedFallbackProfile()) {""","""            if (profile == OrigenBoundsCatalog.boundedFallbackProfile()) {\n                org.powernukkitx.terra.SourceStageProfile.rootRejected(false);"""),
 ("""        } catch (IllegalArgumentException invalidId) {\n            publishUnsupported""","""        } catch (IllegalArgumentException invalidId) {\n            org.powernukkitx.terra.SourceStageProfile.rootRejected(false);\n            publishUnsupported"""),
 ("""            throw setupFailure;
        }
    }


    private void publishUnsupported""","""            throw setupFailure;
        }
        } finally {org.powernukkitx.terra.SourceStageProfile.finishMeasure(phaseMeasure);}
    }


    private void publishUnsupported"""),
 ("""            public boolean commit() {
                if (!lifecycle.beginCompletion()) return false;""","""            public boolean commit() {
                var phaseMeasure=root?org.powernukkitx.terra.SourceStageProfile.measure(1):null;
                try {
                if (!lifecycle.beginCompletion()) return false;"""),
 ("""                    throw commitFailure;
                }
            }

            @Override
            public void abort()""","""                    throw commitFailure;
                }
                } finally {org.powernukkitx.terra.SourceStageProfile.finishMeasure(phaseMeasure);}
            }

            @Override
            public void abort()"""),
 ("""    public void setBlockState(int x, int y, int z, BlockState blockState, boolean physics) {
        PlacementTransaction tx = requirePlacement();""","""    public void setBlockState(int x, int y, int z, BlockState blockState, boolean physics) {
        var phaseMeasure=org.powernukkitx.terra.SourceStageProfile.measure(3);
        try {
        PlacementTransaction tx = requirePlacement();"""),
 ("""        boolean newStateIsLiquid = isWaterIdentifier(identifier);""","""        boolean newStateIsLiquid = isWaterIdentifier(identifier);
        org.powernukkitx.terra.SourceStageProfile.waterDecision(oldLayerOneFluid,water.writeWaterLayer(),newStateIsLiquid);"""),
 ("""    }

    private static boolean isWaterIdentifier(String identifier) {""","""        } finally {org.powernukkitx.terra.SourceStageProfile.finishMeasure(phaseMeasure);}
    }

    private static boolean isWaterIdentifier(String identifier) {"""),
 ("""    public BlockState getBlockState(int x, int y, int z) {
        PlacementTransaction tx = activePlacement;""","""    public BlockState getBlockState(int x, int y, int z) {
        var phaseMeasure=org.powernukkitx.terra.SourceStageProfile.measure(2);
        try {
        PlacementTransaction tx = activePlacement;"""),
 ("""    }

    private PlacementTransaction findCached(PlacementTransaction from, BlockVector3 position) {""","""        } finally {org.powernukkitx.terra.SourceStageProfile.finishMeasure(phaseMeasure);}
    }

    private PlacementTransaction findCached(PlacementTransaction from, BlockVector3 position) {""")])
edit(PROFILE,[
 ("""    private int phase=-1,next;""","""    // Four inclusive measurements: root begin, root commit, public state read, public state write.
    // Read/write sampling phase is anchor-dependent; never a decision source.
    private static final boolean ROOT_PHASE_ENABLED=Boolean.getBoolean("pnxterra.fixture.sourceRootPhaseProfile");
    private final long[] phaseRejectBlank=new long[STAGES],phaseRejectUnsupported=new long[STAGES];
    private final long[] waterDecisions=new long[STAGES],waterOldLayer=new long[STAGES],waterWriteLayer=new long[STAGES],waterClearLayer=new long[STAGES];
    public static void waterDecision(boolean oldLayer,boolean writeLayer,boolean newIsWater) {
        if(!ROOT_PHASE_ENABLED)return;
        SourceStageProfile p=active();if(p==null)return;
        int s=p.phase;p.waterDecisions[s]++;
        if(oldLayer)p.waterOldLayer[s]++;
        if(writeLayer&&!newIsWater)p.waterWriteLayer[s]++;
        else if(oldLayer)p.waterClearLayer[s]++;
    }
    public static void rootRejected(boolean blank) {
        if(!ROOT_PHASE_ENABLED)return;
        SourceStageProfile p=active();if(p==null)return;
        (blank?p.phaseRejectBlank:p.phaseRejectUnsupported)[p.phase]++;
    }
    private final long[] phaseCalls=new long[4*STAGES],phaseSamples=new long[4*STAGES];
    private final long[] phaseWall=new long[4*STAGES],phaseCpu=new long[4*STAGES],phaseCpuSamples=new long[4*STAGES];
    public record PhaseMeasure(SourceStageProfile owner,int slot,long wall,long cpu) {}
    public static PhaseMeasure measure(int kind) {
        if(!ROOT_PHASE_ENABLED)return null;
        SourceStageProfile p=active();
        if(p==null||kind<0||kind>=4||!(p.phase==0||p.phase==5||p.phase==10||p.phase==11))return null;
        int slot=kind*STAGES+p.phase;long ordinal=++p.phaseCalls[slot];
        if(kind>=2&&((ordinal+p.n+kind)&15)!=0)return null;
        return new PhaseMeasure(p,slot,System.nanoTime(),cpu());
    }
    public static void finishMeasure(PhaseMeasure m) {
        if(m==null)return;
        long c=cpu(),w=System.nanoTime();SourceStageProfile p=m.owner;
        if(w<m.wall||p!=CURRENT.get()||p.phase!=m.slot%STAGES)return;
        p.phaseSamples[m.slot]++;p.phaseWall[m.slot]+=w-m.wall;
        if(m.cpu>=0&&c>=m.cpu){p.phaseCpuSamples[m.slot]++;p.phaseCpu[m.slot]+=c-m.cpu;}
    }
    private int phase=-1,next;"""),
 ("""            " attempts="+csv(attempts)+" accepted="+csv(accepted)+" nonempty="+csv(nonempty)+" writes="+csv(writes));""","""            " attempts="+csv(attempts)+" accepted="+csv(accepted)+" nonempty="+csv(nonempty)+" writes="+csv(writes));
        if(ROOT_PHASE_ENABLED)emit("P121_ROOT_PHASE n="+n+" x="+x+" z="+z+
            " calls="+csv(phaseCalls)+" samples="+csv(phaseSamples)+" cpuSamples="+csv(phaseCpuSamples)+
            " wall="+csv(phaseWall)+" cpu="+csv(phaseCpu)+" blank="+csv(phaseRejectBlank)+" unsupported="+csv(phaseRejectUnsupported)+
            " waterDecisions="+csv(waterDecisions)+" waterOld="+csv(waterOldLayer)+" waterWrite="+csv(waterWriteLayer)+" waterClear="+csv(waterClearLayer));""")])

RUN=PROFILE.with_name("run.py")
r=RUN.read_text();old="'-Dpnxterra.fixture.sourceStageProfile='+os.environ['PNX_SOURCE_STAGE_PROFILE'],"
new=old+"'-Dpnxterra.fixture.sourceRootPhaseProfile='+os.getenv('PNX_SOURCE_ROOT_PHASE_PROFILE','false'),"
assert r.count(old)==2
RUN.write_text(r.replace(old,new))
print("P121_ROOT_PHASE_TRANSFORM",RUN,sha256(r.encode()).hexdigest(),sha256(RUN.read_bytes()).hexdigest())
