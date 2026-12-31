package r16.expressionprobe;
import org.objectweb.asm.*;
public final class ExpressionProbeContracts {
 static byte[] generate(int mode){
  var w=new ClassWriter(0);w.visit(Opcodes.V21,Opcodes.ACC_PUBLIC,"Test","", "java/lang/Object",null);
  var m=w.visitMethod(Opcodes.ACC_PUBLIC,"evaluate","(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D",null,null);m.visitCode();
  m.visitVarInsn(Opcodes.ALOAD,2);
  if(mode==0){m.visitInsn(Opcodes.ICONST_0);m.visitInsn(Opcodes.DALOAD);}
  else if(mode==1){m.visitInsn(Opcodes.ICONST_0);m.visitInsn(Opcodes.DCONST_1);m.visitInsn(Opcodes.DASTORE);m.visitInsn(Opcodes.DCONST_0);}
  else if(mode==2){m.visitVarInsn(Opcodes.ASTORE,3);m.visitInsn(Opcodes.DCONST_0);}
  else{m.visitInsn(Opcodes.ARRAYLENGTH);m.visitInsn(Opcodes.I2D);}
  m.visitInsn(Opcodes.DRETURN);m.visitMaxs(4,4);m.visitEnd();w.visitEnd();return w.toByteArray();
 }
 public static void main(String[] args){for(int i=0;i<4;i++)if(ExpressionArgumentProbe.inspect(generate(i)).safe()!=(i==0||i==3))throw new AssertionError("verifier "+i);System.out.println("P121_EXPR_ARG_PROBE_CONTRACT_PASS 4");}
}
