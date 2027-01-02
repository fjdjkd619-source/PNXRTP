package stage764;
import java.lang.reflect.*;
import java.util.*;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import org.powernukkitx.block.*;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.math.BlockVector3;
import org.powernukkitx.terra.delegate.PNXServerWorld;
import org.powernukkitx.terra.TerraGenerator;

/** Actual native adapter/class contract. Only dummy managers and cached terrain;
 * no Server, Level, real generation context, filesystem, journal or player. */
public final class ContractWorld764 extends PNXServerWorld {
 private int minCalls,maxCalls;private boolean failMax;
 public ContractWorld764(){super(null,null);}
 @Override public int getMinHeight(){minCalls++;return -64;}
 @Override public int getMaxHeight(){maxCalls++;if(failMax)throw new IllegalStateException("height-contract");return 319;}
 private static void req(boolean x,String m){if(!x)throw new AssertionError(m);}
 private static Field f(Class<?> c,String n)throws Exception{Field v=c.getDeclaredField(n);v.setAccessible(true);return v;}
 private static Method m(Class<?> c,String n,Class<?>... p)throws Exception{Method v=c.getDeclaredMethod(n,p);v.setAccessible(true);return v;}
 private static final Method HASH,PRIM,ORIGINAL,DISPATCH,CLONE;
 private static final Field CACHES,LEVEL,BASE,CX,CZ;
 private static final Class<?> TX;
 static {
    try{
       HASH=m(BlockManager.class,"hashXYZ",int.class,int.class,int.class,int.class);
       PRIM=m(BlockManager.class,"stage764IsCachedCoordinates",int.class,int.class,int.class,int.class);
       CACHES=f(BlockManager.class,"caches");LEVEL=f(PNXServerWorld.class,"level");BASE=f(PNXServerWorld.class,"lastBaseTerrain");
       CX=f(PNXServerWorld.class,"lastBaseX");CZ=f(PNXServerWorld.class,"lastBaseZ");
       TX=Class.forName(PNXServerWorld.class.getName()+"$PlacementTransaction",false,PNXServerWorld.class.getClassLoader());
       ORIGINAL=m(PNXServerWorld.class,"stableLayer",TX,int.class,int.class,int.class,int.class);
       DISPATCH=m(PNXServerWorld.class,"stage764StableLayerDispatch",TX,int.class,int.class,int.class,int.class);
       CLONE=m(PNXServerWorld.class,"stage764StableLayerPrimitive",TX,int.class,int.class,int.class,int.class);
    }catch(Exception e){throw new ExceptionInInitializerError(e);}
 }
 @SuppressWarnings("unchecked") static Long2ObjectOpenHashMap<Block> cache(BlockManager x)throws Exception{return (Long2ObjectOpenHashMap<Block>)CACHES.get(x);}
 static long key(BlockManager bm,int x,int y,int z,int layer)throws Exception{return (Long)HASH.invoke(bm,x,y,z,layer);}
 static void put(BlockManager bm,int x,int y,int z,int layer,Block b)throws Exception{cache(bm).put(key(bm,x,y,z,layer),b);}
 static boolean primitive(BlockManager bm,int x,int y,int z,int layer)throws Exception{return (Boolean)PRIM.invoke(bm,x,y,z,layer);}
 static Object tx(BlockManager staged,Object parent)throws Exception{
    Constructor<?>[] cs=TX.getDeclaredConstructors();req(cs.length==1,"native private transaction constructor");
    Constructor<?> c=cs[0];req(Modifier.isPrivate(c.getModifiers())&&c.getParameterCount()==15,"native record ctor shape");
    c.setAccessible(true);return c.newInstance("f","s",0,0,0,null,staged,parent,null,List.of(),List.of(),null,Thread.currentThread(),null,null);
 }
 static final class Result {
    final Object state;final Class<?> exception;final int min,max;
    Result(Object state,Class<?> exception,int min,int max){this.state=state;this.exception=exception;this.min=min;this.max=max;}
 }
 Result call(Method method,Object tx,int x,int y,int z,int layer)throws Exception{
    minCalls=maxCalls=0;
    try{return new Result(method.invoke(this,tx,x,y,z,layer),null,minCalls,maxCalls);}
    catch(InvocationTargetException e){return new Result(null,e.getCause().getClass(),minCalls,maxCalls);}
 }
 static void same(Result a,Result b,String label){req(a.state==b.state&&a.exception==b.exception&&a.min==b.min&&a.max==b.max,label);}
 void compare(Object tx,int x,int y,int z,int layer,BlockState expected,Class<?> exception,int min,int max,String label)throws Exception{
    Result ref=call(ORIGINAL,tx,x,y,z,layer);req(ref.state==expected&&ref.exception==exception&&ref.min==min&&ref.max==max,label+" native oracle");
    same(ref,call(DISPATCH,tx,x,y,z,layer),label+" actual dispatch");
    same(ref,call(CLONE,tx,x,y,z,layer),label+" primitive clone");
 }
 static final class Foreign extends BlockManager{
    int calls;
    Foreign(){super(null);}
    @Override public boolean isCached(BlockVector3 v,int layer){calls++;return v.getX()==7&&v.getY()==-64&&v.getZ()==9&&layer==1;}
 }
 static void maps()throws Exception{
    BlockManager bm=new BlockManager(null);Block air=new BlockAir();
    Random r=new Random(764);
    int[] edges={Integer.MIN_VALUE,Integer.MAX_VALUE,-30_000_001,-30_000_000,-1,0,1,29_999_999,30_000_000,30_000_001,-64,319};
    int checked=0;
    for(int i=0;i<20000;i++){
       int x=i<edges.length?edges[i]:r.nextInt(),y=i<edges.length?edges[edges.length-i-1]:r.nextInt(),z=i<edges.length?edges[(i+3)%edges.length]:r.nextInt(),layer=i%5-2;
       long h=key(bm,x,y,z,layer);
       // Contains semantics: a present-null key remains present, independent of state-read behavior.
       cache(bm).remove(h);req(!bm.isCached(new BlockVector3(x,y,z),layer)&&!primitive(bm,x,y,z,layer),"current miss "+i);checked++;
       cache(bm).put(h,(i&1)==0?null:air);
       req(bm.isCached(new BlockVector3(x,y,z),layer)&&primitive(bm,x,y,z,layer),"current hit incl null "+i);checked++;
       cache(bm).remove(h);req(!primitive(bm,x,y,z,layer),"no stale cache "+i);checked++;
    }
    Foreign f=new Foreign();req(primitive(f,7,-64,9,1)&&!primitive(f,7,-64,9,0)&&f.calls==2,"new API subtype original virtual method fallback");
    System.out.println("P121_STAGE764_NATIVE_MAP_CONTRACT checks="+checked+" subtypeFallback=2");
 }
 public static void run(boolean enabled)throws Exception{
    ClassLoader plugin=PNXServerWorld.class.getClassLoader();
    Class<?> permit=Class.forName("org.powernukkitx.terra.delegate.Stage764CoordinatePermit",true,plugin);
    req(permit.getField("ENABLED").getBoolean(null)==enabled,"actual adapter guard mode");
    req(BlockManager.class.getClassLoader()==ContractWorld764.class.getClassLoader().getParent().getParent()
       ||BlockManager.class.getClassLoader()!=plugin,"native core not duplicate child type");
    ContractWorld764 w=new ContractWorld764();BlockManager level=(BlockManager)LEVEL.get(w);
    req(level.getClass()==BlockManager.class,"actual world constructor new exact manager");
    Block dirt=new BlockDirt(),stone=new BlockStone(),air=new BlockAir();
    BlockState ds=dirt.getBlockState(),ss=stone.getBlockState(),as=air.getBlockState();req(ds!=ss&&ss!=as&&ds!=as,"distinct native states");
    // All miss tests use the original existing BaseTerrain interface, never call a live generator.
    int x=-17,z=-33;
    CX.setInt(w,x>>4);CZ.setInt(w,z>>4);
    int[] baseCalls={0};
    BASE.set(w,(TerraGenerator.BaseTerrain)(lx,y,lz,layer)->{baseCalls[0]++;req(lx==(x&15)&&lz==(z&15),"original local coords");return layer==1?ss:as;});
    put(level,x,-64,z,0,dirt);
    // Name is deliberately assigned only in this isolated build contract to exercise the exact
    // bounded diagnostic hook. Stage765 must obtain real compute-worker markers independently.
    String previous=Thread.currentThread().getName();
    try{
       if(enabled)Thread.currentThread().setName("ComputeThreadPool-thread-0");
       w.compare(null,x,-64,z,0,ds,null,1,1,"inclusive lower cached primary");
       int before=baseCalls[0];w.compare(null,x,-64,z,1,ss,null,1,1,"other layer native base miss");
       req(baseCalls[0]-before==3,"each native path accessed same original base exactly once");
    }finally{Thread.currentThread().setName(previous);}
    BlockManager root=new BlockManager(null),nested=new BlockManager(null);
    Object rt=tx(root,null),nt=tx(nested,rt);
    put(root,x,319,z,0,stone);put(level,x,319,z,0,dirt);
    w.compare(nt,x,319,z,0,ss,null,1,1,"nested miss parent hit upper inclusive");
    put(nested,x,319,z,0,air);w.compare(nt,x,319,z,0,as,null,1,1,"nearest nested air authoritative");
    put(root,x,319,z,1,dirt);w.compare(nt,x,319,z,1,ds,null,1,1,"separate fluid layer parent");
    cache(nested).remove(key(nested,x,319,z,0));cache(root).remove(key(root,x,319,z,0));
    w.compare(nt,x,319,z,0,ds,null,1,1,"current removal reveals owner cache");
    cache(level).remove(key(level,x,319,z,0));
    w.compare(nt,x,319,z,0,as,null,1,1,"current removal reveals immutable base");
    w.failMax=true;w.compare(nt,x,-65,z,0,BlockAir.STATE,null,1,0,"original lower short circuit");w.failMax=false;
    w.compare(nt,x,320,z,1,BlockAir.STATE,null,1,1,"original upper rejection");
    w.failMax=true;w.compare(nt,x,0,z,0,null,IllegalStateException.class,1,1,"virtual height exception");w.failMax=false;
    w.compare(null,x+16,0,z,0,null,NullPointerException.class,1,1,"original missing detached base generator failure");
    // Signed packed-coordinate behavior not redefined; same native hash and exact cached value.
    put(level,Integer.MIN_VALUE,0,Integer.MAX_VALUE,1,stone);
    w.compare(null,Integer.MIN_VALUE,0,Integer.MAX_VALUE,1,ss,null,1,1,"signed extreme native hash");
    maps();
    System.out.println("P121_STAGE764_NATIVE_WORLD_CONTRACT enabled="+enabled+" nativeServer=false stableCases=12");
 }
}
