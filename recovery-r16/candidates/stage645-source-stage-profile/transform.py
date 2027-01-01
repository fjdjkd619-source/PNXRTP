from pathlib import Path
from hashlib import sha256
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
def edit(path,changes):
 p=S/path;s=p.read_text();before=sha256(s.encode()).hexdigest()
 for old,new in changes:
  assert s.count(old)==1,(str(p),"exact source anchor",s.count(old),old[:100])
  s=s.replace(old,new)
 p.write_text(s)
 print("P121_SOURCE_STAGE_TRANSFORM",path,before,sha256(s.encode()).hexdigest())
edit("TerraGenerator.java",[
 ("""                int completedFeatureStages = 0;
                for (var generationStage : configPack.getStages()) {
                    generationStage.populate(protoWorld);
                    completedFeatureStages++;
                }""","""                try (var stageProbe=SourceStageProfile.begin(chunkX,chunkZ)) {
                int completedFeatureStages = 0;
                for (var generationStage : configPack.getStages()) {
                    if(stageProbe!=null)stageProbe.enter(completedFeatureStages);
                    generationStage.populate(protoWorld);
                    if(stageProbe!=null)stageProbe.leave(completedFeatureStages);
                    completedFeatureStages++;
                }"""),
 ("""                anchorSession.drainDiagnosticGrouping();""","""                if(stageProbe!=null)stageProbe.enter(13);
                anchorSession.drainDiagnosticGrouping();
                if(stageProbe!=null)stageProbe.leave(13);"""),
 ("""                serverWorld.apply(chunk);""","""                if(stageProbe!=null)stageProbe.enter(14);
                serverWorld.apply(chunk);
                if(stageProbe!=null)stageProbe.leave(14);"""),
 ("""                anchorSession.finishPopulation();""","""                if(stageProbe!=null)stageProbe.enter(15);
                anchorSession.finishPopulation();
                if(stageProbe!=null)stageProbe.leave(15);
                }""")])
edit("delegate/PNXServerWorld.java",[
 ("""        if (activePlacement != null) {
            throw new IllegalStateException("A root Terra placement is already active on this world adapter");""","""        org.powernukkitx.terra.SourceStageProfile.rootAttempt();
        if (activePlacement != null) {
            throw new IllegalStateException("A root Terra placement is already active on this world adapter");"""),
 ("""            activePlacement = root;
            return placementScope;""","""            activePlacement = root;
            org.powernukkitx.terra.SourceStageProfile.rootAccepted();
            return placementScope;"""),
 ("""                    long count = COMMITTED_PLACEMENTS.incrementAndGet();""","""                    org.powernukkitx.terra.SourceStageProfile.rootNonempty(committedWrites);
                    long count = COMMITTED_PLACEMENTS.incrementAndGet();""")])
