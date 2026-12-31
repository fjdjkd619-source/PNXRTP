from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage531 exact preimage "+a[:100]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('''    private record Info(Feature feature,int radius,Grid grid,Map<Stage,Set<Biome>> allowed){}''','''    private record Info(Feature feature,int radius,Grid grid,Map<Stage,Set<Biome>> allowed,GridSourceBounds bounds){}''')
once('''    private final ConfigPack pack;private final List<Info> info=new ArrayList<>();''','''    private static final boolean PRECISE=Boolean.getBoolean("pnxterra.fixture.preciseGridSources");
    private final ConfigPack pack;private final List<Info> info=new ArrayList<>(),originalInfo=new ArrayList<>(),mediumGrid=new ArrayList<>();
    private final Map<Stage,Set<Biome>> mediumNonGrid=new HashMap<>();
    private final LinkedHashMap<TargetKey,Boolean> mediumSourceCache=new LinkedHashMap<>(256,.75f,true);
    private long sourceChecks,oldTotal,newTotal,reducedTargets;
    private int mediumFeatures,mediumGrids,mediumNonGrids,rectangles;''')
once('''            var coll=(ProbabilityCollection<?>)field(f.getClass(),"structures").get(f);int max=0;
            for(var root:coll.getContents())max=Math.max(max,radius(f.getID(),(Structure)root));
            if(max<=32)continue;longCount++;
            var d=f.getDistributor();Grid grid=null;if(d.getClass().getName().equals("com.dfsek.terra.addons.feature.distributor.distributors.PaddedGridDistributor")){
                var c=d.getClass();grid=new Grid(field(c,"width").getInt(d),field(c,"cellWidth").getInt(d),field(c,"salt").getInt(d));gridCount++;
            }else nonGrid++;
            var a=allowed.get(f);if(a!=null){active++;info.add(new Info(f,max,grid,a));}''','''            var coll=(ProbabilityCollection<?>)field(f.getClass(),"structures").get(f);int max=0;GridSourceBounds rectangle=null;
            for(var root:coll.getContents()){
                Structure selected=(Structure)root;int r=radius(f.getID(),selected);max=Math.max(max,r);
                if(PRECISE){
                    var p=OrigenBoundsCatalog.resolveRuntimeProfile(f.getID(),id(selected));
                    var bound=p.evidence().contains("RUNTIME_BOUNDED_FALLBACK")?GridSourceBounds.square(r):GridSourceBounds.from(p.writeBounds(),r);
                    rectangle=rectangle==null?bound:rectangle.union(bound);
                }
            }
            if(max<=32&&(!PRECISE||max<=16))continue;
            var d=f.getDistributor();Grid grid=null;
            if(d.getClass().getName().equals("com.dfsek.terra.addons.feature.distributor.distributors.PaddedGridDistributor")){
                var c=d.getClass();grid=new Grid(field(c,"width").getInt(d),field(c,"cellWidth").getInt(d),field(c,"salt").getInt(d));
            }
            var a=allowed.get(f);
            GridSourceBounds square=GridSourceBounds.square(max);
            if(!PRECISE)rectangle=square;
            if(rectangle==null||!square.contains(rectangle))throw new IllegalStateException("invalid certified feature rectangle "+f.getID());
            if(max<=32){
                if(a!=null){
                    mediumFeatures++;
                    if(grid!=null){mediumGrids++;mediumGrid.add(new Info(f,max,grid,a,rectangle));}
                    else{
                        mediumNonGrids++;
                        for(var e:a.entrySet())mediumNonGrid.computeIfAbsent(e.getKey(),k->Collections.newSetFromMap(new IdentityHashMap<>())).addAll(e.getValue());
                    }
                }
                continue;
            }
            longCount++;if(grid!=null)gridCount++;else nonGrid++;
            if(a!=null){
                active++;if(PRECISE)originalInfo.add(new Info(f,max,grid,a,square));
                if(grid!=null&&!rectangle.equals(square))rectangles++;
                info.add(new Info(f,max,grid,a,grid==null?square:rectangle));
            }''')
once('''        System.out.printf("SPARSE_INVENTORY long=%d grid=%d nongrid=%d active=%d%n",longCount,gridCount,nonGrid,active);''','''        System.out.printf("SPARSE_INVENTORY long=%d grid=%d nongrid=%d active=%d%n",longCount,gridCount,nonGrid,active);
        if(PRECISE)System.out.printf("P121_PRECISE_GRID_INVENTORY rectangleLong=%d medium=%d mediumGrid=%d mediumNonGrid=%d stages=%d%n",rectangles,mediumFeatures,mediumGrids,mediumNonGrids,mediumNonGrid.size());''')
