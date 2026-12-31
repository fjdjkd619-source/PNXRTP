from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java")
s=p.read_text()
a='            if(baseBytes<0||baseBytes>MAX_TOTAL_BYTES)throw new IOException("Mounted base quota");'
b='            requireMountableBase(baseBytes);'
assert s.count(a)==1
s=s.replace(a,b)
a='    void attachReadOnlyBaseForTest(MountedBase base,long baseBytes)throws IOException{'
assert s.count(a)==1
s=s.replace(a,'    static void requireMountableBase(long bytes)throws IOException{if(bytes<0||bytes>MAX_TOTAL_BYTES)throw new IOException("Mounted base quota");}\n'+a)
p.write_text(s)
