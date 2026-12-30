import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
/** Exact P121 class preimage bytecode experiment, not a production source replacement.
 * No method or stage control changed; only annotate the actual per-refill hint snapshot. */
public class InjectCertifiedPriority {
 static final String MANAGER="org/powernukkitx/level/generator/ChunkGenerationManager";
 static final String PRIORITY="org/powernukkitx/level/generator/ScopedViewReadinessPriority";
 static final String SNAP="L"+PRIORITY+"$Snapshot;";
 static final String GEN="Lorg/powernukkitx/level/generator/Generator;",LEVEL="Lorg/powernukkitx/level/Level;";
 public static void main(String[] args)throws Exception{
 byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(MANAGER+".class")).readAllBytes();}
 String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
 if(!sha.equals(args[2]))throw new IllegalStateException("wrong exact class preimage "+sha);
 int[] patched={0};var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
 reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
 @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){var m=super.visitMethod(a,n,d,s,e);if(!n.equals("refill")||!d.equals("()V"))return m;
 return new MethodVisitor(Opcodes.ASM9,m){
 @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
 super.visitMethodInsn(op,owner,name,desc,itf);
 if(op==Opcodes.INVOKEVIRTUAL&&owner.equals(PRIORITY)&&name.equals("live")&&desc.equals("(JLjava/util/function/LongPredicate;)"+SNAP)){
  ++patched[0];super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,MANAGER,"generator",GEN);
  super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,MANAGER,"level",LEVEL);
  super.visitMethodInsn(Opcodes.INVOKESTATIC,PRIORITY,"withExactSources","("+SNAP+GEN+LEVEL+")"+SNAP,false);
 }
 }};}},0);
 if(patched[0]!=1)throw new IllegalStateException("expected exactly one hint snapshot call, got "+patched[0]);
 Path dest=Path.of(args[1]).resolve(MANAGER+".class");Files.createDirectories(dest.getParent());Files.write(dest,writer.toByteArray());
 System.out.println("EXACT_P121_PRIORITY_CALLSITE_PATCHED "+sha+" count=1");
 }
}
