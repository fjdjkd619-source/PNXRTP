import java.nio.file.*;
import java.util.HexFormat;
import java.security.*;
import org.objectweb.asm.*;

/** Exact Stage638 manager preimage, one native schedule() CAS only. */
public final class InjectScheduleReadBeforeCas implements Opcodes {
 static final String M="org/powernukkitx/level/generator/ChunkGenerationManager", H="org/powernukkitx/level/generator/ScheduleReadBeforeCas";
 static final String B="java/util/concurrent/atomic/AtomicBoolean", PIN="72612c7f5f41400241ea093e6d04e6c9a68f2ed836a9365bfd14e599a0fe312d";
 public static void main(String[] args)throws Exception{
  Path file=Path.of(args[0]).resolve(M+".class");byte[] old=Files.readAllBytes(file);
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!PIN.equals(sha))throw new IllegalStateException("Stage638 exact controller preimage "+sha);
  ClassReader reader=new ClassReader(old);ClassWriter writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
  int[] c=new int[3];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    MethodVisitor base=super.visitMethod(a,n,d,sig,ex);
    if(!n.equals("schedule")||!d.equals("()V"))return base;
    c[0]++;
    return new MethodVisitor(ASM9,base){
     String field;
     @Override public void visitFieldInsn(int op,String owner,String name,String desc){
      field=op==GETFIELD&&owner.equals(M)?name:null;
      super.visitFieldInsn(op,owner,name,desc);
     }
     @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      if(op==INVOKEVIRTUAL&&owner.equals(B)&&name.equals("set")&&desc.equals("(Z)V")&&"schedulerRequested".equals(field)){
       c[1]++; // only observe native prior wake, do not change instruction
      }
      if(op==INVOKEVIRTUAL&&owner.equals(B)&&name.equals("compareAndSet")&&desc.equals("(ZZ)Z")&&"schedulerRunning".equals(field)){
       if(c[1]!=1)throw new IllegalStateException("native requested wake not seen before CAS");
       super.visitMethodInsn(INVOKESTATIC,H,"acquire","(L"+B+";ZZ)Z",false);c[2]++;
      }else super.visitMethodInsn(op,owner,name,desc,itf);
      field=null;
     }
    };
   }
  },0);
  if(!java.util.Arrays.equals(c,new int[]{1,1,1}))throw new IllegalStateException("Stage650 native schedule anchors "+java.util.Arrays.toString(c));
  Files.write(file,writer.toByteArray());
  System.out.println("P121_SCHEDULE_READ_CAS_EXACT_CORE preimage="+sha+" calls="+java.util.Arrays.toString(c));
 }
}
