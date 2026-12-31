import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
public class InjectNativeCellValue {
 static final String C="com/dfsek/terra/addons/noise/samplers/noise/CellularSampler", H="com/dfsek/terra/addons/noise/samplers/noise/P121CellValueMath",D="(JDDD)D";
 static void args(MethodVisitor v){v.visitVarInsn(Opcodes.ALOAD,0);v.visitVarInsn(Opcodes.LLOAD,1);v.visitVarInsn(Opcodes.DLOAD,3);v.visitVarInsn(Opcodes.DLOAD,5);v.visitVarInsn(Opcodes.DLOAD,7);}
 public static void main(String[]args)throws Exception{
  byte[] bytes;try(var z=new ZipFile(args[0])){bytes=z.getInputStream(z.getEntry(C+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
  if(!sha.equals("26ac315095d14eacbc73fd8b091847c39bba1f7c618eaa4703bc905e7d884b2a"))throw new IllegalStateException("Cellular exact preimage "+sha);
  var r=new ClassReader(bytes);var w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] count={0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
    @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
      if(n.equals("getNoiseRaw")&&d.equals(D)){count[0]++;return super.visitMethod((a&~(Opcodes.ACC_PUBLIC|Opcodes.ACC_PROTECTED))|Opcodes.ACC_PRIVATE,"pnx$originalRaw3d",d,sig,ex);}
      return super.visitMethod(a,n,d,sig,ex);
    }
    @Override public void visitEnd(){
      if(count[0]!=1)throw new IllegalStateException("unexpected method count");
      var v=super.visitMethod(Opcodes.ACC_PUBLIC,"getNoiseRaw",D,null,null);v.visitCode();Label fallback=new Label(),fast=new Label();
      v.visitVarInsn(Opcodes.ALOAD,0);v.visitFieldInsn(Opcodes.GETFIELD,C,"returnType","L"+C+"$ReturnType;");
      v.visitFieldInsn(Opcodes.GETSTATIC,C+"$ReturnType","CellValue","L"+C+"$ReturnType;");
      v.visitJumpInsn(Opcodes.IF_ACMPNE,fallback);
      v.visitVarInsn(Opcodes.LLOAD,1);v.visitInsn(Opcodes.L2I);v.visitVarInsn(Opcodes.DLOAD,3);v.visitVarInsn(Opcodes.DLOAD,5);v.visitVarInsn(Opcodes.DLOAD,7);
      v.visitLdcInsn(0.39614353d);v.visitVarInsn(Opcodes.ALOAD,0);v.visitFieldInsn(Opcodes.GETFIELD,C,"jitterModifier","D");v.visitInsn(Opcodes.DMUL);
      v.visitVarInsn(Opcodes.ALOAD,0);v.visitFieldInsn(Opcodes.GETFIELD,C,"distanceFunction","L"+C+"$DistanceFunction;");v.visitMethodInsn(Opcodes.INVOKEVIRTUAL,C+"$DistanceFunction","ordinal","()I",false);
      v.visitFieldInsn(Opcodes.GETSTATIC,C,"RAND_VECS_3D","[D");v.visitMethodInsn(Opcodes.INVOKESTATIC,H,"fast","(IDDDDI[D)D",false);v.visitVarInsn(Opcodes.DSTORE,9);
      v.visitVarInsn(Opcodes.DLOAD,9);v.visitMethodInsn(Opcodes.INVOKESTATIC,"java/lang/Double","isNaN","(D)Z",false);v.visitJumpInsn(Opcodes.IFNE,fallback);
      v.visitFieldInsn(Opcodes.GETSTATIC,H,"SHADOW","Z");v.visitJumpInsn(Opcodes.IFEQ,fast);
      v.visitVarInsn(Opcodes.DLOAD,9);args(v);v.visitMethodInsn(Opcodes.INVOKESPECIAL,C,"pnx$originalRaw3d",D,false);
      v.visitMethodInsn(Opcodes.INVOKESTATIC,H,"check","(DD)D",false);v.visitInsn(Opcodes.DRETURN);
      v.visitLabel(fast);v.visitVarInsn(Opcodes.DLOAD,9);v.visitInsn(Opcodes.DRETURN);
      v.visitLabel(fallback);args(v);v.visitMethodInsn(Opcodes.INVOKESPECIAL,C,"pnx$originalRaw3d",D,false);v.visitInsn(Opcodes.DRETURN);
      v.visitMaxs(0,0);v.visitEnd();super.visitEnd();
    }
  },ClassReader.EXPAND_FRAMES);
  Path dest=Path.of(args[1]).resolve(C+".class");Files.createDirectories(dest.getParent());Files.write(dest,w.toByteArray());System.out.println("P121_NATIVE_CELLVALUE_EXACT_OVERLAY "+sha);
 }
}
