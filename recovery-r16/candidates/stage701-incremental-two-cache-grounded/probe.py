"""Only Stage659 read-only metrics/fixture guard adaptation; leave client route exact."""
from pathlib import Path
import subprocess
source=Path('recovery-r16/candidates/stage659-native-survival-edge-motion/R16NetworkReadinessProbe.java')
assert subprocess.check_output(['git','hash-object',str(source)],text=True).strip()=='256f7fe421283261babb5551fbc60755a44a8a51'
s=source.read_text()
def once(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
once(' private final Map<String,Player> fixtures=new LinkedHashMap<>();private final Set<String> seeded=new HashSet<>();',
     '  private final Map<String,Player> fixtures=new LinkedHashMap<>();\n  private final Set<Level> cacheSeen=Collections.newSetFromMap(new IdentityHashMap<Level,Boolean>());')
once('  int before=pool.getParallelism();pool.setParallelism(computeBudget);',
     '   int before=pool.getParallelism();if(before!=computeBudget)throw new IllegalStateException("Stage701 requires native pool unchanged");')
once('''    if(java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".fixture-write-inventory"))&&seeded.add(p.getName())){
     boolean a=p.getName().endsWith("A");p.getInventory().setItem(0,org.powernukkitx.item.Item.get(a?"minecraft:apple":"minecraft:bread",0,a?3:5));
     System.out.printf("P121_LOCAL_INVENTORY_SEEDED name=%s%n",p.getName());
    }
''','')
once('if(p.spawned && java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".fixture-write-inventory"))) sampleGround(p);',
     'if(p.spawned && java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".stage701-ground"))) sampleGround(p);')
once('''   System.out.printf(Locale.ROOT,"P121_TICK_SAMPLE intervalMs=%.2f tps=%.2f compute=%d active=%d queued=%d%n",interval,getServer().getTicksPerSecondAverage(),getServer().getComputeThreadPool().getParallelism(),getServer().getComputeThreadPool().getActiveThreadCount(),getServer().getComputeThreadPool().getQueuedSubmissionCount());''',
     '''    var rt=Runtime.getRuntime();
    System.out.printf(Locale.ROOT,"P121_TICK_SAMPLE intervalMs=%.2f tps=%.2f compute=%d active=%d queued=%d atMs=%d heapUsed=%d heapMax=%d%n",interval,getServer().getTicksPerSecondAverage(),getServer().getComputeThreadPool().getParallelism(),getServer().getComputeThreadPool().getActiveThreadCount(),getServer().getComputeThreadPool().getQueuedSubmissionCount(),System.currentTimeMillis(),rt.totalMemory()-rt.freeMemory(),rt.maxMemory());''')
once('   if(p.getLevel()!=null && sampledLevels.add(p.getLevel()))sampleLevelCadence(p.getLevel());',
     '    if(p.getLevel()!=null && sampledLevels.add(p.getLevel())){sampleLevelCadence(p.getLevel());sampleCacheMode(p.getLevel());}')
once(' private void sampleLevelCadence(Level level){','''  private void sampleCacheMode(Level level){
   if(!cacheSeen.add(level))return;
   try{
    if(!level.getName().equals("world"))throw new IllegalStateException("unexpected fixture level");
    var generator=level.getGenerator();
    if(!generator.getClass().getName().equals("org.powernukkitx.terra.TerraGenerator"))throw new IllegalStateException("unexpected native generator");
    Object cache=value(generator,generator.getClass(),"generationBiomeProvider");
    Object original=value(generator,generator.getClass(),"biomeProvider");
    if(cache==null||original==null||!original.getClass().getName().equals("com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider"))
      throw new IllegalStateException("missing exact original provider");
    if(generator.getClass().getMethod("getBiomeProvider").invoke(generator)!=original)
      throw new IllegalStateException("external provider identity changed");
    boolean enabled=cache.getClass().getName().equals("org.powernukkitx.terra.OriginalColumnMemo");
    boolean shadow=enabled&&f(cache.getClass(),"fullShadow").getBoolean(cache);
    if(enabled!=Boolean.getBoolean("pnxterra.originalColumnMemo")||(enabled?cache==original:cache!=original)
        ||shadow||Boolean.getBoolean("pnxterra.originalColumnMemo.shadow"))
      throw new IllegalStateException("wrong original Column mode/full shadow");
    Object rle=value(generator,generator.getClass(),"detachedRleCache");
    if(rle==null||!rle.getClass().getName().equals("org.powernukkitx.terra.RleDetachedCache"))
      throw new IllegalStateException("missing exact RLE cache");
    boolean rleEnabled=f(rle.getClass(),"enabled").getBoolean(rle),rleShadow=f(rle.getClass(),"shadow").getBoolean(rle),rleRetired=f(rle.getClass(),"retired").getBoolean(rle);
    if(!rleEnabled||rleShadow||rleRetired||!Boolean.getBoolean("pnxterra.detachedRleCache")||Boolean.getBoolean("pnxterra.detachedRleCache.shadow"))
      throw new IllegalStateException("wrong RLE mode/shadow or retired");
    System.out.println("P121_STAGE701_CACHE_MODE enabled="+enabled+" shadow="+shadow+" originalExternal=true rleEnabled="+rleEnabled+" rleShadow="+rleShadow+" rleRetired="+rleRetired);
   }catch(ReflectiveOperationException|RuntimeException failure){
    System.out.println("P121_STAGE701_CACHE_MODE_ERROR "+failure.getClass().getName());
   }
  }
  private void sampleLevelCadence(Level level){''')
once('lastMs=%.3f levelTps=%.3f%n",','lastMs=%.3f levelTps=%.3f atMs=%d%n",')
once('level.tickRateTimeNanos/1e6,level.getMeasuredTps());','level.tickRateTimeNanos/1e6,level.getMeasuredTps(),System.currentTimeMillis());')
assert '.fixture-write-inventory' not in s and '.setParallelism(' not in s and '.setItem(' not in s
Path('build701/R16NetworkReadinessProbe.java').write_text(s)
print('P121_STAGE701_READ_ONLY_PROBE no inventory or pool mutation; exact native local route')
