import java.nio.file.*;
import java.util.HexFormat;
import java.security.*;
import org.objectweb.asm.*;

/** Preserve exact native calls; only record entry, suspension and successful native state transition. */
public final class InjectSourceTrace implements Opcodes {
 static final String M="org/powernukkitx/level/generator/ChunkGenerationManager",H="org/powernukkitx/level/generator/SourceTrace",CH="org/powernukkitx/level/format/Chunk",TASK="org/powernukkitx/level/generator/ChunkGenerationTask",STATE="org/powernukkitx/level/generator/ChunkGenerationState",FUT="java/util/concurrent/CompletableFuture";
 static final String C="L"+CH+";",T="L"+TASK+";",S="L"+STATE+";",R="L"+M+"$GenerationRequest;";
 static final String PIN="dc959812b4fa0354ca1a03172094042ca6a35e15456975fbb481aa4850c5b52d";
 public static void main(String[] args)throws Exception{
  Path file=Path.of(args[0]).resolve(M+".class");byte[] old=Files.readAllBytes(file);
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!PIN.equals(sha))throw new IllegalStateException("Stage606 native manager preimage "+sha);
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] counts=new int[7];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var base=super.visitMethod(a,n,d,sig,ex);
    if(n.equals("refill")&&d.equals("()V")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitCode(){super.visitCode();super.visitMethodInsn(INVOKESTATIC,H,"resetPlan","()V",false);counts[4]++;}
      @Override public void visitInsn(int op){if(op==RETURN)super.visitMethodInsn(INVOKESTATIC,H,"resetPlan","()V",false);super.visitInsn(op);}
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       String p="org/powernukkitx/level/generator/ScopedViewReadinessPriority";
       if(op==INVOKEVIRTUAL&&owner.equals(p+"$Snapshot")&&name.equals("score")&&desc.equals("(IIII)I")){
        super.visitMethodInsn(INVOKESTATIC,H,"score","(L"+p+"$Snapshot;IIII)I",false);counts[5]++;return;
       }
       if(op==INVOKESTATIC&&owner.equals(p)&&name.equals("interleave")&&desc.equals("(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;")){
        super.visitMethodInsn(INVOKESTATIC,H,"interleave",desc,false);counts[6]++;return;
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
        super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKEVIRTUAL,M+"$Candidate","priority","()I",false);
        super.visitMethodInsn(INVOKESTATIC,H,"submit","(Ljava/lang/Object;"+C+T+"I)V",false);counts[3]++;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    if(n.equals("runTask")&&d.equals("("+R+C+T+")V")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitCode(){super.visitCode();super.visitVarInsn(ALOAD,2);super.visitVarInsn(ALOAD,3);super.visitMethodInsn(INVOKESTATIC,H,"entry","("+C+T+")V",false);counts[0]++;}
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&owner.equals(FUT)&&name.equals("isDone")&&desc.equals("()Z")){
        super.visitVarInsn(ALOAD,2);super.visitVarInsn(ALOAD,3);super.visitMethodInsn(INVOKESTATIC,H,"isDone","(L"+FUT+";"+C+T+")Z",false);counts[1]++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    if(n.equals("finishTaskExecution")&&d.equals("("+R+C+T+S+"Ljava/lang/Throwable;Z)V")){
     return new MethodVisitor(ASM9,base){
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&owner.equals(CH)&&name.equals("compareAndSetGenerationState")&&desc.equals("("+S+S+")Z")){
        super.visitMethodInsn(INVOKESTATIC,H,"stateCAS","("+C+S+S+")Z",false);counts[2]++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    return base;
   }
  },0);
  if(!java.util.Arrays.equals(counts,new int[]{1,1,3,1,1,1,1}))throw new IllegalStateException("Stage606 exact core anchors absent "+java.util.Arrays.toString(counts));
  Files.write(file,writer.toByteArray());
  System.out.println("P121_SOURCE_EXACT_CORE preimage="+sha+" calls=1,1,3,1,1,1,1");
 }
}
