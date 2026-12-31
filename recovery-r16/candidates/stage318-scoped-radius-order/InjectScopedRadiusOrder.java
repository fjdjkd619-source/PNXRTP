import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
/** The native union geometry already tests tick square and visible circle independently.
 * Remove only the erroneous fallback for visible > tick, while preserving bounds. */
public class InjectScopedRadiusOrder {
 public static void main(String[] args)throws Exception{
  String pcm="org/powernukkitx/level/PlayerChunkManager";
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(pcm+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("d89d44a5ad01eb88cc119e3a091350bb34193d440f83c3980d03a02ff535b626"))throw new IllegalStateException("Exact publisher preimage mismatch "+sha);
  int[] count={0};var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public MethodVisitor visitMethod(int access,String name,String descriptor,String signature,String[] exceptions){
    var v=super.visitMethod(access,name,descriptor,signature,exceptions);
    if(!name.equals("scopedViewCeiling")||!descriptor.equals("(IIII)I"))return v;
    return new MethodVisitor(Opcodes.ASM9,v){
     @Override public void visitJumpInsn(int op,Label label){
      if(op==Opcodes.IF_ICMPGE){
       // Original bci 11: if tick >= visible goto actual union calculation.
       // The prior guard already rejects negative visible and tick >12.
       // Also reject negative tick and visible >12 rather than bounding by order.
       super.visitInsn(Opcodes.POP2);
       Label fallback=new Label();
       super.visitVarInsn(Opcodes.ILOAD,3);super.visitJumpInsn(Opcodes.IFLT,fallback);
       super.visitVarInsn(Opcodes.ILOAD,2);super.visitIntInsn(Opcodes.BIPUSH,12);super.visitJumpInsn(Opcodes.IF_ICMPLE,label);
       super.visitLabel(fallback);count[0]++;
      }else super.visitJumpInsn(op,label);
     }
    };
   }
  },ClassReader.EXPAND_FRAMES);
  if(count[0]!=1)throw new IllegalStateException("Unexpected scoped radius jump count "+count[0]);
  Path out=Path.of(args[1]).resolve(pcm+".class");Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());
  System.out.println("P121_SCOPED_RADIUS_ORDER_EXACT_PATCH "+sha+" count=1");
 }
}
