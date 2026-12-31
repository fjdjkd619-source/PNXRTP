package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
import java.util.*;
/** Pure generated evaluator: the only reference consumer is an actual graph
 * validated dynamic call or a fresh primitive array operation. No field
 * writes, identity comparisons, reference stores, or arbitrary method calls. */
public final class PnxMemoExpressionProof implements Opcodes{
 public static final String FIELD="pnxMemoPureFields_541";
 private static final boolean NATIVE_MATH=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemoNativeMath");
 private static final String NATIVE_MATH_CLASS="com.dfsek.paralithic.functions.natives.NativeMath";
 private static final Set<String> MATH_PINS=Set.of("133c446275cc97a173b58db3c1ee0bc1096e9cda37a6c1b5c1a2a18d4ce070d6","dec7149993dc639792518451ba10446885f99b9aa93524504f032a662227696e");
 private static final boolean MATH_PINNED=checkNativeMath();
 private static final java.util.concurrent.atomic.AtomicLong NATIVE_MATH_MARKS=new java.util.concurrent.atomic.AtomicLong();
 private static boolean checkNativeMath(){
  if(!NATIVE_MATH)return false;
  try{
   Class<?> c=Class.forName(NATIVE_MATH_CLASS,false,PnxMemoExpressionProof.class.getClassLoader());
   try(var in=c.getResourceAsStream("NativeMath.class")){
    return in!=null&&MATH_PINS.contains(HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(in.readAllBytes())));
   }
  }catch(Exception unavailable){return false;}
 }
 private static final String DYN="com/dfsek/paralithic/functions/dynamic/DynamicFunction",
 CTX="Lcom/dfsek/paralithic/functions/dynamic/Context;",EVAL="("+CTX+"[D)D";
 private static final Set<String> MATH=Set.of("abs","min","max","sin","cos","tan","asin","acos","atan","atan2","pow","sqrt","cbrt","floor","ceil","round","exp","log","log10","log1p","expm1","sinh","cosh","tanh","signum","copySign","hypot","rint","toRadians","toDegrees","fma","scalb");
 public static String inspect(byte[] raw){
  try{
   var r=new ClassReader(raw);if(!r.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_")||!r.getSuperName().equals("java/lang/Object"))return null;
   var names=new TreeSet<String>();boolean[] bad={false},nativeMathUsed={false};int[] count={0};
   r.accept(new ClassVisitor(ASM9){
    @Override public FieldVisitor visitField(int a,String n,String d,String sig,Object v){if(n.equals(FIELD))bad[0]=true;return null;}
    @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
     if(!n.equals("evaluate")||!d.equals(EVAL))return null;
     count[0]++;if((a&(ACC_NATIVE|ACC_STATIC|ACC_ABSTRACT|ACC_SYNCHRONIZED))!=0)bad[0]=true;
     return new MethodVisitor(ASM9){
      void reject(){bad[0]=true;}
      @Override public void visitInsn(int op){
       if(op==NOP||(op>=ICONST_M1&&op<=DCONST_1)||op==DALOAD||op==DASTORE||op==ARRAYLENGTH||
          op==DUP||op==DUP2||op==POP||op==POP2||(op>=IADD&&op<=LXOR)||(op>=I2L&&op<=I2S)||(op>=LCMP&&op<=DCMPG)||op==DRETURN)return;
       reject();
      }
      @Override public void visitVarInsn(int op,int v){
       if(op==ALOAD&&(v>=0&&v<=2))return;
       if(v>=3&&(op==DLOAD||op==ILOAD||op==LLOAD||op==FLOAD||op==DSTORE||op==ISTORE||op==LSTORE||op==FSTORE))return;
       reject();
      }
      @Override public void visitIntInsn(int op,int v){if(op!=BIPUSH&&op!=SIPUSH&&!(op==NEWARRAY&&v==T_DOUBLE))reject();}
      @Override public void visitFieldInsn(int op,String o,String n,String d){
       if(op!=GETFIELD||!o.equals(r.getClassName())||!d.equals("L"+DYN+";")||n.isEmpty()||n.contains(";")){reject();return;}names.add(n);
      }
      @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){
       if(op==INVOKEINTERFACE&&itf&&o.equals(DYN)&&n.equals("eval")&&d.equals(EVAL))return;
       if(op==INVOKESTATIC&&(o.equals("java/lang/Math")||o.equals("java/lang/StrictMath"))&&MATH.contains(n)&&d.matches("\\([IDFJ]+\\)[IDFJ]"))return;
       if(MATH_PINNED&&op==INVOKESTATIC&&!itf&&o.equals("com/dfsek/paralithic/functions/natives/NativeMath")
            &&(n.equals("intPow")&&d.equals("(DD)D")||n.equals("pow2")&&d.equals("(D)D"))){nativeMathUsed[0]=true;return;}
       reject();
      }
      @Override public void visitJumpInsn(int op,Label l){if((op<IFEQ||op>IF_ICMPLE)&&op!=GOTO)reject();}
      @Override public void visitLdcInsn(Object v){if(!(v instanceof Number))reject();}
      @Override public void visitTypeInsn(int op,String t){reject();}
      @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... args){reject();}
      @Override public void visitIincInsn(int v,int i){if(v<3)reject();}
      @Override public void visitTableSwitchInsn(int a,int b,Label d,Label... l){reject();}
      @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] l){reject();}
      @Override public void visitMultiANewArrayInsn(String d,int n){reject();}
      @Override public void visitTryCatchBlock(Label a,Label b,Label h,String t){reject();}
     };
    }
   },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
   boolean good=count[0]==1&&!bad[0];
   if(good&&nativeMathUsed[0]){long n=NATIVE_MATH_MARKS.incrementAndGet();if(n<=8||(n&31L)==0)System.out.printf("P121_MEMO_NATIVE_MATH_MARK n=%d class=%s%n",n,r.getClassName());}
   return good?(nativeMathUsed[0]?"@MATH@":"")+String.join(";",names):null;
  }catch(RuntimeException invalid){return null;}
 }
}
