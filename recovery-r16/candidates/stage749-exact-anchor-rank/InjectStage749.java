import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

public final class InjectStage749 implements Opcodes {
 static final String P="org/powernukkitx/level/generator/ChunkGenerationManager";
 static final String H="org/powernukkitx/level/generator/ExactBarrierRank749";
 static final String S="org/powernukkitx/level/generator/ScopedViewReadinessPriority$Snapshot";
 static final String I="org/powernukkitx/level/generator/ScopedViewReadinessPriority";
 static final String C=P+"$Candidate", R=P+"$GenerationRequest";
 static final String LEVEL="org/powernukkitx/level/Level", LOCK="java/util/concurrent/locks/ReentrantLock";
 static final String INTER="(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;";
 static final String CHOOSE="(Ljava/util/List;L"+S+";L"+LEVEL+";L"+LOCK+";JI)Ljava/util/List;";
 static void req(boolean b,String m){ExactClassComposition.require(b,m);}
 public static void main(String[] args)throws Exception{
  req(args.length==2,"exact core and output directory");
  Path core=Path.of(args[0]);
  req(ExactClassComposition.sha(Files.readAllBytes(core)).equals("89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"),"core pin");
  byte[] old;try(var z=new ZipFile(core.toFile())){
   old=ExactClassComposition.read(z,P+".class");
   req(ExactClassComposition.sha(old).equals("af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35"),"manager pin");
   req(ExactClassComposition.sha(ExactClassComposition.read(z,"org/powernukkitx/level/generator/NearHolePriority.class")).equals("01c16d52b6fc946a12ceff823e33925222116f5c7db1eb3e7c84c46b997709d7"),"exact focus");
   req(ExactClassComposition.sha(ExactClassComposition.read(z,S+".class")).equals("c64a81fe235ece0ec74b3da8f360c6b1ed92697a32341539702c175e7919222c"),"exact snapshot");
   req(ExactClassComposition.sha(ExactClassComposition.read(z,I+".class")).equals("63c8123e2ef91dd38e9901045924ced2e34b188caf6ab0bbb17b5d09b05c4f4d"),"exact interleave");
  }
  var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);int[] counts=new int[5];
  Set<String> callers=new TreeSet<>();
  cr.accept(new ClassVisitor(ASM9,cw){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
    var mv=super.visitMethod(a,n,d,sig,e);
    if(!n.equals("refill")||!d.equals("()V")){
      return new MethodVisitor(ASM9,mv){
       boolean lockCall=false,monitor=false,caller=false;
       @Override public void visitInsn(int op){if(op==MONITORENTER||op==MONITOREXIT)monitor=true;super.visitInsn(op);}
       @Override public void visitMethodInsn(int op,String o,String m,String md,boolean itf){
        if(o.equals(P)&&m.equals("refill")&&md.equals("()V"))caller=true;
        if(o.equals(LOCK)&&(m.equals("lock")||m.equals("tryLock")))lockCall=true;
        super.visitMethodInsn(op,o,m,md,itf);
       }
       @Override public void visitEnd(){if(caller){callers.add(n+d);req(!lockCall&&!monitor&&(a&ACC_SYNCHRONIZED)==0,"refill caller lock drift");}super.visitEnd();}
      };
    }
    req((a&ACC_SYNCHRONIZED)==0,"refill monitor drift");counts[0]++;
    return new MethodVisitor(ASM9,mv){
      @Override public void visitCode(){super.visitCode();super.visitMethodInsn(INVOKESTATIC,H,"begin","()V",false);}
      @Override public void visitInsn(int op){req(op!=MONITORENTER&&op!=MONITOREXIT,"refill lock drift");super.visitInsn(op);}
      @Override public void visitFieldInsn(int op,String o,String name,String desc){
       super.visitFieldInsn(op,o,name,desc);
       if(op==PUTFIELD&&o.equals(R)&&name.equals("deferrals")&&desc.equals("I")){
        counts[3]++;super.visitVarInsn(ALOAD,11);super.visitMethodInsn(INVOKESTATIC,H,"deferred","(Ljava/lang/Object;)V",false);
       }
      }
      @Override public void visitMethodInsn(int op,String o,String m,String md,boolean itf){
       req(!(o.equals(LOCK)&&(m.equals("lock")||m.equals("tryLock"))),"refill queue lock drift");
       super.visitMethodInsn(op,o,m,md,itf);
       if(op==INVOKESTATIC&&o.equals(I)&&m.equals("interleave")&&md.equals(INTER)){
        counts[1]++;
        // Native stack has actual interleaved List. Exact frozen locals:
        // 9 live focused snapshot, 11 launch budget; queue lock field for explicit guard.
        super.visitVarInsn(ALOAD,9);super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,P,"level","L"+LEVEL+";");
        super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,P,"generationQueueLock","L"+LOCK+";");
        super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,P,"priorityOpportunities","J");
        super.visitVarInsn(ILOAD,11);super.visitMethodInsn(INVOKESTATIC,H,"choose",CHOOSE,false);
       }
       if(op==INVOKEVIRTUAL&&o.equals(P)&&m.equals("launch")&&md.equals("(L"+C+";)Z")){
        counts[2]++;super.visitInsn(DUP);super.visitVarInsn(ALOAD,10);super.visitInsn(SWAP);
        super.visitMethodInsn(INVOKESTATIC,H,"launched","(Ljava/lang/Object;Z)V",false);
       }
       if(op==INVOKEVIRTUAL&&o.equals(P)&&m.equals("pollPending")&&md.equals("()L"+R+";"))counts[4]++;
      }
    };
   }
  },0);
  req(Arrays.equals(counts,new int[]{1,1,1,1,1})&&callers.size()==1,"exact hook counts/caller "+Arrays.toString(counts)+callers);
  byte[] out=cw.toByteArray();var changed=ExactClassComposition.changed(old,out);
  req(changed.equals(Set.of("refill()V")),"method drift "+changed);
  req(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(out)),"parameter drift");
  Path dst=Path.of(args[1],P+".class");Files.createDirectories(dst.getParent());Files.write(dst,out);
  System.out.println("P121_STAGE749_EXACT_HOOK old="+ExactClassComposition.sha(old)+" new="+ExactClassComposition.sha(out)+" changes="+changed+" counts="+Arrays.toString(counts)+" callers="+callers);
 }
}
