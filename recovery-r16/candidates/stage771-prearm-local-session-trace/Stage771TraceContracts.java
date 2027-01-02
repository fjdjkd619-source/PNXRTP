package org.powernukkitx.network.process.handler;
import java.net.*;
public final class Stage771TraceContracts {
 public static void main(String[] args)throws Exception {
  boolean expected=Boolean.parseBoolean(args[0]);
  if(Stage771PrearmTrace.guarded()!=expected)throw new AssertionError("guard");
  if(!Stage771PrearmTrace.local(new InetSocketAddress(InetAddress.getLoopbackAddress(),1))||Stage771PrearmTrace.local(InetSocketAddress.createUnresolved("127.0.0.1",1))||Stage771PrearmTrace.local(new InetSocketAddress(InetAddress.getByAddress(new byte[]{1,2,3,4}),1))||Stage771PrearmTrace.local(null))throw new AssertionError("local guard");
  var c=new Stage771PrearmTrace.TraceCounter();Object a=new Object(),b=new Object(),z=new Object();
  if(c.claim(null)!=0||c.claim(a)!=1||c.claim(b)!=2||c.claim(z)!=0)throw new AssertionError("identity cap");
  for(int i=0;i<62;i++)if(c.claim(i%2==0?a:b)!=(i%2==0?1:2))throw new AssertionError("rows");
  if(c.claim(a)!=0||c.claim(b)!=0)throw new AssertionError("total cap");
  System.out.println("P121_STAGE771_CONTRACT guard="+expected+" sessions=2 rows=64 localExact=true");
 }
}