package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
public final class ReverseProjectionContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static PlacementRecord root(ChunkPos a,int n,int j,List<BlockWrite> writes){return new PlacementRecord(new PlacementKey("reverse|999|dimension=0",999,a,"f"+n,"r"+j,a.x()*16,64,a.z()*16,0,j),writes);}
 public static void main(String[] args){
  var random=new SplittableRandom(41520261231L);long exact=0,writes=0,winners=0;
  for(int n=0;n<2500;n++){
   var target=new ChunkPos(random.nextInt(-123456,123456),random.nextInt(-123456,123456));var records=new ArrayList<PlacementRecord>();
   for(int j=0;j<n%11;j++){
    var a=new ChunkPos(target.x()+random.nextInt(-2,3),target.z()+random.nextInt(-2,3));var list=new ArrayList<BlockWrite>();
    for(int k=0;k<1+n%97;k++){
     int x=target.x()*16+random.nextInt(3),z=target.z()*16+random.nextInt(3),y=63+random.nextInt(3),layer=random.nextInt(2);
     if(random.nextInt(5)==0)x+=16*random.nextInt(-1,2);
     list.add(new BlockWrite(x,y,z,layer,new byte[]{(byte)j,(byte)k,7}));writes++;
    }
    var r=root(a,n,j,list);records.add(r);if(kDuplicate(n,j))records.add(r);
   }
   Collections.shuffle(records,new Random(n));
   var a=PlacementProjection.resolveOriginal(records,target);var b=PlacementProjection.resolveReverse(records,target);
   must(a.equals(b)&&new ArrayList<>(a.keySet()).equals(new ArrayList<>(b.keySet())),"winner mismatch "+n);exact++;winners+=a.size();
  }
  // Large remote-heavy record with explicit repeated local writes and both layers.
  var p=new ChunkPos(-131,212);var list=new ArrayList<BlockWrite>();
  for(int i=0;i<300000;i++)list.add(new BlockWrite(p.x()*16+(i%7==0?0:16),64+i%16,p.z()*16+i%16,i%2,new byte[]{(byte)i,2}));
  var huge=root(p,9999,1,list);long at=System.nanoTime();var legacy=PlacementProjection.resolveOriginal(List.of(huge),p);long old=System.nanoTime()-at;at=System.nanoTime();var candidate=PlacementProjection.resolveReverse(List.of(huge),p);long next=System.nanoTime()-at;
  must(legacy.equals(candidate),"large remote winner mismatch");
  var conflicting=new PlacementRecord(huge.key(),List.of(new BlockWrite(p.x()*16,64,p.z()*16,0,new byte[]{9})));
  for(boolean reverse:new boolean[]{false,true})try{if(reverse)PlacementProjection.resolveReverse(List.of(huge,conflicting),p);else PlacementProjection.resolveOriginal(List.of(huge,conflicting),p);throw new AssertionError("conflicting identity accepted");}catch(IllegalStateException good){}
  System.out.printf(java.util.Locale.ROOT,"REVERSE_PROJECTION_CONTRACT_PASS exact=%d writes=%d winners=%d large=300000 oldMs=%.3f newMs=%.3f%n",exact,writes,winners,old/1e6,next/1e6);
 }
 static boolean kDuplicate(int n,int j){return(n+j)%13==0;}
}
