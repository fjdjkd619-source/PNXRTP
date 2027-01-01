"""Build the exact native preimage and Stage687-only readback candidate; no other source changes."""
from pathlib import Path
import subprocess
S=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/PnxDurableProjectionReadback.java')
OLD=Path('recovery-r16/candidates/stage366-single-pass-readback/PnxDurableProjectionReadback.java')
sha=lambda p:subprocess.check_output(['git','hash-object',str(p)],text=True).strip()
assert sha(S)=='262b8c234cf5f4e46809b7d16756ae9df2e7aa06'
assert sha(OLD)=='60300b82d2bb6edbf779e03eefc5c2b80469410b'
root=Path('stage687-src')
base=root/'baseline'/S.name;base.parent.mkdir(parents=True,exist_ok=True)
original=S.read_text();base.write_text(original)
text=original
def replace(a,b):
    global text
    assert text.count(a)==1,a
    text=text.replace(a,b)
replace('    private PnxDurableProjectionReadback() {}','''    private PnxDurableProjectionReadback() {}
    private static final boolean SINGLE687=Boolean.getBoolean("pnxterra.readback.stage687");
    private static final boolean SHADOW687=Boolean.getBoolean("pnxterra.readback.stage687.shadow");
    private static final boolean TRACE687=Boolean.getBoolean("pnxterra.readback.stage687.trace");
    private static final java.util.concurrent.atomic.AtomicLong VERIFIED687=new java.util.concurrent.atomic.AtomicLong(),
        DIRECT687=new java.util.concurrent.atomic.AtomicLong(),MATCH687=new java.util.concurrent.atomic.AtomicLong(),
        FALLBACK687=new java.util.concurrent.atomic.AtomicLong();
''')
replace('''    public static Proof capture(ChunkPos chunk,int low,int high,NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> winners){''','''    /** Reuse one eight-byte BIG_ENDIAN header per operation, with identical byte order. */
    private static void field687(MessageDigest m,int index,byte[] value,byte[] header){
        if(header==null){field(m,index,value);return;}
        int n=value.length;
        header[0]=(byte)(index>>>24);header[1]=(byte)(index>>>16);header[2]=(byte)(index>>>8);header[3]=(byte)index;
        header[4]=(byte)(n>>>24);header[5]=(byte)(n>>>16);header[6]=(byte)(n>>>8);header[7]=(byte)n;
        m.update(header);m.update(value);
    }
    public static Proof capture(ChunkPos chunk,int low,int high,NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> winners){''')
replace('''        var md=sha();BitSet mask=new BitSet();
        for(var e:sorted.entrySet()){mask.set(e.getKey());field(md,e.getKey(),e.getValue());}''','''        var md=sha();BitSet mask=new BitSet();byte[] header=SINGLE687?new byte[8]:null;
        for(var e:sorted.entrySet()){mask.set(e.getKey());field687(md,e.getKey(),e.getValue(),header);}''')
replace('''        var md=sha();int currentY=Integer.MIN_VALUE;ChunkSection section=null;''','''        long started=TRACE687?System.nanoTime():0L;
        var md=sha();byte[] header=SINGLE687?new byte[8]:null;
        int currentY=Integer.MIN_VALUE;ChunkSection section=null;StrictReadbackSection687 direct=null;
''')
replace('''            if(currentY!=sectionY){currentY=sectionY;byte[] raw=source.apply(sectionY);section=raw==null?null:decode(raw,sectionY);}
            BlockState b=section==null?BlockAir.STATE:section.getBlockState(x,y&15,z,layer);''','''            if(currentY!=sectionY){
                currentY=sectionY;byte[] raw=source.apply(sectionY);section=null;direct=null;
                if(raw!=null){
                    if(SINGLE687){
                        direct=StrictReadbackSection687.decodeCurrent(raw,sectionY);
                        if(direct!=null){
                            if(SHADOW687){
                                section=decode(raw,sectionY);
                                for(int xx=0;xx<16;xx++)for(int zz=0;zz<16;zz++)for(int yy=0;yy<16;yy++)for(int ll=0;ll<2;ll++)
                                    if(direct.get(xx,yy,zz,ll)!=section.getBlockState(xx,yy,zz,ll))
                                        throw new IOException("Stage687 direct native block identity mismatch "+sectionY);
                                if(TRACE687)MATCH687.incrementAndGet();
                            }
                            if(TRACE687)DIRECT687.incrementAndGet();
                        }else{
                            if(TRACE687)FALLBACK687.incrementAndGet();
                            section=decode(raw,sectionY);
                        }
                    }else section=decode(raw,sectionY);
                }
            }
            BlockState b=direct!=null?direct.get(x,y&15,z,layer):section==null?BlockAir.STATE:section.getBlockState(x,y&15,z,layer);''')
replace('''            field(md,i,data);''','''            field687(md,i,data,header);''')
replace('''        if(!MessageDigest.isEqual(md.digest(),proof.expected))throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());
    }''','''        if(!MessageDigest.isEqual(md.digest(),proof.expected))throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());
        if(TRACE687 && SINGLE687){
            long n=VERIFIED687.incrementAndGet();
            if(n<=32||(n&127L)==0)
                System.out.println("P121_STAGE687_RAW n="+n+" directSections="+DIRECT687.get()+" shadowMatches="+MATCH687.get()
                    +" legacyFallback="+FALLBACK687.get()+" cells="+proof.cells()+" verifyNs="+(System.nanoTime()-started));
        }
    }''')
candidate=root/'candidate'/S.name;candidate.parent.mkdir(parents=True,exist_ok=True);candidate.write_text(text)
print('P121_STAGE687_SOURCE_EXACT',sha(base),sha(candidate))
