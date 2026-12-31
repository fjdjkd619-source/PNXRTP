package org.powernukkitx.level.generator;
import java.util.*;
public final class ForwardCapacityContracts{
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args){
  var b=new ScopedExplicitViewDemand.Book(16,0,0);
  var targets=List.of(List.of(1L,2L,3L,4L,5L,6L));
  for(int i=1;i<=3;i++)must(b.chooseForwardOrdinary(targets)==i&&b.forwardSize()==i,"ordinary forward slot");
  must(b.chooseForwardOrdinary(targets)==null,"three-substitution fairness streak");
  must(b.reserve(100L),"ordinary demand resets streak");
  must(b.chooseForwardOrdinary(targets)==4L&&b.forwardSize()==4,"fourth bounded forward slot");
  must(b.chooseForwardOrdinary(targets)==null,"no fifth");
  b.release(2);must(b.chooseForwardOrdinary(targets)==2L&&b.forwardSize()==4,"completion releases exact forward slot");
  must(b.size()<=16,"unchanged total cap");
  System.out.println("P121_FORWARD_CAPACITY_CONTRACT_PASS");
 }
}
