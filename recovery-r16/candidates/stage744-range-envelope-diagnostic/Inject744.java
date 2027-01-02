import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Exact method-entry and return observation only. Original provider method body preserved. */
public final class Inject744 implements Opcodes {
 static final String P="com/dfsek/terra/addons/biome/extrusion/BiomeExtrusionProvider";
 static final String H="com/dfsek/terra/addons/biome/extrusion/RangeEnvelope744";
 static final String S="L"+H+"$Sample;";
 static final String DESC="(Lcom/dfsek/terra/api/world/biome/Biome;IIIJ)Lcom/dfsek/terra/api/world/biome/Biome;";
 static final String TARGET="extrude"+DESC;
 static final String JAR="8b99c0ed889fee1156603e5911553a94acca14ed7c01813e5722b33969a34dc6";
 static final String OLD="45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63";
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static byte[] transform(byte[] raw){
  var reader=new ClassReader(raw);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
  int[] count=new int[3];
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    var base=super.visitMethod(access,name,desc,sig,ex);
    if(!(name+desc).equals(TARGET))return base;
    count[0]++;
    return new MethodVisitor(ASM9,base){
      @Override public void visitCode(){
       super.visitCode();
       super.visitVarInsn(ALOAD,0);
       super.visitFieldInsn(GETFIELD,P,"extrusions","Ljava/util/List;");
       super.visitVarInsn(ALOAD,1);
       super.visitVarInsn(ILOAD,3);
       super.visitMethodInsn(INVOKESTATIC,H,"begin","(Ljava/util/List;Ljava/lang/Object;I)"+S,false);
       super.visitVarInsn(ASTORE,9);count[1]++;
      }
      @Override public void visitInsn(int op){
       if(op==ARETURN){
        count[2]++;super.visitInsn(DUP);super.visitVarInsn(ALOAD,9);super.visitInsn(SWAP);
        super.visitMethodInsn(INVOKESTATIC,H,"end","("+S+"Ljava/lang/Object;)V",false);
       }
       super.visitInsn(op);
      }
      @Override public void visitMaxs(int maxStack,int maxLocals){
       need(maxLocals==9,"unexpected native locals "+maxLocals);super.visitMaxs(maxStack,10);
      }
    };
   }
  },0);
  need(Arrays.equals(count,new int[]{1,1,1}),"hook cardinality "+Arrays.toString(count));
  byte[] out=writer.toByteArray();
  need(ExactClassComposition.changed(raw,out).equals(Set.of(TARGET)),"unexpected method image change");
  need(Arrays.equals(ExactClassComposition.canonical(raw,Set.of(TARGET),0),ExactClassComposition.canonical(out,Set.of(TARGET),0)),"non-target class change");
  return out;
 }
 public static void main(String[] args)throws Exception{
  need(args.length==2,"exact original addon jar and output class dir");
  Path original=Path.of(args[0]),out=Path.of(args[1]);
  need(ExactClassComposition.sha(Files.readAllBytes(original)).equals(JAR),"exact extrusion addon");
  try(var a=new ZipFile(original.toFile())){
   byte[] raw=ExactClassComposition.read(a,P+".class");
   need(ExactClassComposition.sha(raw).equals(OLD),"exact provider preimage");
   byte[] patched=transform(raw);Path path=out.resolve(P+".class");Files.createDirectories(path.getParent());Files.write(path,patched);
   System.out.println("P121_STAGE744_HOOK_SHA class="+P+" pre="+OLD+" post="+ExactClassComposition.sha(patched));
  }
 }
}
