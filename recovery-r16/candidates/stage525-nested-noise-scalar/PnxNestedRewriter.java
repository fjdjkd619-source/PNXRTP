package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;

/** Proves straight-line call sites by a small typed grammar. The candidate
 * must allocate a fresh constant-length double[] and fill every element
 * exactly once in index order, then immediately consume it in DynamicFunction
 * eval. All jumps, labels, frames and any unsupported expression reject that
 * site. No general bytecode/escape assumption. Nested sites are independent. */
public final class PnxNestedRewriter implements Opcodes{
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.nestedNoiseScalar");
 private static final String DYN="com/dfsek/paralithic/functions/dynamic/DynamicFunction";
 private static final String CTX="Lcom/dfsek/paralithic/functions/dynamic/Context;";
 private static final String EVAL="("+CTX+"[D)D",HELPER="com/dfsek/paralithic/eval/PnxNestedCalls";
 private static final int BARRIER=-1;
 private static final AtomicLong SITES=new AtomicLong(),CLASSES=new AtomicLong();
 private record T(int op,int n,String owner,String name,String desc,Object literal){}
 private record Site(int end,int arity,List<Integer> remove){}
 private static T t(int op){return new T(op,0,null,null,null,null);}
 private static T t(int op,int n){return new T(op,n,null,null,null,null);}
 private static T t(int op,String o,String n,String d){return new T(op,0,o,n,d,null);}
 private static int integer(T x){
  if(x.op>=ICONST_M1&&x.op<=ICONST_5)return x.op-ICONST_0;
  if(x.op==BIPUSH||x.op==SIPUSH)return x.n;
  if(x.op==LDC&&x.literal instanceof Integer i)return i;
  return Integer.MIN_VALUE;
 }
 private static final class Parse{
  final List<T> ts;final String owner;
  Parse(List<T> ts,String owner){this.ts=ts;this.owner=owner;}
  T at(int i){return i>=0&&i<ts.size()?ts.get(i):t(BARRIER);}
  boolean op(int i,int op){return at(i).op==op;}
  boolean var(int i,int op,int slot){return op(i,op)&&at(i).n==slot;}
  Site call(int start,int depth){
   if(depth>12||!var(start,ALOAD,0))return null;
   T f=at(start+1);
   if(f.op!=GETFIELD||!owner.equals(f.owner)||!("L"+DYN+";").equals(f.desc)||!var(start+2,ALOAD,1))return null;
   int n=integer(at(start+3));if(n<1||n>16||!op(start+4,NEWARRAY)||at(start+4).n!=T_DOUBLE)return null;
   var drop=new ArrayList<Integer>();drop.add(start+3);drop.add(start+4);int i=start+5;
   for(int a=0;a<n;a++){
    if(!op(i,DUP)||integer(at(i+1))!=a)return null;
    drop.add(i);drop.add(i+1);i+=2;
    int values=0;
    for(int count=0;count<256;count++){
     T x=at(i);
     if(x.op==DASTORE){
      if(values!=1)return null;drop.add(i++);break;
     }
     if(x.op==DCONST_0||x.op==DCONST_1||x.op==DLOAD||(x.op==LDC&&x.literal instanceof Double)){values++;i++;}
     else if(var(i,ALOAD,2)&&integer(at(i+1))>=0&&op(i+2,DALOAD)){values++;i+=3;}
     else if(x.op==DNEG){if(values<1)return null;i++;}
     else if(x.op==DADD||x.op==DSUB||x.op==DMUL||x.op==DDIV||x.op==DREM){if(values<2)return null;values--;i++;}
     else if(var(i,ALOAD,0)){Site nested=call(i,depth+1);if(nested==null)return null;values++;i=nested.end+1;}
     else return null;
     if(count==255)return null;
    }
   }
   T m=at(i);
   return m.op==INVOKEINTERFACE&&DYN.equals(m.owner)&&"eval".equals(m.name)&&EVAL.equals(m.desc)?new Site(i,n,List.copyOf(drop)):null;
  }
 }
 /** Mirror every instruction event, including labels, so edits only affect
  * the exact proven preimage. Existing frames are copied, never crossed by
  * a rewritten region (the input/output stack at its ends are identical). */
 private static class Trace extends MethodVisitor{
  int index=0;
  Trace(MethodVisitor delegate){super(ASM9,delegate);}
  boolean emit(T x){index++;return true;}
  @Override public void visitInsn(int op){if(emit(t(op)))super.visitInsn(op);}
  @Override public void visitIntInsn(int op,int n){if(emit(t(op,n)))super.visitIntInsn(op,n);}
  @Override public void visitVarInsn(int op,int n){if(emit(t(op,n)))super.visitVarInsn(op,n);}
  @Override public void visitFieldInsn(int op,String o,String n,String d){if(emit(t(op,o,n,d)))super.visitFieldInsn(op,o,n,d);}
  @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){if(emit(t(op,o,n,d)))super.visitMethodInsn(op,o,n,d,itf);}
  @Override public void visitLdcInsn(Object v){if(emit(new T(LDC,0,null,null,null,v)))super.visitLdcInsn(v);}
  @Override public void visitTypeInsn(int op,String t){emit(t(BARRIER));super.visitTypeInsn(op,t);}
  @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... a){emit(t(BARRIER));super.visitInvokeDynamicInsn(n,d,h,a);}
  @Override public void visitJumpInsn(int op,Label l){emit(t(BARRIER));super.visitJumpInsn(op,l);}
  @Override public void visitLabel(Label l){emit(t(BARRIER));super.visitLabel(l);}
  @Override public void visitFrame(int t,int nl,Object[] l,int ns,Object[] s){emit(t(BARRIER));super.visitFrame(t,nl,l,ns,s);}
  @Override public void visitIincInsn(int v,int i){emit(t(BARRIER));super.visitIincInsn(v,i);}
  @Override public void visitTableSwitchInsn(int a,int b,Label l,Label... ls){emit(t(BARRIER));super.visitTableSwitchInsn(a,b,l,ls);}
  @Override public void visitLookupSwitchInsn(Label l,int[] k,Label[] ls){emit(t(BARRIER));super.visitLookupSwitchInsn(l,k,ls);}
  @Override public void visitMultiANewArrayInsn(String d,int n){emit(t(BARRIER));super.visitMultiANewArrayInsn(d,n);}
 }
 public static byte[] rewrite(byte[] input){
  if(!ENABLED)return input;
  try{
   var r=new ClassReader(input);if(!r.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_"))return input;
   var ts=new ArrayList<T>();int[] methods={0};
   r.accept(new ClassVisitor(ASM9){
    @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
     if(!"evaluate".equals(n)||!EVAL.equals(d))return null;methods[0]++;
     if((a&(ACC_STATIC|ACC_NATIVE|ACC_ABSTRACT))!=0)throw new IllegalArgumentException("flags");
     return new Trace(null){@Override boolean emit(T x){ts.add(x);return false;}};
    }
   },0);
   if(methods[0]!=1||ts.size()>65536)return input;
   var parse=new Parse(ts,r.getClassName());var remove=new BitSet();var replace=new HashMap<Integer,Integer>();
   for(int i=0;i<ts.size();i++){
    Site site=parse.call(i,0);if(site==null||site.arity<2||site.arity>4)continue;
    for(int j:site.remove){if(remove.get(j)||replace.containsKey(j))throw new IllegalArgumentException("overlap");remove.set(j);}
    if(remove.get(site.end)||replace.put(site.end,site.arity)!=null)throw new IllegalArgumentException("duplicate site");
   }
   if(replace.isEmpty())return input;
   ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
   r.accept(new ClassVisitor(ASM9,w){
    @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
     var mv=super.visitMethod(a,n,d,sig,ex);if(!"evaluate".equals(n)||!EVAL.equals(d))return mv;
     return new Trace(mv){
      @Override boolean emit(T x){
       int i=index++;if(i>=ts.size()||!x.equals(ts.get(i)))throw new IllegalArgumentException("preimage changed "+i);
       Integer arity=replace.get(i);
       if(arity!=null){mv.visitMethodInsn(INVOKESTATIC,HELPER,"eval"+arity,"(L"+DYN+";"+CTX+"D".repeat(arity)+")D",false);return false;}
       return !remove.get(i);
      }
      @Override public void visitEnd(){if(index!=ts.size())throw new IllegalArgumentException("incomplete trace");super.visitEnd();}
     };
    }
   },0);
   byte[] out=w.toByteArray();long n=CLASSES.incrementAndGet(),sites=SITES.addAndGet(replace.size());
   if(n<=8||(n&127L)==0)System.out.printf("P121_NESTED_NOISE_SITES classes=%d sites=%d%n",n,sites);
   return out;
  }catch(RuntimeException invalid){return input;}
 }
}
