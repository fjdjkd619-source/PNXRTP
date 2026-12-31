package org.powernukkitx.level.generator;
import java.util.*;
public final class NearReserveForwardContracts{
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[]args){
  var b=new ScopedExplicitViewDemand.Book(16,4,0);
  for(long i=0;i<12;i++)must(b.reserve(i,false),"ordinary far slot");
  must(!b.reserve(50,false),"four slots reserved");
  must(b.chooseForwardOrdinary(List.of(List.of(70L)))==null,"ordinary forward may not borrow near reservation");
  for(long i=50;i<54;i++)must(b.reserve(i,true),"actual near slots");
  must(b.size()==16&&!b.reserve(90,true),"cap unchanged");
  b.release(1);b.release(2);b.release(3);b.release(4);b.release(5);
  var f=b.chooseForwardOrdinary(List.of(List.of(70L)));must(f!=null&&f==70&&b.size()==12,"forward ordinary capacity still available");
  must(b.chooseForwardOrdinary(List.of(List.of(71L)))==null,"preserve near reserve after forward");
  var legacy=new ScopedExplicitViewDemand.Book(16,0,0);
  for(long i=0;i<15;i++)must(legacy.reserve(i,true),"old capacity");
  must(legacy.chooseForwardOrdinary(List.of(List.of(99L)))==99,"reserve0 exact prior behavior");
  System.out.println("P121_NEAR_RESERVE_FORWARD_CONTRACT_PASS");
 }
}
