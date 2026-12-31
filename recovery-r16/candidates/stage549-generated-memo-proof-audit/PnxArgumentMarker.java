package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
/** Marker admitted only by inspection of the exact generated class bytes
 * passed to DynamicClassLoader.defineClass. No registry crosses addon loaders. */
public final class PnxArgumentMarker {
 private static final String SEED_FREE="pnxterraSeedContextUnused_520";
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
   if(!r.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_")||!ExpressionArgumentProof.inspect(bytes).safe()){
    if(Boolean.getBoolean("pnxterra.fixture.memoProofAudit")){PnxMemoExpressionProof.audit("outer-argument-proof",r.getClassName());PnxMemoExpressionProof.inspect(bytes);}
    return refused(bytes);
   }
   boolean[] collision={false};r.accept(new ClassVisitor(Opcodes.ASM9){
    @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){if(n.equals(FIELD)||n.equals(SEED_FREE))collision[0]=true;return null;}
   },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
   if(collision[0])return refused(bytes);
   boolean seedFree=SEED_PROOF&&contextUnused(bytes);
   String memoFields=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemo")?PnxMemoExpressionProof.inspect(bytes):null;
   ClassWriter w=new ClassWriter(r,0);
   r.accept(new ClassVisitor(Opcodes.ASM9,w){
    @Override public void visitEnd(){super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,FIELD,"Z",null,Integer.valueOf(1)).visitEnd();if(seedFree)super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,SEED_FREE,"Z",null,Integer.valueOf(1)).visitEnd();if(memoFields!=null)super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,PnxMemoExpressionProof.FIELD,"Ljava/lang/String;",null,memoFields).visitEnd();super.visitEnd();}
   },0);
   long n=SAFE.incrementAndGet();if(n<=8||(n&63)==0)System.out.printf("P121_EXPR_MARKER_SAFE n=%d refused=%d%n",n,REFUSED.get());
   return PnxScalarCompiler.specialize(w.toByteArray());
  }catch(RuntimeException malformed){return refused(bytes);}
 }
 private static byte[] refused(byte[] b){long n=REFUSED.incrementAndGet();if(n<=8)System.out.printf("P121_EXPR_MARKER_REFUSED n=%d%n",n);return b;}
}
