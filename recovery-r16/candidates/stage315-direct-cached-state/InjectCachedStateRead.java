import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;import org.objectweb.asm.*;
public class InjectCachedStateRead {
 static final String MANAGER="org/powernukkitx/level/generator/object/BlockManager";
 static final String MAP="it/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap";
 static final String BLOCK="org/powernukkitx/block/Block",STATE="Lorg/powernukkitx/block/BlockState;";
 public static void main(String[] args)throws Exception{
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(MANAGER+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
  int[] found={0,0,0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public FieldVisitor visitField(int a,String n,String d,String sig,Object val){
    if(n.equals("caches")&&d.equals("L"+MAP+";"))found[0]++;
    return super.visitField(a,n,d,sig,val);
   }
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
    if(n.equals("hashXYZ")&&d.equals("(IIII)J"))found[1]++;
    if(n.equals("getExactCachedStateOrNull"))found[2]++;
    return super.visitMethod(a,n,d,sig,e);
   }
   @Override public void visitEnd(){
    if(found[0]!=1||found[1]!=1||found[2]!=0)throw new IllegalStateException("Unexpected exact BlockManager schema "+Arrays.toString(found));
    var v=super.visitMethod(Opcodes.ACC_PUBLIC|Opcodes.ACC_FINAL,"getExactCachedStateOrNull","(IIII)"+STATE,null,null);
    v.visitCode();v.visitVarInsn(Opcodes.ALOAD,0);v.visitFieldInsn(Opcodes.GETFIELD,MANAGER,"caches","L"+MAP+";");
    v.visitVarInsn(Opcodes.ALOAD,0);for(int i=1;i<=4;i++)v.visitVarInsn(Opcodes.ILOAD,i);
    v.visitMethodInsn(Opcodes.INVOKEVIRTUAL,MANAGER,"hashXYZ","(IIII)J",false);
    v.visitMethodInsn(Opcodes.INVOKEVIRTUAL,MAP,"get","(J)Ljava/lang/Object;",false);
    v.visitTypeInsn(Opcodes.CHECKCAST,BLOCK);v.visitInsn(Opcodes.DUP);
    Label exists=new Label();v.visitJumpInsn(Opcodes.IFNONNULL,exists);v.visitInsn(Opcodes.POP);v.visitInsn(Opcodes.ACONST_NULL);v.visitInsn(Opcodes.ARETURN);
    v.visitLabel(exists);v.visitMethodInsn(Opcodes.INVOKEVIRTUAL,BLOCK,"getBlockState","()"+STATE,false);v.visitInsn(Opcodes.ARETURN);v.visitMaxs(0,0);v.visitEnd();
    super.visitEnd();
   }
  },ClassReader.EXPAND_FRAMES);
  Path dest=Path.of(args[1]).resolve(MANAGER+".class");Files.createDirectories(dest.getParent());Files.write(dest,writer.toByteArray());
  System.out.println("P121_EXACT_CACHE_READ_METHOD originalClassSha="+sha+" added=1 no existing methods changed");
 }
}
