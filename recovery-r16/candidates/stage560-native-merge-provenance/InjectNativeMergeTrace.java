import java.nio.file.*;import java.util.zip.*;import java.security.*;import java.util.*;import org.objectweb.asm.*;
public final class InjectNativeMergeTrace {
 static final String CLS="org/powernukkitx/level/generator/object/BlockManager";
 public static void main(String[] args)throws Exception{
  Path target=Path.of(args[1]).resolve(CLS+".class");byte[] old=Files.readAllBytes(target);
  var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] count={0},cached={0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var mv=super.visitMethod(a,n,d,s,e);if(n.equals("getExactCachedStateOrNull")&&d.equals("(IIII)Lorg/powernukkitx/block/BlockState;"))cached[0]++;
    if(!n.equals("merge")||!d.equals("(L"+CLS+";)V"))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitCode(){super.visitCode();count[0]++;super.visitVarInsn(Opcodes.ALOAD,1);super.visitMethodInsn(Opcodes.INVOKESTATIC,"org/powernukkitx/level/format/ProjectionMutationProbe","traceMerge","(L"+CLS+";)V",false);}};
   }
  },0);
  if(count[0]!=1||cached[0]!=1)throw new IllegalStateException("exact derived merge preimage mismatch "+count[0]+"/"+cached[0]);
  Path dest=Path.of(args[1]).resolve(CLS+".class");Files.createDirectories(dest.getParent());Files.write(dest,w.toByteArray());
  System.out.println("P121_NATIVE_MERGE_TRACE sha="+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old)));
 }
}
