package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
/** Marker admitted only by inspection of the exact generated class bytes
 * passed to DynamicClassLoader.defineClass. No registry crosses addon loaders. */
public final class PnxArgumentMarker {
 public static final String FIELD="pnxterraOuterArgsVerified_429";
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.expressionScratch");
 private static final java.util.concurrent.atomic.AtomicLong SAFE=new java.util.concurrent.atomic.AtomicLong(),REFUSED=new java.util.concurrent.atomic.AtomicLong();
 public static byte[] markIfSafe(byte[] bytes){
  if(!ENABLED)return bytes;
  try{
   var r=new ClassReader(bytes);
   if(!r.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_")||!ExpressionArgumentProof.inspect(bytes).safe())return refused(bytes);
   boolean[] collision={false};r.accept(new ClassVisitor(Opcodes.ASM9){
    @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){if(n.equals(FIELD))collision[0]=true;return null;}
   },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
   if(collision[0])return refused(bytes);
   ClassWriter w=new ClassWriter(r,0);
   r.accept(new ClassVisitor(Opcodes.ASM9,w){
    @Override public void visitEnd(){super.visitField(Opcodes.ACC_PUBLIC|Opcodes.ACC_STATIC|Opcodes.ACC_FINAL|Opcodes.ACC_SYNTHETIC,FIELD,"Z",null,Integer.valueOf(1)).visitEnd();super.visitEnd();}
   },0);
   long n=SAFE.incrementAndGet();if(n<=8||(n&63)==0)System.out.printf("P121_EXPR_MARKER_SAFE n=%d refused=%d%n",n,REFUSED.get());
   return PnxScalarCompiler.specialize(w.toByteArray());
  }catch(RuntimeException malformed){return refused(bytes);}
 }
 private static byte[] refused(byte[] b){long n=REFUSED.incrementAndGet();if(n<=8)System.out.printf("P121_EXPR_MARKER_REFUSED n=%d%n",n);return b;}
}
