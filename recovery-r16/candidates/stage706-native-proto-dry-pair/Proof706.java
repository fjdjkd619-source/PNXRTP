import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;
public final class Proof706 {
 static final String C="org/powernukkitx/terra/delegate/PNXProtoChunk";
 static final Set<String> METHODS=Set.of("setBlock(IIILcom/dfsek/terra/api/block/state/BlockState;)V","trace706(ZZZZZZ)V","<clinit>()V","lambda$static$0()[J");
 static final Set<String> FIELDS=Set.of("DRY706Z","TRACE706Z","COUNTERS706Ljava/lang/ThreadLocal;");
 static byte[] strip(byte[] in){ClassWriter w=new ClassWriter(0);
  new ClassReader(in).accept(new ClassVisitor(Opcodes.ASM9,w){
   public FieldVisitor visitField(int a,String n,String d,String s,Object v){return FIELDS.contains(n+d)?null:super.visitField(a,n,d,s,v);}
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return METHODS.contains(n+d)?null:super.visitMethod(a,n,d,s,e);}
   public void visitAttribute(Attribute a){throw new IllegalStateException("unknown "+a.type);}
  },ClassReader.SKIP_DEBUG);return w.toByteArray();}
 static void req(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static void mainCheck(byte[] a,byte[] b,String label){req(Arrays.equals(ExactClassComposition.canonical(a,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(b,Set.of(),ClassReader.SKIP_DEBUG)),label);
   req(ExactClassComposition.methodParameters(a).equals(ExactClassComposition.methodParameters(b)),label+" parameters");}
 public static void main(String[] args)throws Exception{
  String n=C+".class";byte[] a,b=Files.readAllBytes(Path.of(args[1]).resolve(n)),c=Files.readAllBytes(Path.of(args[2]).resolve(n));
  try(ZipFile jar=new ZipFile(args[0])){a=ExactClassComposition.read(jar,n);}
  req(ExactClassComposition.sha(a).equals("aaccd902dc0bac8849d90d2a797ce60fe9026df2a5a36deaf195c51a871f68cb"),"native Stage703 preimage SHA");
  mainCheck(a,b,"exact native source preimage");req(Arrays.equals(strip(b),strip(c)),"unrelated candidate code/field/class diff");
  var old=ExactClassComposition.methodParameters(b);var next=ExactClassComposition.methodParameters(c);
  for(var e:old.entrySet())req(e.getValue().equals(next.get(e.getKey())),"existing method parameters changed");
  next.keySet().removeAll(old.keySet());req(next.keySet().equals(Set.of("trace706(ZZZZZZ)V","lambda$static$0()[J")),"new method scope "+next.keySet());
  for(String dir:List.of(args[1],args[2]))try(var f=Files.walk(Path.of(dir))){req(f.filter(Files::isRegularFile).count()==1,"unexpected generated class");}
  System.out.println("P121_STAGE706_EXACT_PREIMAGE class="+n+" native="+ExactClassComposition.sha(a)+" baseline="+ExactClassComposition.sha(b)+" candidate="+ExactClassComposition.sha(c));
 }
}
