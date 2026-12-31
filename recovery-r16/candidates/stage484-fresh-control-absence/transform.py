from pathlib import Path
p=Path("recovery-r16/candidates/stage423-control-sample-scratch/ControlSampleScratch.java")
s=p.read_text()
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage484 exact preimage "+a[:100]+" count="+str(s.count(a)))
 return s.replace(a,b)
s=once(s," record Controls(Path limit,Path current){}",''' private static final boolean FRESH_MISSING_PAIR=Boolean.getBoolean("pnxterra.fixture.freshMissingControlPair");
 private long missingChecks,confirmedMissing,referenceFallbacks;
 record Controls(Path limit,Path current,File limitFile,File currentFile){
  Controls(Path limit,Path current){this(limit,current,
   FRESH_MISSING_PAIR&&limit.getFileSystem()==FileSystems.getDefault()?limit.toFile():null,
   FRESH_MISSING_PAIR&&current.getFileSystem()==FileSystems.getDefault()?current.toFile():null);}
 }
 static boolean referenceBothMissing(Controls c){return Files.notExists(c.limit())&&Files.notExists(c.current());}
 static boolean bothMissing(Controls c){
  if(!FRESH_MISSING_PAIR||c.limitFile()==null||c.currentFile()==null)return referenceBothMissing(c);
  return LOCAL.get().freshMissing(c);
 }
 /** Never retain existence/absence. Fast boolean probes only avoid exceptions
  * for present controls. When both are false, a fresh parent enumeration must
  * establish that both names are really absent. Unknown permissions, dangling
  * entries, non-default filesystem or any listing failure use the exact
  * original notExists semantics. No limit/current value or quota cached. */
 private boolean freshMissing(Controls c){
  boolean absent=false,fallback=false;
  try{
   if(c.limitFile().exists()||c.currentFile().exists())return recordMissing(false,false);
   Path parent=c.limit().getParent();
   if(parent==null||!parent.equals(c.current().getParent()))fallback=true;
   else{
    boolean found=false;
    try(var entries=Files.newDirectoryStream(parent)){
     for(Path entry:entries){var name=entry.getFileName();if(name.equals(c.limit().getFileName())||name.equals(c.current().getFileName())){found=true;break;}}
    }
    if(found)fallback=true;else absent=true;
   }
  }catch(IOException|SecurityException|DirectoryIteratorException uncertain){fallback=true;}
  if(fallback)absent=referenceBothMissing(c);
  return recordMissing(absent,fallback);
 }
 private boolean recordMissing(boolean absent,boolean fallback){
  long n=++missingChecks;if(absent)confirmedMissing++;if(fallback)referenceFallbacks++;
  if(n==1||(n&65535)==0)System.out.printf("P121_FRESH_CONTROL_ABSENCE n=%d missing=%d fallback=%d thread=%s%n",n,confirmedMissing,referenceFallbacks,Thread.currentThread().getName());
  return absent;
 }''')
p.write_text(s)
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java");s=p.read_text()
a='''        for(var pair:ControlSampleScratch.topology(root,membership)){
            Path limitPath=pair.limit(),currentPath=pair.current();
            if(Files.notExists(limitPath)&&Files.notExists(currentPath))continue;'''
b='''        for(var pair:ControlSampleScratch.topology(root,membership)){
            Path limitPath=pair.limit(),currentPath=pair.current();
            if(ControlSampleScratch.bothMissing(pair))continue;'''
p.write_text(once(s,a,b))
