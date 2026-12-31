package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
/** Marker admitted only by inspection of the exact generated class bytes
 * passed to DynamicClassLoader.defineClass. No registry crosses addon loaders. */
public final class PnxArgumentMarker {
 private static final String SEED_FREE="pnxterraSeedContextUnused_520";
 private static final String Y_FREE="pnxMemoYUnused_557";
 private static final boolean Y_AUDIT=Boolean.getBoolean("pnxterra.fixture.directExpressionRepeatAudit")||Boolean.getBoolean("pnxterra.fixture.directExpressionMemoCandidate");
 /** Called only after original outer-argument non-escape proof. Every actual
  * outer read must consume a literal index, and index 1 is forbidden. */
 private static boolean yUnused(byte[] bytes){
  int[] count={0};boolean[] bad={false};
  new ClassReader(bytes).accept(new ClassVisitor(Opcodes.ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] ex){
    if(!n.equals("evaluate")||!d.equals("(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D"))return null;
    count[0]++;
    return new MethodVisitor(Opcodes.ASM9){
     int state;
     void clear(){if(state!=0)bad[0]=true;state=0;}
     void index(int i){if(state!=1||i<0||i>2||i==1)bad[0]=true;state=2;}
     @Override public void visitVarInsn(int op,int slot){clear();if(slot==2){if(op==Opcodes.ALOAD)state=1;else bad[0]=true;}}
     @Override public void visitInsn(int op){
      if(state==1){if(op==Opcodes.ARRAYLENGTH)state=0;else if(op>=Opcodes.ICONST_M1&&op<=Opcodes.ICONST_5)index(op-Opcodes.ICONST_0);else clear();}
      else if(state==2){if(op==Opcodes.DALOAD)state=0;else clear();}
     }
     @Override public void visitIntInsn(int op,int i){if(state==1&&(op==Opcodes.BIPUSH||op==Opcodes.SIPUSH))index(i);else clear();}
     @Override public void visitLdcInsn(Object v){if(state==1&&v instanceof Integer i)index(i);else clear();}
     @Override public void visitLabel(Label l){clear();}
     @Override public void visitFieldInsn(int op,String o,String n,String d){clear();}
     @Override public void visitMethodInsn(int op,String o,String n,String d,boolean f){clear();}
     @Override public void visitJumpInsn(int op,Label l){clear();}
     @Override public void visitTypeInsn(int op,String t){clear();}
     @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object...args){clear();}
     @Override public void visitIincInsn(int v,int i){clear();if(v==2)bad[0]=true;}
     @Override public void visitTableSwitchInsn(int a,int b,Label d,Label...l){clear();}
     @Override public void visitLookupSwitchInsn(Label d,int[]k,Label[]l){clear();}
     @Override public void visitMultiANewArrayInsn(String d,int n){clear();}
     @Override public void visitEnd(){clear();}
    };
   }
  },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  return count[0]==1&&!bad[0];
 }
 private static final boolean SEED_PROOF=Boolean.getBoolean("pnxterra.fixture.seedContextUnused");
 private static boolean contextUnused(byte[] bytes){
  int[] count={0};boolean[] unsafe={false};
  new ClassReader(bytes).accept(new ClassVisitor(Opcodes.ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] ex){
    if(!n.equals("evaluate")||!d.equals("(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D"))return null;
    count[0]++;
    if((a&(Opcodes.ACC_STATIC|Opcodes.ACC_NATIVE|Opcodes.ACC_ABSTRACT|Opcodes.ACC_SYNCHRONIZED))!=0)unsafe[0]=true;
    return new MethodVisitor(Opcodes.ASM9){
     @Override public void visitVarInsn(int op,int slot){if(slot==1)unsafe[0]=true;}
     @Override public void visitIincInsn(int slot,int increment){if(slot==1)unsafe[0]=true;}
    };
   }
  },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  return count[0]==1&&!unsafe[0];
 }
 public static final String FIELD="pnxterraOuterArgsVerified_429";
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.expressionScratch");
 private static final java.util.concurrent.atomic.AtomicLong SAFE=new java.util.concurrent.atomic.AtomicLong(),REFUSED=new java.util.concurrent.atomic.AtomicLong();
 public static byte[] markIfSafe(byte[] bytes){
  if(!ENABLED)return bytes;
  try{
   var r=new ClassReader(bytes);
   if(!r.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_")||!ExpressionArgumentProof.inspect(bytes).safe())return refused(bytes);
   boolean[] collision={false};r.accept(new ClassVisitor(Opcodes.ASM9){
    @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){if(n.equals(FIELD)||n.equals(SEED_FREE)||n.equals(Y_FREE))collision[0]=true;return null;}
   },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
   if(collision[0])return refused(bytes);
   boolean seedFree=SEED_PROOF&&contextUnused(bytes);
   String memoFields=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemo")?PnxMemoExpressionProof.inspect(bytes):null;
   boolean yFree=Y_AUDIT&&memoFields!=null&&yUnused(bytes);
   ClassWriter w=new ClassWriter(r,0);
   r.accept(new ClassVisitor(Opcodes.ASM9,w){
    @Override public void visitEnd(){super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,FIELD,"Z",null,Integer.valueOf(1)).visitEnd();if(seedFree)super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,SEED_FREE,"Z",null,Integer.valueOf(1)).visitEnd();if(yFree)super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,Y_FREE,"Z",null,Integer.valueOf(1)).visitEnd();if(memoFields!=null)super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,PnxMemoExpressionProof.FIELD,"Ljava/lang/String;",null,memoFields).visitEnd();super.visitEnd();}
   },0);
   long n=SAFE.incrementAndGet();if(n<=8||(n&63)==0)System.out.printf("P121_EXPR_MARKER_SAFE n=%d refused=%d%n",n,REFUSED.get());
   return PnxScalarCompiler.specialize(w.toByteArray());
  }catch(RuntimeException malformed){return refused(bytes);}
 }
 private static byte[] refused(byte[] b){long n=REFUSED.incrementAndGet();if(n<=8)System.out.printf("P121_EXPR_MARKER_REFUSED n=%d%n",n);return b;}
}
