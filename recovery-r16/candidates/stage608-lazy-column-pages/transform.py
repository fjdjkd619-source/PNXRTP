from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/SharedColumnMemo.java")
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,("Stage608 exact source preimage",a[:140],s.count(a))
 s=s.replace(a,b)
once(r'''    private static final class Group { final AtomicIntegerArray cells=new AtomicIntegerArray((256*H+1)/2); }''',r'''    // Each x-column plane (16 z columns) spans an even number of packed
    // 16-bit cells: 16*H/2 words. The existing global word/half index
    // remains unchanged; only storage is split into contiguous pages.
    private static final boolean PAGED=Boolean.getBoolean("pnxterra.fixture.lazyColumnPages");
    private static final int PAGE_COUNT=16,PAGE_WORDS=16*H/2,TOTAL_WORDS=(256*H+1)/2;
    private static final java.util.concurrent.atomic.AtomicLong GROUPS_CREATED=new java.util.concurrent.atomic.AtomicLong(),
        PAGES_CREATED=new java.util.concurrent.atomic.AtomicLong(),EVICTIONS=new java.util.concurrent.atomic.AtomicLong();
    // Build the entire small UTF-8 observation (including its line ending)
    // before acquiring stdout. A single byte-array write prevents formatter
    // fragments from interleaving with JUL's separate stderr writer.
    private static void traceRecord(String format,Object... args){
        byte[] record=String.format(java.util.Locale.ROOT,format,args)
            .getBytes(java.nio.charset.StandardCharsets.UTF_8);
        System.out.write(record,0,record.length);
    }
    private static final class Group {
        final AtomicIntegerArray cells=PAGED?null:new AtomicIntegerArray(TOTAL_WORDS);
        final java.util.concurrent.atomic.AtomicReferenceArray<AtomicIntegerArray> pages=PAGED?
            new java.util.concurrent.atomic.AtomicReferenceArray<>(PAGE_COUNT):null;
        final long id=GROUPS_CREATED.incrementAndGet();
        private int pageCount;
        Group(){
            if(id<=8||(id&63)==0)
                traceRecord("P121_SHARED_COLUMN_GROUP n=%d lazy=%b initialWords=%d totalWords=%d%n",
                    id,PAGED,PAGED?0:TOTAL_WORDS,TOTAL_WORDS);
        }
        AtomicIntegerArray cellsFor(int slot){
            if(!PAGED)return cells;
            int page=slot/PAGE_WORDS;
            AtomicIntegerArray present=pages.get(page);
            if(present!=null)return present;
            // Publish one zeroed page under this group's monitor, only on
            // first access. No external lock is acquired from this monitor.
            synchronized(this){
                present=pages.get(page);
                if(present==null){
                    present=new AtomicIntegerArray(PAGE_WORDS);
                    pages.set(page,present);
                    int allocated=++pageCount;
                    long n=PAGES_CREATED.incrementAndGet();
                    if(n<=8||(n&255)==0)
                        traceRecord("P121_SHARED_COLUMN_PAGE n=%d group=%d page=%d groupPages=%d words=%d%n",
                            n,id,page,allocated,PAGE_WORDS);
                }
                return present;
            }
        }
        int slotInPage(int slot){return PAGED?slot%PAGE_WORDS:slot;}
        synchronized int allocatedPages(){return PAGED?pageCount:PAGE_COUNT;}
    }''')
once(r'''    private static final class Counts {long hits,misses;}''',r'''    private static final class Counts {long hits,misses; int pageShadows;}''')
once(r'''                int word=group.cells.get(slot),code=(word>>>shift)&0xffff;''',r'''                AtomicIntegerArray cells=group.cellsFor(slot);
                slot=group.slotInPage(slot);
                int word=cells.get(slot),code=(word>>>shift)&0xffff;''')
once(r'''                    if(shadow&&source.get(y)!=value)throw new IllegalStateException("Shared immutable column mismatch");''',r'''                    if(shadow&&source.get(y)!=value)throw new IllegalStateException("Shared immutable column mismatch");
                    if(PAGED&&stats.pageShadows<64){
                        if(source.get(y)!=value)throw new IllegalStateException("Paged immutable column native identity mismatch");
                        if(++stats.pageShadows==64)traceRecord("P121_SHARED_COLUMN_PAGE_SHADOW n=64 thread=%s%n",Thread.currentThread().getName());
                    }''')
once(r'''                    if(group.cells.compareAndSet(slot,word,(word&~mask)|(encoded<<shift)))return fresh;
                    word=group.cells.get(slot);''',r'''                    if(cells.compareAndSet(slot,word,(word&~mask)|(encoded<<shift)))return fresh;
                    word=cells.get(slot);''')
once(r'''        if(groups.size()>=GROUP_CAP)groups.pollFirstEntry();''',r'''        if(groups.size()>=GROUP_CAP){
            var evicted=groups.pollFirstEntry();
            long n=EVICTIONS.incrementAndGet();
            if(n<=8||(n&63)==0)
                traceRecord("P121_SHARED_COLUMN_EVICT n=%d group=%d allocatedPages=%d%n",
                    n,evicted.getValue().id,evicted.getValue().allocatedPages());
        }''')
p.write_text(s)
