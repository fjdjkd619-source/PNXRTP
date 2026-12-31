package r16.expressionprobe;
import java.lang.instrument.*;
import java.security.ProtectionDomain;
import java.util.concurrent.atomic.AtomicLong;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
public final class ExpressionArgumentProbe {
 private static final AtomicLong SEEN=new AtomicLong(),SAFE=new AtomicLong(),UNSAFE=new AtomicLong();
 public record Proof(boolean safe,int reads,String reason){}
 static AbstractInsnNode next(AbstractInsnNode n){for(n=n.getNext();n!=null&&n.getOpcode()<0;n=n.getNext()){}return n;}
 static boolean constantInt(AbstractInsnNode n){if(n==null)return false;int op=n.getOpcode();return op>=Opcodes.ICONST_M1&&op<=Opcodes.ICONST_5||op==Opcodes.BIPUSH||op==Opcodes.SIPUSH||n instanceof LdcInsnNode l&&l.cst instanceof Integer;}
 public static Proof inspect(byte[] bytes){
  ClassNode c=new ClassNode();new ClassReader(bytes).accept(c,ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  int count=0,reads=0;
  for(MethodNode m:c.methods)if(m.name.equals("evaluate")&&m.desc.equals("(Lcom/dfsek/paralithic/functions/dynamic/Context;[D)D")){
   count++;if((m.access&(Opcodes.ACC_STATIC|Opcodes.ACC_NATIVE|Opcodes.ACC_ABSTRACT))!=0)return new Proof(false,reads,"method flags");
   for(AbstractInsnNode n=m.instructions.getFirst();n!=null;n=n.getNext()){
    if(n instanceof VarInsnNode v&&v.var==2){
     if(v.getOpcode()!=Opcodes.ALOAD)return new Proof(false,reads,"outer argument slot write/other opcode "+v.getOpcode());
     var q=next(n);
     if(q!=null&&q.getOpcode()==Opcodes.ARRAYLENGTH){reads++;continue;}
     if(!constantInt(q)||next(q)==null||next(q).getOpcode()!=Opcodes.DALOAD)return new Proof(false,reads,"outer argument array use not scalar read");
     reads++;
    }else if(n instanceof IincInsnNode x&&x.var==2)return new Proof(false,reads,"outer slot increment");
   }
  }
  return count==1?new Proof(true,reads,"all outer argument references consumed by scalar read"):new Proof(false,reads,"evaluate method count "+count);
 }
 public static void premain(String args,Instrumentation inst){
  System.out.println("P121_EXPR_ARG_AGENT_READY");
  inst.addTransformer(new ClassFileTransformer(){
   @Override public byte[] transform(Module mod,ClassLoader loader,String name,Class<?> redef,ProtectionDomain pd,byte[] b){
    if(name==null||!name.startsWith("com/dfsek/paralithic/ExpressionIMPL_"))return null;
    long n=SEEN.incrementAndGet();Proof p;
    try{p=inspect(b);}catch(Throwable bad){p=new Proof(false,0,bad.getClass().getName());}
    if(p.safe())SAFE.incrementAndGet();else UNSAFE.incrementAndGet();
    if(n<=16||n%32==0||!p.safe())System.out.printf("P121_EXPR_ARG_CLASS n=%d safe=%d unsafe=%d class=%s reads=%d reason=%s%n",n,SAFE.get(),UNSAFE.get(),name,p.reads(),p.reason());
    return null;
   }
  });
  Runtime.getRuntime().addShutdownHook(new Thread(()->System.out.printf("P121_EXPR_ARG_FINAL seen=%d safe=%d unsafe=%d%n",SEEN.get(),SAFE.get(),UNSAFE.get()),"expression-argument-report"));
 }
}
