from pathlib import Path
import hashlib
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
before=hashlib.sha256(s.encode()).hexdigest()
if before!="a15352bc39a870165b19d7418e2bd7fefa603fb6a190539255133d8f880157f5":
 raise SystemExit("Stage612 exact Stage531 source hash refused: "+before)
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage612 exact preimage "+a[:120]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('''    private final Map<Stage,Set<Biome>> mediumNonGrid=new HashMap<>();''','''    private final Map<Stage,Set<Biome>> mediumNonGrid=new HashMap<>();
    private static final boolean CELL_PRECISE=Boolean.getBoolean("pnxterra.fixture.nonGridSourceCells");
    // All radii are the original independently certified *symmetric* maxima.
    private final Map<Stage,IdentityHashMap<Biome,Integer>> mediumRadius=new HashMap<>();
    private final List<Info> mediumReference=new ArrayList<>();
    private record MediumCellKey(long seed,int x,int z,int dx,int dz){}
    private final LinkedHashMap<MediumCellKey,Boolean> mediumCellCache=new LinkedHashMap<>(256,.75f,true);
    private final boolean cellEnabled;
    private long cellShadows,cellOldTotal,cellNewTotal,cellReducedTargets;''')
once('''                        for(var e:a.entrySet())mediumNonGrid.computeIfAbsent(e.getKey(),k->Collections.newSetFromMap(new IdentityHashMap<>())).addAll(e.getValue());''','''                        for(var e:a.entrySet())mediumNonGrid.computeIfAbsent(e.getKey(),k->Collections.newSetFromMap(new IdentityHashMap<>())).addAll(e.getValue());
                        if(CELL_PRECISE){
                            mediumReference.add(new Info(f,max,null,a,square));
                            for(var e:a.entrySet()){
                                var biomes=mediumRadius.computeIfAbsent(e.getKey(),k->new IdentityHashMap<>());
                                for(var biome:e.getValue())biomes.merge(biome,max,Math::max);
                            }
                        }''')
once('''        if(PRECISE)System.out.printf("P121_PRECISE_GRID_INVENTORY rectangleLong=%d medium=%d mediumGrid=%d mediumNonGrid=%d stages=%d%n",rectangles,mediumFeatures,mediumGrids,mediumNonGrids,mediumNonGrid.size());''','''        if(PRECISE)System.out.printf("P121_PRECISE_GRID_INVENTORY rectangleLong=%d medium=%d mediumGrid=%d mediumNonGrid=%d stages=%d%n",rectangles,mediumFeatures,mediumGrids,mediumNonGrids,mediumNonGrid.size());
        cellEnabled=CELL_PRECISE&&PRECISE&&mediumReference.size()==mediumNonGrids&&mediumRadius.size()==mediumNonGrid.size();
        // An unfamiliar or unproved candidate inventory retains the previous
        // certified source closure; the fixture will reject missing admission.
        System.out.println("P121_NON_GRID_CELL_EFFECTIVE enabled="+cellEnabled+" medium="+mediumNonGrids+" stages="+mediumRadius.size()+" long="+nonGrid);''')
once('''    private void gridSources(Set<ChunkPos> result,Info f,long seed,long x,long z){''','''    /** Native outer origins cover exactly the current resolution cell; the
     * locator only chooses Y. For a fixed stage + biome, the union of symmetric
     * feature reaches is exactly its maximum radius. Unknown native biomes
     * are already refused by sample(), as in the original closure. */
    private boolean mediumSourceCells(long seed,int sx,int sz,int dx,int dz){
        var k=new MediumCellKey(seed,sx,sz,dx,dz);
        Boolean hit=mediumCellCache.get(k);if(hit!=null)return hit;
        boolean found=false;
        outer:for(var e:mediumRadius.entrySet()){
            int r=e.getKey().resolution;
            for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r){
                int need=NonGridSourceCells.required(dx,dz,x,z,r);
                if(need>32)continue;
                for(var biome:sample(e.getKey(),(sx<<4)+x,(sz<<4)+z,seed)){
                    Integer radius=e.getValue().get(biome);
                    if(radius!=null&&radius>=need){found=true;break outer;}
                }
            }
        }
        mediumCellCache.put(k,found);
        if(mediumCellCache.size()>4096)mediumCellCache.remove(mediumCellCache.firstEntry().getKey());
        return found;
    }
    private boolean mayInAnchorCells(Info f,int sx,int sz,int dx,int dz,long seed){
        for(var e:f.allowed.entrySet()){
            int r=e.getKey().resolution;
            for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r){
                if(NonGridSourceCells.required(dx,dz,x,z,r)>f.radius)continue;
                for(var biome:sample(e.getKey(),(sx<<4)+x,(sz<<4)+z,seed))
                    if(e.getValue().contains(biome))return true;
            }
        }
        return false;
    }
    private boolean mayInAnchorReference(Info f,int sx,int sz,int dx,int dz,long seed){
        // Reference directly tests inclusive target intersection for EVERY
        // possible horizontal origin within a sampled native resolution cell.
        // No required-distance helper and no biome-radius union.
        for(var e:f.allowed.entrySet()){
            int r=e.getKey().resolution;
            for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r){
                boolean may=false;
                outer:for(int ox=0;ox<r;ox++)for(int oz=0;oz<r;oz++){
                    long bx=dx*16L+x+ox,bz=dz*16L+z+oz;
                    if(bx+f.radius>=0&&bx-f.radius<=15&&bz+f.radius>=0&&bz-f.radius<=15){may=true;break outer;}
                }
                if(may)for(var biome:sample(e.getKey(),(sx<<4)+x,(sz<<4)+z,seed))
                    if(e.getValue().contains(biome))return true;
            }
        }
        return false;
    }
    private boolean mediumSourceReference(long seed,int sx,int sz,int dx,int dz){
        // Independently enumerate each actual medium non-grid feature, never
        // using the candidate's per-biome max-radius union or result cache.
        for(var f:mediumReference)if(mayInAnchorReference(f,sx,sz,dx,dz,seed))return true;
        return false;
    }
    private void gridSources(Set<ChunkPos> result,Info f,long seed,long x,long z){''')
once('''        var selected=compute(seed,cx,cz,info,PRECISE);''','''        var selected=compute(seed,cx,cz,info,PRECISE,cellEnabled,false);
        if(cellEnabled&&cellShadows<128){
            var broad=compute(seed,cx,cz,info,PRECISE,false,false);
            var reference=compute(seed,cx,cz,info,PRECISE,true,true);
            if(!selected.equals(reference)||!broad.containsAll(selected)||!selected.contains(new ChunkPos(cx,cz)))
                throw new IllegalStateException("non-grid cell source reference/subset contradiction");
            long n=++cellShadows;cellOldTotal+=broad.size();cellNewTotal+=selected.size();
            if(selected.size()<broad.size())cellReducedTargets++;
            if(n<=8||(n&31L)==0)System.out.println("P121_NON_GRID_CELL_SHADOW n="+n+" broad="+cellOldTotal+" selected="+cellNewTotal+" reducedTargets="+cellReducedTargets);
        }''')
once('''            var original=compute(seed,cx,cz,originalInfo,false);''','''            var original=compute(seed,cx,cz,originalInfo,false,false,false);''')
once('''    private Set<ChunkPos> compute(long seed,int cx,int cz,List<Info> chosen,boolean precise){''','''    private Set<ChunkPos> compute(long seed,int cx,int cz,List<Info> chosen,boolean precise,boolean cells,boolean reference){''')
once('''                var a=new ChunkPos(sx,sz);if(!result.contains(a)&&mediumSource(seed,sx,sz))result.add(a);''','''                var a=new ChunkPos(sx,sz);
                if(!result.contains(a)&&(cells?(reference?mediumSourceReference(seed,sx,sz,sx-cx,sz-cz):mediumSourceCells(seed,sx,sz,sx-cx,sz-cz)):mediumSource(seed,sx,sz)))result.add(a);''')
once('''              var a=new ChunkPos(sx,sz);if(!result.contains(a)&&mayInAnchor(f,sx,sz,seed))result.add(a);}}''','''              var a=new ChunkPos(sx,sz);
              if(!result.contains(a)&&(cells?(reference?mayInAnchorReference(f,sx,sz,sx-cx,sz-cz,seed):mayInAnchorCells(f,sx,sz,sx-cx,sz-cz,seed)):mayInAnchor(f,sx,sz,seed)))result.add(a);}}''')
p.write_text(s)
print("P121_NON_GRID_CELL_SOURCE_PREIMAGE "+before+" postimage="+hashlib.sha256(s.encode()).hexdigest())
