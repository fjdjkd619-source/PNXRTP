import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;import org.objectweb.asm.*;
/** Exact one frozen constructor's repeated weighted-grid point body.
 * The native central biome/neighbor order, dmul/dadd/ddiv and grid write stay
 * byte-for-byte in the miss path; hit branches to existing dstore result join. */
public final class InjectExactGridMemo {
 static final String C="com/dfsek/terra/addons/chunkgenerator/generation/math/interpolation/ChunkInterpolator";
 static final String H="com/dfsek/terra/addons/chunkgenerator/generation/math/interpolation/GridMemo";
 static final String D="(Ljava/lang/Object;Ljava/lang/Object;JIIIIII";
 public static void main(String[]args)throws Exception{
  byte[] old;try(var zip=new ZipFile(args[0])){old=zip.getInputStream(zip.getEntry(C+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("16145d8c7a21b2dbf838f9cc30e59ee93908f88faaa9e52717d88c71fc673a5a"))throw new IllegalStateException("Grid exact class preimage "+sha);
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] count={0,0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] ex){
    MethodVisitor mv=super.visitMethod(access,name,desc,signature,ex);
    if(!name.equals("<init>")||!desc.equals("(JIILcom/dfsek/terra/api/world/biome/generation/BiomeProvider;IILcom/dfsek/terra/api/properties/PropertyKey;I)V"))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){
     final Label join=new Label();
     void args(){
      super.visitVarInsn(Opcodes.ALOAD,5);super.visitVarInsn(Opcodes.ALOAD,8);super.visitVarInsn(Opcodes.LLOAD,1);
      for(int local:new int[]{6,7,9,19,26,22})super.visitVarInsn(Opcodes.ILOAD,local);
     }
     @Override public void visitVarInsn(int opcode,int local){
      super.visitVarInsn(opcode,local);
      if(opcode==Opcodes.ISTORE&&local==26){
       args();super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"lookup",D+")Ljava/lang/Double;",false);
       var miss=new Label();super.visitInsn(Opcodes.DUP);super.visitJumpInsn(Opcodes.IFNULL,miss);
       super.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/Double","doubleValue","()D",false);
       super.visitVarInsn(Opcodes.DSTORE,34);super.visitJumpInsn(Opcodes.GOTO,join);
       super.visitLabel(miss);super.visitInsn(Opcodes.POP);count[0]++;
      }
      if(opcode==Opcodes.DSTORE&&local==34){
       args();super.visitVarInsn(Opcodes.DLOAD,34);super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"store",D+"D)V",false);
       super.visitLabel(join);count[1]++;
      }
     }
    };
   }
  },ClassReader.EXPAND_FRAMES);
  if(count[0]!=1||count[1]!=1)throw new IllegalStateException("grid point exact injection mismatch "+Arrays.toString(count));
  Path f=Path.of(args[1]).resolve(C+".class");Files.createDirectories(f.getParent());Files.write(f,writer.toByteArray());System.out.println("P121_GRID_EXACT_INJECTION "+sha+" "+Arrays.toString(count));
 }
}
