import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
public class Surrogate740 {
  public static void main(String[] args)throws Exception{
    byte[] b=Files.readAllBytes(Path.of(args[0]));ClassReader r=new ClassReader(b);ClassWriter w=new ClassWriter(0);
    ClassVisitor v=new ClassVisitor(Opcodes.ASM9,w){
      @Override public void visit(int ver,int acc,String name,String sign,String sup,String[] intr){
        w.visit(Opcodes.V21,Opcodes.ACC_PUBLIC|Opcodes.ACC_SUPER,name,null,"java/lang/Object",null);
      }
      @Override public FieldVisitor visitField(int a,String n,String d,String s,Object val){
        if(Set.of("coldGenerationAccess","nativeEnvelopeAccess","stage740EverEnteredPrivateColdScope","stage740PrivateAccessInitialized","stage740EntryReported","stage740BypassReported").contains(n))return w.visitField(a,n,d,s,val);
        return null;
      }
      @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
        if(Set.of("hasPrivateColdAccess","stage740TraceEntry","stage740TraceOnce").contains(n))return w.visitMethod(a,n,d,s,e);
        return null;
      }
      @Override public void visitNestMember(String s){}
      @Override public void visitNestHost(String s){}
      @Override public void visitInnerClass(String n,String o,String i,int a){}
      @Override public void visitSource(String s,String d){}
      @Override public void visitEnd(){w.visitEnd();}
    };
    r.accept(v,0);
    Path p=Path.of(args[1]);Files.createDirectories(p.getParent());Files.write(p,w.toByteArray());
  }
}