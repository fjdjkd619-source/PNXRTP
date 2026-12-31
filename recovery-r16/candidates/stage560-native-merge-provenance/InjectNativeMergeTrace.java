import java.nio.file.*;import java.util.zip.*;import java.security.*;import java.util.*;import org.objectweb.asm.*;
public final class InjectNativeMergeTrace {
 static final String CLS="org/powernukkitx/level/generator/object/BlockManager";
 public static void main(String[] args)throws Exception{
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(CLS+".class")).readAllBytes();}
  var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] count={0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var mv=super.visitMethod(a,n,d,s,e);
    if(!n.equals("merge")||!d.equals("(L"+CLS+";)V"))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitCode(){super.visitCode();count[0]++;super.visitVarInsn(Opcodes.ALOAD,1);super.visitMethodInsn(Opcodes.INVOKESTATIC,"org/powernukkitx/level/format/ProjectionMutationProbe","traceMerge","(L"+CLS+";)V",false);}};
   }
  },0);
  if(count[0]!=1)throw new IllegalStateException("exact merge preimage mismatch");
  Path dest=Path.of(args[1]).resolve(CLS+".class");Files.createDirectories(dest.getParent());Files.write(dest,w.toByteArray());
  System.out.println("P121_NATIVE_MERGE_TRACE sha="+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old)));
 }
}
