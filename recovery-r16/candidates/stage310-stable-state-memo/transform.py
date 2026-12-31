from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java')
s=p.read_text()
anchor='    private final AtomicLong unavailableTerrainReads = new AtomicLong();'
assert s.count(anchor)==1
s=s.replace(anchor,'''    private static final boolean STABLE_MEMO=Boolean.getBoolean("pnxterra.stable.memo");
    private static final boolean STABLE_MEMO_SHADOW=Boolean.getBoolean("pnxterra.stable.memo.shadow");
    private static final AtomicLong STABLE_MEMO_HITS=new AtomicLong(),STABLE_SHADOW_CHECKS=new AtomicLong();
    // This view lives for one anchor, keyed by native immutable state identity (both layers).
    private final Thread stableMemoOwner=Thread.currentThread();
    private final java.util.IdentityHashMap<org.powernukkitx.block.BlockState,java.util.IdentityHashMap<org.powernukkitx.block.BlockState,BlockState>> stableViews=new java.util.IdentityHashMap<>();
    private int stableViewPairs;
    private BlockState memoStableView(org.powernukkitx.block.BlockState base,org.powernukkitx.block.BlockState fluid){
        if(Thread.currentThread()!=stableMemoOwner)return PNXBlockStateDelegate.fromLayers(base,fluid);
        var byFluid=stableViews.get(base);BlockState cached=byFluid==null?null:byFluid.get(fluid);
        if(cached!=null){
            long n=STABLE_MEMO_HITS.incrementAndGet();
            if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_HITS "+n);
            return cached;
        }
        if(stableViewPairs>=512){stableViews.clear();stableViewPairs=0;byFluid=null;}
        if(byFluid==null){byFluid=new java.util.IdentityHashMap<>();stableViews.put(base,byFluid);}
        BlockState result=PNXBlockStateDelegate.fromLayers(base,fluid);byFluid.put(fluid,result);stableViewPairs++;
        return result;
    }
    private BlockState stableState(PlacementTransaction tx,int x,int y,int z){
        if(!STABLE_MEMO)return PNXBlockStateDelegate.fromLayers(stableLayer(tx,x,y,z,0),stableLayer(tx,x,y,z,1));
        org.powernukkitx.block.BlockState base=null,fluid=null;
        if(y<getMinHeight()||y>getMaxHeight()){base=BlockAir.STATE;fluid=BlockAir.STATE;}
        else {
            var pos=new BlockVector3(x,y,z);
            for(var cursor=tx;cursor!=null&&(base==null||fluid==null);cursor=cursor.parent){
                if(base==null&&cursor.staged.isCached(pos,0))base=cursor.staged.getBlockStateAt(x,y,z,0);
                if(fluid==null&&cursor.staged.isCached(pos,1))fluid=cursor.staged.getBlockStateAt(x,y,z,1);
            }
            if(base==null&&level.isCached(pos,0))base=level.getBlockStateAt(x,y,z,0);
            if(fluid==null&&level.isCached(pos,1))fluid=level.getBlockStateAt(x,y,z,1);
            if(base==null||fluid==null){
                int cx=x>>4,cz=z>>4;
                if(lastBaseTerrain==null||cx!=lastBaseX||cz!=lastBaseZ){
                    lastBaseTerrain=generatorWrapper.immutableBaseTerrainForPlacement(cx,cz);lastBaseX=cx;lastBaseZ=cz;
                }
                if(base==null)base=lastBaseTerrain.get(x&15,y,z&15,0);
                if(fluid==null)fluid=lastBaseTerrain.get(x&15,y,z&15,1);
            }
        }
        BlockState view=memoStableView(base,fluid);
        if(STABLE_MEMO_SHADOW){
            var originalBase=stableLayer(tx,x,y,z,0);var originalFluid=stableLayer(tx,x,y,z,1);
            var original=PNXBlockStateDelegate.fromLayers(originalBase,originalFluid);
            if(base!=originalBase||fluid!=originalFluid||view.getClass()!=original.getClass()||
               view.getHandle()!=original.getHandle()||!view.matches(original)||!original.matches(view))
                throw new IllegalStateException("Exact stable layer/view mismatch");
            long n=STABLE_SHADOW_CHECKS.incrementAndGet();
            if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_SHADOW_MATCH "+n);
        }
        return view;
    }

'''+anchor)
old='            return PNXBlockStateDelegate.fromLayers(stableLayer(tx,x,y,z,0),stableLayer(tx,x,y,z,1));'
assert s.count(old)==1
s=s.replace(old,'            return stableState(tx,x,y,z);')
p.write_text(s)
