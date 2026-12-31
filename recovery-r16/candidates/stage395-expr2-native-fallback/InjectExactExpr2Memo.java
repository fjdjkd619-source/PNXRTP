import java.nio.file.*;import java.util.zip.*;import java.util.*;import java.security.*;import org.objectweb.asm.*;
public final class InjectExactExpr2Memo {
 static final String C="com/dfsek/terra/addons/noise/paralithic/noise/NoiseFunction2",H="com/dfsek/terra/addons/noise/samplers/noise/Expr2Memo",NOISE="com/dfsek/terra/api/noise/NoiseSampler",FLAG="pnxExactMemoEligible";
 public static void main(String[]args)throws Exception{
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(C+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("1f39bd0b03fb413b3223dfe3d3f7a96b1adce5815516c1de6102839224f8e2ff"))throw new IllegalStateException("expr2 exact preimage "+sha);
  var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] count={0,0,0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){if(n.equals(FLAG))count[2]++;return super.visitField(a,n,d,s,v);}
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){var mv=super.visitMethod(a,n,d,s,e);
    if(n.equals("<init>")&&d.equals("(L"+NOISE+";)V"))return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitInsn(int op){if(op==Opcodes.RETURN){super.visitVarInsn(Opcodes.ALOAD,0);super.visitVarInsn(Opcodes.ALOAD,1);super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"eligible","(L"+NOISE+";)Z",false);super.visitFieldInsn(Opcodes.PUTFIELD,C,FLAG,"Z");count[1]++;}super.visitInsn(op);}};
    if(!n.equals("eval")||!d.equals("(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D"))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
     if(op==Opcodes.INVOKEINTERFACE&&owner.equals(NOISE)&&name.equals("noise")&&desc.equals("(JDD)D")){
      // Original actual seed and raw coordinates already evaluated exactly once.
      super.visitVarInsn(Opcodes.DSTORE,8);super.visitVarInsn(Opcodes.DSTORE,6);super.visitVarInsn(Opcodes.LSTORE,4);super.visitVarInsn(Opcodes.ASTORE,3);
      Label fallback=new Label(),end=new Label();super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,C,FLAG,"Z");super.visitJumpInsn(Opcodes.IFEQ,fallback);
      super.visitVarInsn(Opcodes.ALOAD,3);super.visitVarInsn(Opcodes.LLOAD,4);super.visitVarInsn(Opcodes.DLOAD,6);super.visitVarInsn(Opcodes.DLOAD,8);super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"sample","(L"+NOISE+";JDD)D",false);super.visitJumpInsn(Opcodes.GOTO,end);
      super.visitLabel(fallback);super.visitVarInsn(Opcodes.ALOAD,3);super.visitVarInsn(Opcodes.LLOAD,4);super.visitVarInsn(Opcodes.DLOAD,6);super.visitVarInsn(Opcodes.DLOAD,8);super.visitMethodInsn(op,owner,name,desc,itf);
      super.visitLabel(end);count[0]++;
     }else super.visitMethodInsn(op,owner,name,desc,itf);
    }};
   }
   @Override public void visitEnd(){if(count[2]!=0)throw new IllegalStateException("eligibility field collision");super.visitField(Opcodes.ACC_PRIVATE|Opcodes.ACC_FINAL,FLAG,"Z",null,null).visitEnd();super.visitEnd();}
  },0);
  if(count[0]!=1||count[1]!=1||count[2]!=0)throw new IllegalStateException("exact expr2 constructor/callsite "+Arrays.toString(count));Path out=Path.of(args[1]).resolve(C+".class");Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());System.out.println("P121_EXPR2_EXACT_FAST_GUARD "+sha);
 }
}
