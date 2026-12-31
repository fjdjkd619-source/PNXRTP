package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
/** Marker admitted only by inspection of the exact generated class bytes
 * passed to DynamicClassLoader.defineClass. No registry crosses addon loaders. */
public final class PnxArgumentMarker {
 public static final String FIELD="pnxterraOuterArgsVerified_429";
 private static final boolean AUDIT=Boolean.getBoolean("pnxterra.fixture.generatedContextAudit");
 private static final java.util.concurrent.atomic.AtomicLong AUDITED=new java.util.concurrent.atomic.AtomicLong(),SEEDED=new java.util.concurrent.atomic.AtomicLong(),NEW_ARRAYS=new java.util.concurrent.atomic.AtomicLong(),CTX_LOADS=new java.util.concurrent.atomic.AtomicLong(),CTX_CALLS=new java.util.concurrent.atomic.AtomicLong();
 private static void audit(byte[] bytes){
  if(!AUDIT)return;
  var cr=new ClassReader(bytes);int[] counts=new int[5];StringBuilder ops=new StringBuilder();
  cr.accept(new ClassVisitor(Opcodes.ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] ex){
    if(!n.equals("evaluate")||!d.equals("(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D"))return null;
    return new MethodVisitor(Opcodes.ASM9){
     void add(String item){if(ops.length()<16000)ops.append(item).append(';');}
     @Override public void visitVarInsn(int op,int var){if(op==Opcodes.ALOAD&&var==1)counts[0]++;if(var==1&&op!=Opcodes.ALOAD)counts[4]++;add("V"+op+":"+var);}
     @Override public void visitInsn(int op){if(op==Opcodes.DASTORE)counts[3]++;add("I"+op);}
     @Override public void visitIntInsn(int op,int v){if(op==Opcodes.NEWARRAY&&v==Opcodes.T_DOUBLE)counts[2]++;add("N"+op+":"+v);}
     @Override public void visitTypeInsn(int op,String type){add("T"+op+":"+type);}
     @Override public void visitFieldInsn(int op,String owner,String name,String desc){add("F"+op+":"+name+":"+desc);}
     @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){if(d.contains("Lcom/dfsek/paralithic/functions/dynamic/Context;"))counts[1]++;add("M"+op+":"+o+"."+n+d);}
     @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... args){add("DY:"+n+d);}
     @Override public void visitJumpInsn(int op,Label l){add("J"+op);}
     @Override public void visitLabel(Label l){add("LABEL");}
     @Override public void visitLdcInsn(Object v){add("LDC:"+(v==null?"null":v.getClass().getSimpleName()));}
     @Override public void visitIincInsn(int v,int step){if(v==1)counts[4]++;add("INC:"+v);}
     @Override public void visitTableSwitchInsn(int a,int b,Label d,Label... l){add("SWITCH");}
     @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] l){add("SWITCH");}
    };
   }
  },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  long n=AUDITED.incrementAndGet(),seeded=counts[0]>0?SEEDED.incrementAndGet():SEEDED.get(),arrays=NEW_ARRAYS.addAndGet(counts[2]),loads=CTX_LOADS.addAndGet(counts[0]),calls=CTX_CALLS.addAndGet(counts[1]);
  if(counts[0]>0&&seeded<=12)System.out.printf("P121_CONTEXT_CLASS %s ctxLoads=%d ctxCalls=%d arrays=%d stores=%d otherSlotUse=%d trace=%s%n",cr.getClassName(),counts[0],counts[1],counts[2],counts[3],counts[4],ops);
  if(n<=8||(n&127L)==0)System.out.printf("P121_CONTEXT_AUDIT n=%d seeded=%d arrays=%d loads=%d calls=%d%n",n,seeded,arrays,loads,calls);
 }
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.expressionScratch");
 private static final java.util.concurrent.atomic.AtomicLong SAFE=new java.util.concurrent.atomic.AtomicLong(),REFUSED=new java.util.concurrent.atomic.AtomicLong();
 public static byte[] markIfSafe(byte[] bytes){
  if(!ENABLED)return bytes;
  try{
   var r=new ClassReader(bytes);
   audit(bytes);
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
