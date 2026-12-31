package r16.expressionprobe;
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
public final class ExpressionArgumentProbe {
 public record Proof(boolean safe,int reads,String reason){}
 private static final class EvalVisitor extends MethodVisitor{
  int state,reads;String failure;
  EvalVisitor(){super(Opcodes.ASM9);}
  void fail(String s){if(failure==null)failure=s;}
  void other(String s){if(state!=0)fail("outer array followed by "+s);state=0;}
  @Override public void visitVarInsn(int op,int var){
   other("var");if(var==2){if(op==Opcodes.ALOAD)state=1;else fail("outer slot opcode "+op);}
  }
  @Override public void visitInsn(int op){
   if(state==1){if(op==Opcodes.ARRAYLENGTH){reads++;state=0;}else if(op>=Opcodes.ICONST_M1&&op<=Opcodes.ICONST_5)state=2;else other("insn "+op);}
   else if(state==2){if(op==Opcodes.DALOAD){reads++;state=0;}else other("insn "+op);}
  }
  @Override public void visitIntInsn(int op,int operand){if(state==1&&(op==Opcodes.BIPUSH||op==Opcodes.SIPUSH))state=2;else other("int "+op);}
  @Override public void visitLdcInsn(Object value){if(state==1&&value instanceof Integer)state=2;else other("ldc");}
  @Override public void visitTypeInsn(int op,String type){other("type");}
  @Override public void visitFieldInsn(int op,String owner,String name,String desc){other("field");}
  @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){other("call");}
  @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... args){other("indy");}
  @Override public void visitJumpInsn(int op,Label label){other("jump");}
  @Override public void visitIincInsn(int var,int incr){other("iinc");if(var==2)fail("outer slot iinc");}
  @Override public void visitTableSwitchInsn(int min,int max,Label dflt,Label... labels){other("tableswitch");}
  @Override public void visitLookupSwitchInsn(Label dflt,int[] keys,Label[] labels){other("lookupswitch");}
  @Override public void visitMultiANewArrayInsn(String desc,int dims){other("multianewarray");}
  @Override public void visitEnd(){other("method end");}
 }
 public static Proof inspect(byte[] bytes){
  var found=new ArrayList<EvalVisitor>();var invalid=new boolean[1];
  new ClassReader(bytes).accept(new ClassVisitor(Opcodes.ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    if(!n.equals("evaluate")||!d.equals("(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D"))return null;
    if((a&(Opcodes.ACC_STATIC|Opcodes.ACC_NATIVE|Opcodes.ACC_ABSTRACT))!=0)invalid[0]=true;
    EvalVisitor m=new EvalVisitor();found.add(m);return m;
   }
  },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  if(invalid[0]||found.size()!=1)return new Proof(false,0,"evaluate method/flags "+found.size());
  var m=found.getFirst();return new Proof(m.failure==null,m.reads,m.failure==null?"all outer arguments scalar read only":m.failure);
 }
 public static void main(String[] args)throws Exception{
  long seen=0,safe=0,unsafe=0,reads=0;
  try(var files=Files.walk(Path.of(args[0]))){
   for(var f:files.filter(x->Files.isRegularFile(x)&&x.getFileName().toString().endsWith(".class")).toList()){
    byte[] b=Files.readAllBytes(f);var c=new ClassReader(b);if(!c.getClassName().startsWith("com/dfsek/paralithic/ExpressionIMPL_"))continue;
    Proof p=inspect(b);seen++;if(p.safe())safe++;else unsafe++;reads+=p.reads();
    if(seen<=16||!p.safe()||(seen&31)==0)System.out.printf("P121_EXPR_ARG_CLASS n=%d safe=%d unsafe=%d class=%s reads=%d reason=%s%n",seen,safe,unsafe,c.getClassName(),p.reads(),p.reason());
   }
  }
  System.out.printf("P121_EXPR_ARG_FINAL seen=%d safe=%d unsafe=%d reads=%d%n",seen,safe,unsafe,reads);
  if(seen==0)throw new AssertionError("no exact generated expression classes dumped");
 }
}
