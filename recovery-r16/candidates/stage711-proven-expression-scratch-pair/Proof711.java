import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;
public final class Proof711 {
 static final String E="com/dfsek/terra/addons/noise/samplers/noise/ExpressionFunction";
 static final String L="com/dfsek/paralithic/util/DynamicClassLoader";
 static final String S="com/dfsek/paralithic/util/ExpressionScratch711";
 static final Map<String,String> PIN=Map.of(E,"f4e67de1a95768e7a13bf6a39e57d96ea45fa22c150ae6a443d64c7e7ff84d7f",L,"0a5a70ba3d00352eb647b89ba673cbd61c42b050de69d8a1fe358f11035eae11");
 static final Set<String> E_METHODS=Set.of("<init>(Ljava/util/Map;Ljava/lang/String;Ljava/util/Map;Lcom/dfsek/paralithic/eval/parser/Parser$ParseOptions;)V","getNoiseRaw(JDD)D","getNoiseRaw(JDDD)D");
 static final Set<String> L_METHODS=Set.of("defineClass(Ljava/lang/String;[B)Ljava/lang/Class;");
 static final Set<String> HELPERS=Set.of(S+".class",S+"$Ticket.class",S+"$Gate.class",S+"$Eval.class",S+"$Frames.class");
 static byte[] strip(byte[] in,String owner){
  ClassWriter writer=new ClassWriter(0);
  new ClassReader(in).accept(new ClassVisitor(Opcodes.ASM9,writer){
   public FieldVisitor visitField(int a,String n,String d,String sig,Object v){
    if(owner.equals(E)&&(n+d).equals("scratch711L"+S+"$Ticket;"))return null;
    return super.visitField(a,n,d,sig,v);
   }
   public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    return (owner.equals(E)?E_METHODS:L_METHODS).contains(n+d)?null:super.visitMethod(a,n,d,sig,ex);
   }
   public void visitInnerClass(String name,String outer,String inner,int access){
    if(owner.equals(E)&&name.equals(S+"$Ticket"))return;
    super.visitInnerClass(name,outer,inner,access);
   }
   public void visitAttribute(Attribute a){throw new IllegalStateException("unknown "+a.type);}
  },ClassReader.SKIP_DEBUG);return writer.toByteArray();
 }
 static void req(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 static Set<String> files(Path root)throws Exception{var s=new TreeSet<String>();try(var f=Files.walk(root)){for(Path p:f.filter(Files::isRegularFile).toList())s.add(root.relativize(p).toString().replace('\\','/'));}return s;}
 public static void main(String[] args)throws Exception{
  Path b=Path.of(args[1]),c=Path.of(args[2]);var oldNames=Set.of(E+".class",L+".class");var more=new TreeSet<>(oldNames);more.addAll(HELPERS);
  req(files(b).equals(oldNames)&&files(c).equals(more),"exact compiled class set "+files(c));
  try(ZipFile jar=new ZipFile(args[0])){
   for(String n:List.of(E,L)){
    String path=n+".class";byte[] old=ExactClassComposition.read(jar,path),base=Files.readAllBytes(b.resolve(path)),next=Files.readAllBytes(c.resolve(path));
    req(ExactClassComposition.sha(old).equals(PIN.get(n)),"exact archived native SHA "+n);
    req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(base,Set.of(),ClassReader.SKIP_DEBUG)),"native source preimage mismatch "+n);
    req(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(base)),"native MethodParameters mismatch");
    req(Arrays.equals(strip(base,n),strip(next,n)),"unrelated candidate code/field/class difference "+n);
    req(ExactClassComposition.methodParameters(base).equals(ExactClassComposition.methodParameters(next)),"candidate method and parameters difference "+n);
    System.out.println("P121_STAGE711_EXACT_PREIMAGE class="+n+" native="+ExactClassComposition.sha(old)+" baseline="+ExactClassComposition.sha(base)+" candidate="+ExactClassComposition.sha(next));
   }
  }
  System.out.println("P121_STAGE711_EXACT_SCOPE two modified classes, helper-only additions "+HELPERS);
 }
}
