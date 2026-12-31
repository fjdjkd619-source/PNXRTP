import java.nio.file.*;import java.util.*;import java.util.zip.*;import org.objectweb.asm.*;
public final class InjectSafeInitialCohort {
 public static void main(String[] args)throws Exception{
  String name="org/powernukkitx/Player";byte[] original;try(var zip=new ZipFile(args[0])){original=zip.getInputStream(zip.getEntry(name+".class")).readAllBytes();}
  var r=new ClassReader(original);var w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] methods={0},returns={0};var fields=new HashSet<String>();
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] ex){
    var mv=super.visitMethod(a,n,d,s,ex);
    if(!n.equals("isInitialSpawnReady")||!d.equals("()Z"))return mv;
    methods[0]++;
    return new MethodVisitor(Opcodes.ASM9,mv){
     @Override public void visitFieldInsn(int op,String owner,String name,String desc){if(op==Opcodes.GETFIELD&&owner.equals("org/powernukkitx/Player"))fields.add(name);super.visitFieldInsn(op,owner,name,desc);}
     @Override public void visitInsn(int op){
      if(op==Opcodes.IRETURN){
       returns[0]++;Label originalTrue=new Label();
       super.visitInsn(Opcodes.DUP);super.visitJumpInsn(Opcodes.IFNE,originalTrue);
       super.visitInsn(Opcodes.POP);super.visitVarInsn(Opcodes.ALOAD,0);
       super.visitMethodInsn(Opcodes.INVOKESTATIC,"org/powernukkitx/SafeInitialCohort","ready","(Lorg/powernukkitx/Player;)Z",false);
       super.visitLabel(originalTrue);
      }
      super.visitInsn(op);
     }
    };
   }
  },0);
  if(methods[0]!=1||returns[0]!=1||!fields.containsAll(Set.of("loggedIn","spawned","initialRespawnReady","chunkLoadCount","spawnThreshold")))throw new IllegalStateException("exact native spawn readiness shape changed "+methods[0]+"/"+returns[0]+" "+fields);
  Path out=Path.of(args[1]).resolve(name+".class");Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());System.out.println("P121_SAFE_COHORT_EXACT_INJECTION threshold original retained");
 }
}
