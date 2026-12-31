import java.nio.file.*;import java.security.*;import java.util.*;import java.util.zip.*;import org.objectweb.asm.*;
/** One audited native submitCompletion callsite. The Runnable body is unchanged. */
public final class InjectCompletionDispatch {
 static final String M="org/powernukkitx/level/generator/ChunkGenerationManager";
 static final String H="org/powernukkitx/level/generator/CompletionDispatch";
 static final String CH="org/powernukkitx/level/format/Chunk";
 public static void main(String[] args)throws Exception{
  Path f=Path.of(args[0]).resolve(M+".class");byte[] old=Files.readAllBytes(f);
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals(args[1]))throw new IllegalStateException("Completion manager preimage "+sha);
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] count={0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] exceptions){
    MethodVisitor v=super.visitMethod(access,name,desc,signature,exceptions);
    if(!name.equals("submitCompletion")||!desc.equals("(L"+M+"$GenerationRequest;L"+CH+";)V"))return v;
    return new MethodVisitor(Opcodes.ASM9,v){
     @Override public void visitMethodInsn(int opcode,String owner,String n,String d,boolean itf){
      if(opcode==Opcodes.INVOKEVIRTUAL&&owner.equals("java/util/concurrent/ForkJoinPool")&&n.equals("execute")&&d.equals("(Ljava/lang/Runnable;)V")){
       super.visitVarInsn(Opcodes.ALOAD,2);
       super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"submit","(Ljava/util/concurrent/ForkJoinPool;Ljava/lang/Runnable;L"+CH+";)V",false);count[0]++;
      }else super.visitMethodInsn(opcode,owner,n,d,itf);
     }
    };
   }
  },0);
  if(count[0]!=1)throw new IllegalStateException("Expected exactly one completion executor call "+count[0]);
  Files.write(f,writer.toByteArray());System.out.println("P121_COMPLETION_EXACT_INJECTION "+sha);
 }
}
