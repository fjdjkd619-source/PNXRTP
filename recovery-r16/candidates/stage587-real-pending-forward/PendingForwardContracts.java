package org.powernukkitx.level.generator;
final class PendingForwardContracts{
 public static void main(String[] args){
  var b=new ScopedExplicitViewDemand.Book(16,0,0);
  if(b.recentReal(7,1))throw new AssertionError();
  b.noteReal(7,1);if(!b.recentReal(7,1)||b.size()!=0)throw new AssertionError("hint grants demand");
  if(b.recentReal(7,15_000_000_002L))throw new AssertionError("expired");
  for(long i=100;i<357;i++)b.noteReal(i,20_000_000_000L+i);
  if(b.recentReal(100,20_000_000_500L)||!b.recentReal(356,20_000_000_500L)||b.size()!=0)throw new AssertionError("bounded non-owning roots");
  if(!b.reserve(123)||b.size()!=1)throw new AssertionError();b.release(123);
  if(b.size()!=0||!b.recentReal(123,20_000_000_500L))throw new AssertionError("owner distinct");
  System.out.println("P121_PENDING_FORWARD_CONTRACT bounded256=true TTL=true nonOwning=true");
 }
}
