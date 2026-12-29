package org.powernukkitx.terra.crosschunk.journal;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;

/** Focused red controls for the v4 diagnostic reuse predicate. Mutations
 * defensively copy value bytes; matching is by identity and original order. */
public final class FixturePreparedIdentityContract {
 public static void main(String[] args)throws Exception{
  if(args.length!=0)throw new IllegalArgumentException("no arguments");
  Method same=FixtureLevelDbDerivedIndex.class.getDeclaredMethod("sameObjects",List.class,List.class);same.setAccessible(true);
  byte[] value={1,2,3};var a=new JournalShardedIndex.Mutation("placements","one",value,false);var b=new JournalShardedIndex.Mutation("placements","two",value,false);
  var copy=new JournalShardedIndex.Mutation("placements","one",value,false);
  value[0]=42;byte[] read=a.value();read[1]=100;
  if(a.value()[0]!=1||a.value()[1]!=2)throw new AssertionError("Mutation not immutable");
  var original=new ArrayList<>(List.of(a,b));
  if(!Boolean.TRUE.equals(same.invoke(null,original,List.copyOf(original))))throw new AssertionError("identical immutable references did not match");
  for(var distinct:List.of(List.of(copy,b),List.of(b,a),List.of(a),List.<JournalShardedIndex.Mutation>of()))
   if(Boolean.TRUE.equals(same.invoke(null,original,distinct)))throw new AssertionError("stale/reconstructed/reordered plan could match");
  System.out.println("FIXTURE_PREPARED_IDENTITY_PASS immutable value, same refs, 4 distinct/reordered/size controls");
 }
}
