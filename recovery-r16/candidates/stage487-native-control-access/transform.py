from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java")
s=p.read_text()
a='''        for(var pair:ControlSampleScratch.topology(root,membership)){
            Path limitPath=pair.limit(),currentPath=pair.current();
            if(Files.notExists(limitPath)&&Files.notExists(currentPath))continue;'''
b='''        for(var pair:ControlSampleScratch.topology(root,membership)){
            Path limitPath=pair.limit(),currentPath=pair.current();
            if(NATIVE_CONTROL_ACCESS?(NativeControlAccessProbe.notExists(limitPath)&&NativeControlAccessProbe.notExists(currentPath))
               :(Files.notExists(limitPath)&&Files.notExists(currentPath)))continue;'''
assert s.count(a)==1;s=s.replace(a,b)
a='    static Long v2AvailableBytesScratch(Path root,String membership)throws IOException{'
b='    private static final boolean NATIVE_CONTROL_ACCESS=Boolean.getBoolean("pnxterra.fixture.nativeControlAccess");\n'+a
assert s.count(a)==1;p.write_text(s.replace(a,b))
