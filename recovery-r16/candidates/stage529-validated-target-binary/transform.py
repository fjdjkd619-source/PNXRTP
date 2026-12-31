from pathlib import Path
base=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
p=base/"JournalTargetIndex.java";s=p.read_text()
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage529 exact preimage "+a[:100]+" count="+str(s.count(a)))
 return s.replace(a,b)
s=once(s,"    private static final int PAGE_COUNT = 16;",'''    private static final int PAGE_COUNT = 16;
    private static final boolean BINARY=Boolean.getBoolean("pnxterra.fixture.validatedTargetBinary");
    private static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.validatedTargetBinaryShadow");
    private static final java.util.concurrent.atomic.AtomicLong MATCHES=new java.util.concurrent.atomic.AtomicLong();
    private static volatile boolean shadowDone,borrowWitness;
    /** Only the private lock-held pendingRows map in appendPlacementGroup
     * calls this helper. The projected target planner reads but never mutates
     * directory/page bytes; every new row and Mutation remains independently
     * allocated and all original heap/plan admissions remain in force. */
    static byte[] groupPendingRow(byte[] value){
        if(!BINARY)return value.clone();
        if(!borrowWitness){borrowWitness=true;System.out.println("P121_GROUP_TARGET_ROW_REUSE n=1");}
        return value;
    }''')
s=once(s,"        int page = Character.digit(id.charAt(0), 16);",'''        int page = Character.digit(id.charAt(0), 16);
        byte[] parsed=BINARY?HexFormat.of().parseHex(id):null;''')
s=once(s,"            byte[] updated = PlacementJournal.insertTargetId(old, id);",'''            // readPage has already independently validated count, page identity,
            // strict sorted order and uniqueness of this exact private snapshot.
            byte[] updated = BINARY ? insertValidated(old,parsed,counts[page]) : PlacementJournal.insertTargetId(old,id);
            if(BINARY&&SHADOW&&!shadowDone){
                byte[] reference=PlacementJournal.insertTargetId(old,id);
                if(!Arrays.equals(updated,reference))throw new AssertionError("validated target binary raw bytes differ");
                long n=MATCHES.incrementAndGet();
                if(n<=8||(n&4095L)==0)System.out.printf("P121_TARGET_BINARY_SHADOW n=%d%n",n);
                if(n>=4096)shadowDone=true;
            }''')
s=once(s,"    static boolean isMutation(JournalShardedIndex.Mutation mutation) {",'''    /** This method is intentionally private; only plan after readPage may call
     * it. The generic insertTargetId still validates arbitrary untrusted rows. */
    private static byte[] insertValidated(byte[] old,byte[] id,int count)throws IOException{
        if(id.length!=ID_BYTES||count<0||count>MAX_TARGET_ENTRIES)throw new IOException("Invalid validated target insertion");
        if(old==null){
            if(count!=0)throw new IOException("Missing validated target page");
            return ByteBuffer.allocate(Integer.BYTES+ID_BYTES).putInt(~1).put(id).array();
        }
        if(old.length!=Integer.BYTES+count*ID_BYTES||ByteBuffer.wrap(old).getInt()!=~count)throw new IOException("Invalid validated target page shape");
        int lo=0,hi=count;
        while(lo<hi){
            int mid=(lo+hi)>>>1,offset=Integer.BYTES+mid*ID_BYTES;
            int cmp=Arrays.compareUnsigned(old,offset,offset+ID_BYTES,id,0,ID_BYTES);
            if(cmp==0)return null;
            if(cmp<0)lo=mid+1;else hi=mid;
        }
        if(count==MAX_TARGET_ENTRIES)throw new JournalCapacityException("Target index full");
        int insertion=Integer.BYTES+lo*ID_BYTES;byte[] result=new byte[old.length+ID_BYTES];
        System.arraycopy(old,Integer.BYTES,result,Integer.BYTES,insertion-Integer.BYTES);
        ByteBuffer.wrap(result).putInt(~(count+1)).position(insertion).put(id);
        System.arraycopy(old,insertion,result,insertion+ID_BYTES,old.length-insertion);
        return result;
    }

    static boolean isMutation(JournalShardedIndex.Mutation mutation) {''')
p.write_text(s)
p=base/"PlacementJournal.java";s=p.read_text()
s=once(s,"                    return value==null?placementStore.get(family,key):value.clone();","                    return value==null?placementStore.get(family,key):JournalTargetIndex.groupPendingRow(value);")
p.write_text(s)
