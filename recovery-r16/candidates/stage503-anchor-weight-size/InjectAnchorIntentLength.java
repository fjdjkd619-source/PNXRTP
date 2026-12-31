import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;
import org.objectweb.asm.*;
/** Preserve original pinned adapter class bytes semantically; append one package-private
 * array-length getter only. No original method or field rewritten. */
public final class InjectAnchorIntentLength{
 static final String PREFIX="org/powernukkitx/terra/crosschunk/journal/";
 static void inject(ZipFile zip,Path out,String type,String field,String getter)throws Exception{
  String name=PREFIX+type,path=name+".class";byte[] raw=zip.getInputStream(zip.getEntry(path)).readAllBytes();
  var reader=new ClassReader(raw);if(!reader.getClassName().equals(name))throw new IllegalStateException("class preimage");
  var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] count={0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public FieldVisitor visitField(int access,String n,String d,String sig,Object value){
    if(n.equals(field)){
     if(!d.equals("[B")||(access&(Opcodes.ACC_PRIVATE|Opcodes.ACC_FINAL|Opcodes.ACC_STATIC))!=(Opcodes.ACC_PRIVATE|Opcodes.ACC_FINAL))throw new IllegalStateException("expected immutable array");
     count[0]++;
    }
    return super.visitField(access,n,d,sig,value);
   }
   @Override public MethodVisitor visitMethod(int access,String n,String desc,String sig,String[] ex){
    if(n.equals(getter))throw new IllegalStateException("getter collision");
    return super.visitMethod(access,n,desc,sig,ex);
   }
   @Override public void visitEnd(){
    if(count[0]!=1)throw new IllegalStateException("exact array field count");
    var m=super.visitMethod(0,getter,"()I",null,null);
    m.visitCode();m.visitVarInsn(Opcodes.ALOAD,0);m.visitFieldInsn(Opcodes.GETFIELD,name,field,"[B");m.visitInsn(Opcodes.ARRAYLENGTH);m.visitInsn(Opcodes.IRETURN);m.visitMaxs(1,1);m.visitEnd();super.visitEnd();
   }
  },0);
  Path target=out.resolve(path);if(Files.exists(target))throw new IllegalStateException("unexpected prior overlay");
  Files.createDirectories(target.getParent());Files.write(target,writer.toByteArray());
  System.out.printf("P121_ANCHOR_LENGTH_OVERLAY class=%s original=%s%n",type,HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)));
 }
 public static void main(String[] args)throws Exception{try(var z=new ZipFile(args[0])){
  Path out=Path.of(args[1]);inject(z,out,"BlockWrite","canonicalState","canonicalStateLength");
  inject(z,out,"BlockEntityIntent","payload","payloadLength");inject(z,out,"EntitySpawnIntent","payload","payloadLength");
 }}
}
