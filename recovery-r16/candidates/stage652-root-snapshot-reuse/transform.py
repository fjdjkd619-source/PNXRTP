from pathlib import Path
from hashlib import sha256
import re, subprocess, sys
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
P=S/"delegate/PNXServerWorld.java"
mode=sys.argv[1] if len(sys.argv)>1 else "--transform"
if mode=="--pins":
 pins={
   P:"7b1e4f1049f6204c43698862becfbb2b8c78dfbe",
   S/"crosschunk/journal/pnx/PnxPlacementCommitter.java":"0a57bae1b93512684ad04b0985c8cfd3b8bdc0d9",
   S/"crosschunk/journal/pnx/PnxPlacementRecordFactory.java":"fbb04b6e99f506f34ef3fe92b330efca7b2f7862",
   Path("src/main/java/org/powernukkitx/level/generator/object/BlockManager.java"):"6dbaa76609c4a67c8cdcddc0d152133dfd96e156",
   Path("recovery-r16/candidates/stage645-source-stage-profile/run.py"):"d398cbda780e3848d5cc716740933e23c8a42965",
 }
 for p,expected in pins.items():
  got=subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
  assert got==expected,(p,got,expected)
 print("P121_ROOT_SNAPSHOT_SOURCE_PINS",len(pins))
elif mode=="--native":
 # Candidate core may add other, independently pinned methods. The actual getBlocks
 # instructions and referenced members must still be exactly the frozen jar implementation.
 def body(jar):
  s=subprocess.check_output(["javap","-p","-c","-classpath",jar,"org.powernukkitx.level.generator.object.BlockManager"],text=True)
  m=re.findall(r"^  public java\.util\.List<org\.powernukkitx\.block\.Block> getBlocks\(\);\s*\n    Code:\s*\n((?: +\d+:.*\n)+)",s,re.M)
  assert len(m)==1,(jar,"native getBlocks absent")
  lines=re.sub(r"#\d+","#",m[0]).splitlines()
  ins=[line.split(":",1)[1].strip() for line in lines]
  assert [x.split()[0] for x in ins]==["new","dup","aload_0","getfield","invokevirtual","invokespecial","areturn"],ins
  assert "java/util/ArrayList" in ins[0] and "Field places:" in ins[3]
  assert ".values:" in ins[4] and 'java/util/ArrayList."<init>":(Ljava/util/Collection;)V' in ins[5],ins
  return ins
 orig=body("ready/powernukkitx.jar");candidate=body("build-candidate/production-candidate-core.jar")
 assert candidate==orig,(orig,candidate)
 print("P121_ROOT_SNAPSHOT_NATIVE_CONTRACT getBlocksFrozen=true",orig)
elif mode=="--runner":
 p=Path(sys.argv[2]);s=p.read_text()
 old="'-Dpnxterra.fixture.sourceStageProfile='+os.environ['PNX_SOURCE_STAGE_PROFILE'],"
 new=old+"'-Dpnxterra.fixture.rootSnapshotReuse='+os.environ['PNX_ROOT_SNAPSHOT'],"
 assert s.count(old)==2 and "PNX_ROOT_SNAPSHOT" not in s
 p.write_text(s.replace(old,new))
 print("P121_ROOT_SNAPSHOT_RUNNER freshAndCold=2")
else:
 assert mode=="--transform"
 s=P.read_text();before=sha256(s.encode()).hexdigest()
 anchors=[
 ("""                if (transaction.journalTicket != null) {
                    var finalWrites = transaction.staged.getBlocks();""",
  """                List<Block> rootSnapshot = null;
                if (transaction.journalTicket != null) {
                    var finalWrites = transaction.staged.getBlocks();
                    rootSnapshot = finalWrites;"""),
 ("""                } else if (transaction.staged.getBlocks().isEmpty()
                        && transaction.tiles.local.isEmpty()""",
  """                } else if (RootSnapshotReuse.use(transaction.staged,rootSnapshot,0).isEmpty()
                        && transaction.tiles.local.isEmpty()"""),
 ("""                    BlockManager anchorWrites = new BlockManager(level.getLevel());
                    for (Block block : transaction.staged.getBlocks()) {""",
  """                    BlockManager anchorWrites = new BlockManager(level.getLevel());
                    for (Block block : RootSnapshotReuse.use(transaction.staged,rootSnapshot,1)) {"""),
 ("""                int committedWrites = transaction.staged.getBlocks().size();""",
  """                int committedWrites = RootSnapshotReuse.use(transaction.staged,rootSnapshot,2).size();"""),
 ]
 for old,new in anchors:
  assert s.count(old)==1,("snapshot exact source anchor",s.count(old),old)
  s=s.replace(old,new)
 P.write_text(s)
 print("P121_ROOT_SNAPSHOT_TRANSFORM",before,sha256(s.encode()).hexdigest(),"anchors",len(anchors))
