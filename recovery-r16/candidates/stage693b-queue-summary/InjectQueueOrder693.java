import org.objectweb.asm.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.nio.file.*;
import java.security.MessageDigest;
public class InjectQueueOrder693 implements Opcodes {
 static final String P="org/powernukkitx/level/generator/", M=P+"ChunkGenerationManager", R=M+"$GenerationRequest", C=M+"$Candidate", S=P+"ChunkGenerationState", H=P+"QueueOrder693", SERVER="org/powernukkitx/Server", FJ="java/util/concurrent/ForkJoinPool";
 static final String CTOR="(ILjava/util/concurrent/ForkJoinPool$ForkJoinWorkerThreadFactory;Ljava/lang/Thread$UncaughtExceptionHandler;Z)V";
 static byte[] read(ZipFile jar,String n)throws Exception {try(var in=jar.getInputStream(Objects.requireNonNull(jar.getEntry(n+".class")))){return in.readAllBytes();}}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static Map<String,byte[]> images(byte[] cls){
  var out=new TreeMap<String,byte[]>();var writers=new TreeMap<String,ClassWriter>();new ClassReader(cls).accept(new ClassVisitor(ASM9){
   public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){var w=new ClassWriter(0);w.visit(V21,ACC_PUBLIC,"Queue693MethodImage",null,"java/lang/Object",null);if(writers.put(n+d,w)!=null)throw new IllegalStateException("duplicate method");return w.visitMethod(a,n,d,sig,ex);}
  },0);writers.forEach((k,w)->{w.visitEnd();out.put(k,w.toByteArray());});return out;
 }
 static void transform(ZipFile z,String target,String pin,Path root)throws Exception {
  byte[] old=read(z,target);if(!sha(old).equals(pin))throw new IllegalStateException("native preimage "+target+" "+sha(old));
  var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);var touched=new TreeSet<String>();int[] counts=new int[4];
  cr.accept(new ClassVisitor(ASM9,cw){
   @Override public MethodVisitor visitMethod(int acc,String n,String d,String sig,String[] ex){
    var mv=super.visitMethod(acc,n,d,sig,ex);
    boolean stop=target.equals(SERVER)&&n.equals("forceShutdown")&&d.equals("()V");
    boolean ctor=target.equals(SERVER)&&n.equals("<init>"),launch=target.equals(M)&&n.equals("launch")&&d.equals("(L"+C+";)Z"),schedule=target.equals(M)&&n.equals("schedule")&&d.equals("()V");
    if(!ctor&&!launch&&!schedule&&!stop)return mv;
    return new MethodVisitor(ASM9,mv){
      private int lastOpcode=-1;
      private boolean exactPoolField=false;
      @Override public void visitFieldInsn(int op,String owner,String name,String desc){
       exactPoolField=op==GETFIELD&&owner.equals(SERVER)&&name.equals("computeThreadPool")&&desc.equals("L"+FJ+";");
       super.visitFieldInsn(op,owner,name,desc);
      }
      @Override public void visitInsn(int op){lastOpcode=op;exactPoolField=false;super.visitInsn(op);}
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf) {
       if(stop&&exactPoolField&&op==INVOKEVIRTUAL&&owner.equals(FJ)&&name.equals("shutdownNow")&&desc.equals("()Ljava/util/List;")){
        // Exact native Server forceShutdown() Code offset750: getfield compute pool; invokevirtual shutdownNow; pop.
        // Preserve the returned List and invoke only an observational snapshot after native shutdown returns.
        counts[3]++;touched.add(n+d);super.visitInsn(DUP);super.visitMethodInsn(op,owner,name,desc,itf);
        super.visitInsn(SWAP);super.visitMethodInsn(INVOKESTATIC,H,"reportClosed","(L"+FJ+";)V",false);exactPoolField=false;lastOpcode=op;return;
       }
       if(ctor&&op==INVOKESPECIAL&&owner.equals(FJ)&&name.equals("<init>")&&desc.equals(CTOR)){
        if(lastOpcode!=ICONST_0)throw new IllegalStateException("expected pinned native false");
        counts[0]++;touched.add(n+d);super.visitMethodInsn(INVOKESTATIC,H,"poolMode","(Z)Z",false);
       }
       if((launch||schedule)&&op==INVOKEVIRTUAL&&owner.equals(FJ)&&name.equals("execute")&&desc.equals("(Ljava/lang/Runnable;)V")){
        if(launch){
         counts[1]++;
         super.visitVarInsn(ALOAD,1);
         super.visitMethodInsn(INVOKEVIRTUAL,C,"request","()L"+R+";",false);
         super.visitFieldInsn(GETFIELD,R,"state","L"+S+";");
         super.visitMethodInsn(INVOKEVIRTUAL,S,"getNativeId","()I",false);
        }else{counts[2]++;super.visitInsn(ICONST_M1);}
        touched.add(n+d);
        super.visitMethodInsn(INVOKESTATIC,H,"wrap","(Ljava/lang/Runnable;I)Ljava/lang/Runnable;",false);
       }
       super.visitMethodInsn(op,owner,name,desc,itf);lastOpcode=op;exactPoolField=false;
      }
    };
   }
  },0);
  int[] expected=target.equals(SERVER)?new int[]{1,0,0,1}:new int[]{0,1,1,0};
  if(!Arrays.equals(counts,expected))throw new IllegalStateException("anchors "+Arrays.toString(counts));
  byte[] changed=cw.toByteArray();var a=images(old);var b=images(changed);
  if(!a.keySet().equals(b.keySet()))throw new IllegalStateException("method set changed");
  var actual=new TreeSet<String>();for(var k:a.keySet())if(!Arrays.equals(a.get(k),b.get(k)))actual.add(k);
  if(!Arrays.equals(ExactClassComposition.canonical(old,touched,0),ExactClassComposition.canonical(changed,touched,0)))throw new IllegalStateException("non-target full class delta");
  if(!actual.equals(touched))throw new IllegalStateException("unexpected method delta "+actual);
  Path out=root.resolve(target+".class");Files.createDirectories(out.getParent());Files.write(out,changed);
  System.out.println("P121_STAGE693_EXACT pre="+sha(old)+" post="+sha(changed)+" methods="+actual+" anchors="+Arrays.toString(counts));
 }
 public static void main(String[] args)throws Exception {
  try(var z=new ZipFile(args[0])){
   transform(z,SERVER,"8fe96ae9141c2b6139c0a417d5b3af79aa4c6ab387c80b8462f000fec01efc3b",Path.of(args[1]));
   transform(z,M,"af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35",Path.of(args[1]));
  }
 }
}
