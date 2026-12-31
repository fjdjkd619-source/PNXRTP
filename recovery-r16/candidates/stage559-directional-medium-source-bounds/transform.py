from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage559 exact preimage "+a[:100]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('''    private final Map<Stage,Set<Biome>> mediumNonGrid=new HashMap<>();''','''    private final Map<Stage,Set<Biome>> mediumNonGrid=new HashMap<>();
    private static final boolean DIRECTIONAL_MEDIUM=Boolean.getBoolean("pnxterra.fixture.directionalMediumSource");
    private final Map<Stage,Map<Biome,GridSourceBounds>> directionalMedium=new HashMap<>();
    private final Map<Stage,GridSourceBounds> stageMediumBounds=new HashMap<>();
    private record DirectionKey(long seed,int x,int z,int dx,int dz){}
    private final LinkedHashMap<DirectionKey,Boolean> directionalCache=new LinkedHashMap<>(256,.75f,true);
    private long directionalChecks,directionalOriginal,directionalSelected,directionalReduced;''')
once('''                        for(var e:a.entrySet())mediumNonGrid.computeIfAbsent(e.getKey(),k->Collections.newSetFromMap(new IdentityHashMap<>())).addAll(e.getValue());''','''                        for(var e:a.entrySet()){
                            mediumNonGrid.computeIfAbsent(e.getKey(),k->Collections.newSetFromMap(new IdentityHashMap<>())).addAll(e.getValue());
                            if(DIRECTIONAL_MEDIUM){
                                var map=directionalMedium.computeIfAbsent(e.getKey(),k->new IdentityHashMap<>());
                                for(var biome:e.getValue())map.merge(biome,rectangle,GridSourceBounds::union);
                                stageMediumBounds.merge(e.getKey(),rectangle,GridSourceBounds::union);
                            }
                        }''')
once('''    private void gridSources(Set<ChunkPos> result,Info f,long seed,long x,long z){''','''    // Stage samples the blended provider at the cell base but invokes features
    // at each actual x/z in the r-by-r cell. Only exclude a cell if its full
    // origin rectangle cannot intersect target under ANY eligible root's
    // certified inclusive horizontal bounds. Legacy dynamic bounds remain square.
    static boolean possible(GridSourceBounds bounds,long cellX,long cellZ,int resolution,long targetX,long targetZ){
        return cellX<=bounds.maxOriginX(targetX)&&cellX+resolution-1>=bounds.minOriginX(targetX)
            &&cellZ<=bounds.maxOriginZ(targetZ)&&cellZ+resolution-1>=bounds.minOriginZ(targetZ);
    }
    private boolean directionalSource(long seed,int sx,int sz,int tx,int tz){
        var key=new DirectionKey(seed,sx,sz,tx-sx,tz-sz);var known=directionalCache.get(key);if(known!=null)return known;
        long targetX=(long)tx*16,targetZ=(long)tz*16;
        boolean found=false;
        outer:for(var e:directionalMedium.entrySet()){
            var stage=e.getKey();int r=stage.resolution;var whole=stageMediumBounds.get(stage);
            for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r){
                int cellX=(sx<<4)+x,cellZ=(sz<<4)+z;
                if(!possible(whole,cellX,cellZ,r,targetX,targetZ))continue;
                for(var biome:sample(stage,cellX,cellZ,seed)){
                    var b=e.getValue().get(biome);
                    if(b!=null&&possible(b,cellX,cellZ,r,targetX,targetZ)){found=true;break outer;}
                }
            }
        }
        directionalCache.put(key,found);if(directionalCache.size()>4096)directionalCache.remove(directionalCache.firstEntry().getKey());
        return found;
    }
    private void gridSources(Set<ChunkPos> result,Info f,long seed,long x,long z){''')
once('''        var selected=compute(seed,cx,cz,info,PRECISE);''','''        var selected=compute(seed,cx,cz,info,PRECISE,DIRECTIONAL_MEDIUM);
        if(DIRECTIONAL_MEDIUM&&PRECISE&&directionalChecks<128){
            var before=compute(seed,cx,cz,info,true,false);
            if(!before.containsAll(selected)||!selected.contains(new ChunkPos(cx,cz)))throw new IllegalStateException("directional medium source subset contradiction");
            long n=++directionalChecks;directionalOriginal+=before.size();directionalSelected+=selected.size();if(selected.size()<before.size())directionalReduced++;
            if(n<=8||(n&31L)==0)System.out.printf("P121_DIRECTIONAL_MEDIUM_SHADOW n=%d old=%d selected=%d reducedTargets=%d%n",n,directionalOriginal,directionalSelected,directionalReduced);
        }''')
once('''compute(seed,cx,cz,originalInfo,false)''','''compute(seed,cx,cz,originalInfo,false,false)''')
once('''private Set<ChunkPos> compute(long seed,int cx,int cz,List<Info> chosen,boolean precise){''','''private Set<ChunkPos> compute(long seed,int cx,int cz,List<Info> chosen,boolean precise,boolean directional){''')
once('''if(!result.contains(a)&&mediumSource(seed,sx,sz))result.add(a);''','''if(!result.contains(a)&&(directional?directionalSource(seed,sx,sz,cx,cz):mediumSource(seed,sx,sz)))result.add(a);''')
p.write_text(s)
