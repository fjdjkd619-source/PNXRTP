package org.powernukkitx.terra.crosschunk.journal;
import java.util.concurrent.atomic.AtomicInteger;
/** Exact ASCII predicates for native content-addressed metadata. No path,
 * digest, CRC, SHA, or identity checks are removed. Unknown name grammars
 * retain original regex. */
final class NativeAsciiValidation {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.asciiValidation");
 private static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.asciiValidationShadow");
 private static final AtomicInteger H=new AtomicInteger(),F=new AtomicInteger(),N=new AtomicInteger();
 static boolean lowerHex(String s,int start,int count){
  if(s==null||start<0||count<0||start>s.length()||s.length()-start<count)return false;
  for(int i=start,end=start+count;i<end;i++){char c=s.charAt(i);if(!((c>='0'&&c<='9')||(c>='a'&&c<='f')))return false;}
  return true;
 }
 static boolean hex64(String s){return s!=null&&s.length()==64&&lowerHex(s,0,64);}
 static boolean family(String s){
  if(s==null||s.length()<1||s.length()>32)return false;
  char c=s.charAt(0);if(c<'a'||c>'z')return false;
  for(int i=1;i<s.length();i++){c=s.charAt(i);if(!((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'||c=='-'))return false;}
  return true;
 }
 static boolean knownName(String s,String kind){
  if(s==null)return false;
  if(!"root".equals(kind)&&!"page".equals(kind)&&!"tail".equals(kind))return originalName(s,kind);
  String suffix=kind.equals("tail")?".wal":".bin";int len=kind.length();
  return s.length()==len+1+32+suffix.length()&&s.startsWith(kind)&&s.charAt(len)=='-'&&s.endsWith(suffix)&&lowerHex(s,len+1,32);
 }
 static boolean originalName(String s,String kind){return s!=null&&s.matches(kind+"-[0-9a-f]{32}\\."+(kind.equals("tail")?"wal":"bin"));}
 static boolean validHash(String s){
  if(!ENABLED)return s!=null&&s.matches("[0-9a-f]{64}");
  boolean actual=hex64(s);
  if(SHADOW&&H.get()<128&&H.incrementAndGet()<=128){if(actual!=(s!=null&&s.matches("[0-9a-f]{64}")))throw new AssertionError("native digest validation");if(H.get()==128)System.out.println("P121_ASCII_SHADOW hash=128");}
  return actual;
 }
 static boolean validFamily(String s){
  if(!ENABLED)return s!=null&&s.matches("[a-z][a-z0-9_-]{0,31}");
  boolean actual=family(s);
  if(SHADOW&&F.get()<128&&F.incrementAndGet()<=128){if(actual!=(s!=null&&s.matches("[a-z][a-z0-9_-]{0,31}")))throw new AssertionError("native family validation");if(F.get()==128)System.out.println("P121_ASCII_SHADOW family=128");}
  return actual;
 }
 static boolean validName(String s,String kind){
  if(!ENABLED)return originalName(s,kind);
  boolean actual=knownName(s,kind);
  if(SHADOW&&N.get()<128&&N.incrementAndGet()<=128){if(actual!=originalName(s,kind))throw new AssertionError("native epoch name validation");if(N.get()==128)System.out.println("P121_ASCII_SHADOW name=128");}
  return actual;
 }
}
