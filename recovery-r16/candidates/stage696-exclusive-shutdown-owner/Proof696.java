import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;
public final class Proof696 {
 static final String C="org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime";
 static final String POS="Lorg/powernukkitx/terra/crosschunk/journal/ChunkPos;";
 static final String PREP="Lorg/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator$Prepared;";
 static final Set<String> METHODS=Set.of("scheduleTargetPersistence("+POS+")Z","close()V",
   "deferPreparedTargetDuringClose("+POS+PREP+"Ljava/lang/String;)Z",
   "persistPreparedTargetDuringClose("+POS+PREP+")Z","<clinit>()V");
 static byte[] strip(byte[] in){ClassWriter w=new ClassWriter(0);
  new ClassReader(in).accept(new ClassVisitor(Opcodes.ASM9,w){
   public FieldVisitor visitField(int a,String n,String d,String s,Object v){return (n+d).equals("CLOSE_SCHEDULED_696Z")?null:super.visitField(a,n,d,s,v);}
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return METHODS.contains(n+d)?null:super.visitMethod(a,n,d,s,e);}
   public void visitAttribute(Attribute a){throw new IllegalStateException("unknown "+a.type);}
  },ClassReader.SKIP_DEBUG);return w.toByteArray();}
 static void req(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static void same(byte[] a,byte[] b,String label){req(Arrays.equals(ExactClassComposition.canonical(a,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(b,Set.of(),ClassReader.SKIP_DEBUG)),label);
  req(ExactClassComposition.methodParameters(a).equals(ExactClassComposition.methodParameters(b)),label+" parameters");}
 static Set<String> files(Path root)throws Exception{var s=new TreeSet<String>();try(var f=Files.walk(root)){for(Path p:f.filter(Files::isRegularFile).toList())s.add(root.relativize(p).toString().replace('\\','/'));}return s;}
 public static void main(String[] args)throws Exception{
 Path b=Path.of(args[1]),c=Path.of(args[2]);var names=files(b);req(names.equals(files(c))&&names.contains(C+".class"),"compiled set");
 try(ZipFile jar=new ZipFile(args[0])){
  var oldNames=new TreeSet<String>();jar.stream().filter(e->e.getName().equals(C+".class")||e.getName().startsWith(C+"$")&&e.getName().endsWith(".class")).forEach(e->oldNames.add(e.getName()));
  req(names.equals(oldNames),"native runtime classes exact "+names+" vs "+oldNames);
  for(String n:names){byte[] old=ExactClassComposition.read(jar,n),base=Files.readAllBytes(b.resolve(n)),next=Files.readAllBytes(c.resolve(n));
   same(old,base,"Stage680 native source preimage mismatch "+n);
   if(n.equals(C+".class")){req(Arrays.equals(strip(base),strip(next)),"unrelated runtime member change");
    req(ExactClassComposition.methodParameters(base).equals(ExactClassComposition.methodParameters(next)),"method signatures changed");
   }else same(base,next,"nested semantics changed");
   System.out.println("P121_STAGE696_CLASS "+n+" native="+ExactClassComposition.sha(old)+" baseline="+ExactClassComposition.sha(base)+" candidate="+ExactClassComposition.sha(next));
  }
 }
 System.out.println("P121_STAGE696_EXACT_PREIMAGE_AND_4_METHOD_SCOPE "+METHODS);
 }
}
