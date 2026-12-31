from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java")
s=p.read_text()
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage434 preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
start=s.index("    byte[] getLocalForMountedFixture(");end=s.index("    boolean contains(",start)
x=s[start:end]
a="        JournalShardGate.Lease shardLease = JournalShardGate.acquire(path);"
x=once(x,a,'''        final boolean fast=Boolean.getBoolean("pnxterra.fixture.localSelectedRow");
        if(fast){
            if(Thread.currentThread().isInterrupted())throw new IOException("Interrupted while waiting for journal shard admission");
            // Exact filesystem absence under index lock; no gate held. Never
            // acquire the globally ordered shard gate while this lock is held.
            lock.lock();
            try{
                ensureOpen();
                if(!JournalFileSystem.exists(path)){
                    long n=LOCAL_ABSENT.incrementAndGet();
                    if(n<=8||(n&511)==0)System.out.printf("P121_LOCAL_SHARD_ABSENT n=%d%n",n);
                    return null;
                }
            }finally{lock.unlock();}
        }
        JournalShardGate.Lease shardLease = JournalShardGate.acquire(path);''')
a='''byte[] value = readShard(path).get(key);'''
# mounted fixture transformed code sometimes assigns local variable instead
if x.count(a)!=1:
 a='''byte[] value = readShard(path).get(key);'''
 if x.count(a)!=1:raise SystemExit("Stage434 local value preimage "+x)
x=x.replace(a,'''byte[] value = fast?readSelectedShard(path,key):readShard(path).get(key);
                if(fast){
                    long n=LOCAL_SELECTED.incrementAndGet();
                    if(n<=128&&Boolean.getBoolean("pnxterra.fixture.localSelectedShadow")){
                        byte[] old=readShard(path).get(key);
                        if(!java.util.Arrays.equals(value,old))throw new IOException("Local selected row differs from complete native map");
                        if(n==128)System.out.println("P121_LOCAL_SELECTED_SHADOW 128");
                    }
                    if(n<=8||(n&511)==0)System.out.printf("P121_LOCAL_SELECTED n=%d present=%s%n",n,value!=null);
                }''')
s=s[:start]+x+s[end:]
# Exact present-file decoder, same existing validation and CRC, only selected value retained.
s=once(s,"    private TreeMap<String, byte[]> readShard(Path path) throws IOException {",'''    private static final java.util.concurrent.atomic.AtomicLong LOCAL_ABSENT=new java.util.concurrent.atomic.AtomicLong(),LOCAL_SELECTED=new java.util.concurrent.atomic.AtomicLong();
    private byte[] readSelectedShard(Path path,String wanted)throws IOException{
        if(!JournalFileSystem.exists(path))return null;
        long size=Files.size(path);
        if(size<HEADER_BYTES+TRAILER_BYTES||size>MAX_SHARD_BYTES)throw new IOException("Journal shard file size outside accepted range: "+path);
        CRC32C crc=new CRC32C();byte[] found=null,scratchValue=null;
        try(DataInputStream input=openShard(path,size)){
            byte[] headerBytes=new byte[HEADER_BYTES];input.readFully(headerBytes);crc.update(headerBytes,0,headerBytes.length);
            ByteBuffer header=ByteBuffer.wrap(headerBytes);
            int magic=header.getInt(),version=header.getInt(),count=header.getInt(),payloadLength=header.getInt();
            if(magic!=MAGIC||version!=VERSION||count<0||count>MAX_SHARD_ENTRIES||payloadLength<0||size!=HEADER_BYTES+(long)payloadLength+TRAILER_BYTES)
                throw new IOException("Invalid journal shard header: "+path);
            byte[] lengthsBytes=new byte[Integer.BYTES*2];ByteBuffer lengths=ByteBuffer.wrap(lengthsBytes);long consumed=0;String previous=null;
            for(int i=0;i<count;i++){
                if(payloadLength-consumed<Integer.BYTES*2L)throw new IOException("Journal shard entry lengths exceed declared payload: "+path);
                input.readFully(lengthsBytes);crc.update(lengthsBytes,0,lengthsBytes.length);lengths.clear();
                int kl=lengths.getInt(),vl=lengths.getInt();consumed+=lengthsBytes.length;
                if(kl<=0||kl>MAX_KEY_BYTES||vl<0||vl>MAX_VALUE_BYTES||kl+(long)vl>payloadLength-consumed)
                    throw new IOException("Invalid journal shard entry length: "+path);
                byte[] kb=new byte[kl];input.readFully(kb);crc.update(kb,0,kb.length);
                String key=decodeKey(kb);if(previous!=null&&previous.compareTo(key)>=0)throw new IOException("Journal shard keys are duplicated or unordered: "+path);
                previous=key;
                if(key.equals(wanted)){found=new byte[vl];input.readFully(found);crc.update(found,0,vl);}
                else if(vl>0){
                    if(scratchValue==null)scratchValue=new byte[Math.min(8192,vl)];
                    for(int left=vl;left>0;){int n=Math.min(left,scratchValue.length);input.readFully(scratchValue,0,n);crc.update(scratchValue,0,n);left-=n;}
                }
                consumed+=kl+(long)vl;
            }
            if(consumed!=payloadLength)throw new IOException("Journal shard payload length does not match its entries: "+path);
            int expected=input.readInt();if((int)crc.getValue()!=expected)throw new IOException("Journal shard CRC32C integrity check failed: "+path);
            if(input.read()!=-1)throw new IOException("Trailing bytes in journal shard: "+path);
        }catch(EOFException truncated){throw new IOException("Truncated journal shard payload: "+path,truncated);}
        if(Files.size(path)!=size)throw new IOException("Journal shard changed while being read");return found;
    }
    private TreeMap<String, byte[]> readShard(Path path) throws IOException {''')
p.write_text(s)
