package org.powernukkitx.level.generator;
import java.util.*;
import java.util.concurrent.*;
public final class ScopedOwnershipContracts {
 static void must(boolean ok,String m){if(!ok)throw new AssertionError(m);}
 static Object nativeDemand(long key)throws Exception{
  var c=Class.forName("org.powernukkitx.level.generator.ChunkGenerationManager$GenerationDemand");
  var init=c.getDeclaredConstructor(int.class,int.class,long.class,ChunkGenerationState.class);
  if(!init.trySetAccessible())throw new AssertionError("native constructor");
  return init.newInstance((int)(key>>32),(int)key,key,ChunkGenerationState.COMPLETE);
 }
 static ScopedDemandOwnership.Scope claimed(long key,Object nativeObj){
  var scope=new ScopedDemandOwnership.Scope(key);
  ScopedDemandOwnership.request(scope,()->{ScopedDemandOwnership.claim(nativeObj);return new CompletableFuture<>();});
  must(scope.ready&&scope.demand==nativeObj,"actual object scoped claim");
  return scope;
 }
 public static void main(String[] args)throws Exception{
  System.setProperty("pnxterra.explicit.view.release","true");
  var map=new ConcurrentHashMap<Long,Object>();
  Object a=nativeDemand(1);var sa=claimed(1,a);map.put(1L,a);
  must(ScopedDemandOwnership.detach(map,sa)==a&&!map.containsKey(1L),"sole scope detached");
  Object b=nativeDemand(2);ScopedDemandOwnership.claim(b);var sb=claimed(2,b);map.put(2L,b);
  must(ScopedDemandOwnership.detach(map,sb)==null&&map.get(2L)==b,"ordinary prior owner protected");
  Object c=nativeDemand(3);var sc=claimed(3,c);ScopedDemandOwnership.claim(c);map.put(3L,c);
  must(ScopedDemandOwnership.detach(map,sc)==null&&map.get(3L)==c,"ordinary concurrent later owner protected");
  Object d=nativeDemand(4);var sd=claimed(4,d);Object replacement=nativeDemand(4);map.put(4L,replacement);
  must(ScopedDemandOwnership.detach(map,sd)==null&&map.get(4L)==replacement,"stale scope cannot detach replacement");
  Object e=nativeDemand(5);var se=claimed(5,e);var latest=claimed(5,e);map.put(5L,e);
  must(ScopedDemandOwnership.detach(map,se)==null&&ScopedDemandOwnership.detach(map,latest)==e,"token replacement exact");
  var book=new ScopedExplicitViewDemand.Book(4);
  must(book.reserve(7),"first book");var old=book.register(7);must(book.release(7,old),"old detached");
  must(book.reserve(7),"new book");var current=book.register(7);
  must(!book.release(7,old)&&book.size()==1&&book.release(7,current)&&book.size()==0,"old callback cannot release new admission");
  System.out.println("P121_SCOPED_OWNERSHIP_CONTRACT_PASS nativeGenerationDemand=true");
 }
}