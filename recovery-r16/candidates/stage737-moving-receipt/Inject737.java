import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;
/** Exact Stage703 bytecode hooks; stack-neutral observations; no method/field addition. */
public final class Inject737 implements Opcodes {
 static final String FRAME="org/powernukkitx/network/nethernet/NetherNetFrameCodec";
 static final String NET="org/cloudburstmc/netty/channel/nethernet/NetherNetChannel";
 static final String HELP="org/powernukkitx/network/Stage737Delivery";
 static final String FM="encode(Lio/netty/channel/ChannelHandlerContext;Lorg/cloudburstmc/protocol/bedrock/netty/BedrockBatchWrapper;Ljava/util/List;)V";
 static final String NM="doWrite(Lio/netty/channel/ChannelOutboundBuffer;)V";
 static final String FRAME_HASH="d6ca6d3144c695d31098236af8f9d9197557e0386f443c98aa5df68520e07428";
 static final String NET_HASH="b8998dcf4dfb58798e74ef7b8db5acc02740beaece9d299104a2286a43094e08";
 static final String CORE_HASH="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02";
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static byte[] transform(byte[] raw,boolean frame){
  String target=frame?FM:NM;
  var reader=new ClassReader(raw);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
  int[] count=new int[3];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    var base=super.visitMethod(access,name,desc,sig,ex);
    if(!(name+desc).equals(target))return base;
    count[0]++;
    return new MethodVisitor(ASM9,base){
     @Override public void visitInsn(int op){
      if(frame&&op==RETURN){
       count[1]++;super.visitVarInsn(ALOAD,1);super.visitVarInsn(ALOAD,2);
       super.visitMethodInsn(INVOKESTATIC,HELP,"frame","(Lio/netty/channel/ChannelHandlerContext;Lorg/cloudburstmc/protocol/bedrock/netty/BedrockBatchWrapper;)V",false);
      }
      super.visitInsn(op);
     }
     @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      super.visitMethodInsn(op,owner,name,desc,itf);
      if(!frame&&owner.equals(NET)&&name.equals("queuedBytes")&&desc.equals("()J")){
       need(op==INVOKEVIRTUAL&&!itf,"native queuedBytes opcode");count[1]++;
       super.visitInsn(DUP2);super.visitVarInsn(ALOAD,0);
       super.visitMethodInsn(INVOKESTATIC,HELP,"queued","(JLio/netty/channel/Channel;)V",false);
      }
      if(!frame&&owner.equals(NET)&&name.equals("countSent")&&desc.equals("(II)V")){
       need(op==INVOKEVIRTUAL&&!itf,"native countSent opcode");count[2]++;
       // Exact pinned doWrite: local4 is ByteBuf for both raw ByteBuf and NetherNetPacket branches.
       // CountSent follows successful segment/native send and precedes outbound buffer removal.
       super.visitVarInsn(ALOAD,0);super.visitVarInsn(ALOAD,4);
       super.visitMethodInsn(INVOKESTATIC,HELP,"submitted","(Lio/netty/channel/Channel;Lio/netty/buffer/ByteBuf;)V",false);
      }
     }
    };
   }
  },0);
  need(Arrays.equals(count,frame?new int[]{1,1,0}:new int[]{1,1,1}),"hook cardinality "+Arrays.toString(count));
  byte[] out=writer.toByteArray();
  need(ExactClassComposition.changed(raw,out).equals(Set.of(target)),"unexpected method image change");
  need(Arrays.equals(ExactClassComposition.canonical(raw,Set.of(target),0),ExactClassComposition.canonical(out,Set.of(target),0)),"non-target class change");
  System.out.println("P121_STAGE737_HOOK_EXACT class="+(frame?FRAME:NET)+" methods="+target+" hooks="+Arrays.toString(count));
  return out;
 }
 public static void main(String[] args)throws Exception{
  need(args.length==3,"exact production jar, local current fixture core, output class dir");
  Path original=Path.of(args[0]),out=Path.of(args[2]);
  need(ExactClassComposition.sha(Files.readAllBytes(original)).equals(CORE_HASH),"exact production core");
  try(var a=new ZipFile(original.toFile());var b=new ZipFile(args[1])){
   for(String n:List.of(FRAME,NET)){
    byte[] raw=ExactClassComposition.read(a,n+".class");
    need(ExactClassComposition.sha(raw).equals(n.equals(FRAME)?FRAME_HASH:NET_HASH),"exact preimage "+n);
    need(Arrays.equals(raw,ExactClassComposition.read(b,n+".class")),"fixture preimage changed "+n);
    byte[] patched=transform(raw,n.equals(FRAME));Path path=out.resolve(n+".class");Files.createDirectories(path.getParent());Files.write(path,patched);
    System.out.println("P121_STAGE737_HOOK_SHA class="+n+" pre="+ExactClassComposition.sha(raw)+" post="+ExactClassComposition.sha(patched));
   }
  }
 }
}
