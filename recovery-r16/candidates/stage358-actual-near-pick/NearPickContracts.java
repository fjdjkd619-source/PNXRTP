package org.powernukkitx.level.generator;
import java.util.*;
public final class NearPickContracts {
 public static void main(String[] args){
  var book=new ScopedExplicitViewDemand.Book(16,0);
  var a=new ArrayList<Long>();var b=new ArrayList<Long>();
  for(long i=1;i<=30;i++){a.add(i);b.add(i+100);}
  List<List<Long>> groups=List.of(a,b);
  for(int i=0;i<16;i++){
   long got=book.choose(1000+i,false,groups);
   if((i&7)==7){if(got!=1000+i)throw new AssertionError("ordinary fairness");}
   else if((i&1)==0?got>=100:got<=100)throw new AssertionError("player rotation");
  }
  if(book.size()!=16||book.choose(900,false,groups)!=null)throw new AssertionError("total cap");
  book.release(1);if(book.choose(901,false,List.of())!=901L)throw new AssertionError("no idle capacity");
  if(book.size()!=16)throw new AssertionError("retry cap");
  System.out.println("P121_NEAR_PICK_CONTRACT_PASS");
 }
}