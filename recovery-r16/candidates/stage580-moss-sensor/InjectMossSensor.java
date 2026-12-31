import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;import org.objectweb.asm.*;
public class InjectMossSensor {
 static final String SENSOR="org/powernukkitx/entity/ai/sensor/BlockSensor",ENTITY="org/powernukkitx/entity/EntityIntelligent",NAMED="org/powernukkitx/network/positiontracking/NamedPosition";
 static byte[] read(ZipFile z,String n)throws Exception{return z.getInputStream(z.getEntry(n+".class")).readAllBytes();}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 public static void main(String[] a)throws Exception{
  byte[] old,named;try(var z=new ZipFile(a[0])){old=read(z,SENSOR);named=read(z,NAMED);}
  if(!sha(old).equals("a6c7e3ae84d5efcb4fd95e5d4f2305f1c9c608e11d0badf40e34e57cc9e02d8d"))throw new IllegalStateException("sensor preimage");
  // Exact NamedPosition no-argument constructor is only Vector3.<init>().
  List<String> body=new ArrayList<>();new ClassReader(named).accept(new ClassVisitor(Opcodes.ASM9){
   @Override public MethodVisitor visitMethod(int access,String n,String d,String sig,String[] ex){
    if(!n.equals("<init>")||!d.equals("()V"))return null;
    return new MethodVisitor(Opcodes.ASM9){
     @Override public void visitVarInsn(int o,int v){body.add(o+":"+v);}
     @Override public void visitMethodInsn(int o,String owner,String name,String d,boolean itf){body.add(o+":"+owner+":"+name+":"+d);}
     @Override public void visitInsn(int o){body.add(""+o);}
     @Override public void visitFieldInsn(int o,String owner,String n,String d){body.add("field");}
     @Override public void visitTypeInsn(int o,String t){body.add("type");}
     @Override public void visitJumpInsn(int o,Label l){body.add("jump");}
     @Override public void visitIntInsn(int o,int n){body.add("int");}
     @Override public void visitLdcInsn(Object x){body.add("ldc");}
     @Override public void visitInvokeDynamicInsn(String n,String d,Handle b,Object... args){body.add("indy");}
    };
   }},ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  if(!body.equals(List.of("25:0","183:org/powernukkitx/math/Vector3:<init>:()V","177")))throw new IllegalStateException("unexpected NamedPosition constructor "+body);
  Path gen=Path.of(a[2]);Files.createDirectories(gen.getParent());Files.writeString(gen,"package org.powernukkitx.entity.ai.sensor; final class MossSensorPins{static final String NAMED=\""+sha(named)+"\";}\n");
  ClassReader r=new ClassReader(old);ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] found={0,0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public FieldVisitor visitField(int a,String n,String d,String sig,Object v){if(n.equals("searchOffsets")&&d.equals("[I"))found[0]++;return super.visitField(a,n,d,sig,v);}
   @Override public MethodVisitor visitMethod(int access,String n,String d,String sig,String[] ex){
    MethodVisitor v=super.visitMethod(access,n,d,sig,ex);
    if(!n.equals("sense")||!d.equals("(L"+ENTITY+";)V"))return v;found[1]++;
    return new MethodVisitor(Opcodes.ASM9,v){
     @Override public void visitCode(){super.visitCode();super.visitVarInsn(Opcodes.ALOAD,0);super.visitVarInsn(Opcodes.ALOAD,1);super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,SENSOR,"searchOffsets","[I");
      super.visitMethodInsn(Opcodes.INVOKESTATIC,"org/powernukkitx/entity/ai/sensor/MossSensorFast","trySense","(L"+SENSOR+";L"+ENTITY+";[I)Z",false);
      Label legacy=new Label();super.visitJumpInsn(Opcodes.IFEQ,legacy);super.visitInsn(Opcodes.RETURN);super.visitLabel(legacy);
     }};
   }
  },ClassReader.EXPAND_FRAMES);
  if(found[0]!=1||found[1]!=1)throw new IllegalStateException("sensor schema "+Arrays.toString(found));
  Path dest=Path.of(a[1]).resolve(SENSOR+".class");Files.createDirectories(dest.getParent());Files.write(dest,w.toByteArray());
  System.out.println("P121_SENSOR_INJECT exactSensor="+sha(old)+" named="+sha(named));
 }
}
