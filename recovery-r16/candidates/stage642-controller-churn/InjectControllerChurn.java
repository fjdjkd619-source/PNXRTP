import java.nio.file.*;
import java.util.HexFormat;
import java.security.*;
import org.objectweb.asm.*;

/** Stage638 exact actual bytecode preimage observed on both seeds; diagnostic insertion only. */
public final class InjectControllerChurn implements Opcodes {
 static final String M="org/powernukkitx/level/generator/ChunkGenerationManager", H="org/powernukkitx/level/generator/ControllerChurnTrace";
 static final String A="java/util/concurrent/atomic/AtomicInteger", B="java/util/concurrent/atomic/AtomicBoolean";
 static final String PIN="72612c7f5f41400241ea093e6d04e6c9a68f2ed836a9365bfd14e599a0fe312d";
 public static void main(String[] args)throws Exception{
  Path file=Path.of(args[0]).resolve(M+".class");byte[] old=Files.readAllBytes(file);
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!PIN.equals(sha))throw new IllegalStateException("Stage638 exact controller preimage "+sha);
  ClassReader reader=new ClassReader(old);ClassWriter writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
  // run entry/return, refill entry/return, first actual active/pending tests,
  // poll/launch/drive, self wake, removed dirty centers, stable checks,
  // actual enqueue increment, schedule entry/CAS/typed origin, dirty adds.
  int[] c=new int[17];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    MethodVisitor base=super.visitMethod(a,n,d,sig,ex);
    if(base==null)return null;
    boolean run=n.equals("runScheduler")&&d.equals("()V"), refill=n.equals("refill")&&d.equals("()V"),
     reeval=n.equals("processReevaluations")&&d.equals("()V"), enqueue=n.equals("enqueueLocked")&&d.equals("(L"+M+"$GenerationRequest;)V"),
     schedule=n.equals("schedule")&&d.equals("()V"), around=n.equals("reevaluateAround")&&d.equals("(II)V");
    return new MethodVisitor(ASM9,base){
     String field;
     boolean activeSeen,pendingSeen;
     void hook(String name,String desc){super.visitMethodInsn(INVOKESTATIC,H,name,desc,false);}
     @Override public void visitCode(){
      super.visitCode();
      if(run){hook("runBegin","()V");c[0]++;}
      if(refill){super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,M,"refillLowWater","I");hook("refillBegin","(I)V");c[2]++;}
      if(schedule){hook("call","()V");c[13]++;}
     }
     @Override public void visitFieldInsn(int op,String owner,String name,String desc){
      field=op==GETFIELD&&owner.equals(M)?name:null;
      super.visitFieldInsn(op,owner,name,desc);
     }
     @Override public void visitInsn(int op){
      if(op==RETURN&&run){hook("runEnd","()V");c[1]++;}
      if(op==RETURN&&refill){hook("refillEnd","()V");c[3]++;}
      super.visitInsn(op);
     }
     @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      if(owner.equals(M)&&name.equals("schedule")&&desc.equals("()V")){
       super.visitLdcInsn(n);hook("origin","(Ljava/lang/String;)V");c[15]++;
      }
      if(refill&&owner.equals(M)&&name.equals("driveDependencies")&&desc.equals("(Lorg/powernukkitx/level/format/Chunk;)V")){
       hook("drove","()V");c[8]++;
      }
      if(reeval&&owner.equals(M)&&name.equals("tryEnqueueStableState")&&desc.equals("(Lorg/powernukkitx/level/format/Chunk;)V")){
       hook("stable","()V");c[11]++;
      }
      super.visitMethodInsn(op,owner,name,desc,itf);
      if(refill&&owner.equals(A)&&name.equals("get")&&desc.equals("()I")){
       if(!activeSeen&&"inFlight".equals(field)){super.visitInsn(DUP);hook("active","(I)V");c[4]++;activeSeen=true;}
       if(!pendingSeen&&"pendingCount".equals(field)){super.visitInsn(DUP);hook("pending","(I)V");c[5]++;pendingSeen=true;}
      }
      if(refill&&owner.equals(M)&&name.equals("pollPending")&&desc.equals("()L"+M+"$GenerationRequest;")){
       super.visitInsn(DUP);hook("polled","(Ljava/lang/Object;)V");c[6]++;
      }
      if(refill&&owner.equals(M)&&name.equals("launch")&&desc.equals("(L"+M+"$Candidate;)Z")){
       super.visitInsn(DUP);hook("launched","(Z)V");c[7]++;
      }
      if(refill&&owner.equals(B)&&name.equals("set")&&desc.equals("(Z)V")&&"schedulerRequested".equals(field)){hook("selfWake","()V");c[9]++;}
      if(reeval&&name.equals("remove")&&desc.equals("(Ljava/lang/Object;)Z")&&"dirtyCenters".equals(field)){
       super.visitInsn(DUP);hook("removed","(Z)V");c[10]++;
      }
      if(enqueue&&owner.equals(A)&&name.equals("incrementAndGet")&&desc.equals("()I")&&"pendingCount".equals(field)){
       hook("enqueued","()V");c[12]++;
      }
      if(schedule&&owner.equals(B)&&name.equals("compareAndSet")&&desc.equals("(ZZ)Z")&&"schedulerRunning".equals(field)){
       super.visitInsn(DUP);hook("acquired","(Z)V");c[14]++;
      }
      if(around&&name.equals("add")&&desc.equals("(Ljava/lang/Object;)Z")){
       super.visitInsn(DUP);hook("dirtyAdd","(Z)V");c[16]++;
      }
      field=null;
     }
    };
   }
  },0);
  if(c[0]!=1||c[1]<1||c[2]!=1||c[3]<1||c[4]!=1||c[5]!=1||c[6]<1||c[7]<1||c[8]<1||c[9]!=1||c[10]!=1||c[11]!=1||c[12]!=1||c[13]!=1||c[14]!=1||c[15]<1||c[16]!=1)
   throw new IllegalStateException("Stage642 native controller anchors "+java.util.Arrays.toString(c));
  Files.write(file,writer.toByteArray());
  System.out.println("P121_CONTROLLER_CHURN_EXACT_CORE preimage="+sha+" calls="+java.util.Arrays.toString(c));
 }
}
