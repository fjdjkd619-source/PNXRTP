package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.nio.charset.StandardCharsets;
final class ControlNumericContracts{
 public static void main(String[] args)throws Exception{
  Path p=Files.createTempFile("pnx-control", ".txt");
  try{
   String[] vals={"0","123\n","  9223372036854775807\r\n","+42","\u0661\u0662","000000000000007","\t5\u0000"," max \n"," ".repeat(300)+"225\n"};
   for(int i=0;i<vals.length;i++){
    Files.writeString(p,vals[i],StandardCharsets.UTF_8);
    long expected=vals[i].trim().equals("max")?-1:Long.parseLong(vals[i].trim());
    long actual=ControlSampleScratch.readNumber(p,true,"control");
    if(actual!=expected)throw new AssertionError(vals[i]);
   }
   for(String bad:new String[]{"","-1","9223372036854775808","max","12a"}){
    Files.writeString(p,bad,StandardCharsets.UTF_8);
    try{ControlSampleScratch.readNumber(p,false,"control");throw new AssertionError("accepted "+bad);}catch(IOException expected){}
   }
   Files.write(p,new byte[]{(byte)0xc0,(byte)0xaf});
   try{ControlSampleScratch.readNumber(p,true,"control");throw new AssertionError("malformed UTF8 accepted");}catch(IOException expected){}
   Files.writeString(p,"44");if(ControlSampleScratch.readNumber(p,false,"control")!=44)throw new AssertionError();
   Files.writeString(p,"55");if(ControlSampleScratch.readNumber(p,false,"control")!=55)throw new AssertionError("stale");
   System.out.println("P121_CONTROL_NUMERIC_CONTRACT canonical=true fallback=true malformed_refused=true fresh=true");
  }finally{Files.deleteIfExists(p);}
 }
}