once('''    private Set<ChunkPos> compute(long seed,int cx,int cz){
        var result=new TreeSet<ChunkPos>();
        for(int x=cx-2;x<=cx+2;x++)for(int z=cz-2;z<=cz+2;z++)result.add(new ChunkPos(x,z));
        long x=(long)cx*16,z=(long)cz*16;
        for(var f:info){
            if(f.grid!=null){
              for(var pos:f.grid.origins(seed,x-f.radius,z-f.radius,x+15+f.radius,z+15+f.radius)){
                ChunkPos anchor=ChunkPos.fromBlock((int)pos[0],(int)pos[1]);if(!result.contains(anchor)&&mayAt(f,(int)pos[0],(int)pos[1],seed))result.add(anchor);
              }
            }else{int r=(f.radius+15)/16;for(int sx=cx-r;sx<=cx+r;sx++)for(int sz=cz-r;sz<=cz+r;sz++){
              var a=new ChunkPos(sx,sz);if(!result.contains(a)&&mayInAnchor(f,sx,sz,seed))result.add(a);}}
        }
        return result;
    }''','''    /** For a source chunk, union all medium non-grid feature stage/biome
     * opportunities. One actual column scan per stage/cell, not per feature.
     * Conservative: no locator, distributor or individual root assumed absent. */
    private boolean mediumSource(long seed,int cx,int cz){
        var k=new TargetKey(seed,cx,cz);Boolean hit=mediumSourceCache.get(k);if(hit!=null)return hit;
        boolean found=false;
        outer:for(var e:mediumNonGrid.entrySet()){
            int r=e.getKey().resolution;
            for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r)
                for(var biome:sample(e.getKey(),(cx<<4)+x,(cz<<4)+z,seed))
                    if(e.getValue().contains(biome)){found=true;break outer;}
        }
        mediumSourceCache.put(k,found);
        if(mediumSourceCache.size()>4096)mediumSourceCache.remove(mediumSourceCache.firstEntry().getKey());
        return found;
    }
    private void gridSources(Set<ChunkPos> result,Info f,long seed,long x,long z){
        GridSourceBounds b=f.bounds;
        for(var pos:f.grid.origins(seed,b.minOriginX(x),b.minOriginZ(z),b.maxOriginX(x),b.maxOriginZ(z))){
            ChunkPos anchor=ChunkPos.fromBlock((int)pos[0],(int)pos[1]);
            if(!result.contains(anchor)&&mayAt(f,(int)pos[0],(int)pos[1],seed))result.add(anchor);
        }
    }
    private Set<ChunkPos> compute(long seed,int cx,int cz){
        var selected=compute(seed,cx,cz,info,PRECISE);
        if(PRECISE&&sourceChecks<128){
            var original=compute(seed,cx,cz,originalInfo,false);
            if(!original.containsAll(selected)||!selected.contains(new ChunkPos(cx,cz)))throw new IllegalStateException("precise source subset contradiction");
            long n=++sourceChecks;oldTotal+=original.size();newTotal+=selected.size();if(selected.size()<original.size())reducedTargets++;
            if(n<=8||(n&31L)==0)System.out.printf("P121_PRECISE_GRID_SHADOW n=%d old=%d selected=%d reducedTargets=%d%n",n,oldTotal,newTotal,reducedTargets);
        }
        return selected;
    }
    private Set<ChunkPos> compute(long seed,int cx,int cz,List<Info> chosen,boolean precise){
        var result=new TreeSet<ChunkPos>();int base=precise?1:2;
        for(int x=cx-base;x<=cx+base;x++)for(int z=cz-base;z<=cz+base;z++)result.add(new ChunkPos(x,z));
        long x=(long)cx*16,z=(long)cz*16;
        if(precise){
            for(int sx=cx-2;sx<=cx+2;sx++)for(int sz=cz-2;sz<=cz+2;sz++){
                var a=new ChunkPos(sx,sz);if(!result.contains(a)&&mediumSource(seed,sx,sz))result.add(a);
            }
            if(result.size()<25)for(var f:mediumGrid)gridSources(result,f,seed,x,z);
        }
        for(var f:chosen){
            if(f.grid!=null)gridSources(result,f,seed,x,z);
            else{int r=(f.radius+15)/16;for(int sx=cx-r;sx<=cx+r;sx++)for(int sz=cz-r;sz<=cz+r;sz++){
              var a=new ChunkPos(sx,sz);if(!result.contains(a)&&mayInAnchor(f,sx,sz,seed))result.add(a);}}
        }
        return result;
    }''')
p.write_text(s)
