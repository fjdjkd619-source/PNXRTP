import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
/** Exact frozen adapter stableId bytecode kept as private legacy method; optional wrapper. */
public final class InjectStablePlacementIdentity{
 public static void main(String[]args)throws Exception{
  final String K="org/powernukkitx/terra/crosschunk/journal/PlacementKey",H="org/powernukkitx/terra/crosschunk/journal/StablePlacementIdentity",D="()Ljava/lang/String;",OLD="pnx$stableIdLegacy";
  byte[] raw;try(var z=new ZipFile(args[0])){raw=z.getInputStream(z.getEntry(K+".class")).readAllBytes();}
  var reader=new ClassReader(raw);if(!reader.getClassName().equals(K)||!reader.getSuperName().equals("java/lang/Record"))throw new IllegalStateException("exact placement record class");
  var writer=new ClassWriter(reader,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] count={0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    if(name.equals(OLD))throw new IllegalStateException("legacy method collision");
    if(name.equals("stableId")&&desc.equals(D)){
     if((access&(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_ABSTRACT))!=Opcodes.ACC_PUBLIC)throw new IllegalStateException("stableId preimage access");
     count[0]++;return super.visitMethod((access&~Opcodes.ACC_PUBLIC)|Opcodes.ACC_PRIVATE|Opcodes.ACC_SYNTHETIC,OLD,desc,sig,ex);
    }
    return super.visitMethod(access,name,desc,sig,ex);
   }
   @Override public void visitEnd(){
    if(count[0]!=1)throw new IllegalStateException("stableId preimage count");
    var m=super.visitMethod(Opcodes.ACC_PUBLIC,"stableId",D,null,null);m.visitCode();
    Label fast=new Label(),ret=new Label();
    m.visitFieldInsn(Opcodes.GETSTATIC,H,"ENABLED","Z");m.visitJumpInsn(Opcodes.IFNE,fast);
    m.visitVarInsn(Opcodes.ALOAD,0);m.visitMethodInsn(Opcodes.INVOKESPECIAL,K,OLD,D,false);m.visitInsn(Opcodes.ARETURN);
    m.visitLabel(fast);m.visitVarInsn(Opcodes.ALOAD,0);m.visitMethodInsn(Opcodes.INVOKESTATIC,H,"compute","(L"+K+";)Ljava/lang/String;",false);m.visitVarInsn(Opcodes.ASTORE,1);
    m.visitMethodInsn(Opcodes.INVOKESTATIC,H,"shouldShadow","()Z",false);m.visitJumpInsn(Opcodes.IFEQ,ret);
    m.visitVarInsn(Opcodes.ALOAD,1);m.visitVarInsn(Opcodes.ALOAD,0);m.visitMethodInsn(Opcodes.INVOKESPECIAL,K,OLD,D,false);m.visitMethodInsn(Opcodes.INVOKESTATIC,H,"verify","(Ljava/lang/String;Ljava/lang/String;)V",false);
    m.visitLabel(ret);m.visitVarInsn(Opcodes.ALOAD,1);m.visitInsn(Opcodes.ARETURN);m.visitMaxs(0,0);m.visitEnd();super.visitEnd();
   }
  },ClassReader.EXPAND_FRAMES);
  Path p=Path.of(args[1]).resolve(K+".class");if(Files.exists(p))throw new IllegalStateException("unexpected prior key overlay");
  Files.createDirectories(p.getParent());Files.write(p,writer.toByteArray());
  System.out.printf("P121_PLACEMENT_IDENTITY_OVERLAY original=%s%n",HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)));
 }
}
