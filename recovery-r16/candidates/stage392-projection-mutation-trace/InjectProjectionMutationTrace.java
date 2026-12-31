import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;import org.objectweb.asm.*;
public final class InjectProjectionMutationTrace {
 static final String C="org/powernukkitx/level/format/Chunk",U="org/powernukkitx/level/format/UnsafeChunk",H="org/powernukkitx/level/format/ProjectionMutationProbe",S="Lorg/powernukkitx/block/BlockState;";
 static void edit(Path jar,Path output,String cls)throws Exception{
  byte[] old;try(var z=new ZipFile(jar.toFile())){var e=z.getEntry(cls+".class");if(e==null)throw new IllegalStateException("missing exact native class");old=z.getInputStream(e).readAllBytes();}
  var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] matches={0},field={0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){if(cls.equals(U)&&n.equals("chunk")&&d.equals("L"+C+";"))field[0]++;return super.visitField(a,n,d,s,v);}
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){var mv=super.visitMethod(a,n,d,s,e);if(!(n.equals("setBlockState")&&d.equals("(III"+S+"I)V")||n.equals("getAndSetBlockState")&&d.equals("(III"+S+"I)"+S)))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitCode(){super.visitCode();matches[0]++;super.visitVarInsn(Opcodes.ALOAD,0);if(cls.equals(U))super.visitFieldInsn(Opcodes.GETFIELD,U,"chunk","L"+C+";");for(int i=1;i<=3;i++)super.visitVarInsn(Opcodes.ILOAD,i);super.visitVarInsn(Opcodes.ALOAD,4);super.visitVarInsn(Opcodes.ILOAD,5);super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"write","(L"+C+";III"+S+"I)V",false);}};
   }
  },0);
  if(matches[0]!=2||cls.equals(U)&&field[0]!=1)throw new IllegalStateException("unexpected exact mutation preimage "+cls+" methods="+matches[0]+" field="+field[0]);
  Path dest=output.resolve(cls+".class");Files.createDirectories(dest.getParent());Files.write(dest,w.toByteArray());System.out.println("P121_PROJECTION_MUTATION_CALLSITE "+cls+" sha="+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old))+" count=2");
 }
 public static void main(String[]a)throws Exception{edit(Path.of(a[0]),Path.of(a[1]),C);edit(Path.of(a[0]),Path.of(a[1]),U);}
}
