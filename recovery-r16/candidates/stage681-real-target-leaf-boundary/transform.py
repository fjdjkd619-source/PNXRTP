from pathlib import Path
import ast,sys,subprocess
P=Path('recovery-r16/candidates/stage366-single-pass-readback')
def one(s,a,b):
    assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b)
if sys.argv[1:]==['--driver']:
    p=Path('network-exp/run.py');s=p.read_text()
    a=' try:\n  while time.monotonic()-started<180 and server.poll() is None:'
    assert s.count(a)==1
    s=s[:s.index(a)]
    a="'-Dpnxterra.fixture.persistTiming=true',";assert s.count(a)==1
    s=s.replace(a,a+"'-Dpnxterra.fixture.stage674.trace=true','-Dpnxterra.fixture.stage674.inject=true','-Dpnxterra.fixture.stage674.unsafe='+os.environ['PNX_STAGE674_UNSAFE'],'-Dpnxterra.fixture.stage681.target=true',")
    s+=r'''
 try:
  assert seed==999 and os.environ['PNX_STAGE674_UNSAFE'] in ('true','false')
  while time.monotonic()-started<180 and server.poll() is None:
   data=serverlog.read_text(errors='replace')
   if 'Done (' in data and 'Opening server on' in data:state='STARTED';break
   time.sleep(.5)
  if state=='STARTED':
   (root/'.stage681-start').write_text('isolated native explicit target diagnostic\n')
   deadline=time.monotonic()+900
   while time.monotonic()<deadline and server.poll() is None:
    data=serverlog.read_text(errors='replace')
    if os.environ['PNX_STAGE674_UNSAFE']=='true':
     if 'P121_STAGE681_RAW_COMPARE target=5,12 diff=1 leafBit=true' in data and 'projected-cell hash mismatch ChunkPos[x=5, z=12]' in data and ('HALTED' in data or 'Permanent chunk generation failure' in data and 'generation halted' in data.lower()):
      state='EXPECTED_DURABLE_FAILURE';break
    elif 'P121_STAGE681_TARGET_READY' in data and re.search(r'P121_STAGE674_LEAF phase=replay .*target=5,12 leaf=80,66,192 .*pending=false available=true',data):
     state='READY_AND_REPLAYED';break
    if 'P121_STAGE681_TARGET_ERROR' in data:
     state='TARGET_ERROR';break
    time.sleep(.5)
 except Exception as e:
  error=type(e).__name__+': '+str(e)
 finally:
  if server.poll() is None:
   try:cmd('stop');server.wait(timeout=120)
   except Exception as e:
    error=error or type(e).__name__+': '+str(e)
    server.kill();server.wait(timeout=15)
result={'scope':'isolated explicit native target diagnostic; no clients, no survival timing claim','seed':seed,'state':state,'error':error,'serverExit':server.returncode,'cpuAffinity':sorted(server_affinity)}
(p/'result.json').write_text(json.dumps(result,indent=2))
print('P121_STAGE681_DRIVER',json.dumps(result))
assert state in ('EXPECTED_DURABLE_FAILURE','READY_AND_REPLAYED') and not error and server.returncode==0
'''
    ast.parse(s);p.write_text(s)
