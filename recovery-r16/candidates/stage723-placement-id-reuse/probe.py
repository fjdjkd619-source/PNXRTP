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
     '   int before=pool.getParallelism();if(before!=computeBudget)throw new IllegalStateException("Stage698 requires native pool unchanged");')
once('''    if(java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".fixture-write-inventory"))&&seeded.add(p.getName())){
     boolean a=p.getName().endsWith("A");p.getInventory().setItem(0,org.powernukkitx.item.Item.get(a?"minecraft:apple":"minecraft:bread",0,a?3:5));
     System.out.printf("P121_LOCAL_INVENTORY_SEEDED name=%s%n",p.getName());
    }
''','')
once('if(p.spawned && java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".fixture-write-inventory"))) sampleGround(p);',
     'if(p.spawned && java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".stage698-ground"))) sampleGround(p);')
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
    Object cache=value(generator,generator.getClass(),"detachedRleCache");
    if(cache==null||!cache.getClass().getName().equals("org.powernukkitx.terra.RleDetachedCache"))throw new IllegalStateException("missing exact cache");
    boolean enabled=f(cache.getClass(),"enabled").getBoolean(cache),shadow=f(cache.getClass(),"shadow").getBoolean(cache);
    if(enabled!=Boolean.getBoolean("pnxterra.detachedRleCache")||shadow||Boolean.getBoolean("pnxterra.detachedRleCache.shadow"))
      throw new IllegalStateException("wrong RLE mode/shadow");
    ClassLoader cl=generator.getClass().getClassLoader();
    Class<?> reader=Class.forName("org.powernukkitx.terra.crosschunk.finalize.PnxDurableProjectionReadback",false,cl);
    if(reader.getClassLoader()!=cl)throw new IllegalStateException("wrong adapter reader classloader");
    boolean header=f(reader,"HEADER689").getBoolean(null);
    if(header!=Boolean.getBoolean("pnxterra.readback.stage689.headerReuse")||header!=enabled)
       throw new IllegalStateException("wrong header mode");
    System.out.printf("P121_STAGE698_CACHE_MODE enabled=%s shadow=%s header=%s%n",enabled,shadow,header);
    Class<?> runtime=Class.forName("org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime",false,cl);
    if(runtime.getClassLoader()!=cl)throw new IllegalStateException("wrong runtime classloader");
    boolean close=f(runtime,"CLOSE_SCHEDULED_696").getBoolean(null);
    if(!close||!getServer().isPrimaryThread()||getServer().isLevelThreadMode())
       throw new IllegalStateException("Stage704 requires genuine main level owner and exact close flag");
    System.out.printf("P121_STAGE704_OWNER tid=%d primary=%s levelThread=%s closeFlag=%s%n",Thread.currentThread().threadId(),getServer().isPrimaryThread(),getServer().isLevelThreadMode(),close);
   }catch(ReflectiveOperationException|RuntimeException failure){
    System.out.println("P121_STAGE698_CACHE_MODE_ERROR "+failure.getClass().getName());
   }
  }
  private void sampleLevelCadence(Level level){''')
once('lastMs=%.3f levelTps=%.3f%n",','lastMs=%.3f levelTps=%.3f atMs=%d%n",')
once('level.tickRateTimeNanos/1e6,level.getMeasuredTps());','level.tickRateTimeNanos/1e6,level.getMeasuredTps(),System.currentTimeMillis());')
assert '.fixture-write-inventory' not in s and '.setParallelism(' not in s and '.setItem(' not in s
Path('build698/R16NetworkReadinessProbe.java').write_text(s)
print('P121_STAGE698_READ_ONLY_PROBE no inventory or pool mutation; exact native local route')
