package org.powernukkitx.terra.cloudbench;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;
import java.nio.file.*;
import java.nio.ByteBuffer;
import java.io.*;
import java.util.zip.GZIPOutputStream;
import java.security.MessageDigest;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;

/** Observes the native executor only. No injected command, pause, map writes or fabricated target. */
public final class Stage700CloseProbe extends PluginBase {
 private Level level;private Object runtime;private boolean requested,finished;
 private long started,ownerTid,runtimeWaitStart;
 private long gateQueue,gateScan,gatePhysical,gateMapBusy,gateMapNoIndirect,gateMapCap,gateMapPass;private int waves=0,maxQueued=0,maxScheduled=0,maxPending=0;
 private final List<CompletableFuture<IChunk>> futures=new ArrayList<>();
 private final SortedSet<String> originalTargets=new TreeSet<>();
 private String phase;
 private final SortedSet<String> recoveryTargets=new TreeSet<>(),recoveryWitness=new TreeSet<>(),recoveryWatch=new TreeSet<>();
 private final Map<String,CompletableFuture<IChunk>> recoveryFutures=new LinkedHashMap<>();
 private final Set<String> recoveryReady=new HashSet<>(),observedRecoveryEdges=new HashSet<>(),recoveryRetains=new HashSet<>();
 private final Map<String,SortedSet<Integer>> protectedCells=new TreeMap<>();
 private Iterator<String> proofIterator;private boolean recoveryStarted,proofReady;private long recoveryStart;
 private static final String P="org.powernukkitx.terra.crosschunk.";
 private static void req(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 private static void out(String s){System.out.println("P121_STAGE700 "+s);}
 private static Field field(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
 private static Object get(Object o,String n)throws Exception{return field(o.getClass(),n).get(o);}
 private static Object call(Object o,String n,Class<?>[] p,Object...args)throws Exception{Method m=o.getClass().getMethod(n,p);m.setAccessible(true);return m.invoke(o,args);}
 private static String coord(Object p)throws Exception{
  req(p.getClass().getName().equals(P+"journal.ChunkPos"),"foreign position");
  return call(p,"x",new Class<?>[0])+","+call(p,"z",new Class<?>[0]);
 }
 private static int axis(Object p,String n)throws Exception{return (int)call(p,n,new Class<?>[0]);}
 private void fail(Throwable e){if(finished)return;finished=true;out("ERROR "+e);e.printStackTrace();getServer().shutdown();}
 @Override public void onEnable(){
  try{
   req(Boolean.getBoolean("pnxterra.stage700.cloudOnly"),"explicit cloud-only probe flag");
   phase=System.getProperty("pnxterra.stage710.phase");req(Set.of("capture","cold","control").contains(phase),"exact recovery fixture phase");
   req(Boolean.getBoolean("pnxterra.stage696.closeScheduled"),"fixed owner ON");
   diag710("PHASE "+phase);
   Path mark=Path.of(".stage700-cloud-only");req(Files.isRegularFile(mark,LinkOption.NOFOLLOW_LINKS)&&Files.readString(mark).equals("stage700-cloud-owner-v1\n"+Path.of("").toAbsolutePath().normalize()+"\n"),"exact cloud marker");
   var parsed=getServer().getSettings();
   var net=parsed.networkSettings();var nn=net.netherNetSettings();
   req("127.0.0.1".equals(parsed.baseSettings().ip())&&"builtin".equals(nn.signalingMode())
     &&nn.stunServers().isEmpty()&&nn.iceServers().isEmpty()&&nn.advertiseAddresses().equals(List.of("127.0.0.1"))
     &&!net.enableQuery()&&nn.signalingPort()==27052&&nn.udpPort()==27052&&!getServer().isLevelThreadMode(),
     "native parsed loopback/no STUN only ip="+parsed.baseSettings().ip()+" mode="+nn.signalingMode()+" stunCount="+nn.stunServers().size()+" iceCount="+nn.iceServers().size()+" advertise="+nn.advertiseAddresses()+" query="+net.enableQuery()+" levelThread="+getServer().isLevelThreadMode());
   out("NETWORK_CONFIG ip="+parsed.baseSettings().ip()+" mode="+nn.signalingMode()+" stun="+nn.stunServers().size()+" ice="+nn.iceServers().size()+" advertise="+String.join(",",nn.advertiseAddresses())+" query="+net.enableQuery()+" signaling="+nn.signalingPort()+" udp="+nn.udpPort()+" levelThread="+getServer().isLevelThreadMode());
   getServer().getScheduler().scheduleRepeatingTask(this,this::tick,1);
   out("ARMED arm="+System.getProperty("pnxterra.stage696.closeScheduled"));
  }catch(Exception e){fail(e);}
 }
 private void wave(){
  req(waves<3,"bounded regions");int baseX=4+waves*8,baseZ=-8-waves*8;
  for(int x=baseX;x<baseX+6;x++)for(int z=baseZ;z<baseZ+6;z++){originalTargets.add(x+","+z);futures.add(level.requestChunkGenerationToState(x,z,ChunkGenerationState.COMPLETE));}
  waves++;out("REQUEST wave="+waves+" distinct="+futures.size()+" first="+baseX+","+baseZ);
 }
 private record Queued(Object pos,IChunk chunk){}
 private Queued callback(Runnable cmd)throws Exception{
  if(!cmd.getClass().getName().startsWith(P+"finalize.PnxCrossChunkFinalizer$$Lambda"))return null;
  Object target=null;IChunk chunk=null;boolean owner=false;
  for(Field f:cmd.getClass().getDeclaredFields()){
   f.setAccessible(true);Object v=f.get(cmd);
   if(v==runtime)owner=true;
   if(v!=null&&v.getClass().getName().equals(P+"journal.ChunkPos")){if(target!=null)return null;target=v;}
   if(v instanceof IChunk c){if(chunk!=null)return null;chunk=c;}
  }
  return target!=null&&chunk!=null&&owner?new Queued(target,chunk):null;
 }
 private void gateSummary(){System.out.println("P121_STAGE715 CAPTURE_GATES queueEligible="+gateQueue+" scanExact="+gateScan+" nativePhysicalExact="+gatePhysical+" mappingLockBusy="+gateMapBusy+" mappingNoIndirect="+gateMapNoIndirect+" mappingCap="+gateMapCap+" mappingPass="+gateMapPass);}
 private static void diag710(String line){System.out.println("P121_STAGE710 "+line);}
 private static String join(Collection<String> ids){return ids.isEmpty()?"-":String.join(";",ids);}
 private static int x(String id){return Integer.parseInt(id.split(",")[0]);}
 private static int z(String id){return Integer.parseInt(id.split(",")[1]);}
 private static final String POS="-?\\d+,-?\\d+";
 private static void parseIds(String line,Set<String> dst){for(String v:line.split(";")){req(v.matches(POS)&&dst.add(v),"exact unique coordinate");}}
 private record EdgeSnapshot(SortedSet<String> accepted,SortedMap<String,SortedSet<String>> edges){}
 /** Read-only exact sparse barrier -> missing already accepted anchor relation, native lock. */
 private EdgeSnapshot missingEdges()throws Exception{
  Object scheduler=get(runtime,"scheduler");
  var lock=(java.util.concurrent.locks.ReentrantLock)get(scheduler,"lock");
  if(!lock.tryLock())return null;
  try{
   req(!(boolean)get(scheduler,"closed"),"running open scheduler snapshot");
   Set<?> accepted=(Set<?>)get(scheduler,"requestedAnchors");Map<?,?> submitting=(Map<?,?>)get(scheduler,"submittingAnchors");
   Map<?,?> bars=(Map<?,?>)get(scheduler,"targets"),reverse=(Map<?,?>)get(scheduler,"barriersByAnchor");
   req(accepted.size()<=4096&&bars.size()<=4096,"bounded native barrier snapshot");
   SortedMap<String,SortedSet<String>> edges=new TreeMap<>();SortedSet<String> acceptedIDs=new TreeSet<>();
   for(Object a:accepted){
    if(submitting.containsKey(a))continue;
    String aid=coord(a);acceptedIDs.add(aid);Object reverseBars=reverse.get(a);if(!(reverseBars instanceof Set<?> set))continue;
    for(Object bar:set){
     Object target=get(bar,"target");if(bars.get(target)!=bar)continue;
     if(((CompletableFuture<?>)get(bar,"ready")).isDone())continue;
     Object envelope=get(bar,"envelope");Method index=envelope.getClass().getDeclaredMethod("indexOf",a.getClass());index.setAccessible(true);
     int idx=(int)index.invoke(envelope,a);req(idx>=0&&idx<(int)get(envelope,"size"),"native sparse envelope index");
     if(((BitSet)get(bar,"completedAnchors")).get(idx))continue;
     edges.computeIfAbsent(coord(target),ignored->new TreeSet<>()).add(aid);
    }
   }
   return new EdgeSnapshot(acceptedIDs,edges);
  }finally{lock.unlock();}
 }
 private boolean capturePlan(List<Queued> callbacks)throws Exception{
  EdgeSnapshot s=missingEdges();if(s==null){gateMapBusy++;return false;}
  SortedSet<String> selected=new TreeSet<>(originalTargets),watch=new TreeSet<>();
  for(Queued q:callbacks)watch.add(coord(q.pos));selected.addAll(watch);selected.addAll(s.edges.keySet());
  SortedSet<String> indirect=new TreeSet<>();
  for(var v:s.edges.values())indirect.addAll(v);
  indirect.removeAll(selected);req(s.accepted.containsAll(indirect),"exact accepted relation");
  if(indirect.isEmpty()||selected.size()>256){if(indirect.isEmpty())gateMapNoIndirect++;if(selected.size()>256)gateMapCap++;return false;}
  gateMapPass++;
  diag710("CAPTURE_PLAN original="+join(originalTargets)+" targets="+join(selected)+" watch="+join(watch)+" accepted="+join(s.accepted)+" indirect="+join(indirect));
  for(var e:s.edges.entrySet())diag710("CAPTURE_EDGE target="+e.getKey()+" missing="+join(e.getValue()));
  return true;
 }
 private static boolean nativeReady(Chunk c){return c!=null&&!c.isDiscarded()&&c.isStorageResolved()&&c.isInitiated()&&c.isGenerationComplete()&&c.isLightingReady()&&!c.isGenerationPublicationPending()&&c.isAvailable();}
 private static byte[] header(int id,int size){return ByteBuffer.allocate(8).putInt(id).putInt(size).array();}
 private static String shaRaw(byte[] raw)throws Exception{
  MessageDigest m=MessageDigest.getInstance("SHA-256");m.update(header(0,raw==null?-1:raw.length));if(raw!=null)m.update(raw);return HexFormat.of().formatHex(m.digest());
 }
 private String raw(String id)throws Exception{
  req(level.getProvider() instanceof LevelDBProvider,"actual LevelDB provider");
  LevelDBProvider provider=(LevelDBProvider)level.getProvider();
  var db=provider.getStorage().getDb();var dim=level.getDimensionData();req(dim.getMinHeight()==-64&&dim.getMaxHeight()==319,"exact Overworld height");
  int x=x(id),z=z(id);ReadOptions opts=new ReadOptions().verifyChecksums(true);
  MessageDigest m=MessageDigest.getInstance("SHA-256");int count=0;
  for(int y=Math.floorDiv(dim.getMinHeight(),16);y<=Math.floorDiv(dim.getMaxHeight(),16);y++){
   byte[] data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,y,dim),opts);
   m.update(header(y,data==null?-1:data.length));if(data!=null){m.update(data);count++;}
  }
  req(count>0,"no durable raw section bytes "+id);
  byte[] biome=db.get(LevelDBKeyUtil.DATA_3D.getKey(x,z,dim),opts);req(biome!=null&&biome.length>0,"durable biome bytes absent "+id);
  byte[] tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(x,z,dim),opts),extra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z,dim),opts);
  return "sections="+count+" raw="+HexFormat.of().formatHex(m.digest())+" biome="+shaRaw(biome)+" blockEntities="+shaRaw(tiles)+" extra="+shaRaw(extra);
 }
 private void loadProtected()throws Exception{
  Path path=Path.of(".stage710-protected");req(Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS),"protected coordinate plan");
  List<String> rows=Files.readAllLines(path);req(!rows.isEmpty()&&rows.get(0).equals("stage710-committed-cell-union-v1"),"protected format");
  int total=0;
  for(String row:rows.subList(1,rows.size())){
   String[] parts=row.split("=",2);req(parts.length==2&&recoveryWatch.contains(parts[0]),"known watched target");
   SortedSet<Integer> cells=new TreeSet<>();req(protectedCells.put(parts[0],cells)==null,"unique protected target");
   if(!parts[1].equals("-"))for(String token:parts[1].split(";")){int idx=Integer.parseInt(token);req(idx>=0&&idx<384*256*2&&cells.add(idx),"exact protected cell");total++;}
  }
  req(protectedCells.keySet().equals(recoveryWatch)&&total>0&&total<=200000,"bounded committed-cell union");
 }
 private String protectedRaw(String id)throws Exception{
  req(protectedCells.containsKey(id),"protected watched target");
  req(level.getProvider() instanceof LevelDBProvider,"actual LevelDB provider");
  var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();var dim=level.getDimensionData();
  req(dim.getMinHeight()==-64&&dim.getMaxHeight()==319,"exact Overworld height");
  ClassLoader loader=level.getGenerator().getClass().getClassLoader();
  Class<?> read=Class.forName(P+"finalize.PnxDurableProjectionReadback",false,loader),codec=Class.forName(P+"journal.pnx.PnxBlockStateCodec",false,loader);
  Method decode=read.getDeclaredMethod("decode",byte[].class,int.class),encode=codec.getMethod("encode",BlockState.class);decode.setAccessible(true);
  MessageDigest hash=MessageDigest.getInstance("SHA-256");int syOld=Integer.MIN_VALUE;ChunkSection section=null;
  var opts=new ReadOptions().verifyChecksums(true);
  for(int idx:protectedCells.get(id)){
   int block=idx>>>1,y=-64+block/256,lx=(block%256)>>>4,lz=block&15,layer=idx&1,sy=Math.floorDiv(y,16);
   if(sy!=syOld){
    byte[] b=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x(id),z(id),sy,dim),opts);
    section=b==null?null:(ChunkSection)decode.invoke(null,b,sy);syOld=sy;
   }
   BlockState state=section==null?BlockAir.STATE:section.getBlockState(lx,y&15,lz,layer);
   byte[] canonical=(byte[])encode.invoke(null,state);
   hash.update(header(idx,canonical.length));hash.update(canonical);
  }
  return "cells="+protectedCells.get(id).size()+" hash="+HexFormat.of().formatHex(hash.digest());
 }
 private static void writeBlob(DataOutputStream out,byte[] data)throws IOException{
  out.writeInt(data==null?-1:data.length);if(data!=null)out.write(data);
 }
 /** Exact persisted section bytes plus native decoded state sidecar; live light/biome separately labeled. */
 private void dump715(String id,Chunk live,String expectedRaw)throws Exception{
  req(nativeReady(live)&&level.getPhysicalChunkIfLoaded(x(id),z(id))==live,"ready dump exact native identity");
  var provider=(LevelDBProvider)level.getProvider();var db=provider.getStorage().getDb();var dim=level.getDimensionData();
  req(dim.getMinHeight()==-64&&dim.getMaxHeight()==319,"exact Overworld height");
  ClassLoader loader=level.getGenerator().getClass().getClassLoader();
  Class<?> read=Class.forName(P+"finalize.PnxDurableProjectionReadback",false,loader),codec=Class.forName(P+"journal.pnx.PnxBlockStateCodec",false,loader);
  Method decode=read.getDeclaredMethod("decode",byte[].class,int.class),encode=codec.getMethod("encode",BlockState.class);decode.setAccessible(true);
  Path folder=Path.of(".stage715-raw",phase);Files.createDirectories(folder);Path file=folder.resolve(id.replace(',','_')+".bin.gz");
  req(!Files.exists(file,LinkOption.NOFOLLOW_LINKS),"unique raw dump");
  var opts=new ReadOptions().verifyChecksums(true);
  MessageDigest rawHash=MessageDigest.getInstance("SHA-256");int count=0;
  try(var stream=new DataOutputStream(new BufferedOutputStream(new GZIPOutputStream(Files.newOutputStream(file,StandardOpenOption.CREATE_NEW),65536)))){
   stream.writeInt(0x53373135);stream.writeInt(1);stream.writeInt(x(id));stream.writeInt(z(id));stream.writeInt(-4);stream.writeInt(19);
   for(int sy=-4;sy<=19;sy++){
    byte[] b=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x(id),z(id),sy,dim),opts);
    rawHash.update(header(sy,b==null?-1:b.length));if(b!=null){rawHash.update(b);count++;}
    stream.writeInt(sy);writeBlob(stream,b);
    ChunkSection section=b==null?null:(ChunkSection)decode.invoke(null,b,sy);
    List<byte[]> palette=new ArrayList<>();IdentityHashMap<BlockState,Integer> indexes=new IdentityHashMap<>();int[] cells=new int[8192];
    for(int idx=0;idx<4096;idx++){
     int lx=(idx>>>8)&15,lz=(idx>>>4)&15,ly=idx&15;
     for(int layer=0;layer<2;layer++){
      BlockState state=section==null?BlockAir.STATE:section.getBlockState(lx,ly,lz,layer);
      Integer slot=indexes.get(state);if(slot==null){slot=palette.size();indexes.put(state,slot);palette.add((byte[])encode.invoke(null,state));}
      cells[idx*2+layer]=slot;
     }
    }
    req(!palette.isEmpty()&&palette.size()<=8192,"bounded native canonical palette");
    stream.writeInt(palette.size());for(byte[] v:palette){req(v.length>0&&v.length<=65536,"canonical state length");writeBlob(stream,v);}
    stream.writeInt(cells.length);for(int slot:cells)stream.writeShort(slot);
    // Live chunk values are not stored v9 section bytes. Keyed separately to avoid conflating.
    stream.writeInt(4096);
    for(int idx=0;idx<4096;idx++){
     int lx=(idx>>>8)&15,lz=(idx>>>4)&15,ly=idx&15,y=sy*16+ly;
     int biome=live.getBiomeId(lx,y,lz),bl=live.getBlockLight(lx,y,lz),sl=live.getBlockSkyLight(lx,y,lz);
     req(bl>=0&&bl<=15&&sl>=0&&sl<=15,"native light range");
     stream.writeInt(biome);stream.writeByte(bl);stream.writeByte(sl);
    }
   }
   byte[] biome=db.get(LevelDBKeyUtil.DATA_3D.getKey(x(id),z(id),dim),opts),tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(x(id),z(id),dim),opts),extra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x(id),z(id),dim),opts);
   writeBlob(stream,biome);writeBlob(stream,tiles);writeBlob(stream,extra);
   String actual="sections="+count+" raw="+HexFormat.of().formatHex(rawHash.digest())+" biome="+shaRaw(biome)+" blockEntities="+shaRaw(tiles)+" extra="+shaRaw(extra);
   req(actual.equals(expectedRaw),"raw changed during diagnostic capture "+id);
  }
  long length=Files.size(file);req(length>0&&length<=64L*1024*1024,"bounded diagnostic dump");
  MessageDigest digest=MessageDigest.getInstance("SHA-256");
  try(var in=Files.newInputStream(file)){byte[] block=new byte[65536];int n;while((n=in.read(block))>=0)if(n>0)digest.update(block,0,n);}
  System.out.println("P121_STAGE715 DUMP phase="+phase+" id="+id+" bytes="+length+" sha256="+HexFormat.of().formatHex(digest.digest())+" sections=24 canonicalCells=196608 liveBiomeLight=98304");
 }
 private void recoverTick()throws Exception{
  req(getServer().isPrimaryThread()&&getServer().isRunning()&&getServer().getOnlinePlayers().isEmpty(),"headless running primary");
  if(!recoveryStarted){
   if(!Files.isRegularFile(Path.of(".stage700-start"),LinkOption.NOFOLLOW_LINKS))return;
   req(Files.readString(Path.of(".stage700-start")).equals("stage700-start\n"),"exact start marker");
   level=getServer().getDefaultLevel();if(level==null)return;
   req(level.getName().equals("world")&&level.getSeed()==20261228L&&level.getPlayers().isEmpty()&&level.getGenerator().requiresDurableChunkPublication()&&!level.isClosing()&&!getServer().isLevelThreadMode()&&!level.hasTickingAreas(),"exact headless native target world");
   Path plan=Path.of(".stage710-plan");req(Files.isRegularFile(plan,LinkOption.NOFOLLOW_LINKS),"driver plan");
   List<String> planLines=Files.readAllLines(plan);
   req(planLines.size()==4&&planLines.get(0).equals("stage710-native-reissue-v1"),"exact plan format");
   parseIds(planLines.get(1),recoveryTargets);parseIds(planLines.get(2),recoveryWitness);parseIds(planLines.get(3),recoveryWatch);
   req(!recoveryTargets.isEmpty()&&recoveryTargets.size()<=256&&!recoveryWitness.isEmpty()&&recoveryWitness.size()<=4096&&Collections.disjoint(recoveryTargets,recoveryWitness)&&recoveryTargets.containsAll(recoveryWatch),"exact target/witness separation");
   loadProtected();
   ownerTid=Thread.currentThread().threadId();recoveryStart=System.nanoTime();recoveryStarted=true;
   // Compare existing durable callback raw before issuing any new explicit request.
   if(phase.equals("cold"))for(String id:recoveryWatch){diag710("PRESAVED phase=cold id="+id+" "+raw(id));diag710("PROTECTED phase=cold when=before id="+id+" "+protectedRaw(id));}
   // Bounded same target set in both cold and uninterrupted fresh control.
   for(String id:recoveryTargets){
    level.retainGenerationTask(Level.chunkHash(x(id),z(id)));recoveryRetains.add(id);
    recoveryFutures.put(id,level.requestChunkGenerationToState(x(id),z(id),ChunkGenerationState.COMPLETE));
    diag710("REISSUE phase="+phase+" id="+id+" nativeComplete=true");
   }
   return;
  }
  req(ownerTid==Thread.currentThread().threadId()&&!level.isClosing()&&level.getPlayers().isEmpty(),"same native owner");
  req(System.nanoTime()-recoveryStart<TimeUnit.SECONDS.toNanos(540),"native recovery/control timeout");
  if(runtime==null)runtime=get(level.getGenerator(),"journalRuntime");
  if(runtime!=null&&!proofReady){
   EdgeSnapshot snapshot=missingEdges();
   if(snapshot!=null)for(var e:snapshot.edges.entrySet())if(recoveryTargets.contains(e.getKey()))
    for(String a:e.getValue())if(recoveryWitness.contains(a)&&observedRecoveryEdges.add(e.getKey()+":"+a))
      diag710("REDERIVED phase="+phase+" target="+e.getKey()+" anchor="+a);
  }
  if(!proofReady){
   for(var e:recoveryFutures.entrySet()){
    String id=e.getKey();if(recoveryReady.contains(id)||!e.getValue().isDone())continue;
    IChunk exact=e.getValue().join();
    req(exact instanceof Chunk&&level.getPhysicalChunkIfLoaded(x(id),z(id))==exact,"future exact identity "+id);
    if(!nativeReady((Chunk)exact))continue;
    recoveryReady.add(id);diag710("READY phase="+phase+" id="+id+" exact=true lighting=true available=true pending=false");
   }
   if(recoveryReady.size()<recoveryTargets.size())return;
   req(runtime!=null&&("world|"+level.getSeed()+"|dimension=0").equals(call(runtime,"worldKey",new Class<?>[0])),"native journal opened");
   proofIterator=recoveryTargets.iterator();proofReady=true;
  }
  if(proofIterator.hasNext()){
   String id=proofIterator.next();Chunk c=(Chunk)level.getPhysicalChunkIfLoaded(x(id),z(id));req(nativeReady(c),"native ready target no longer available "+id);
   Object journal=call(runtime,"journal",new Class<?>[0]);Class<?> pos=Class.forName(P+"journal.ChunkPos",false,journal.getClass().getClassLoader());
   Object position=pos.getConstructor(int.class,int.class).newInstance(x(id),z(id));
   String digest=(String)call(journal,"placementDigestFor",new Class<?>[]{pos},position);
   Object ack=((Optional<?>)call(journal,"appliedDigestFor",new Class<?>[]{String.class,pos},"world|"+level.getSeed()+"|dimension=0",position)).orElseThrow();
   req(digest.matches("[a-f0-9]{64}")&&digest.equals(ack)&&Boolean.TRUE.equals(call(journal,"isChunkApplied",new Class<?>[]{String.class,pos,String.class},"world|"+level.getSeed()+"|dimension=0",position,digest)),"native exact ACK "+id);
   String fullRaw=raw(id);
   diag710("PROOF phase="+phase+" id="+id+" digest="+digest+" ack="+ack+" "+fullRaw);
   dump715(id,c,fullRaw);
   if(recoveryWatch.contains(id))diag710("PROTECTED phase="+phase+" when=after id="+id+" "+protectedRaw(id));return;
  }
  diag710("DONE phase="+phase+" targets="+recoveryReady.size()+" observedEdges="+observedRecoveryEdges.size());
  finished=true;getServer().shutdown();
 }
 @Override public void onDisable(){if(level!=null)for(String id:recoveryRetains)level.releaseGenerationTask(Level.chunkHash(x(id),z(id)));recoveryRetains.clear();}
 @SuppressWarnings("unchecked")
 private void tick(){
  if(finished)return;
  try{
   if(!phase.equals("capture")){recoverTick();return;}
   req(getServer().isPrimaryThread(),"main owner only");req(getServer().getOnlinePlayers().isEmpty(),"no real players");
   if(!requested){
    if(!Files.isRegularFile(Path.of(".stage700-start"),LinkOption.NOFOLLOW_LINKS))return;
    req(Files.readString(Path.of(".stage700-start")).equals("stage700-start\n"),"start marker");
    level=getServer().getDefaultLevel();if(level==null)return;
    req(level.getName().equals("world")&&level.getSeed()==20261228L&&level.getPlayers().isEmpty()&&level.getGenerator().requiresDurableChunkPublication(),"exact native headless world");
    req(!level.isClosing()&&!getServer().isLevelThreadMode()&&!level.hasTickingAreas()&&getServer().getComputeThreadPool().getParallelism()==2,"native 2 workers, no independent Level thread");
    Object generator=level.getGenerator();req(generator.getClass().getName().equals("org.powernukkitx.terra.TerraGenerator"),"exact Terra generator");
    runtime=get(generator,"journalRuntime");
    if(runtime==null){
     if(runtimeWaitStart==0){runtimeWaitStart=System.nanoTime();out("WAIT_RUNTIME native lazy spawn terrain, read-only");}
     req(System.nanoTime()-runtimeWaitStart<TimeUnit.SECONDS.toNanos(60),"native journal did not naturally open within 60s");
     return;
    }
    req(runtime.getClass().getName().equals(P+"runtime.PnxGenerationJournalRuntime"),"exact runtime class");
    req(("world|"+level.getSeed()+"|dimension=0").equals(call(runtime,"worldKey",new Class<?>[0])),"exact runtime world identity");
    long waitMs=runtimeWaitStart==0?0:(System.nanoTime()-runtimeWaitStart)/1_000_000L;req(waitMs<60000,"native runtime opened too late");
    out("RUNTIME_OPEN waitMs="+waitMs);
    boolean wanted=Boolean.parseBoolean(System.getProperty("pnxterra.stage696.closeScheduled","false"));
    req(field(runtime.getClass(),"CLOSE_SCHEDULED_696").getBoolean(null)==wanted,"actual Stage696 flag");
    ownerTid=Thread.currentThread().threadId();started=System.nanoTime();requested=true;wave();return;
   }
   req(Thread.currentThread().threadId()==ownerTid&&!level.isClosing()&&!getServer().isLevelThreadMode()&&!level.hasTickingAreas()&&level.getPlayers().isEmpty()&&((boolean)call(get(level,"chunkSendQueue"),"isEmpty",new Class<?>[0])),"unchanged running main owner and idle sub-tick");
   for(var f:futures)if(f.isCompletedExceptionally())throw new IllegalStateException("native pre-close request failure");
   Class<?> executorType=Class.forName(P+"runtime.PnxLevelExecutor",false,runtime.getClass().getClassLoader());
   Map<?,?> executors=(Map<?,?>)field(executorType,"EXECUTORS").get(null);Object executor;
   synchronized(executors){executor=executors.get(level);}
   if(executor!=null){
    Map<Object,Object> pending=new LinkedHashMap<>();Set<Object> scheduled;Set<Object> persisting;List<Runnable> fifo;
    synchronized(runtime){
     // No owner tick can execute a command while this main scheduler callback runs.
     // Reconstruct native map iteration order exactly, not sorted order.
     for(var e:((Map<Object,Object>)get(runtime,"pendingFinalizations")).entrySet())pending.put(e.getKey(),e.getValue());
     scheduled=new HashSet<>((Set<Object>)get(runtime,"scheduledTargetPersistence"));
     persisting=new HashSet<>((Set<Object>)get(runtime,"persistingTargets"));
     req(((Set<?>)get(runtime,"preparedGroupClaims")).isEmpty()&&((Set<?>)get(runtime,"fixtureGroupTargets")).isEmpty()&&((Set<?>)get(runtime,"preparedGroupTargets")).isEmpty()&&((Set<?>)get(runtime,"preparedBoundaryTargets")).isEmpty(),"no group/fixture publication path");
     req(((Map<?,?>)get(runtime,"activeTargetFinalizations")).keySet().containsAll(scheduled),"scheduled callback has native active owner");
     synchronized(executor){
      req(!((boolean)get(executor,"draining"))&&field(executor.getClass(),"BATCH").getInt(null)==4,"exact native BATCH4 and no concurrent Level owner drain");
      fifo=new ArrayList<>((Collection<Runnable>)get(executor,"pending"));
     }
    }
    maxQueued=Math.max(maxQueued,fifo.size());maxScheduled=Math.max(maxScheduled,scheduled.size());maxPending=Math.max(maxPending,pending.size());
    if(persisting.isEmpty()&&scheduled.size()>=5&&pending.keySet().containsAll(scheduled)&&fifo.size()>=5){
     gateQueue++;
     List<Queued> callbacks=new ArrayList<>();Set<Object> unique=new HashSet<>();
     boolean prefix=true;
     for(int i=0;i<fifo.size();i++){Queued q=callback(fifo.get(i));if(q==null||!scheduled.contains(q.pos)||!unique.add(q.pos)){if(i<4)prefix=false;continue;}callbacks.add(q);}
     // All queued scheduled targets are genuine. Regardless of whether the
     // native BATCH drains 0..4, the original close scan's first remaining
     // pending entry must be a scheduled callback, not an unscheduled target.
     boolean scanMustSteal=prefix&&callbacks.size()>=5&&unique.equals(scheduled);
     if(scanMustSteal)for(int drained=0;drained<=4;drained++){
       Set<Object> consumed=new HashSet<>();for(int i=0;i<drained;i++)consumed.add(callbacks.get(i).pos);
       Object first=pending.keySet().stream().filter(p->!consumed.contains(p)).findFirst().orElse(null);
       if(first==null||!scheduled.contains(first)){scanMustSteal=false;break;}
     }
     if(scanMustSteal){
      gateScan++;
      List<String> rows=new ArrayList<>();boolean exact=true;
      for(Queued q:callbacks){
       Object prepared=pending.get(q.pos);Object handle=call(prepared,"chunk",new Class<?>[0]);
       Object chunk=call(handle,"chunk",new Class<?>[0]);String digest=(String)call(prepared,"digest",new Class<?>[0]);
       if(!digest.matches("[a-f0-9]{64}")||((boolean)call(prepared,"alreadyApplied",new Class<?>[0]))||chunk!=q.chunk
        ||level.getPhysicalChunkIfLoaded(axis(q.pos,"x"),axis(q.pos,"z"))!=chunk||!(chunk instanceof Chunk c)
        ||c.getGenerationState()!=ChunkGenerationState.COMPLETE||!c.isGenerationPublicationPending()||c.isAvailable()){exact=false;break;}
       rows.add(coord(q.pos)+":"+digest);
      }
      if(exact)gatePhysical++;
      if(exact&&capturePlan(callbacks)){
       gateSummary();
       finished=true;
       out("TRIGGER arm="+System.getProperty("pnxterra.stage696.closeScheduled")+" fifo="+String.join(";",rows)+" pending="+pending.size()+" queue="+fifo.size()+" scheduled="+scheduled.size()+" prefix4=true scanMustSteal=true ownerPrimary=true storageComplete=true publicationPending=true");
       // Ordinary global shutdown only. This does not repair or waive explicit Level unload.
       req(getServer().isRunning(),"capture native running");
       getServer().shutdown();
       diag710("CAPTURE_SHUTDOWN_RETURN serverRunning="+getServer().isRunning()+" levelClosing="+level.isClosing());
       return;
      }
     }
    }
   }
   if(futures.stream().allMatch(CompletableFuture::isDone)&&waves<3)wave();
   if(System.nanoTime()-started>TimeUnit.SECONDS.toNanos(300)||waves==3&&futures.stream().allMatch(CompletableFuture::isDone)){
    gateSummary();finished=true;out("NO_CONDITION maxQueued="+maxQueued+" maxScheduled="+maxScheduled+" maxPending="+maxPending+" requests="+futures.size());getServer().shutdown();
   }
  }catch(Throwable e){finished=false;fail(e);}
 }
}
