import java.nio.file.*;
import java.util.HexFormat;
import java.security.*;
import org.objectweb.asm.*;

/** Exact pinned manager. Only retain current-refill closing cohort state0/state2 score and actual post-CAS submit lane. */
public final class InjectReadyControl implements Opcodes {
 static final String M="org/powernukkitx/level/generator/ChunkGenerationManager",H="org/powernukkitx/level/generator/ExactLightingTrace",CH="org/powernukkitx/level/format/Chunk",TASK="org/powernukkitx/level/generator/ChunkGenerationTask",STATE="org/powernukkitx/level/generator/ChunkGenerationState",FUT="java/util/concurrent/CompletableFuture";
 static final String C="L"+CH+";",T="L"+TASK+";",S="L"+STATE+";",R="L"+M+"$GenerationRequest;";
 static final String N="org/powernukkitx/level/generator/LastNeighborTrace",L="Lorg/powernukkitx/level/Level;",LM="org/powernukkitx/level/lighting/InitialLightingManager";
 static int lightingCalls, controlSubmitCalls, generationWorkerReturns, generationWorkerMethods;
 static final String RC="org/powernukkitx/level/generator/ReadyControl";
 static final String PIN="dc959812b4fa0354ca1a03172094042ca6a35e15456975fbb481aa4850c5b52d";
 public static void main(String[] args)throws Exception{
  Path file=Path.of(args[0]).resolve(M+".class");byte[] old=Files.readAllBytes(file);
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!PIN.equals(sha))throw new IllegalStateException("Stage625 native manager preimage "+sha);
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] counts=new int[9];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var base=super.visitMethod(a,n,d,sig,ex);

    if(n.equals("schedule")&&d.equals("()V")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&owner.equals("java/util/concurrent/ForkJoinPool")&&name.equals("execute")&&desc.equals("(Ljava/lang/Runnable;)V")){
        super.visitMethodInsn(INVOKESTATIC,RC,"execute","(Ljava/util/concurrent/ForkJoinPool;Ljava/lang/Runnable;)V",false);controlSubmitCalls++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    if(n.equals("isGenerationWorker")&&d.equals("()Z")){
     generationWorkerMethods++;
     return new MethodVisitor(ASM9,base){
      @Override public void visitInsn(int op){
       if(op==IRETURN){
        super.visitVarInsn(ALOAD,0);
        super.visitFieldInsn(GETFIELD,M,"executor","Ljava/util/concurrent/ForkJoinPool;");
        super.visitMethodInsn(INVOKESTATIC,RC,"generationWorker","(ZLjava/util/concurrent/ForkJoinPool;)Z",false);generationWorkerReturns++;
       }
       super.visitInsn(op);
      }
     };
    }
    if(n.equals("refill")&&d.equals("()V")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitCode(){super.visitCode();super.visitMethodInsn(INVOKESTATIC,H,"resetPlan","()V",false);counts[0]++;}
      @Override public void visitInsn(int op){if(op==RETURN)super.visitMethodInsn(INVOKESTATIC,H,"resetPlan","()V",false);super.visitInsn(op);}
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       String p="org/powernukkitx/level/generator/ScopedViewReadinessPriority";
       if(op==INVOKEVIRTUAL&&owner.equals(p+"$Snapshot")&&name.equals("score")&&desc.equals("(IIII)I")){
        super.visitMethodInsn(INVOKESTATIC,H,"score","(L"+p+"$Snapshot;IIII)I",false);counts[1]++;return;
       }
       if(op==INVOKESTATIC&&owner.equals(p)&&name.equals("interleave")&&desc.equals("(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;")){
        super.visitMethodInsn(INVOKESTATIC,H,"interleave",desc,false);counts[2]++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    if(n.equals("launch")&&d.equals("(L"+M+"$Candidate;)Z")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&owner.equals("java/util/concurrent/ForkJoinPool")&&name.equals("execute")&&desc.equals("(Ljava/lang/Runnable;)V")){
        super.visitVarInsn(ALOAD,1);
        super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKEVIRTUAL,M+"$Candidate","chunk","()"+C,false);
        super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKEVIRTUAL,M+"$Candidate","task","()"+T,false);
        super.visitMethodInsn(INVOKESTATIC,H,"submit","(Ljava/lang/Object;"+C+T+")V",false);counts[3]++;
        super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKEVIRTUAL,M+"$Candidate","chunk","()"+C,false);
        super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKEVIRTUAL,M+"$Candidate","task","()"+T,false);
        super.visitMethodInsn(INVOKESTATIC,N,"dispatch","("+C+T+")V",false);counts[4]++;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    if(n.equals("reevaluateAround")&&d.equals("(II)V")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(owner.equals(M)&&name.equals("schedule")&&desc.equals("()V")){
        super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,M,"level",L);
        super.visitVarInsn(ILOAD,1);super.visitVarInsn(ILOAD,2);
        super.visitMethodInsn(INVOKESTATIC,N,"wake","("+L+"II)V",false);counts[5]++;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    if(n.equals("dependenciesSatisfied")&&d.equals("("+C+S+")Z")){
     counts[6]++;
     return new MethodVisitor(ASM9,base){
      @Override public void visitInsn(int op){
       if(op==IRETURN){
        super.visitInsn(DUP);super.visitVarInsn(ALOAD,1);super.visitVarInsn(ALOAD,2);
        super.visitMethodInsn(INVOKESTATIC,N,"recheck","(Z"+C+S+")V",false);counts[7]++;
       }
       super.visitInsn(op);
      }
     };
    }
    if(n.equals("runTask")&&d.equals("("+R+C+T+")V")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitCode(){super.visitCode();super.visitVarInsn(ALOAD,2);super.visitVarInsn(ALOAD,3);
       super.visitMethodInsn(INVOKESTATIC,N,"worker","("+C+T+")V",false);counts[8]++;}
     };
    }
    if(n.equals("executeTaskAsync")&&d.equals("("+C+T+")Ljava/util/concurrent/CompletableFuture;")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&owner.equals(LM)&&name.equals("process")&&desc.equals("("+C+")Z")){
        super.visitMethodInsn(INVOKESTATIC,N,"lighting","(L"+LM+";"+C+")Z",false);lightingCalls++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    return base;
   }
  },0);
  if(counts[0]!=1||counts[1]!=1||counts[2]!=1||counts[3]!=1||counts[4]!=1||counts[5]!=1||counts[6]!=1||counts[7]<1||counts[8]!=1||lightingCalls!=1||controlSubmitCalls!=1||generationWorkerMethods!=1||generationWorkerReturns!=1)throw new IllegalStateException("Stage625 exact core anchors absent "+java.util.Arrays.toString(counts));
  Files.write(file,writer.toByteArray());
  System.out.println("P121_READY_CONTROL_EXACT_CORE preimage="+sha+" calls="+java.util.Arrays.toString(counts)+" lighting="+lightingCalls+" controlSubmit="+controlSubmitCalls+" generationWorker="+generationWorkerMethods+","+generationWorkerReturns);
 }
}
