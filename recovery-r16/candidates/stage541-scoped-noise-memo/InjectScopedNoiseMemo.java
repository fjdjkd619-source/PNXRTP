import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import org.objectweb.asm.*;
/** Pinned two-dimensional call sites replace only the final native invocation.
 * All audited public configuration setters on the mutable sampler families
 * bracket the original body with version/active mutation guards. */
public final class InjectScopedNoiseMemo implements Opcodes{
 static final String ROOT="com/dfsek/terra/addons/noise/";
 static final String NATIVE=ROOT+"paralithic/noise/";
 static final String SAMPLER="com/dfsek/terra/api/noise/NoiseSampler";
 static final String CTX="Lcom/dfsek/paralithic/functions/dynamic/Context;",EVAL="("+CTX+"[D)D";
 static final String SCOPE="com/dfsek/paralithic/eval/PnxNoiseMemoScope";
 static final Map<String,String> TARGETS=Map.of(
  NATIVE+"NoiseFunction2","1f39bd0b03fb413b3223dfe3d3f7a96b1adce5815516c1de6102839224f8e2ff",
  NATIVE+"SaltedNoiseFunction2","ff3a36d80e22d733a157a3b3ef737c3f5f41532a2d0f90b5386e2465a7f2e4ac",
  ROOT+"samplers/noise/NoiseFunction","d33f6aa7fecff786316395aceb6ca70f0f16e068bd88bf4b50628941bcc2fa89",
  ROOT+"samplers/noise/CellularSampler","26ac315095d14eacbc73fd8b091847c39bba1f7c618eaa4703bc905e7d884b2a",
  ROOT+"samplers/noise/fractal/FractalNoiseFunction","f4a0757428a776a7a5da39abe671ba45512136b32689eec18156d3e20405d3e0",
  ROOT+"samplers/KernelSampler","792b26f6a74fd1e2b9bf3b9579c1076cb674c0eb8662af7b8c02b54f2c233a17");
 static final Map<String,Integer> SETTERS=Map.of(ROOT+"samplers/noise/NoiseFunction",2,ROOT+"samplers/noise/CellularSampler",5,ROOT+"samplers/noise/fractal/FractalNoiseFunction",4,ROOT+"samplers/KernelSampler",1);
 public static void main(String[] a)throws Exception{
  Path out=Path.of(a[1]);try(var z=new ZipFile(a[0])){
   for(var e:TARGETS.entrySet()){
    String name=e.getKey(),path=name+".class";byte[] b=z.getInputStream(z.getEntry(path)).readAllBytes();
    if(!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b)).equals(e.getValue()))throw new IllegalStateException("pinned noise preimage "+name);
    var reader=new ClassReader(b);boolean call=!SETTERS.containsKey(name);ClassWriter w=new ClassWriter(reader,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
    int[] seen={0};
    reader.accept(new ClassVisitor(ASM9,w){
     @Override public MethodVisitor visitMethod(int access,String n,String d,String sig,String[] ex){
      MethodVisitor mv=super.visitMethod(access,n,d,sig,ex);
      if(call){
       if(!n.equals("eval")||!d.equals(EVAL))return mv;
       return new MethodVisitor(ASM9,mv){
        @Override public void visitMethodInsn(int op,String o,String m,String desc,boolean itf){
         if(op==INVOKEINTERFACE&&o.equals(SAMPLER)&&m.equals("noise")&&desc.equals("(JDD)D")){
          super.visitMethodInsn(INVOKESTATIC,NATIVE+"NoiseMemoCache","sample","(L"+SAMPLER+";JDD)D",false);seen[0]++;
         }else super.visitMethodInsn(op,o,m,desc,itf);
        }
       };
      }
      if(!n.startsWith("set")||!d.endsWith(")V")||(access&ACC_PUBLIC)==0)return mv;
      seen[0]++;
      return new MethodVisitor(ASM9,mv){
       final Label start=new Label(),end=new Label(),handler=new Label();
       @Override public void visitCode(){super.visitCode();super.visitMethodInsn(INVOKESTATIC,SCOPE,"beginMutation","()V",false);super.visitLabel(start);}
       @Override public void visitInsn(int op){if(op==RETURN)super.visitMethodInsn(INVOKESTATIC,SCOPE,"endMutation","()V",false);super.visitInsn(op);}
       @Override public void visitMaxs(int stack,int local){
        super.visitLabel(end);super.visitTryCatchBlock(start,end,handler,null);super.visitLabel(handler);
        super.visitMethodInsn(INVOKESTATIC,SCOPE,"endMutation","()V",false);super.visitInsn(ATHROW);super.visitMaxs(0,0);
       }
      };
     }
    },0);
    if(seen[0]!=(call?1:SETTERS.get(name)))throw new IllegalStateException("noise method count "+name+" "+seen[0]);
    Path file=out.resolve(path);if(Files.exists(file))throw new IllegalStateException("duplicate transformed noise class");Files.createDirectories(file.getParent());Files.write(file,w.toByteArray());
    System.out.printf("P121_SCOPED_MEMO_TRANSFORM %s count=%d%n",name,seen[0]);
   }
  }
 }
}
