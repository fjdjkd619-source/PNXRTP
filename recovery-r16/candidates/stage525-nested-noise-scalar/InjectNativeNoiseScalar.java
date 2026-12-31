import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import org.objectweb.asm.*;

/** Add an exact scalar clone to the original four authenticated native
 * NoiseFunction eval implementations. No old methods altered. No assumptions
 * about other DynamicFunction classes or NoiseSampler implementations. */
public final class InjectNativeNoiseScalar implements Opcodes {
 static final String PKG="com/dfsek/terra/addons/noise/paralithic/noise/";
 static final String CTX="Lcom/dfsek/paralithic/functions/dynamic/Context;";
 static final String EVAL="("+CTX+"[D)D";
 record Spec(String name,int arity,String sha){}
 static final List<Spec> SPECS=List.of(
  new Spec("NoiseFunction2",2,"1f39bd0b03fb413b3223dfe3d3f7a96b1adce5815516c1de6102839224f8e2ff"),
  new Spec("NoiseFunction3",3,"3e1d5b7f7c72be3bd331b76d92eb41fa1507748c81f6ee46e04ec9d52e15dc1b"),
  new Spec("SaltedNoiseFunction2",3,"ff3a36d80e22d733a157a3b3ef737c3f5f41532a2d0f90b5386e2465a7f2e4ac"),
  new Spec("SaltedNoiseFunction3",4,"168df8cd4f3c87ec2f75ae5a848737ea0f8f4499e135e3cc18261f6ddba3e17a"));
 static void require(boolean ok,String reason){if(!ok)throw new IllegalStateException(reason);}
 public static void main(String[] argv)throws Exception{
  Path out=Path.of(argv[1]);try(var jar=new ZipFile(argv[0])){
   for(Spec spec:SPECS){
    String path=PKG+spec.name+".class";byte[] b=jar.getInputStream(jar.getEntry(path)).readAllBytes();
    require(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b)).equals(spec.sha),"original class SHA "+path);
    byte[] changed=cloneEval(b,spec);Path dest=out.resolve(path);require(!Files.exists(dest),"duplicate output");
    Files.createDirectories(dest.getParent());Files.write(dest,changed);
    System.out.println("P121_PINNED_NATIVE_NOISE_SCALAR "+spec.name+" "+spec.arity+" original="+spec.sha);
   }
  }
 }
 static byte[] cloneEval(byte[] b,Spec spec){
  var r=new ClassReader(b);require(r.getClassName().equals(PKG+spec.name),"class name");
  String iface="com/dfsek/paralithic/eval/PnxNestedCalls$Noise"+spec.arity;
  String name="pnxNoise"+spec.arity;
  require(!Arrays.asList(r.getInterfaces()).contains(iface),"already transformed");
  int[] count={0};
  ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
  r.accept(new ClassVisitor(ASM9,w){
   @Override public void visit(int ver,int a,String n,String s,String parent,String[] itfs){
    String[] next=Arrays.copyOf(itfs,itfs.length+1);next[itfs.length]=iface;super.visit(ver,a,n,s,parent,next);
   }
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] ex){require(!n.equals(name),"method collision");return super.visitMethod(a,n,d,s,ex);}
  },0);
  r.accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] ex){
    if(!n.equals("eval")||!EVAL.equals(d))return null;
    require((a&ACC_PUBLIC)!=0&&(a&(ACC_ABSTRACT|ACC_STATIC|ACC_NATIVE|ACC_SYNCHRONIZED))==0,"eval flags");count[0]++;
    return new MethodVisitor(ASM9,w.visitMethod(ACC_PUBLIC|ACC_FINAL|ACC_SYNTHETIC,name,"("+CTX+"D".repeat(spec.arity)+")D",null,ex)){
     int state=0,index=0,mask=0;
     void idle(){require(state==0,"unexpected scalar sequence");}
     @Override public void visitVarInsn(int op,int slot){idle();if(slot==2){require(op==ALOAD,"array local opcode");state=1;}else{require(slot==0||slot==1,"unexpected native local");super.visitVarInsn(op,slot);}}
     @Override public void visitInsn(int op){
      if(state==1){require(op>=ICONST_0&&op<=ICONST_3,"native read index");index=op-ICONST_0;require(index<spec.arity,"index outside arity");state=2;return;}
      if(state==2){require(op==DALOAD,"non-read native array");require((mask&(1<<index))==0,"duplicate native read");mask|=1<<index;state=0;super.visitVarInsn(DLOAD,2+index*2);return;}
      super.visitInsn(op);
     }
     @Override public void visitIntInsn(int op,int v){idle();super.visitIntInsn(op,v);}
     @Override public void visitFieldInsn(int op,String o,String n,String d){idle();super.visitFieldInsn(op,o,n,d);}
     @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){idle();super.visitMethodInsn(op,o,n,d,itf);}
     @Override public void visitTypeInsn(int op,String t){idle();super.visitTypeInsn(op,t);}
     @Override public void visitJumpInsn(int op,Label l){throw new IllegalStateException("unexpected native branch");}
     @Override public void visitLdcInsn(Object v){idle();super.visitLdcInsn(v);}
     @Override public void visitIincInsn(int v,int i){throw new IllegalStateException("unexpected local increment");}
     @Override public void visitMaxs(int s,int l){idle();require(mask==(1<<spec.arity)-1,"missing read");super.visitMaxs(0,0);}
     @Override public void visitEnd(){idle();super.visitEnd();}
    };
   }
  },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  require(count[0]==1,"eval method count");return w.toByteArray();
 }
}
