import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import org.objectweb.asm.*;
/** Exact pinned class observation at successful double return only. */
public final class InjectNoiseMemoAudit implements Opcodes {
 static final String PKG="com/dfsek/terra/addons/noise/paralithic/noise/";
 static final String CTX="Lcom/dfsek/paralithic/functions/dynamic/Context;";
 static final String EVAL="("+CTX+"[D)D";
 record Spec(String name,int kind,String sha){}
 static final List<Spec> SPECS=List.of(
  new Spec("NoiseFunction2",2,"1f39bd0b03fb413b3223dfe3d3f7a96b1adce5815516c1de6102839224f8e2ff"),
  new Spec("NoiseFunction3",3,"3e1d5b7f7c72be3bd331b76d92eb41fa1507748c81f6ee46e04ec9d52e15dc1b"),
  new Spec("SaltedNoiseFunction2",4,"ff3a36d80e22d733a157a3b3ef737c3f5f41532a2d0f90b5386e2465a7f2e4ac"),
  new Spec("SaltedNoiseFunction3",5,"168df8cd4f3c87ec2f75ae5a848737ea0f8f4499e135e3cc18261f6ddba3e17a"));
 public static void main(String[] argv)throws Exception{
  Path out=Path.of(argv[1]);try(var jar=new ZipFile(argv[0])){
   for(Spec spec:SPECS){
    String path=PKG+spec.name+".class";byte[] b=jar.getInputStream(jar.getEntry(path)).readAllBytes();
    if(!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b)).equals(spec.sha))throw new IllegalStateException("exact pinned noise SHA "+path);
    var r=new ClassReader(b);ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] matches={0};
    r.accept(new ClassVisitor(ASM9,w){
     @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
      MethodVisitor mv=super.visitMethod(a,n,d,sig,e);if(!n.equals("eval")||!EVAL.equals(d))return mv;
      return new MethodVisitor(ASM9,mv){
       @Override public void visitInsn(int op){
        if(op==DRETURN){
         super.visitInsn(DUP2);super.visitVarInsn(ALOAD,0);
         super.visitFieldInsn(GETFIELD,PKG+spec.name,"gen","Lcom/dfsek/terra/api/noise/NoiseSampler;");
         super.visitVarInsn(ALOAD,1);super.visitVarInsn(ALOAD,2);super.visitIntInsn(BIPUSH,spec.kind);
         super.visitMethodInsn(INVOKESTATIC,PKG+"NoiseMemoAudit","observe","(DLjava/lang/Object;"+CTX+"[DI)V",false);matches[0]++;
        }
        super.visitInsn(op);
       }
      };
     }
    },0);
    if(matches[0]!=1||!r.getClassName().equals(PKG+spec.name))throw new IllegalStateException("exact native return count");
    Path dest=out.resolve(path);if(Files.exists(dest))throw new IllegalStateException("duplicate native output");
    Files.createDirectories(dest.getParent());Files.write(dest,w.toByteArray());
    System.out.printf("P121_NOISE_MEMO_AUDIT_PIN %s %s%n",spec.name,spec.sha);
   }
  }
 }
}
