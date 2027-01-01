from pathlib import Path
import ast,sys,subprocess
P=Path('recovery-r16/candidates/stage366-single-pass-readback')
def one(s,a,b):
    assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b)
if sys.argv[1:]==['--driver']:
    p=Path('network-exp/run.py');s=p.read_text()
    a="'-Dpnxterra.fixture.persistTiming=true',";assert s.count(a)==2
    trace=a+"'-Dpnxterra.fixture.stage674.trace=true',"
    s=s.replace(a,trace,1);pos=s.index(a,s.index(trace)+len(trace))
    s=s[:pos]+trace+"'-Dpnxterra.fixture.stage674.inject=false',"+s[pos+len(a):]
    s=s.replace(trace,trace+"'-Dpnxterra.fixture.stage674.inject=true','-Dpnxterra.fixture.stage674.unsafe='+os.environ['PNX_STAGE674_UNSAFE'],",1)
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
            && Math.abs(chunk.x())<=4&&Math.abs(chunk.z())<=4&&!FIXTURE_USED.get()){
            fixture=new TreeMap<>();
            for(var e:sorted.entrySet()){
                int i=e.getKey(),block=i>>>1,x=(block%256)>>>4,z=block&15;
                if((i&1)==0&&(x==0||x==15||z==0||z==15))fixture.put(i,e.getValue().clone());
                if(fixture.size()>4096){fixture=null;break;}
            }
        }
        return new Proof(chunk,low,high,mask,md.digest(),fixture);''')
    a='    /** The section callback receives section Y and returns raw native Bedrock-v9 bytes or null for air. */'
    s=one(s,a,'''    private static final java.util.concurrent.atomic.AtomicBoolean FIXTURE_USED=new java.util.concurrent.atomic.AtomicBoolean();
    /** Controlled native callback on an actual published adjacent leaf. Only disposable fixture admission. */
    public static void fixtureBeforeSave(Proof proof,IChunk raw)throws IOException{
        if(proof==null||proof.fixtureCells==null||FIXTURE_USED.get()||!(raw instanceof Chunk c)
            ||!c.isGenerationPublicationPending()||c.isAvailable())return;
        Level l=c.getLevel();
        if(l==null||!l.getName().equals("world")||l.getPhysicalChunkIfLoaded(c.getX(),c.getZ())!=c)return;
        for(var e:proof.fixtureCells.entrySet()){
            int block=e.getKey()>>>1,y=proof.low+block/256,x=(block%256)>>>4,z=block&15;
            var expected=PnxBlockStateCodec.decode(e.getValue());
            if(!expected.getIdentifier().equals("minecraft:spruce_leaves")||!(expected.toBlock() instanceof BlockLeaves template)
                ||template.isCheckDecay()||template.isPersistent()||c.getBlockState(x,y,z,0)!=expected)continue;
            int wx=(c.getX()<<4)+x,wz=(c.getZ()<<4)+z;
            for(int[] d:new int[][]{{-1,0},{1,0},{0,-1},{0,1}}){
                int sx=wx+d[0],sz=wz+d[1];
                if((sx>>4)==c.getX()&&(sz>>4)==c.getZ())continue;
                if(!(l.getPhysicalChunkIfLoaded(sx>>4,sz>>4) instanceof Chunk source)||!LeafDecayBoundary.ready(source)
                    ||!l.isAreaLoaded(new SimpleAxisAlignedBB(sx-2,y-2,sz-2,sx+2,y+2,sz+2)))continue;
                var sourceBlock=l.getBlock(sx,y,sz,0,false);
                if(!(sourceBlock instanceof BlockLeaves)&&!sourceBlock.isAir())continue;
                if(!FIXTURE_USED.compareAndSet(false,true))return;
                if(sourceBlock.isAir()){
                    // Actual fixture leaf in already-published owner only; never modify pending target.
                    if(!l.setBlock(sx,y,sz,0,expected.toBlock(),false,false))throw new IOException("Controlled published source leaf install failed");
                    sourceBlock=l.getBlock(sx,y,sz,0,false);
                }
                if(!(sourceBlock instanceof BlockLeaves leaf))throw new IOException("Controlled actual published leaf missing");
                System.out.printf(Locale.ROOT,"P121_STAGE674_INJECT phase=before target=%d,%d leaf=%d,%d,%d src=%d,%d,%d pending=%b available=%b%n",
                    c.getX(),c.getZ(),wx,y,wz,sx,y,sz,c.isGenerationPublicationPending(),c.isAvailable());
                leaf.onUpdate(Level.BLOCK_UPDATE_NORMAL);
                var actual=c.getBlockState(x,y,z,0);
                if(!(actual.toBlock() instanceof BlockLeaves marked))throw new IOException("Controlled native callback changed leaf type");
                System.out.printf(Locale.ROOT,"P121_STAGE674_INJECT phase=after target=%d,%d leaf=%d,%d,%d update=%b exact=%b%n",
                    c.getX(),c.getZ(),wx,y,wz,marked.isCheckDecay(),actual==expected);
                return;
            }
        }
    }
'''+a)
    p.write_text(s)
    p=P/'PnxChunkHandle.java';s=p.read_text()
    a='            long durableStart=System.nanoTime();provider.getStorage().writeChunkDurable(chunk);long durableDone=System.nanoTime();'
    s=one(s,a,'            PnxDurableProjectionReadback.fixtureBeforeSave(diagnosticDurableProjection,chunk);\n'+a)
    p.write_text(s)
else:raise SystemExit('usage --driver or no args')
