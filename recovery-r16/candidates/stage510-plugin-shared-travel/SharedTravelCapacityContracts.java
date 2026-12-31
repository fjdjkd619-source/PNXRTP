package org.powernukkitx.level.generator;
final class SharedTravelCapacityContracts {
 static void req(boolean ok){if(!ok)throw new AssertionError("shared travel capacity");}
 public static void main(String[] args){
  var b=new ScopedExplicitViewDemand.Book(16,0,0);
  for(long i=0;i<15;i++)req(b.reserve(i));
  req(b.externalCapacity());req(b.chooseExternalForward(20)!=null);req(b.size()==16&&!b.externalCapacity());
  req(b.chooseExternalForward(21)==null);b.release(20);req(b.size()==15&&b.externalCapacity());req(b.chooseExternalForward(21)!=null);
  b.release(21);
  var full=new ScopedExplicitViewDemand.Book(16,4,0);
  for(long i=0;i<12;i++)req(full.reserve(i));
  req(!full.externalCapacity()&&full.chooseExternalForward(22)==null);
  var fair=new ScopedExplicitViewDemand.Book(16,0,0);
  req(fair.chooseExternalForward(100)!=null);req(fair.chooseExternalForward(101)!=null);req(fair.chooseExternalForward(102)!=null);
  req(!fair.externalCapacity()&&fair.chooseExternalForward(103)==null);
  req(fair.reserve(104));req(fair.externalCapacity()&&fair.chooseExternalForward(105)!=null);
  req(!fair.externalCapacity()&&fair.forwardSize()==4);
  System.out.println("P121_SHARED_TRAVEL_CONTRACTS cap=16 reserve=4 forward=4 near_streak=3");
 }
}