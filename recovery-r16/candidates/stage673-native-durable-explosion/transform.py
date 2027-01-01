from pathlib import Path
import subprocess,sys,ast,hashlib
P=Path("recovery-r16/candidates/stage366-single-pass-readback")
Q=Path("recovery-r16/candidates/stage659-native-survival-edge-motion")
def pin(p,sha):
    actual=subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
    assert actual==sha,(p,actual,sha)
def once(s,a,b):
    assert s.count(a)==1,(a[:120],s.count(a))
    return s.replace(a,b)
if sys.argv[1:]==["--pins"]:
    pin(P/"PnxDurableProjectionReadback.java","60300b82d2bb6edbf779e03eefc5c2b80469410b")
    pin(P/"PnxChunkHandle.java","a492e57dbced9aa9016bb11914c307ecd86fb89a")
    pin(Q/"run.py","8b979b54b17890bd15c0691cd11fba89a0dc4050")
    pin(Path("src/main/java/org/powernukkitx/level/format/Chunk.java"),"bdeef44bc2414ca685ad292568f9c17f9bef5f82")
    pin(Path("src/main/java/org/powernukkitx/level/format/UnsafeChunk.java"),"fcac23590f28649447f0cbdb560acb99d8fd5463")
    pin(Path("src/main/java/org/powernukkitx/level/Explosion.java"),"1bec6ad1a0d98af26c5cb07206dfaeeb76828b92")
    print("P121_STAGE673_PINS exact=6")
elif sys.argv[1:]==["--fixture"]:
    p=Path("network-exp/run.py");pin(p,"8b979b54b17890bd15c0691cd11fba89a0dc4050")
    s=p.read_text();a="'-Dpnxterra.fixture.persistTiming=true',";assert s.count(a)==2
    trace=a+"'-Dpnxterra.fixture.stage673.trace=true',"
    s=s.replace(a,trace,1);pos=s.index(a,s.index(trace)+len(trace))
    s=s[:pos]+trace+"'-Dpnxterra.fixture.stage673.inject=false',"+s[pos+len(a):]
    s=s.replace(trace,trace+"'-Dpnxterra.fixture.stage673.inject='+os.environ['PNX_STAGE673_EXPLOSION'],",1)
    ast.parse(s);p.write_text(s)
