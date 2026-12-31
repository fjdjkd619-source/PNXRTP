package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
public final class ExactNativeMathProofContracts implements Opcodes {
 static byte[] method(String owner,String name,String desc,int args){
  var w=new ClassWriter(0);w.visit(V17,ACC_PUBLIC,"com/dfsek/paralithic/ExpressionIMPL_NativeMathFixture",null,"java/lang/Object",null);
  var m=w.visitMethod(ACC_PUBLIC,"evaluate","(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D",null,null);
  m.visitCode();for(int i=0;i<args;i++)m.visitInsn(DCONST_1);
  m.visitMethodInsn(INVOKESTATIC,owner,name,desc,false);m.visitInsn(DRETURN);m.visitMaxs(4,3);m.visitEnd();w.visitEnd();return w.toByteArray();
 }
 public static void main(String[] args){
  String nm="com/dfsek/paralithic/functions/natives/NativeMath";
  boolean on=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemoNativeMath");
  for(byte[] b:new byte[][]{method(nm,"intPow","(DD)D",2),method(nm,"pow2","(D)D",1)}){
   String proof=PnxMemoExpressionProof.inspect(b);
   if(on?!"@MATH@".equals(proof):proof!=null)throw new AssertionError("exact helper pin/marker "+proof+" mode="+on);
  }
  if(PnxMemoExpressionProof.inspect(method(nm,"sigmoid","(DD)D",2))!=null||
     PnxMemoExpressionProof.inspect(method(nm,"pow2","(DD)D",2))!=null||
     PnxMemoExpressionProof.inspect(method("java/lang/Math","random","()D",0))!=null)throw new AssertionError("unproven method admitted");
  System.out.println("P121_NATIVE_MATH_PROOF_CONTRACTS PASS on="+on);
 }
}
