import java.lang.reflect.*;
import java.io.*;
import java.util.*;
/** Isolated diagnostic-only invocation, not native terrain or acceptance evidence. */
public class AtomicObserverContract709 {
 static class Sink extends PrintStream {
  int printf,println;String line;
  Sink(){super(OutputStream.nullOutputStream());}
  @Override public PrintStream printf(Locale l,String f,Object... args){printf++;line=String.format(l,f,args);return this;}
  @Override public void println(String s){println++;line=s;}
 }
 public static void main(String[] args)throws Exception{
  boolean patched=args[0].equals("patched");Class<?> c=Class.forName("org.powernukkitx.terra.RleDetachedCache");
  var ctor=c.getDeclaredConstructor(boolean.class,boolean.class);ctor.setAccessible(true);Object cache=ctor.newInstance(true,false);
  for(var v:Map.of("hits",123L,"captures",7L,"refusals",2L,"shadowCells",9L,"shadowMismatches",1L).entrySet()){var f=c.getDeclaredField(v.getKey());f.setAccessible(true);f.setLong(cache,v.getValue());}
  var trace=c.getDeclaredMethod("trace",String.class);trace.setAccessible(true);
  Sink sink=new Sink();PrintStream stdout=System.out;
  try{System.setOut(sink);trace.invoke(cache,"contract");}finally{System.setOut(stdout);}
  String expected="P121_STAGE688_RLE phase=contract hits=123 captures=7 refusals=2 shadowCells=9 shadowMismatches=1 entries=0 bytes=0 evictions=0";
  if(!(patched?expected:expected+System.lineSeparator()).equals(sink.line)||sink.printf!=(patched?0:1)||sink.println!=(patched?1:0))throw new AssertionError("format / call count");
  System.out.println("P121_STAGE709_RLE_FORMAT_CONTRACT "+args[0]+" printf="+sink.printf+" println="+sink.println+" exactLine="+expected);
 }
}
