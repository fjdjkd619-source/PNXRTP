import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
public class InjectPublisherWindow {
 static final String PCM="org/powernukkitx/level/PlayerChunkManager",HELPER="org/powernukkitx/level/ScopedPublisherWindow";
 static final String PLAYER="Lorg/powernukkitx/Player;",SET="Lit/unimi/dsi/fastutil/longs/LongOpenHashSet;",MAP="Lit/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap;",ROLES="Lit/unimi/dsi/fastutil/longs/Long2IntOpenHashMap;";
 static void field(MethodVisitor v,String name,String desc){v.visitVarInsn(Opcodes.ALOAD,0);v.visitFieldInsn(Opcodes.GETFIELD,PCM,name,desc);}
 public static void main(String[] args)throws Exception{
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(PCM+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("d89d44a5ad01eb88cc119e3a091350bb34193d440f83c3980d03a02ff535b626"))throw new IllegalStateException("Exact publisher preimage mismatch "+sha);
  int[] counts={0,0,0};var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
    @Override public MethodVisitor visitMethod(int access,String n,String d,String signature,String[] exceptions){
      MethodVisitor raw=super.visitMethod(access,n,d,signature,exceptions);
      boolean view=n.equals("updateServerViewChunks")&&d.equals("(IIZ)V"),load=n.equals("loadQueuedChunks")&&d.equals("(Z)V");
      if(!view&&!load)return raw;
      return new MethodVisitor(Opcodes.ASM9,raw){
        Label lastGoto;
        @Override public void visitJumpInsn(int op,Label label){if(op==Opcodes.GOTO)lastGoto=label;super.visitJumpInsn(op,label);}
        @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
          if(load&&owner.equals("org/powernukkitx/event/player/PlayerPreChunkRequestEvent")&&name.equals("getHandlers")){
            if(lastGoto==null)throw new IllegalStateException("Original native defer loop target missing");
            // Exact preimage: immediately previous GOTO is native new-load-budget requeue.
            Label proceed=new Label();field(raw,"player",PLAYER);raw.visitVarInsn(Opcodes.LLOAD,5);field(raw,"inFlightChunks",SET);field(raw,"chunkLoadingQueue",MAP);
            raw.visitMethodInsn(Opcodes.INVOKESTATIC,HELPER,"defer","("+PLAYER+"J"+SET+MAP+")Z",false);
            raw.visitJumpInsn(Opcodes.IFEQ,proceed);
            raw.visitVarInsn(Opcodes.ALOAD,2);raw.visitVarInsn(Opcodes.LLOAD,5);
            raw.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"it/unimi/dsi/fastutil/longs/LongOpenHashSet","add","(J)Z",false);raw.visitInsn(Opcodes.POP);raw.visitJumpInsn(Opcodes.GOTO,lastGoto);raw.visitLabel(proceed);counts[1]++;
          }
          if(load&&owner.equals("org/powernukkitx/level/Level")&&name.equals("getChunkAsync")&&desc.equals("(II)Ljava/util/concurrent/CompletableFuture;")){
            field(raw,"player",PLAYER);raw.visitVarInsn(Opcodes.LLOAD,5);field(raw,"scopedViewRoles",ROLES);
            raw.visitMethodInsn(Opcodes.INVOKESTATIC,HELPER,"promote","("+PLAYER+"J"+ROLES+")V",false);counts[2]++;
          }
          super.visitMethodInsn(op,owner,name,desc,itf);
          if(view&&owner.equals(PCM)&&name.equals("scopedViewCeiling")&&desc.equals("(IIII)I")){
            raw.visitVarInsn(Opcodes.LLOAD,9);for(int i:new int[]{1,2,5,6})raw.visitVarInsn(Opcodes.ILOAD,i);
            field(raw,"sentChunks",SET);field(raw,"inFlightChunks",SET);field(raw,"chunkLoadingQueue",MAP);
            raw.visitMethodInsn(Opcodes.INVOKESTATIC,HELPER,"ceiling","(IJIIII"+SET+SET+MAP+")I",false);counts[0]++;
          }
        }
      };
    }
  },ClassReader.EXPAND_FRAMES);
  if(counts[0]!=1||counts[1]!=1||counts[2]!=1)throw new IllegalStateException("Unexpected publisher callsites "+Arrays.toString(counts));
  Path file=Path.of(args[1]).resolve(PCM+".class");Files.createDirectories(file.getParent());Files.write(file,writer.toByteArray());
  System.out.printf("P121_PUBLISHER_WINDOW_EXACT_PATCH sha=%s counts=%s%n",sha,Arrays.toString(counts));
 }
}
