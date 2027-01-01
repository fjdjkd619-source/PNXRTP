import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;
public final class Proof725{
 static final String C="com/dfsek/paralithic/util/DynamicClassLoader.class";
 static final String H="com/dfsek/paralithic/util/ExpressionScratch711";
 static final Set<String> HELPERS=Set.of(H+".class",H+"$Ticket.class",H+"$Gate.class",H+"$Eval.class",H+"$Frames.class");
 static final String METHOD="defineClass(Ljava/lang/String;[B)Ljava/lang/Class;";
 static final Set<String> TARGET=Set.of(METHOD);
 static void req(boolean b,String w){if(!b)throw new IllegalStateException(w);}
 static Set<String> files(Path root)throws Exception{var s=new TreeSet<String>();try(var f=Files.walk(root)){for(Path p:f.filter(Files::isRegularFile).toList())s.add(root.relativize(p).toString().replace(java.io.File.separatorChar,'/'));}return s;}
 public static void main(String[] args)throws Exception{
  req(args.length==4,"adapter baseline donor output");
  Path base=Path.of(args[1]),donor=Path.of(args[2]),output=Path.of(args[3]);
  var classSet=new TreeSet<>(HELPERS);classSet.add(C);
  req(files(base).equals(Set.of(C))&&files(donor).equals(classSet),"exact compiler class set");
  try(var z=new ZipFile(args[0])){
   byte[] old=ExactClassComposition.read(z,C),b=Files.readAllBytes(base.resolve(C)),d=Files.readAllBytes(donor.resolve(C));
   req(ExactClassComposition.sha(old).equals("9f12360ca7302a7aefcce36cde7b74df74b46292c3d3ba96f0351b7017923adb"),"parent preimage SHA");
   req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(b,Set.of(),ClassReader.SKIP_DEBUG)),"source baseline canonical");
   req(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(b)),"source baseline MethodParameters");
   req(Arrays.equals(ExactClassComposition.canonical(b,TARGET,ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(d,TARGET,ClassReader.SKIP_DEBUG)),"source non-target delta");
   req(ExactClassComposition.methodParameters(b).equals(ExactClassComposition.methodParameters(d)),"source candidate MethodParameters");
   byte[] merged=ExactClassComposition.merge(old,d,METHOD);
   req(ExactClassComposition.changed(old,merged).equals(TARGET),"merged method set");
   req(Arrays.equals(ExactClassComposition.canonical(old,TARGET,0),ExactClassComposition.canonical(merged,TARGET,0)),"non-target canonical incl debug");
   req(Arrays.equals(ExactClassComposition.images(d).get(METHOD),ExactClassComposition.images(merged).get(METHOD)),"donor target exact");
   Files.createDirectories(output.resolve(C).getParent());Files.write(output.resolve(C),merged);
   for(String n:HELPERS)Files.copy(donor.resolve(n),output.resolve(n));
   req(files(output).equals(classSet),"exact output class set");
   System.out.println("P121_STAGE725_PARENT_EXACT old="+ExactClassComposition.sha(old)+" merged="+ExactClassComposition.sha(merged)+" method="+METHOD+" helperClasses="+HELPERS.size());
  }
 }
}
