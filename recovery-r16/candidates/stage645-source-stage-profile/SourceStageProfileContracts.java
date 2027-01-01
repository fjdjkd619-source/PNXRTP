package org.powernukkitx.terra;
public final class SourceStageProfileContracts {
 public static void main(String[] args) throws Exception {
  var original=System.out;
  var bytes=new java.io.ByteArrayOutputStream();
  System.setOut(new java.io.PrintStream(bytes,true,java.nio.charset.StandardCharsets.UTF_8));
  try{
   var p=SourceStageProfile.begin(2,-3);
   if(p==null)throw new AssertionError("enabled profile missing");
   try(p){
    for(int i=0;i<16;i++){
     p.enter(i);
     if(i<13){SourceStageProfile.rootAttempt();SourceStageProfile.rootAccepted();SourceStageProfile.rootNonempty(i+1);}
     p.leave(i);
    }
   }
   SourceStageProfile.rootAttempt(); // must not retain completed sample
   var next=SourceStageProfile.begin(3,-4);if(next==null)throw new AssertionError("profile leaked");
   try(next){for(int i=0;i<16;i++){next.enter(i);next.leave(i);}}
  }finally{System.setOut(original);}
  String s=bytes.toString(java.nio.charset.StandardCharsets.UTF_8);
  if(s.contains("FAILED")||s.lines().count()!=2||!s.contains("x=2 z=-3")||!s.contains("attempts=1,1,1,1,1,1,1,1,1,1,1,1,1")||!s.contains("writes=1,2,3,4,5,6,7,8,9,10,11,12,13")||!s.contains("x=3 z=-4")||!s.contains("attempts=0,0,0,0,0,0,0,0,0,0,0,0,0"))
    throw new AssertionError(s);
  System.out.println("P121_SOURCE_STAGE_CONTRACT exact=true lifecycle=true counters=true");
 }
}
