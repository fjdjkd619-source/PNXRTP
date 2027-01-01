"""Fixture-only post-motion scratch witness. No core/adapter/gameplay writes."""
from pathlib import Path
p=Path('build705/R16NetworkReadinessProbe.java')
s=p.read_text()
def once(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
once('  private final Set<Level> cacheSeen=Collections.newSetFromMap(new IdentityHashMap<Level,Boolean>());',
     '  private final Set<Level> cacheSeen=Collections.newSetFromMap(new IdentityHashMap<Level,Boolean>());\n  private ClassLoader scratchAdapterLoader;\n  private boolean scratchWitnessSubmitted;')
once('    ClassLoader cl=generator.getClass().getClassLoader();','    ClassLoader cl=generator.getClass().getClassLoader();\n    if(scratchAdapterLoader!=null&&scratchAdapterLoader!=cl)throw new IllegalStateException("adapter classloader changed");\n    scratchAdapterLoader=cl;')
once(' private void sample(){',''' private void sample(){
  // No probe tasks before the driver observes both client motion/drain exits.
  var witnessMarker=java.nio.file.Path.of(".stage733-scratch-probe");
  if(!scratchWitnessSubmitted&&scratchAdapterLoader!=null&&java.nio.file.Files.isRegularFile(witnessMarker)){
   scratchWitnessSubmitted=true;
   String phase=System.getProperty("pnxterra.stage712b.phase","");
   try{
    if(java.nio.file.Files.isSymbolicLink(witnessMarker)||!java.nio.file.Files.readString(witnessMarker).equals("after native clients completed; no terrain requests\\n"))
      throw new IllegalStateException("unexpected post-motion witness marker");
    ScratchWitness733.submit(getServer().getComputeThreadPool(),scratchAdapterLoader,java.nio.file.Path.of("plugins/PNX-Terra-1.0.0.jar"),Boolean.getBoolean("pnxterra.stage711.expressionScratch"),phase);
   }catch(Exception|LinkageError failure){
    System.out.println("P121_STAGE733_WITNESS_ERROR phase="+phase+" type="+failure.getClass().getSimpleName());
   }
  }''')
p.write_text(s)
print('P121_STAGE733_POST_MOTION_PROBE read-only actual parent helper frame slots on native compute workers')
