package org.powernukkitx.level.generator;
import java.util.*;
public class ElasticNearContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[]args){
  var b=new ScopedExplicitViewDemand.Book(2,0,2);must(b.reserve(1)&&b.reserve(2)&&!b.reserve(3),"base cap unchanged");
  must(b.scanExtra(100_000_000),"saturated scan");
  must(!b.scanExtra(120_000_000),"bounded scan interval");
  must(b.chooseExtra(List.of(List.of(1L,3L,4L),List.of(5L)))==3L,"first genuine extra");
  must(b.chooseExtra(List.of(List.of(4L),List.of(5L)))==5L,"rotate two players");
  must(b.size()==4&&!b.reserve(6)&&b.chooseExtra(List.of(List.of(6L)))==null,"base+extra hard cap");
  b.release(2);must(!b.reserve(7)&&b.chooseExtra(List.of(List.of(7L)))==7L,"borrow only true near at saturation");
  b.release(3);b.release(5);b.release(7);must(b.reserve(8)&&b.size()==2,"ordinary slot resumes with no leak");
  var disabled=new ScopedExplicitViewDemand.Book(1,0,0);disabled.reserve(10L);must(!disabled.scanExtra(100_000_000)&&disabled.chooseExtra(List.of(List.of(11L)))==null,"off no extra");
  var reserved=new ScopedExplicitViewDemand.Book(3,1,2);reserved.reserve(1L);reserved.reserve(2L);reserved.reserve(3L);must(!reserved.scanExtra(100_000_000),"incompatible reserve fails closed");
  System.out.println("P121_ELASTIC_NEAR_CONTRACT_PASS exact active cap, no eviction, rotated real near, bounded scans");
 }
}
