from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
s=p.read_text()
old="""    private void verifyAdaptiveTargets(PlacementTransaction tx,List<Block> writes){
        if(!generatorWrapper.hasAdaptiveReach())return;
        var anchor=new ChunkPos(tx.originX>>4,tx.originZ>>4);
        var targets=new HashSet<ChunkPos>();
        for(var b:writes)targets.add(ChunkPos.fromBlock(b.getFloorX(),b.getFloorZ()));
        for(var i:tx.tiles.local.values())targets.add(ChunkPos.fromBlock(i.x(),i.z()));
        for(var i:tx.physics)targets.add(ChunkPos.fromBlock(i.x(),i.z()));
        for(var e:tx.entitySpawns){var pos=e.position();targets.add(ChunkPos.fromBlock((int)Math.floor(pos.getX()),(int)Math.floor(pos.getZ())));}
        for(var t:targets)generatorWrapper.verifyAdaptiveTarget(level.getLevel(),anchor,t.x(),t.z());
    }"""
new="""    private static final boolean ADAPTIVE_CACHE_SHADOW=Boolean.getBoolean("pnxterra.shared.column.shadow");
    private static final java.util.concurrent.atomic.AtomicBoolean ADAPTIVE_REUSE_WITNESS=new java.util.concurrent.atomic.AtomicBoolean();
    private final Thread adaptiveProofOwner=Thread.currentThread();
    private final it.unimi.dsi.fastutil.longs.LongOpenHashSet verifiedAdaptiveTargets=new it.unimi.dsi.fastutil.longs.LongOpenHashSet();
    private boolean adaptiveSourceKnown;
    private long adaptiveSource,adaptiveSeed;
    private static long adaptiveCoordinate(int chunkX,int chunkZ){return ((long)chunkX<<32)^(chunkZ&0xffffffffL);}
    private static long adaptiveBlock(int x,int z){return adaptiveCoordinate(x>>4,z>>4);}
    private void verifyAdaptiveTargets(PlacementTransaction tx,List<Block> writes){
        if(!generatorWrapper.hasAdaptiveReach())return;
        var anchor=new ChunkPos(tx.originX>>4,tx.originZ>>4);
        var targets=new it.unimi.dsi.fastutil.longs.LongOpenHashSet();
        for(var b:writes)targets.add(adaptiveBlock(b.getFloorX(),b.getFloorZ()));
        for(var i:tx.tiles.local.values())targets.add(adaptiveBlock(i.x(),i.z()));
        for(var i:tx.physics)targets.add(adaptiveBlock(i.x(),i.z()));
        for(var e:tx.entitySpawns){var pos=e.position();targets.add(adaptiveBlock((int)Math.floor(pos.getX()),(int)Math.floor(pos.getZ())));}
        if(ADAPTIVE_CACHE_SHADOW){
            var original=new HashSet<ChunkPos>();
            for(var b:writes)original.add(ChunkPos.fromBlock(b.getFloorX(),b.getFloorZ()));
            for(var i:tx.tiles.local.values())original.add(ChunkPos.fromBlock(i.x(),i.z()));
            for(var i:tx.physics)original.add(ChunkPos.fromBlock(i.x(),i.z()));
            for(var e:tx.entitySpawns){var pos=e.position();original.add(ChunkPos.fromBlock((int)Math.floor(pos.getX()),(int)Math.floor(pos.getZ())));}
            if(original.size()!=targets.size())throw new IllegalStateException("Adaptive target geometry mismatch");
            for(var t:original)if(!targets.contains(adaptiveCoordinate(t.x(),t.z())))throw new IllegalStateException("Adaptive target geometry mismatch");
        }
        boolean reuse=Thread.currentThread()==adaptiveProofOwner;
        long source=adaptiveCoordinate(anchor.x(),anchor.z()),seed=level.getLevel().getSeed();
        if(reuse&&(!adaptiveSourceKnown||adaptiveSource!=source||adaptiveSeed!=seed)){
            adaptiveSourceKnown=true;adaptiveSource=source;adaptiveSeed=seed;verifiedAdaptiveTargets.clear();
        }
        for(var iterator=targets.iterator();iterator.hasNext();){
            long t=iterator.nextLong();int x=(int)(t>>32),z=(int)t;
            if(reuse&&verifiedAdaptiveTargets.contains(t)){
                if(ADAPTIVE_CACHE_SHADOW)generatorWrapper.verifyAdaptiveTarget(level.getLevel(),anchor,x,z);
                if(!ADAPTIVE_REUSE_WITNESS.get()&&ADAPTIVE_REUSE_WITNESS.compareAndSet(false,true))System.out.println("P121_ADAPTIVE_POSITIVE_PROOF_REUSED shadow="+ADAPTIVE_CACHE_SHADOW);
                continue;
            }
            generatorWrapper.verifyAdaptiveTarget(level.getLevel(),anchor,x,z);
            if(reuse){if(verifiedAdaptiveTargets.size()>=4096)verifiedAdaptiveTargets.clear();verifiedAdaptiveTargets.add(t);}
        }
    }"""
if s.count(old)!=1:raise SystemExit("Exact Stage332 adaptive target preimage mismatch")
p.write_text(s.replace(old,new))
