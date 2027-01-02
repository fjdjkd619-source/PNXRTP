import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
public final class Prove780bGuard implements Opcodes {
 static void req(boolean b,String m){ExactClassComposition.require(b,m);}
 static Map<String,String> fields(byte[] bytes){
  Map<String,String> f=new TreeMap<>();
  new ClassReader(bytes).accept(new ClassVisitor(ASM9){public FieldVisitor visitField(int a,String n,String d,String s,Object v){f.put(n,a+":"+d+":"+s+":"+v);return null;}},0);
  return f;
 }
 public static void main(String[] args)throws Exception{
  byte[] a=Files.readAllBytes(Path.of(args[0])),b=Files.readAllBytes(Path.of(args[1]));
  req(ExactClassComposition.sha(a).equals("fba0435a2128984c9b4c8452bb5b134074cfdf962fa4b1fe9ba297d66c8c7bd2"),"actual Stage779b guard");
  // Independent guardraw.py proves raw semantic equality AND every relocated debug line first.
  var x=ExactClassComposition.images(ExactClassComposition.canonical(a,Set.of(),ClassReader.SKIP_DEBUG));
  var y=ExactClassComposition.images(ExactClassComposition.canonical(b,Set.of(),ClassReader.SKIP_DEBUG));
  var added=new TreeSet<>(y.keySet());added.removeAll(x.keySet());req(y.keySet().containsAll(x.keySet()),"removed method");
  req(added.equals(Set.of("expectedAdapter()Ljava/lang/String;","prepare(Lorg/powernukkitx/Server;Lorg/powernukkitx/plugin/Plugin;)Z")),"added methods "+added);
  var changed=new TreeSet<String>();
  for(var k:x.keySet())if(!Arrays.equals(x.get(k),y.get(k)))changed.add(k);
  req(changed.equals(Set.of("markerText(Ljava/nio/file/Path;)Ljava/lang/String;","exactLayout(Ljava/nio/file/Path;Ljava/lang/Class;)Z","permit(Lorg/powernukkitx/level/Level;)Z")),"changed methods "+changed);
  var p=ExactClassComposition.methodParameters(a);var q=ExactClassComposition.methodParameters(b);
  req(p.entrySet().stream().allMatch(e->e.getValue().equals(q.get(e.getKey()))),"original method parameter drift");
  var af=fields(a);var bf=fields(b);var plus=new TreeSet<>(bf.keySet());plus.removeAll(af.keySet());
  req(plus.equals(Set.of("BRIDGE_SHA","BRIDGE","GUARDED_ARTIFACT"))&&bf.keySet().containsAll(af.keySet()),"field set drift");
  var fc=new TreeSet<String>();for(String k:af.keySet())if(!Objects.equals(af.get(k),bf.get(k)))fc.add(k);
  req(fc.equals(Set.of("MAIN_SHA","METRICS_SHA")),"field pin drift "+fc);
  System.out.println("P121_STAGE780B_GUARD_EXACT changed="+changed+" added="+added+" unchanged="+(x.size()-changed.size())+" originalChecksExact=true nativeRun=false");
 }
}
