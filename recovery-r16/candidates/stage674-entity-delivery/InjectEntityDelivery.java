import org.objectweb.asm.*;
import java.util.zip.ZipFile;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

public final class InjectEntityDelivery implements Opcodes {
 static final String LEVEL="org/powernukkitx/level/Level",PLAYER="org/powernukkitx/Player";
 static final String POLICY="org/powernukkitx/NexuzChunkDeliveryPolicy";
 static final String CHAIN="org/powernukkitx/network/process/auth/ClientChainData";
 static final String PACKET="Lorg/cloudburstmc/protocol/bedrock/packet/BedrockPacket;";
 static final String TRY="(Lorg/powernukkitx/level/format/Chunk;Lorg/powernukkitx/Player;)Z";
 static final String ACCEPT="("+PACKET+")Z";
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static byte[] read(ZipFile jar,String n)throws Exception{
    var e=jar.getEntry(n+".class");need(e!=null,"missing "+n);try(var in=jar.getInputStream(e)){return in.readAllBytes();}
 }
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static Map<String,byte[]> images(byte[] cls) {
    Map<String,ClassWriter> w=new TreeMap<>();
    new ClassReader(cls).accept(new ClassVisitor(ASM9){
       @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
          var image=new ClassWriter(0);image.visit(V21,ACC_PUBLIC,"EntityDeliveryMethodImage",null,"java/lang/Object",null);
          need(w.put(n+d,image)==null,"duplicate method "+n+d);return image.visitMethod(a,n,d,s,e);
       }
    },0);
    Map<String,byte[]> result=new TreeMap<>();w.forEach((k,v)->{v.visitEnd();result.put(k,v.toByteArray());});return result;
 }
 static byte[] inject(byte[] old,boolean level){
    ClassReader reader=new ClassReader(old);ClassWriter writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
    int[] count=new int[5];
    Set<String> changed=level?Set.of("trySendChunk"+TRY,"processChunkRequest()V"):Set.of("sendPacketAccepted"+ACCEPT);
    reader.accept(new ClassVisitor(ASM9,writer){
      @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
        var delegate=super.visitMethod(a,n,d,sig,e);if(!changed.contains(n+d))return delegate;
        final int p=level?(n.equals("trySendChunk")?0:1):2;count[p]++;
        return new MethodVisitor(ASM9,delegate){
          @Override public void visitMethodInsn(int op,String owner,String method,String desc,boolean itf){
            super.visitMethodInsn(op,owner,method,desc,itf);
            if(level&&owner.equals(CHAIN)&&method.equals("isCompatibleWithClientSideChunkGen")&&desc.equals("()Z")){
              need(op==INVOKEVIRTUAL||op==INVOKEINTERFACE,"unexpected chain opcode");count[3]++;
              super.visitMethodInsn(INVOKESTATIC,POLICY,"choose","(Z)Z",false);
            }
          }
          @Override public void visitInsn(int op){
            if(!level&&op==IRETURN){
              count[4]++;super.visitInsn(DUP);super.visitVarInsn(ALOAD,0);super.visitVarInsn(ALOAD,1);
              super.visitMethodInsn(INVOKESTATIC,POLICY,"accepted","(ZL"+PLAYER+";"+PACKET+")V",false);
            }
            super.visitInsn(op);
          }
        };
      }
    },0);
    need(Arrays.equals(count,level?new int[]{1,1,0,2,0}:new int[]{0,0,1,0,3}),"native anchor counts "+Arrays.toString(count));
    byte[] result=writer.toByteArray();Map<String,byte[]> a=images(old),b=images(result);
    need(a.keySet().equals(b.keySet()),"changed method set");
    for(String k:a.keySet())need(Arrays.equals(a.get(k),b.get(k))!=changed.contains(k),"method image mismatch "+k);
    System.out.println("P121_STAGE674_EXACT_CLASS level="+level+" anchors="+Arrays.toString(count));
    return result;
 }
 public static void main(String[] args)throws Exception{
   need(args.length==3,"frozen core, candidate core, output dir");
   need(sha(Files.readAllBytes(Path.of(args[0]))).equals("0d0049bd76811b4491a86db4740227f48ca1309b8ed37294bfa732698fd6651f"),"wrong frozen native core");
   try(var frozen=new ZipFile(args[0]);var candidate=new ZipFile(args[1])){
     for(String n:List.of(LEVEL,PLAYER)){
       byte[] a=read(frozen,n),b=read(candidate,n);need(Arrays.equals(a,b),"unexpected existing native overlay "+n);
       byte[] out=inject(b,n.equals(LEVEL));Path path=Path.of(args[2],n+".class");Files.createDirectories(path.getParent());Files.write(path,out);
       System.out.println("P121_STAGE674_CLASS_SHA "+n+" "+sha(a)+" "+sha(out));
     }
   }
 }
}