elif not sys.argv[1:]:
    p=P/"PnxDurableProjectionReadback.java";s=p.read_text();before=hashlib.sha256(s.encode()).hexdigest()
    s=once(s,"import org.powernukkitx.level.format.ChunkSection;","import org.powernukkitx.level.format.ChunkSection;\nimport org.powernukkitx.level.format.IChunk;\nimport org.powernukkitx.level.format.Chunk;\nimport org.powernukkitx.level.format.Stage673NativeWriteTrace;")
    s=once(s,"        private final byte[] expected;","        private final byte[] expected;\n        private final NavigableMap<Integer,byte[]> trace;")
    s=once(s,"private Proof(ChunkPos chunk,int low,int high,BitSet cells,byte[] expected){","private Proof(ChunkPos chunk,int low,int high,BitSet cells,byte[] expected,NavigableMap<Integer,byte[]> trace){")
    s=once(s,"this.cells=(BitSet)cells.clone();this.expected=expected.clone();","this.cells=(BitSet)cells.clone();this.expected=expected.clone();this.trace=trace;")
    s=once(s,"        return new Proof(chunk,low,high,mask,md.digest());","""        NavigableMap<Integer,byte[]> trace=null;
        if(Stage673NativeWriteTrace.selected(chunk.x(),chunk.z())){
            long bytes=0;for(byte[] state:sorted.values())bytes+=state.length;
            if(sorted.size()>4096||bytes>1048576)System.out.println("P121_STAGE673_TRACE_INVALID proof_cap=true");
            else {trace=new TreeMap<>();for(var e:sorted.entrySet())trace.put(e.getKey(),e.getValue().clone());}
        }
        return new Proof(chunk,low,high,mask,md.digest(),trace);""")
    # Retain exact original durable hashing; only compare additional bounded per-cell trace values.
    s=once(s,"        IdentityHashMap<BlockState,byte[]> canonical=new IdentityHashMap<>();","        IdentityHashMap<BlockState,byte[]> canonical=new IdentityHashMap<>();\n        int traceDiff=0;")
    s=once(s,"            field(md,i,data,header);","""            field(md,i,data,header);
            if(proof.trace!=null&&!Arrays.equals(proof.trace.get(i),data)){
                traceDiff++;
                if(traceDiff<=16)traceCell(proof,"raw",i,proof.trace.get(i),data,state);
            }""")
    a='        if(!MessageDigest.isEqual(md.digest(),proof.expected))throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());'
    s=once(s,a,"""        byte[] actual=md.digest();
        if(proof.trace!=null)System.out.println("P121_STAGE673_COMPARE phase=raw x="+proof.chunk.x()+" z="+proof.chunk.z()+" cells="+proof.cells()+" diff="+traceDiff+" expected="+proof.sha256()+" observed="+HexFormat.of().formatHex(actual));
        if(!MessageDigest.isEqual(actual,proof.expected))throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());""")
    a="    private record RawLayer(BitArray indexes,BlockState[] palette){"
    s=once(s,a,"""    private static String hash(byte[] d){return HexFormat.of().formatHex(sha().digest(d));}
    private static void traceCell(Proof proof,String phase,int index,byte[] want,byte[] got,BlockState b){
        int block=index>>>1;
        System.out.println("P121_STAGE673_CELL phase="+phase+" x="+proof.chunk.x()+" z="+proof.chunk.z()+" lx="+((block%256)>>>4)+" y="+(proof.low+block/256)+" lz="+(block&15)+" layer="+(index&1)+" want="+hash(want)+" got="+hash(got)+" actualId="+b.getIdentifier()+" actualStateHash="+b.blockStateHash());
    }
    static int traceLive(Proof proof,IChunk chunk,String phase){
        if(proof==null||proof.trace==null||!Stage673NativeWriteTrace.arm(chunk))return -1;
        Stage673NativeWriteTrace.phase(chunk,phase);
        try{
            int diff=0;var md=sha();byte[] header=new byte[8];
            IdentityHashMap<BlockState,byte[]> canonical=new IdentityHashMap<>();
            for(var e:proof.trace.entrySet()){
                int i=e.getKey(),block=i>>>1,y=proof.low+block/256,x=(block%256)>>>4,z=block&15,l=i&1;
                BlockState b=chunk.getBlockState(x,y,z,l);byte[] got=canonical.get(b);
                if(got==null){got=PnxBlockStateCodec.encode(b);canonical.put(b,got);}
                field(md,i,got,header);
                if(!Arrays.equals(e.getValue(),got)){diff++;if(diff<=16)traceCell(proof,phase,i,e.getValue(),got,b);}
            }
            System.out.println("P121_STAGE673_COMPARE phase="+phase+" x="+proof.chunk.x()+" z="+proof.chunk.z()+" cells="+proof.cells()+" diff="+diff+" expected="+proof.sha256()+" observed="+HexFormat.of().formatHex(md.digest()));
            return diff;
        }catch(Exception e){System.out.println("P121_STAGE673_TRACE_INVALID live="+e.getClass().getSimpleName());return -1;}
    }
    private static final java.util.concurrent.atomic.AtomicBoolean INJECTED=new java.util.concurrent.atomic.AtomicBoolean();
    /** Controlled fault injection, disposable fixture only. Calls the actual native Explosion API once, on owner thread.
     * Never applicable to a public kit or any actual user world. */
    static void fixtureExplosion(Proof proof,IChunk raw,int before)throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.stage673.inject")||proof==null||proof.trace==null||!Stage673NativeWriteTrace.arm(raw)||before!=0)return;
        if(!(raw instanceof Chunk c)||c.isAvailable()||!c.isGenerationComplete()||!c.isGenerationPublicationPending()||!c.getEntities().isEmpty()||!c.getBlockEntities().isEmpty())return;
        var level=c.getLevel();
        if(level==null||level.getPhysicalChunkIfLoaded(c.getX(),c.getZ())!=c)return;
        for(var e:proof.trace.entrySet()){
            int i=e.getKey(),block=i>>>1,x=(block%256)>>>4,z=block&15,y=proof.low+block/256;
            if((i&1)!=0||x<6||x>9||z<6||z>9||y<=proof.low+5||y>=proof.high-5)continue;
            var state=raw.getBlockState(x,y,z,0);var b=state.toBlock();
            if(b.isAir()||!b.canBeExploded()||!b.isSolid()||b.getResistance()>5.0||b.getId().equals(org.powernukkitx.block.BlockID.TNT)||!Arrays.equals(e.getValue(),PnxBlockStateCodec.encode(state)))continue;
            // Radius 2.0 from the inner chunk stays within the actual physically loaded target, no adjacent chunk requests.
            if(!INJECTED.compareAndSet(false,true))return;
            Stage673NativeWriteTrace.phase(raw,"controlled_native_explosion");
            System.out.println("P121_STAGE673_INJECT phase=before x="+c.getX()+" z="+c.getZ()+" lx="+x+" y="+y+" lz="+z+" id="+state.getIdentifier()+" pending=true available=false source=native_explosion_fixture");
            var center=new org.powernukkitx.level.Position(c.getX()*16+x+0.5,y+0.5,c.getZ()*16+z+0.5,level);
            boolean result=new org.powernukkitx.level.Explosion(center,2.0,(org.powernukkitx.entity.Entity)null).explode();
            System.out.println("P121_STAGE673_INJECT phase=after x="+c.getX()+" z="+c.getZ()+" result="+result);
            traceLive(proof,raw,"after_injection");return;
        }
        System.out.println("P121_STAGE673_INJECT_INCONCLUSIVE no_inner_explodable_winner=true");
    }
"""+a)
    p.write_text(s);print("P121_STAGE673_READBACK_SOURCE",before,hashlib.sha256(s.encode()).hexdigest())
    p=P/"PnxChunkHandle.java";s=p.read_text();before=hashlib.sha256(s.encode()).hexdigest()
    # Existing projection writes are already individually verified at apply. Observe only after complete batch.
    s=once(s,"        chunk.reObfuscateChunk();","        chunk.reObfuscateChunk();\n        org.powernukkitx.level.format.Stage673NativeWriteTrace.arm(chunk);")
    a="                    PlacementProjection.resolve(records,position()));"
    s=once(s,a,a+"\n            PnxDurableProjectionReadback.traceLive(diagnosticDurableProjection,chunk,\"remember\");")
    a="            long durableStart=System.nanoTime();provider.getStorage().writeChunkDurable(chunk);long durableDone=System.nanoTime();"
    s=once(s,a,"""            int before=PnxDurableProjectionReadback.traceLive(diagnosticDurableProjection,chunk,"before_save");
            PnxDurableProjectionReadback.fixtureExplosion(diagnosticDurableProjection,chunk,before);
            org.powernukkitx.level.format.Stage673NativeWriteTrace.phase(chunk,"native_save");
"""+a+"""
            PnxDurableProjectionReadback.traceLive(diagnosticDurableProjection,chunk,"after_save_live");
            org.powernukkitx.level.format.Stage673NativeWriteTrace.phase(chunk,"durable_readback");""")
    p.write_text(s);print("P121_STAGE673_HANDLE_SOURCE",before,hashlib.sha256(s.encode()).hexdigest())
else:raise SystemExit("use --pins, --fixture or no args")
