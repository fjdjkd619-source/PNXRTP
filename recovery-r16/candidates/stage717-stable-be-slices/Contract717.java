package org.powernukkitx.level.format.leveldb;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

public class Contract717 {
 static void require(boolean good,String m){if(!good)throw new AssertionError(m);}
 static void name(ByteArrayOutputStream b,String s)throws Exception{byte[] x=s.getBytes(StandardCharsets.UTF_8);b.write(x.length&255);b.write(x.length>>8);b.write(x);}
 static void integer(ByteArrayOutputStream b,String key,int x)throws Exception{b.write(3);name(b,key);b.write(ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putInt(x).array());}
 static byte[] compound(int x,int y,int z)throws Exception{
  var b=new ByteArrayOutputStream();b.write(10);name(b,"");b.write(8);name(b,"id");name(b,"Chest");integer(b,"x",x);integer(b,"y",y);integer(b,"z",z);b.write(0);return b.toByteArray();
 }
 static byte[] concat(byte[]... parts)throws Exception{var b=new ByteArrayOutputStream();for(byte[] p:parts)b.write(p);return b.toByteArray();}
 static String hash(byte[] bytes)throws Exception{
  var d=MessageDigest.getInstance("SHA-256");d.update(ByteBuffer.allocate(8).putInt(0).putInt(bytes.length).array());d.update(bytes);return HexFormat.of().formatHex(d.digest());
 }
 public static void main(String[] args)throws Exception{
  byte[] a=compound(0,65,0),b=compound(1,65,0),c=compound(1,65,1);
  byte[] original=concat(c,b,a);require(Arrays.equals(StableBlockEntityOrder717.ordered(original,0,0,-64,319),concat(a,b,c)),"sort exact raw slices");
  byte[] sorted=concat(a,b,c);require(StableBlockEntityOrder717.ordered(sorted,0,0,-64,319)==sorted,"already ordered ref");
  byte[][] invalid={concat(a,a),concat(a,compound(16,65,0)),Arrays.copyOf(original,original.length-1),new byte[]{13,0,0},new byte[]{10,0,0,0},concat(a,new byte[]{10,0,0,0})};
  for(byte[] malformed:invalid)require(StableBlockEntityOrder717.ordered(malformed,0,0,-64,319)==malformed,"fallback must return exact original reference");
  var dup=new ByteArrayOutputStream();dup.write(a,0,a.length-1);integer(dup,"x",0);dup.write(0);byte[] duplicateKey=dup.toByteArray();
  require(StableBlockEntityOrder717.ordered(duplicateKey,0,0,-64,319)==duplicateKey,"duplicate key fallback");
  require(args.length==4,"actual saved Stage714 a and b input paths for both keys");
  String[] expect={"58b8aa5bd6e6e943fc37d902e729d20210b9adb6a00dbf4f55a51afe13d82a4b","e514b3c9299615973141c103fc54f052858708d6ae1edf757aec2e1bcd620fb1"};
  for(int i=0;i<args.length;i++){
   byte[] raw=Files.readAllBytes(Path.of(args[i]));
   int which=i%2;byte[] result=StableBlockEntityOrder717.ordered(raw,21739,which==0?-71799:-71800,-64,319);
   require(hash(result).equals(expect[which]),"native archived exact sorted SHA "+args[i]);
   System.out.println("P121_STAGE717_ARCHIVED_BYTE_CONTRACT "+args[i]+" sortedSHA="+hash(result));
  }
  System.out.println("P121_STAGE717_SYNTHETIC_CONTRACT sort exact bytes, all malformed/duplicate original ref");
 }
}
