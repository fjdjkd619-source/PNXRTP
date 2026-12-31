import java.nio.file.*;import java.util.zip.*;import java.util.*;import java.security.*;import org.objectweb.asm.*;
public final class InjectExactExpr2Memo {
 static final String C="com/dfsek/terra/addons/noise/paralithic/noise/NoiseFunction2",H="com/dfsek/terra/addons/noise/samplers/noise/Expr2Memo",NOISE="com/dfsek/terra/api/noise/NoiseSampler";
 public static void main(String[]args)throws Exception{
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(C+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("1f39bd0b03fb413b3223dfe3d3f7a96b1adce5815516c1de6102839224f8e2ff"))throw new IllegalStateException("expr2 exact preimage "+sha);
  var r=new ClassReader(old);var w=new ClassWriter(r,0);int[] count={0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){var mv=super.visitMethod(a,n,d,s,e);if(!n.equals("eval")||!d.equals("(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D"))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
     if(op==Opcodes.INVOKEINTERFACE&&owner.equals(NOISE)&&name.equals("noise")&&desc.equals("(JDD)D")){super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"sample","(L"+NOISE+";JDD)D",false);count[0]++;}
     else super.visitMethodInsn(op,owner,name,desc,itf);
    }};
   }
  },0);
  if(count[0]!=1)throw new IllegalStateException("exact expr2 callsite count "+count[0]);Path out=Path.of(args[1]).resolve(C+".class");Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());System.out.println("P121_EXPR2_EXACT_CALLSITE "+sha);
 }
}
