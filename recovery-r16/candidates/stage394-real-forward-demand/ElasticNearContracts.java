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
  var ahead=new ScopedExplicitViewDemand.Book(2,0,4);ahead.reserve(1);ahead.reserve(2);
  must(ahead.chooseForward(List.of(List.of(3L),List.of(4L)))==3L&&ahead.chooseForward(List.of(List.of(5L),List.of(4L)))==4L,"forward rotates");
  must(ahead.chooseForward(List.of(List.of(6L)))==null,"forward only two extra");
  must(ahead.chooseExtra(List.of(List.of(6L)))==6L&&ahead.size()==5,"near can use remaining bounded extra");
  ahead.release(3L);must(ahead.chooseForward(List.of(List.of(7L)))==7L,"forward slot released");
  var m=ScopedExplicitViewDemand.observe(null,0,0,100);must(m.dx()==0&&m.dz()==0,"no synthetic direction");
  m=ScopedExplicitViewDemand.observe(m,.4,0,100_000_100);must(m.dx()==1&&m.dz()==0,"actual continuous movement before chunk crossing");
  var keys=ScopedExplicitViewDemand.forwardKeys(0,0,m,k->k!=org.powernukkitx.level.Level.chunkHash(2,0));
  must(keys.size()==8&&!keys.contains(org.powernukkitx.level.Level.chunkHash(2,0))&&keys.contains(org.powernukkitx.level.Level.chunkHash(4,1)),"only retained actual forward keys");
  must(ScopedExplicitViewDemand.observe(m,50,0,200_000_100).dx()==0,"teleport reset");
  must(ScopedExplicitViewDemand.observe(m,.4,0,4_000_000_100L).dx()==0,"stationary expiry");
  must(ScopedExplicitViewDemand.forwardKeys(Integer.MAX_VALUE-1,0,m,k->true).isEmpty(),"signed edge");
  System.out.println("P121_ELASTIC_NEAR_CONTRACT_PASS exact active cap; P121_REAL_FORWARD_DEMAND_CONTRACT_PASS");
 }
}
