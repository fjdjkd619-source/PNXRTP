import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Exact one-method legacy shard decoder overlay; every other method_info is copied. */
public final class Transform745 implements Opcodes {
 static final String P="org/powernukkitx/terra/crosschunk/journal/";
 static final String C=P+"JournalShardedIndex", H=P+"LegacyAsciiKey745";
 static final String D="([B)Ljava/lang/String;", TARGET="decodeKey"+D;
 static void req(boolean x,String m){if(!x)throw new IllegalStateException(m);}
 static byte[] stripped(byte[] in){
  var w=new ClassWriter(0);
  new ClassReader(in).accept(new ClassVisitor(ASM9,w){
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return (n+d).equals(TARGET)?null:super.visitMethod(a,n,d,s,e);}
   public void visitAttribute(Attribute a){throw new IllegalStateException("unknown "+a.type);}
  },ClassReader.SKIP_DEBUG);
  return w.toByteArray();
 }
 static byte[] transform(byte[] old)throws Exception{
  req(ExactClassComposition.sha(old).equals("680f03e2e32e1b4eb371ac4c2018031258427eb07038df99f611d27fe0f11357"),"exact frozen legacy index class");
  var cr=new ClassReader(old);req(cr.getClassName().equals(C),"exact class owner");
  var dw=new ClassWriter(ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
  int[] scope={0};
  cr.accept(new ClassVisitor(ASM9){
   public void visit(int v,int a,String n,String s,String parent,String[] itf){dw.visit(v,a,n,s,parent,itf);}
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    if(!(n+d).equals(TARGET))return null;
    req(a==(ACC_PRIVATE|ACC_STATIC)&&s==null&&Arrays.equals(e,new String[]{"java/io/IOException"}),"exact target signature");
    scope[0]++;var m=dw.visitMethod(a,n,d,s,e);
    return new MethodVisitor(ASM9,m){
     int returns,throwsCount,decoder,decode,catchCount,wrap;
     public void visitCode(){
      super.visitCode();
      Label fallback=new Label(),oldPath=new Label();
      // This prologue is outside the original strict decoder try/catch.
      super.visitFieldInsn(GETSTATIC,H,"ENABLED","Z");
      super.visitJumpInsn(IFEQ,oldPath);
      super.visitVarInsn(ALOAD,0);
      super.visitMethodInsn(INVOKESTATIC,H,"tryAscii",D,false);
      super.visitInsn(DUP);super.visitJumpInsn(IFNULL,fallback);super.visitInsn(ARETURN);
      super.visitLabel(fallback);super.visitInsn(POP);super.visitLabel(oldPath);
     }
     public void visitTryCatchBlock(Label a,Label b,Label c,String type){
      req("java/nio/charset/CharacterCodingException".equals(type),"exact original catch");
      catchCount++;super.visitTryCatchBlock(a,b,c,type);
     }
     public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      if(op==INVOKEVIRTUAL&&owner.equals("java/nio/charset/Charset")&&name.equals("newDecoder")&&desc.equals("()Ljava/nio/charset/CharsetDecoder;"))decoder++;
      if(op==INVOKESTATIC&&owner.equals("java/nio/ByteBuffer")&&name.equals("wrap")&&desc.equals("([B)Ljava/nio/ByteBuffer;"))wrap++;
      if(op==INVOKEVIRTUAL&&owner.equals("java/nio/charset/CharsetDecoder")&&name.equals("decode")&&desc.equals("(Ljava/nio/ByteBuffer;)Ljava/nio/CharBuffer;"))decode++;
      super.visitMethodInsn(op,owner,name,desc,itf);
     }
     public void visitInsn(int op){
      if(op==ARETURN){returns++;super.visitMethodInsn(INVOKESTATIC,H,"legacySuccess","()V",false);}
      if(op==ATHROW)throwsCount++;
      super.visitInsn(op);
     }
     public void visitEnd(){req(returns==1&&throwsCount==1&&decoder==1&&wrap==1&&decode==1&&catchCount==1,"exact old decoder anchors");super.visitEnd();}
    };
   }
   public void visitEnd(){req(scope[0]==1,"exact one decoder");dw.visitEnd();}
  },ClassReader.SKIP_FRAMES);
  var donor=dw.toByteArray();var out=new ClassWriter(cr,0);
  cr.accept(new ClassVisitor(ASM9,out){
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return (n+d).equals(TARGET)?null:super.visitMethod(a,n,d,s,e);}
   public void visitEnd(){
    new ClassReader(donor).accept(new ClassVisitor(ASM9){
     public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){req((n+d).equals(TARGET),"unrelated donor");return out.visitMethod(a,n,d,s,e);}
    },0);super.visitEnd();
   }
  },0);
  byte[] result=out.toByteArray();
  req(Arrays.equals(stripped(old),stripped(result)),"unrelated class canonical semantic change");
  var bm=ExactClassComposition.methodParameters(old);var nm=ExactClassComposition.methodParameters(result);
  req(bm.equals(nm),"method signature/parameters changed");
  var before=ExactClassComposition.images(old);var after=ExactClassComposition.images(result);
  req(before.keySet().equals(after.keySet()),"method set changed");
  int kept=0;
  for(var e:before.entrySet())if(!e.getKey().equals(TARGET)){req(Arrays.equals(e.getValue(),after.get(e.getKey())),"unrelated exact method image "+e.getKey());kept++;}
  req(!Arrays.equals(before.get(TARGET),after.get(TARGET)),"decoder unchanged unexpectedly");
  System.out.println("P121_STAGE745_EXACT_FROZEN_METHOD_OVERLAY old="+ExactClassComposition.sha(old)+" new="+ExactClassComposition.sha(result)+" kept="+kept+" target=decodeKey");
  return result;
 }
 public static void main(String[] args)throws Exception{
  req(args.length==2,"frozen adapter and candidate class dir");
  try(var z=new ZipFile(args[0])){
   byte[] result=transform(ExactClassComposition.read(z,C+".class"));
   var p=Path.of(args[1]).resolve(C+".class");Files.createDirectories(p.getParent());Files.write(p,result);
  }
 }
}
