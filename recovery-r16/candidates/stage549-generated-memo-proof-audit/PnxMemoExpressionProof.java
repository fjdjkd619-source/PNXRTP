package com.dfsek.paralithic.eval;
import com.dfsek.terra.lib.asm.*;
import java.util.*;
/** Pure generated evaluator: the only reference consumer is an actual graph
 * validated dynamic call or a fresh primitive array operation. No field
 * writes, identity comparisons, reference stores, or arbitrary method calls. */
public final class PnxMemoExpressionProof implements Opcodes{
 public static final String FIELD="pnxMemoPureFields_541";
 private static final boolean AUDIT=Boolean.getBoolean("pnxterra.fixture.memoProofAudit");
 private static final Set<String> REASONS=new HashSet<>();
 static void audit(String reason,String generated){
  if(!AUDIT)return;
  synchronized(REASONS){if(REASONS.size()<128&&REASONS.add(reason))System.out.printf("P121_MEMO_PROOF_REJECT reason=%s class=%s%n",reason,generated);}
 }
 private static final String DYN="com/dfsek/paralithic/functions/dynamic/DynamicFunction",
 CTX="Lcom/dfsek/paralithic/functions/dynamic/Context;",EVAL="("+CTX+"[D)D";
 private static final Set<String> MATH=Set.of("abs","min","max","sin","cos","tan","asin","acos","atan","atan2","pow","sqrt","cbrt","floor","ceil","round","exp","log","log10","log1p","expm1","sinh","cosh","tanh","signum","copySign","hypot","rint","toRadians","toDegrees","fma","scalb");
 public static String inspect(byte[] raw){
  try{
   var r=new ClassReader(raw);if(!r.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_")||!r.getSuperName().equals("java/lang/Object"))return null;
   var names=new TreeSet<String>();boolean[] bad={false};int[] count={0};
   r.accept(new ClassVisitor(ASM9){
    @Override public FieldVisitor visitField(int a,String n,String d,String sig,Object v){if(n.equals(FIELD))bad[0]=true;return null;}
    @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
     if(!n.equals("evaluate")||!d.equals(EVAL))return null;
     count[0]++;if((a&(ACC_NATIVE|ACC_STATIC|ACC_ABSTRACT|ACC_SYNCHRONIZED))!=0)bad[0]=true;
     return new MethodVisitor(ASM9){
      void reject(String why){bad[0]=true;if(AUDIT)audit(why,r.getClassName());}
      @Override public void visitInsn(int op){
       if(op==NOP||(op>=ICONST_M1&&op<=DCONST_1)||op==DALOAD||op==DASTORE||op==ARRAYLENGTH||
          op==DUP||op==DUP2||op==POP||op==POP2||(op>=IADD&&op<=LXOR)||(op>=I2L&&op<=I2S)||(op>=LCMP&&op<=DCMPG)||op==DRETURN)return;
       reject("insn:"+op);
      }
      @Override public void visitVarInsn(int op,int v){
       if(op==ALOAD&&(v>=0&&v<=2))return;
       if(v>=3&&(op==DLOAD||op==ILOAD||op==LLOAD||op==FLOAD||op==DSTORE||op==ISTORE||op==LSTORE||op==FSTORE))return;
       reject("var:"+op+":slot="+v);
      }
      @Override public void visitIntInsn(int op,int v){if(op!=BIPUSH&&op!=SIPUSH&&!(op==NEWARRAY&&v==T_DOUBLE))reject("int:"+op+":operand="+v);}
      @Override public void visitFieldInsn(int op,String o,String n,String d){
       if(op!=GETFIELD||!o.equals(r.getClassName())||!d.equals("L"+DYN+";")||n.isEmpty()||n.contains(";")){reject("field:"+op+":"+o+"."+n+":"+d);return;}names.add(n);
      }
      @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){
       if(op==INVOKEINTERFACE&&itf&&o.equals(DYN)&&n.equals("eval")&&d.equals(EVAL))return;
       if(op==INVOKESTATIC&&(o.equals("java/lang/Math")||o.equals("java/lang/StrictMath"))&&MATH.contains(n)&&d.matches("\\([IDFJ]+\\)[IDFJ]"))return;
       reject("call:"+op+":"+o+"."+n+":"+d);
      }
      @Override public void visitJumpInsn(int op,Label l){if((op<IFEQ||op>IF_ICMPLE)&&op!=GOTO)reject("jump:"+op);}
      @Override public void visitLdcInsn(Object v){if(!(v instanceof Number))reject("ldc:"+(v==null?"null":v.getClass().getName()));}
      @Override public void visitTypeInsn(int op,String t){reject("type:"+op+":"+t);}
      @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... args){reject("indy:"+n+":"+d+":"+h.getOwner());}
      @Override public void visitIincInsn(int v,int i){if(v<3)reject("iinc:"+v);}
      @Override public void visitTableSwitchInsn(int a,int b,Label d,Label... l){reject("table-switch");}
      @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] l){reject("lookup-switch");}
      @Override public void visitMultiANewArrayInsn(String d,int n){reject("multi-array:"+d);}
      @Override public void visitTryCatchBlock(Label a,Label b,Label h,String t){reject("try-catch:"+t);}
     };
    }
   },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
   return count[0]==1&&!bad[0]?String.join(";",names):null;
  }catch(RuntimeException invalid){return null;}
 }
}
