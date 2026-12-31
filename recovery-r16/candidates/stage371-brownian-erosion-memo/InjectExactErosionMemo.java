import java.nio.file.*;import java.util.zip.*;import java.security.*;import java.util.*;import org.objectweb.asm.*;
public final class InjectExactErosionMemo{
 static final String C="com/dfsek/terra/addons/noise/samplers/noise/PseudoErosionSampler",H="com/dfsek/terra/addons/noise/samplers/noise/ErosionMemo";
 public static void main(String[]args)throws Exception{
  byte[] old;try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(C+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("17c36803e2fadb5942188e6d744709971a82d89b101594a270949d2e38b25a44"))throw new IllegalStateException("erosion exact preimage "+sha);
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,0);int[] count={0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    var mv=super.visitMethod(access,name,desc,sig,ex);if(!name.equals("getNoiseRaw")||!desc.equals("(JDD)D"))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){
     @Override public void visitMethodInsn(int op,String owner,String n,String d,boolean itf){
      if(op==Opcodes.INVOKEVIRTUAL&&owner.equals(C)&&n.equals("heightMap")&&d.equals("(JDD)D")){
       super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"sample","(L"+C+";JDD)D",false);count[0]++;
      }else super.visitMethodInsn(op,owner,n,d,itf);
     }
    };
   }
  },0);
  if(count[0]!=1)throw new IllegalStateException("erosion exact callsite count "+count[0]);
  Path dest=Path.of(args[1]).resolve(C+".class");Files.createDirectories(dest.getParent());Files.write(dest,writer.toByteArray());System.out.println("P121_EROSION_EXACT_INJECTION "+sha);
 }
}
