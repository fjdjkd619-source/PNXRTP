import java.nio.file.*;
import java.util.zip.*;
import java.security.*;
import java.util.HexFormat;
import org.objectweb.asm.*;

/** Exact frozen adapter projection method/callsite, preserves one thenRunAsync. */
public final class InjectState5Projection implements Opcodes {
 static final String P="org/powernukkitx/terra/crosschunk/finalize/PnxCrossChunkFinalizer",H="org/powernukkitx/terra/crosschunk/finalize/State5ProjectionTrace",POS="org/powernukkitx/terra/crosschunk/journal/ChunkPos",FUT="java/util/concurrent/CompletableFuture";
 static final String METHOD="(Lorg/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime;Lorg/powernukkitx/level/Level;Lorg/powernukkitx/level/format/IChunk;)L"+FUT+";";
 static final String CALL="(Ljava/lang/Runnable;Ljava/util/concurrent/Executor;)L"+FUT+";";
 static byte[] read(String jar)throws Exception{try(var z=new ZipFile(jar)){return z.getInputStream(java.util.Objects.requireNonNull(z.getEntry(P+".class"))).readAllBytes();}}
 public static void main(String[] args)throws Exception{
  byte[] nativeBytes=read(args[0]),old=read(args[1]);
  if(!java.util.Arrays.equals(nativeBytes,old))throw new IllegalStateException("Stage603 projection class not frozen native byte-equal");
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] counts=new int[4];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var base=super.visitMethod(a,n,d,sig,ex);
    if(!n.equals("projectTarget")||!d.equals(METHOD))return base;
    if((a&ACC_STATIC)==0)throw new IllegalStateException("Stage603 projectTarget must be static");
    counts[0]++;
    return new MethodVisitor(ASM9,base){
     boolean positionConstructed;
     @Override public void visitVarInsn(int op,int i){
      if(op==ASTORE&&i==3){if(!positionConstructed)throw new IllegalStateException("Stage603 position local not exact");counts[2]++;positionConstructed=false;}
      super.visitVarInsn(op,i);
     }
     @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      if(op==INVOKESPECIAL&&owner.equals(POS)&&name.equals("<init>")&&desc.equals("(II)V")){counts[1]++;positionConstructed=true;}
      if(op==INVOKEVIRTUAL&&owner.equals(FUT)&&name.equals("thenRunAsync")&&desc.equals(CALL)){
       if(counts[2]!=1)throw new IllegalStateException("Stage603 target local not assigned once");
       super.visitVarInsn(ALOAD,3);
       super.visitMethodInsn(INVOKESTATIC,H,"thenRunAsync","(L"+FUT+";Ljava/lang/Runnable;Ljava/util/concurrent/Executor;L"+POS+";)L"+FUT+";",false);counts[3]++;return;
      }
      super.visitMethodInsn(op,owner,name,desc,itf);
     }
    };
   }
  },0);
  if(!java.util.Arrays.equals(counts,new int[]{1,1,1,1}))throw new IllegalStateException("Stage603 exact projection anchors absent "+java.util.Arrays.toString(counts));
  Path dest=Path.of(args[2]).resolve(P+".class");Files.createDirectories(dest.getParent());Files.write(dest,writer.toByteArray());
  System.out.println("P121_STATE5_EXACT_PROJECTION native="+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old))+" calls=1,1,1,1");
 }
}
