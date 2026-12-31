from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java")
s=p.read_text()
def once(old,new):
 global s
 if s.count(old)!=1:raise SystemExit("Stage423 preimage "+old[:120]+" count="+str(s.count(old)))
 s=s.replace(old,new)
once('    private static String readControl(Path path) throws IOException {','''    private static final boolean FAST_CONTROL=Boolean.getBoolean("pnxterra.fixture.controlScratch");
    private static String readControl(Path path) throws IOException {
        return FAST_CONTROL?ControlSampleScratch.read(path):readControlReference(path);
    }
    static String readControlReference(Path path) throws IOException {''')
once('    static Long v2AvailableBytes(Path root, String membership) throws IOException {','''    static Long v2AvailableBytes(Path root, String membership) throws IOException {
        return FAST_CONTROL?v2AvailableBytesScratch(root,membership):v2AvailableBytesReference(root,membership);
    }
    static Long v2AvailableBytesScratch(Path root,String membership)throws IOException{
        Long available=null;boolean found=false;
        for(var pair:ControlSampleScratch.topology(root,membership)){
            Path limitPath=pair.limit(),currentPath=pair.current();
            if(Files.notExists(limitPath)&&Files.notExists(currentPath))continue;
            String limitText=ControlSampleScratch.read(limitPath).trim();
            long current=parseCgroupBytes(ControlSampleScratch.read(currentPath),"cgroup v2 current");
            found=true;
            if("max".equals(limitText))continue;
            long limit=parseCgroupBytes(limitText,"cgroup v2 limit");
            long remaining=limit>current?limit-current:0L;
            if(available==null||available>remaining)available=remaining;
        }
        if(!found)throw new IOException("Missing cgroup v2 memory accounting");
        return available;
    }
    static Long v2AvailableBytesReference(Path root, String membership) throws IOException {''')
# Reference path uses exact original fresh reader even when test flag on.
start=s.index('    static Long v2AvailableBytesReference(')
end=s.index('    private static long parseCgroupBytes',start)
s=s[:start]+s[start:end].replace('readControl(limitPath)','readControlReference(limitPath)').replace('readControl(currentPath)','readControlReference(currentPath)')+s[end:]
p.write_text(s)
