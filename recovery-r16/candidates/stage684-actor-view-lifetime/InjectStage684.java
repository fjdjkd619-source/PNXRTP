import org.objectweb.asm.*;
import java.util.*;
import java.nio.file.*;
import java.security.*;
import java.util.zip.*;
public final class InjectStage684 implements Opcodes {
 static final String P="org/powernukkitx/Player", M="org/powernukkitx/level/PlayerChunkManager", L="org/powernukkitx/level/ActorViewCleanup";
 static final String T="org/powernukkitx/NexuzActorLifecycleTrace", A="org/powernukkitx/NexuzChunkDeliveryPolicy";
 static final String ACCEPT="(Lorg/cloudburstmc/protocol/bedrock/packet/BedrockPacket;)Z", HOOK="(ZL"+P+";Lorg/cloudburstmc/protocol/bedrock/packet/BedrockPacket;)V";
 static final String SHA="4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569";
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static byte[] read(ZipFile jar,String n)throws Exception{var e=jar.getEntry(n+".class");need(e!=null,"missing "+n);try(var i=jar.getInputStream(e)){return i.readAllBytes();}}
 static Map<String,byte[]> images(byte[] c){
  Map<String,ClassWriter> w=new TreeMap<>();
  new ClassReader(c).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var image=new ClassWriter(0);image.visit(V21,ACC_PUBLIC,"MethodImage",null,"java/lang/Object",null);
    need(w.put(n+d,image)==null,"duplicate method "+n+d);return image.visitMethod(a,n,d,s,e);
   }
  },0);
  Map<String,byte[]> r=new TreeMap<>();w.forEach((k,v)->{v.visitEnd();r.put(k,v.toByteArray());});return r;
 }
 static void prove(byte[] a,byte[] b,String changed){
  var x=images(a);var y=images(b);need(x.keySet().equals(y.keySet()),"method set changed");
  for(String k:x.keySet())need(Arrays.equals(x.get(k),y.get(k))!=k.equals(changed),"unexpected method image "+k);
 }
 static byte[] trace(byte[] a){
  var r=new ClassReader(a);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] counts=new int[3];
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    var v=super.visitMethod(access,name,desc,sig,ex);
    if(!(name+desc).equals("sendPacketAccepted"+ACCEPT))return v;
    counts[0]++;
    return new MethodVisitor(ASM9,v){
     @Override public void visitMethodInsn(int op,String owner,String n,String d,boolean itf){
      if(owner.equals(A)&&n.equals("accepted")&&d.equals(HOOK)&&op==INVOKESTATIC)counts[1]++;
      super.visitMethodInsn(op,owner,n,d,itf);
     }
     @Override public void visitInsn(int op){
      if(op==IRETURN){counts[2]++;super.visitInsn(DUP);super.visitVarInsn(ALOAD,0);super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKESTATIC,T,"accepted",HOOK,false);}
      super.visitInsn(op);
     }
    };
   }
  },0);
  need(Arrays.equals(counts,new int[]{1,3,3}),"unexpected Stage680 accepted-send anchors "+Arrays.toString(counts));
  byte[] b=w.toByteArray();prove(a,b,"sendPacketAccepted"+ACCEPT);return b;
 }
 static byte[] cleanup(byte[] a){
  var r=new ClassReader(a);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] counts=new int[4];
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    var v=super.visitMethod(access,name,desc,sig,ex);
    if(!(name+desc).equals("unloadChunkForPlayer(J)V"))return v;
    need(access==ACC_PRIVATE,"unexpected unload access "+access);counts[0]++;
    v.visitCode();v.visitVarInsn(ALOAD,0);v.visitVarInsn(ALOAD,0);v.visitFieldInsn(GETFIELD,M,"player","L"+P+";");
    v.visitVarInsn(LLOAD,1);v.visitMethodInsn(INVOKESTATIC,L,"unload","(L"+M+";L"+P+";J)V",false);v.visitInsn(RETURN);v.visitMaxs(0,0);v.visitEnd();
    // Read the original method's exact anchors, but don't forward its bytecode to the writer.
    return new MethodVisitor(ASM9){
     @Override public void visitMethodInsn(int op,String owner,String n,String d,boolean itf){
      if(owner.equals("org/powernukkitx/level/Level")&&n.equals("unregisterChunkLoader")&&d.equals("(Lorg/powernukkitx/level/ChunkLoader;II)Z"))counts[1]++;
      if(owner.equals("org/powernukkitx/level/Level")&&n.equals("getChunkEntities")&&d.equals("(II)Ljava/util/Map;"))counts[2]++;
      if(owner.equals("org/powernukkitx/entity/Entity")&&n.equals("despawnFrom")&&d.equals("(L"+P+";)V"))counts[3]++;
     }
    };
   }
  },0);
  need(Arrays.equals(counts,new int[]{1,1,1,1}),"unexpected unload native anchors "+Arrays.toString(counts));
  byte[] b=w.toByteArray();prove(a,b,"unloadChunkForPlayer(J)V");return b;
 }
 static void write(Path dir,String n,byte[] b)throws Exception{Path p=dir.resolve(n+".class");Files.createDirectories(p.getParent());Files.write(p,b);}
 public static void main(String[] args)throws Exception{
  need(args.length==3,"exact stage680 core, off and on overlay output");
  Path core=Path.of(args[0]);need(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(core))).equals(SHA),"wrong stage680 native core");
  try(var z=new ZipFile(core.toFile())){
   byte[] p=trace(read(z,P)),m=cleanup(read(z,M));write(Path.of(args[1]),P,p);write(Path.of(args[2]),P,p);write(Path.of(args[2]),M,m);
   System.out.println("P121_STAGE684_EXACT traceOnly=sendPacketAccepted cleanupOnly=unloadChunkForPlayer");
  }
 }
}
