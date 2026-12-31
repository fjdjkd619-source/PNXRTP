import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
/** Exact PCM scoped geometry return hook, no retention/reference count mutation. */
public class InjectPlayerViewCeiling {
 static final String C="org/powernukkitx/level/PlayerChunkManager",H="org/powernukkitx/level/generator/ScopedExplicitViewDemand";
 public static void main(String[]args)throws Exception{
  byte[] orig;try(var z=new ZipFile(args[0])){orig=z.getInputStream(z.getEntry(C+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(orig));
  if(!sha.equals("d89d44a5ad01eb88cc119e3a091350bb34193d440f83c3980d03a02ff535b626"))throw new IllegalStateException("exact PCM "+sha);
  var r=new ClassReader(orig);var w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] counts={0,0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var v=super.visitMethod(a,n,d,s,e);
    if(!n.equals("scopedViewCeiling")||!d.equals("(IIII)I"))return v;
    counts[0]++;
    return new MethodVisitor(Opcodes.ASM9,v){
     @Override public void visitInsn(int op){
      if(op==Opcodes.IRETURN){
       for(int i=0;i<4;i++)super.visitVarInsn(Opcodes.ILOAD,i);
       super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"playerCeiling","(IIIII)I",false);counts[1]++;
      }
      super.visitInsn(op);
     }
    };
   }
  },ClassReader.EXPAND_FRAMES);
  if(counts[0]!=1||counts[1]!=4)throw new IllegalStateException("unexpected scoped return sites "+Arrays.toString(counts));
  Path dst=Path.of(args[1]).resolve(C+".class");Files.createDirectories(dst.getParent());Files.write(dst,w.toByteArray());
  System.out.println("P121_PLAYER_VIEW_RETENTION_PATCH "+sha+" "+Arrays.toString(counts));
 }
}
