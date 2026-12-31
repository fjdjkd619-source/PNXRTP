import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
/** Pinned fixture core only. Insert a stack-neutral count selector into the single compute-pool call. */
public final class InjectComputeParallelism {
 static final String C="org/powernukkitx/Server",U="org/powernukkitx/utils/Utils",H="org/powernukkitx/level/generator/FixtureComputeParallelism";
 public static void main(String[]args)throws Exception{
  byte[] orig;try(var z=new ZipFile(args[0])){orig=z.getInputStream(z.getEntry(C+".class")).readAllBytes();}
  var reader=new ClassReader(orig);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] counts={0,0,0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var v=super.visitMethod(a,n,d,s,e);
    if(!n.equals("<init>"))return v;
    return new MethodVisitor(Opcodes.ASM9,v){
     @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       super.visitMethodInsn(op,owner,name,desc,itf);
       if(op==Opcodes.INVOKESTATIC&&owner.equals(U)&&name.equals("backgroundPoolThreads")&&desc.equals("(Z)I")){
         counts[0]++;super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"choose","(I)I",false);
       }
       if(op==Opcodes.INVOKESPECIAL&&owner.equals("java/util/concurrent/ForkJoinPool")&&name.equals("<init>")&&desc.equals("(ILjava/util/concurrent/ForkJoinPool$ForkJoinWorkerThreadFactory;Ljava/lang/Thread$UncaughtExceptionHandler;Z)V"))counts[1]++;
     }
     @Override public void visitFieldInsn(int op,String owner,String name,String desc){
       if(op==Opcodes.PUTFIELD&&owner.equals(C)&&name.equals("computeThreadPool")&&desc.equals("Ljava/util/concurrent/ForkJoinPool;"))counts[2]++;
       super.visitFieldInsn(op,owner,name,desc);
     }
    };
   }
  },0);
  if(!Arrays.equals(counts,new int[]{1,1,1}))throw new IllegalStateException("unexpected constructor sites "+Arrays.toString(counts));
  Path out=Path.of(args[1],C+".class");Files.createDirectories(out.getParent());Files.write(out,writer.toByteArray());
  System.out.printf("P121_COMPUTE_PATCH preimage=%s sites=%s%n",HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(orig)),Arrays.toString(counts));
 }
}