elif not sys.argv[1:]:
    p=P/'PnxDurableProjectionReadback.java';s=p.read_text()
    s=one(s,'import org.powernukkitx.level.format.ChunkSection;','''import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.block.BlockLeaves;
import org.powernukkitx.block.LeafDecayBoundary;
import org.powernukkitx.level.Level;
import org.powernukkitx.math.SimpleAxisAlignedBB;''')
    s=one(s,'        private final byte[] expected;','        private final byte[] expected;\n        private final NavigableMap<Integer,byte[]> fixtureCells;')
    s=one(s,'private Proof(ChunkPos chunk,int low,int high,BitSet cells,byte[] expected){','private Proof(ChunkPos chunk,int low,int high,BitSet cells,byte[] expected,NavigableMap<Integer,byte[]> fixtureCells){')
    s=one(s,'this.cells=(BitSet)cells.clone();this.expected=expected.clone();','this.cells=(BitSet)cells.clone();this.expected=expected.clone();this.fixtureCells=fixtureCells;')
    s=one(s,'        return new Proof(chunk,low,high,mask,md.digest());','''        NavigableMap<Integer,byte[]> fixture=null;
        if(LeafDecayBoundary.fixtureEnabled()&&Boolean.getBoolean("pnxterra.fixture.stage674.inject")
            &&chunk.x()==5&&chunk.z()==12&&!FIXTURE_USED.get()){
            if(sorted.size()>4096)throw new IllegalStateException("Stage681 exact target proof exceeds bound");
            fixture=new TreeMap<>();
            for(var e:sorted.entrySet())fixture.put(e.getKey(),e.getValue().clone());
        }
        return new Proof(chunk,low,high,mask,md.digest(),fixture);''')
    a='    /** The section callback receives section Y and returns raw native Bedrock-v9 bytes or null for air. */'
    s=one(s,a,'''    private static final java.util.concurrent.atomic.AtomicBoolean FIXTURE_USED=new java.util.concurrent.atomic.AtomicBoolean();
    /** Controlled native callback on an actual published diagonal leaf, exact Nexuz cell. */
    public static void fixtureBeforeSave(Proof proof,IChunk raw)throws IOException{
        if(proof==null||proof.fixtureCells==null||FIXTURE_USED.get()||!(raw instanceof Chunk c)
            ||!c.isGenerationPublicationPending()||c.isAvailable())return;
        if(c.getX()!=5||c.getZ()!=12)throw new IOException("unexpected Stage681 target");
        Level l=c.getLevel();
        if(l==null||!l.getName().equals("world")||l.getPhysicalChunkIfLoaded(c.getX(),c.getZ())!=c)throw new IOException("Stage681 target owner unavailable");
        int wx=80,y=66,wz=192,sx=79,sz=191;
        int targetIndex=(((y-proof.low)*256+(wx&15)*16+(wz&15))*2);
        byte[] wanted=proof.fixtureCells.get(targetIndex);
        if(wanted==null)throw new IOException("Stage681 actual target spruce projection absent");
        var expected=PnxBlockStateCodec.decode(wanted);
        if(!expected.getIdentifier().equals("minecraft:spruce_leaves")||!(expected.toBlock() instanceof BlockLeaves template)
            ||template.isCheckDecay()||template.isPersistent()||c.getBlockState(0,y,0,0)!=expected)throw new IOException("Stage681 target exact spruce state absent");
        if(!(l.getPhysicalChunkIfLoaded(sx>>4,sz>>4) instanceof Chunk source)||!LeafDecayBoundary.ready(source))
            throw new IOException("Stage681 source is not published");
        int diffBefore=0;
        for(var e:proof.fixtureCells.entrySet()){
            int i=e.getKey(),block=i>>>1,yy=proof.low+block/256,x=(block%256)>>>4,z=block&15;
            if(!Arrays.equals(e.getValue(),PnxBlockStateCodec.encode(c.getBlockState(x,yy,z,i&1))))diffBefore++;
        }
        if(diffBefore!=0)throw new IOException("Stage681 preexisting drift before controlled native callback: "+diffBefore);
        for(int sy:new int[]{y-1,y,y+1}){
            if(!l.isAreaLoaded(new SimpleAxisAlignedBB(sx-2,sy-2,sz-2,sx+2,sy+2,sz+2)))continue;
            int possible=0;
            for(var e:proof.fixtureCells.entrySet()){
                int i=e.getKey(),block=i>>>1,yy=proof.low+block/256,x=(block%256)>>>4,z=block&15;
                if((i&1)==0&&x==0&&z==0&&Math.abs(yy-sy)<=1){
                    var blockState=PnxBlockStateCodec.decode(e.getValue());
                    if(blockState.toBlock() instanceof BlockLeaves other&&!other.isCheckDecay())possible++;
                }
            }
            if(possible!=1)continue;
            var sourceBlock=l.getBlock(sx,sy,sz,0,false);
            if(!(sourceBlock instanceof BlockLeaves)&&!sourceBlock.isAir())continue;
            if(!FIXTURE_USED.compareAndSet(false,true))return;
            if(sourceBlock.isAir()){
                if(!l.setBlock(sx,sy,sz,0,expected.toBlock(),false,false))throw new IOException("published source leaf install failed");
                sourceBlock=l.getBlock(sx,sy,sz,0,false);
            }
            if(!(sourceBlock instanceof BlockLeaves leaf))throw new IOException("actual published leaf missing");
            System.out.printf(Locale.ROOT,"P121_STAGE674_INJECT phase=before target=5,12 leaf=80,66,192 src=%d,%d,%d pending=%b available=%b diff=0 cells=%d sha=%s%n",
                sx,sy,sz,c.isGenerationPublicationPending(),c.isAvailable(),proof.cells(),proof.sha256());
            leaf.onUpdate(Level.BLOCK_UPDATE_NORMAL);
            var actual=c.getBlockState(0,y,0,0);
            if(!(actual.toBlock() instanceof BlockLeaves marked))throw new IOException("controlled native callback changed leaf type");
            int diffAfter=0;
            for(var e:proof.fixtureCells.entrySet()){
                int i=e.getKey(),block=i>>>1,yy=proof.low+block/256,x=(block%256)>>>4,z=block&15;
                if(!Arrays.equals(e.getValue(),PnxBlockStateCodec.encode(c.getBlockState(x,yy,z,i&1))))diffAfter++;
            }
            System.out.printf(Locale.ROOT,"P121_STAGE674_INJECT phase=after target=5,12 leaf=80,66,192 update=%b exact=%b diff=%d%n",
                marked.isCheckDecay(),actual==expected,diffAfter);
            return;
        }
        throw new IOException("Stage681 no exact single-leaf published diagonal source available");
    }
'''+a)
    # Exact per-cell native persisted witness, original digest remains authoritative.
    a='        IdentityHashMap<BlockState,byte[]> canonical=new IdentityHashMap<>();'
    s=one(s,a,a+'\n        int fixtureDiff=0;boolean fixtureLeafBit=false;')
    a='            field(md,i,data,header);'
    s=one(s,a,a+'''
            if(proof.fixtureCells!=null&&!Arrays.equals(proof.fixtureCells.get(i),data)){
                fixtureDiff++;
                if(x==0&&z==0&&y==66&&layer==0&&state.getIdentifier().equals("minecraft:spruce_leaves")
                   &&state.toBlock() instanceof BlockLeaves leaf&&leaf.isCheckDecay()&&!leaf.isPersistent())fixtureLeafBit=true;
            }''')
    a='        if(!MessageDigest.isEqual(md.digest(),proof.expected))throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());'
    s=one(s,a,'''        byte[] actualDigest=md.digest();
        if(proof.fixtureCells!=null)System.out.printf(Locale.ROOT,"P121_STAGE681_RAW_COMPARE target=5,12 diff=%d leafBit=%b cells=%d expected=%s actual=%s%n",fixtureDiff,fixtureLeafBit,proof.cells(),proof.sha256(),HexFormat.of().formatHex(actualDigest));
        if(!MessageDigest.isEqual(actualDigest,proof.expected))throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());''')
    s=one(s,'Math.abs((long)proof.chunk.x())<=4&&Math.abs((long)proof.chunk.z())<=4','(Math.abs((long)proof.chunk.x())<=4&&Math.abs((long)proof.chunk.z())<=4||proof.chunk.x()==5&&proof.chunk.z()==12)')
    p.write_text(s)
    c=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator.java');s=c.read_text()
    s=one(s,'Math.abs((long)prepared.target.x())<=4&&Math.abs((long)prepared.target.z())<=4','(Math.abs((long)prepared.target.x())<=4&&Math.abs((long)prepared.target.z())<=4||prepared.target.x()==5&&prepared.target.z()==12)')
    c.write_text(s)
    p=P/'PnxChunkHandle.java';s=p.read_text()
    a='            long durableStart=System.nanoTime();provider.getStorage().writeChunkDurable(chunk);long durableDone=System.nanoTime();'
    s=one(s,a,'            PnxDurableProjectionReadback.fixtureBeforeSave(diagnosticDurableProjection,chunk);\n'+a)
    p.write_text(s)
else:raise SystemExit('usage --driver or no args')
