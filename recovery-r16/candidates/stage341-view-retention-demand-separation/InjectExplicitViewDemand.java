import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
/** Exact released core preimage and two isolated callsites. */
public class InjectExplicitViewDemand {
 static final String M="org/powernukkitx/level/generator/ChunkGenerationManager",H="org/powernukkitx/level/generator/ScopedExplicitViewDemand",L="org/powernukkitx/level/Level";
 public static void main(String[]args)throws Exception{
  byte[] old;try(var zip=new ZipFile(args[0])){old=zip.getInputStream(zip.getEntry(M+".class")).readAllBytes();}
  String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
  if(!sha.equals("5c5db3273999cd00ab9309082ca6972a9b12101396e245f5423a226a91742f6c"))throw new IllegalStateException("Manager exact preimage "+sha);
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] count={0,0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex){
    var v=super.visitMethod(access,name,desc,sig,ex);
    boolean needs=name.equals("needsProgress")&&desc.equals("(Lorg/powernukkitx/level/format/Chunk;Lorg/powernukkitx/level/generator/ChunkGenerationState;)Z");
    boolean request=name.equals("requestView")&&desc.equals("(II)V");
    if(!needs&&!request)return v;
    return new MethodVisitor(Opcodes.ASM9,v){
     boolean ceiling=false;
     @Override public void visitMethodInsn(int op,String owner,String n,String d,boolean itf){
      if(request&&owner.equals(M)&&n.equals("onChunkViewAcquired")&&d.equals("(Lorg/powernukkitx/level/format/IChunk;)V")){
       super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,M,"level","L"+L+";");
       super.visitVarInsn(Opcodes.ILOAD,1);super.visitVarInsn(Opcodes.ILOAD,2);
       super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"note","(L"+L+";II)V",false);count[1]++;
      }
      super.visitMethodInsn(op,owner,n,d,itf);
      if(needs&&owner.equals(L)&&n.equals("getChunkViewProgressCeiling")&&d.equals("(J)I"))ceiling=true;
     }
     @Override public void visitJumpInsn(int op,Label label){
      if(needs&&ceiling){
       if(op!=Opcodes.IF_ICMPLE)throw new IllegalStateException("Unexpected native scoped ceiling comparison "+op);
       super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"grantView","(II)Z",false);super.visitJumpInsn(Opcodes.IFEQ,label);count[0]++;ceiling=false;
      }else super.visitJumpInsn(op,label);
     }
    };
   }
  },ClassReader.EXPAND_FRAMES);
  if(count[0]!=1||count[1]!=1)throw new IllegalStateException("unexpected injection counts "+Arrays.toString(count));
  Path dest=Path.of(args[1]).resolve(M+".class");Files.createDirectories(dest.getParent());Files.write(dest,writer.toByteArray());System.out.println("P121_EXPLICIT_VIEW_EXACT_PATCH "+sha+" "+Arrays.toString(count));
 }
}
