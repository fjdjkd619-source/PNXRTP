import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.security.*;
import org.objectweb.asm.*;

/** Frozen native direct Level.trySendChunk and existing provider cache assembly only. */
public final class InjectSendPathProbe implements Opcodes {
 static final String L="org/powernukkitx/level/Level", P="org/powernukkitx/Player",
   C="org/powernukkitx/level/format/Chunk", I="org/powernukkitx/level/format/IChunk",
   LP="org/powernukkitx/level/format/LevelProvider", D="org/powernukkitx/level/format/leveldb/LevelDBProvider",
   H="org/powernukkitx/level/SendPathProbe", BP="org/cloudburstmc/protocol/bedrock/packet/BedrockPacket";
 static final String SEND="(L"+C+";L"+P+";)Z", PAIR="(II)Lit/unimi/dsi/fastutil/Pair;",
   SUB="(II)L"+LP+"$SubChunkRequestData;", ASSEMBLE="(L"+C+"$NetworkPayload;)Lio/netty/buffer/ByteBuf;";
 static byte[] read(JarFile j,String n)throws Exception{
  var e=j.getJarEntry(n+".class");if(e==null)throw new IllegalStateException(n);
  try(var stream=j.getInputStream(e)){return stream.readAllBytes();}
 }
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static void patch(JarFile frozen,JarFile fixture,Path out,String owner)throws Exception{
  byte[] old=read(fixture,owner), pin=read(frozen,owner);
  if(!Arrays.equals(old,pin))throw new IllegalStateException("Non-frozen "+owner);
  ClassReader reader=new ClassReader(old);ClassWriter writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
  int[] count=new int[9];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    var base=super.visitMethod(access,name,desc,sig,ex);
    boolean level=owner.equals(L)&&name.equals("trySendChunk")&&desc.equals(SEND);
    boolean provider=owner.equals(D)&&name.equals("requestChunkData")&&desc.equals(PAIR);
    if(!level&&!provider)return base;
    count[0]++;
    return new MethodVisitor(ASM9,base){
     private void call(String method,String descriptor){super.visitMethodInsn(INVOKESTATIC,H,method,descriptor,false);}
     private void phase(String which,int number){super.visitIntInsn(BIPUSH,number);call(which,"(I)V");}
     @Override public void visitCode(){
      super.visitCode();
      if(level){super.visitVarInsn(ALOAD,1);super.visitVarInsn(ALOAD,2);call("begin","(L"+C+";L"+P+";)V");}
     }
     @Override public void visitInsn(int op){
      if(level&&op==IRETURN){super.visitInsn(DUP);call("finish","(Z)V");count[7]++;}
      if(level&&op==ATHROW){call("exceptional","()V");count[8]++;}
      super.visitInsn(op);
     }
     @Override public void visitMethodInsn(int op,String actualOwner,String n,String d,boolean itf){
      int stage=-1;
      if(level){
       if(actualOwner.equals(L)&&n.equals("prepareChunkLightingForSend")&&d.equals("(IIZ)Z"))stage=0;
       else if(actualOwner.equals(LP)&&n.equals("requestChunkData")&&d.equals(PAIR))stage=1;
       else if(actualOwner.equals(LP)&&n.equals("requestSubChunkModeData")&&d.equals(SUB))stage=2;
       else if(actualOwner.equals(P)&&n.equals("sendChunk")&&d.equals("(IIL"+BP+";)V"))stage=3;
       else if(actualOwner.equals(L)&&n.equals("sendChunkBlockEntities")&&d.equals("(L"+I+";L"+P+";)V"))stage=4;
      }else if(actualOwner.equals(D)&&n.equals("assembleCachedPayload")&&d.equals(ASSEMBLE))stage=5;
      if(stage>=0){
       count[stage+1]++;
       if(stage==3){super.visitInsn(DUP);call("encodedPacket","(L"+BP+";)V");}
       phase("enter",stage);
      }
      super.visitMethodInsn(op,actualOwner,n,d,itf);
      if(stage>=0)phase("exit",stage);
     }
    };
   }
  },0);
  if(owner.equals(L)){
   if(count[0]!=1||count[1]!=1||count[2]!=1||count[3]!=1||count[4]!=1||count[5]!=1||count[6]!=0||count[7]<2)
    throw new IllegalStateException("Exact direct-send sites absent "+Arrays.toString(count));
  } else if(!Arrays.equals(count,new int[]{1,0,0,0,0,0,1,0,0}))
   throw new IllegalStateException("Exact cache assembly site absent "+Arrays.toString(count));
  byte[] next=writer.toByteArray();Path file=out.resolve(owner+".class");Files.createDirectories(file.getParent());Files.write(file,next);
  System.out.println("P121_SEND_PATH_EXACT_NATIVE class="+owner+" original="+sha(old)+" transformed="+sha(next)+" sites="+Arrays.toString(count));
 }
 public static void main(String[] args)throws Exception{
  try(var frozen=new JarFile(args[0]);var fixture=new JarFile(args[1])){
   patch(frozen,fixture,Path.of(args[2]),L);
   patch(frozen,fixture,Path.of(args[2]),D);
  }
 }
}
