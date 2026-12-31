package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
import java.util.Arrays;
import java.util.concurrent.atomic.AtomicLong;
/** Certify and clone the exact generated evaluate body to a separately typed
 * entry. No approximate math, folding, context reuse or mutation of evaluate. */
public final class PnxScalarCompiler implements Opcodes {
 private static final String EVAL="(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D",
  SCALAR="(Lcom/dfsek/paralithic/functions/dynamic/Context;DDD)D",
  METHOD="pnxEvaluateThree", INTERFACE="com/dfsek/paralithic/eval/PnxScalar3";
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.expressionScalar");
 private static final AtomicLong SAFE=new AtomicLong(),REFUSED=new AtomicLong();
 private static final class Reject extends RuntimeException{Reject(String s){super(s);}}
 public static byte[] specialize(byte[] original){
  if(!ENABLED)return original;
  try{
   ClassReader r=new ClassReader(original);
   if(!r.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_")||Arrays.asList(r.getInterfaces()).contains(INTERFACE))return original;
   // First verify the entire method before adding the interface or method.
   int[] count={0};boolean[] collision={false};
   r.accept(new ClassVisitor(ASM9){
    @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
     if(n.equals(METHOD))collision[0]=true;
     if(!n.equals("evaluate")||!d.equals(EVAL))return null;
     if((a&(ACC_STATIC|ACC_NATIVE|ACC_ABSTRACT|ACC_SYNCHRONIZED))!=0||(a&ACC_PUBLIC)==0)throw new Reject("flags");
     count[0]++;return new ScalarCode(null);
    }
   },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
   if(count[0]!=1||collision[0])throw new Reject("method inventory");
   // The original methods are copied by ASM's reader/writer fast path.
   ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
   r.accept(new ClassVisitor(ASM9,w){
    @Override public void visit(int version,int access,String name,String signature,String parent,String[] interfaces){
      String[] next=Arrays.copyOf(interfaces,interfaces.length+1);next[interfaces.length]=INTERFACE;
      super.visit(version,access,name,signature,parent,next);
    }
   },0);
   r.accept(new ClassVisitor(ASM9){
    @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
      if(!n.equals("evaluate")||!d.equals(EVAL))return null;
      return new ScalarCode(w.visitMethod(ACC_PUBLIC|ACC_FINAL|ACC_SYNTHETIC,METHOD,SCALAR,null,ex));
    }
   },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
   byte[] result=w.toByteArray();long n=SAFE.incrementAndGet();
   if(n<=8||(n&63)==0)System.out.printf("P121_EXPR_SCALAR_CLASS n=%d refused=%d%n",n,REFUSED.get());
   return result;
  }catch(RuntimeException failure){
   long n=REFUSED.incrementAndGet();if(n<=8)System.out.printf("P121_EXPR_SCALAR_REFUSED n=%d reason=%s%n",n,failure.getMessage());
   return original; // exact marker scratch/original remains available
  }
 }
 private static final class ScalarCode extends MethodVisitor {
  int state,index;
  ScalarCode(MethodVisitor mv){super(ASM9,mv);}
  void idle(){if(state!=0)throw new Reject("nontrivial array operation");}
  void index(int i){if(i<0||i>2)throw new Reject("argument outside three");index=i;state=2;}
  int local(int x){if(x==2)throw new Reject("array slot local");return x>=3?x+5:x;}
  @Override public void visitVarInsn(int op,int var){
   idle();if(var==2){if(op!=ALOAD)throw new Reject("array slot store");state=1;}
   else super.visitVarInsn(op,local(var));
  }
  @Override public void visitInsn(int op){
   if(state==1){
    if(op==ARRAYLENGTH){state=0;super.visitInsn(ICONST_3);return;}
    if(op>=ICONST_0&&op<=ICONST_2){index(op-ICONST_0);return;}
    throw new Reject("array consumer");
   }
   if(state==2){if(op!=DALOAD)throw new Reject("array load opcode");state=0;super.visitVarInsn(DLOAD,2+2*index);return;}
   super.visitInsn(op);
  }
  @Override public void visitIntInsn(int op,int v){if(state==1&&(op==BIPUSH||op==SIPUSH)){index(v);return;}idle();super.visitIntInsn(op,v);}
  @Override public void visitLdcInsn(Object v){if(state==1&&v instanceof Integer i){index(i);return;}idle();super.visitLdcInsn(v);}
  @Override public void visitLabel(Label l){idle();super.visitLabel(l);}
  @Override public void visitTypeInsn(int op,String t){idle();super.visitTypeInsn(op,t);}
  @Override public void visitFieldInsn(int op,String o,String n,String d){idle();super.visitFieldInsn(op,o,n,d);}
  @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){idle();super.visitMethodInsn(op,o,n,d,itf);}
  @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... args){idle();super.visitInvokeDynamicInsn(n,d,h,args);}
  @Override public void visitJumpInsn(int op,Label l){idle();super.visitJumpInsn(op,l);}
  @Override public void visitIincInsn(int v,int i){idle();super.visitIincInsn(local(v),i);}
  @Override public void visitTableSwitchInsn(int min,int max,Label d,Label... ls){idle();super.visitTableSwitchInsn(min,max,d,ls);}
  @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] ls){idle();super.visitLookupSwitchInsn(d,k,ls);}
  @Override public void visitMultiANewArrayInsn(String d,int dims){idle();super.visitMultiANewArrayInsn(d,dims);}
  @Override public void visitMaxs(int stack,int locals){idle();super.visitMaxs(0,0);}
  @Override public void visitEnd(){idle();super.visitEnd();}
 }
}
