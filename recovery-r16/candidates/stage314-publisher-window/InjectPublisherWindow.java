import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;import org.objectweb.asm.tree.*;
public class InjectPublisherWindow {
 static final String PCM="org/powernukkitx/level/PlayerChunkManager",HELPER="org/powernukkitx/level/ScopedPublisherWindow";
 static final String PLAYER="Lorg/powernukkitx/Player;",SET="Lit/unimi/dsi/fastutil/longs/LongOpenHashSet;",MAP="Lit/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap;",ROLES="Lit/unimi/dsi/fastutil/longs/Long2IntOpenHashMap;";
 static void field(InsnList list,String name,String desc){list.add(new VarInsnNode(Opcodes.ALOAD,0));list.add(new FieldInsnNode(Opcodes.GETFIELD,PCM,name,desc));}
 public static void main(String[] args)throws Exception{
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(PCM+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("d89d44a5ad01eb88cc119e3a091350bb34193d440f83c3980d03a02ff535b626"))throw new IllegalStateException("Exact publisher preimage mismatch "+sha);
  var node=new ClassNode();new ClassReader(old).accept(node,ClassReader.EXPAND_FRAMES);
  int ceiling=0,defer=0,promote=0;
  for(var method:node.methods){
    if(method.name.equals("updateServerViewChunks")&&method.desc.equals("(IIZ)V")){
      for(var in:method.instructions.toArray())if(in instanceof MethodInsnNode m&&m.owner.equals(PCM)&&m.name.equals("scopedViewCeiling")&&m.desc.equals("(IIII)I")){
        var a=new InsnList();a.add(new VarInsnNode(Opcodes.LLOAD,9));for(int i:new int[]{1,2,5,6})a.add(new VarInsnNode(Opcodes.ILOAD,i));
        field(a,"sentChunks",SET);field(a,"inFlightChunks",SET);field(a,"chunkLoadingQueue",MAP);
        a.add(new MethodInsnNode(Opcodes.INVOKESTATIC,HELPER,"ceiling","(IJIIII"+SET+SET+MAP+")I",false));
        method.instructions.insert(m,a);ceiling++;
      }
    }else if(method.name.equals("loadQueuedChunks")&&method.desc.equals("(Z)V")){
      for(var in:method.instructions.toArray())if(in instanceof MethodInsnNode m&&m.owner.equals("org/powernukkitx/event/player/PlayerPreChunkRequestEvent")&&m.name.equals("getHandlers")){
        AbstractInsnNode p=in.getPrevious();while(p!=null&&!(p instanceof JumpInsnNode j&&j.getOpcode()==Opcodes.GOTO))p=p.getPrevious();
        if(!(p instanceof JumpInsnNode jump))throw new IllegalStateException("No original deferred requeue loop target");
        // Existing nearest-first queue uses local 2 requeue scratch, local 5 hash.
        var a=new InsnList();var proceed=new LabelNode();field(a,"player",PLAYER);a.add(new VarInsnNode(Opcodes.LLOAD,5));
        field(a,"inFlightChunks",SET);field(a,"chunkLoadingQueue",MAP);
        a.add(new MethodInsnNode(Opcodes.INVOKESTATIC,HELPER,"defer","("+PLAYER+"J"+SET+MAP+")Z",false));
        a.add(new JumpInsnNode(Opcodes.IFEQ,proceed));
        a.add(new VarInsnNode(Opcodes.ALOAD,2));a.add(new VarInsnNode(Opcodes.LLOAD,5));a.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL,"it/unimi/dsi/fastutil/longs/LongOpenHashSet","add","(J)Z",false));a.add(new InsnNode(Opcodes.POP));a.add(new JumpInsnNode(Opcodes.GOTO,jump.label));a.add(proceed);
        method.instructions.insertBefore(m,a);defer++;
      }
      for(var in:method.instructions.toArray())if(in instanceof MethodInsnNode m&&m.owner.equals("org/powernukkitx/level/Level")&&m.name.equals("getChunkAsync")&&m.desc.equals("(II)Ljava/util/concurrent/CompletableFuture;")){
        var a=new InsnList();field(a,"player",PLAYER);a.add(new VarInsnNode(Opcodes.LLOAD,5));field(a,"scopedViewRoles",ROLES);
        a.add(new MethodInsnNode(Opcodes.INVOKESTATIC,HELPER,"promote","("+PLAYER+"J"+ROLES+")V",false));
        method.instructions.insertBefore(m,a);promote++;
      }
    }
  }
  if(ceiling!=1||defer!=1||promote!=1)throw new IllegalStateException("Unexpected publisher callsites "+ceiling+"/"+defer+"/"+promote);
  var writer=new ClassWriter(ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);node.accept(writer);
  Path file=Path.of(args[1]).resolve(PCM+".class");Files.createDirectories(file.getParent());Files.write(file,writer.toByteArray());
  System.out.printf("P121_PUBLISHER_WINDOW_EXACT_PATCH sha=%s ceiling=%d defer=%d promote=%d%n",sha,ceiling,defer,promote);
 }
}
