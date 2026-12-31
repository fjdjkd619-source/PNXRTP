package com.dfsek.terra.addons.chunkgenerator.generation.math.interpolation;
public final class GridMemoContracts{
 static void must(boolean b,String n){if(!b)throw new AssertionError(n);}
 public static void main(String[] args){
  Object p=new Object();
  var a=new GridMemo.Key(1,p,999,-64,319,8,-16,-4,32);
  GridMemo.publish(a,-0.0d);
  var same=new GridMemo.Key(1,p,999,-64,319,8,-16,-4,32);
  must(Double.doubleToRawLongBits(GridMemo.CACHE.getIfPresent(same))==Double.doubleToRawLongBits(-0.0d),"raw signed zero");
  GridMemo.publish(same,-0.0d);
  try{GridMemo.publish(same,0.0d);throw new AssertionError("raw mismatch accepted");}catch(IllegalStateException expected){}
  for(var different:new GridMemo.Key[]{new GridMemo.Key(2,p,999,-64,319,8,-16,-4,32),new GridMemo.Key(1,new Object(),999,-64,319,8,-16,-4,32),new GridMemo.Key(1,p,998,-64,319,8,-16,-4,32),new GridMemo.Key(1,p,999,-63,319,8,-16,-4,32),new GridMemo.Key(1,p,999,-64,320,8,-16,-4,32),new GridMemo.Key(1,p,999,-64,319,9,-16,-4,32),new GridMemo.Key(1,p,999,-64,319,8,16,-4,32),new GridMemo.Key(1,p,999,-64,319,8,-16,4,32),new GridMemo.Key(1,p,999,-64,319,8,-16,-4,-32)})must(GridMemo.CACHE.getIfPresent(different)==null,"exact identity separation");
  must(GridMemo.lookup(new Object(),p,999,-64,319,8,-16,-4,32)==null,"unknown provider fallback");
  for(int i=0;i<100000;i++)GridMemo.publish(new GridMemo.Key(1,p,999,-64,319,8,i,0,0),i);
  GridMemo.CACHE.cleanUp();must(GridMemo.CACHE.estimatedSize()<=GridMemo.CAP,"bounded shared grid");
  System.out.println("P121_GRID_MEMO_CONTRACT_PASS");
 }
}
