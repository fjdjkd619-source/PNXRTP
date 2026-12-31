import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;import org.objectweb.asm.*;
public final class InjectExpressionScratch {
 static final String BUILDER="com/dfsek/paralithic/eval/ExpressionBuilder",FUNC="com/dfsek/terra/addons/noise/samplers/noise/ExpressionFunction",NORM="com/dfsek/terra/addons/noise/normalizer/ExpressionNormalizer",E="com/dfsek/paralithic/Expression",H="com/dfsek/terra/addons/noise/samplers/noise/ExpressionScratch",FLAG="pnxExactScratchEligible";
 static byte[] read(ZipFile z,String c,String sha)throws Exception{byte[] b=z.getInputStream(z.getEntry(c+".class")).readAllBytes();String actual=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));if(!actual.equals(sha))throw new IllegalStateException(c+" preimage "+actual);return b;}
 static void save(Path root,String c,byte[] b)throws Exception{Path out=root.resolve(c+".class");Files.createDirectories(out.getParent());Files.write(out,b);}
 public static void main(String[]a)throws Exception{Path out=Path.of(a[1]);try(var z=new ZipFile(a[0])){
  save(out,BUILDER,builder(read(z,BUILDER,a.length>2&&a[2].equals("parent")?"f125ba4d741b1918bde103a70ba31507d3e819768a26f441a306e4235508af9c":"e6d5b1d55b2d202c93904f55416eae8c548a6c6d71a3227f32960fb8e8d42157")));
  if(a.length>2&&(a[2].equals("builder")||a[2].equals("parent"))){System.out.println("P121_EXPR_BUILDER_MARKER_ONLY");return;}
  save(out,FUNC,sampler(read(z,FUNC,"f4e67de1a95768e7a13bf6a39e57d96ea45fa22c150ae6a443d64c7e7ff84d7f"),FUNC,false));
  save(out,NORM,sampler(read(z,NORM,"202d239041152c0b01f0c263fb2dd0cc68eebf4cf8d9493912708370795c0432"),NORM,true));
 }System.out.println("P121_EXPR_SCRATCH_EXACT_TRANSFORMS 3");}
 static byte[] builder(byte[] raw){
  var r=new ClassReader(raw);var w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] count={0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){var mv=super.visitMethod(a,n,d,sig,ex);
    if(!n.equals("get")||!d.equals("(Lcom/dfsek/paralithic/node/Node;)L"+E+";"))return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){
     @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      if(op==Opcodes.INVOKEVIRTUAL&&owner.equals("com/dfsek/paralithic/util/DynamicClassLoader")&&name.equals("defineClass")&&desc.equals("(Ljava/lang/String;[B)Ljava/lang/Class;")){
       // Inspect and mark the ACTUAL definition bytes, then pass same
       // verified methods with one synthetic static final marker field.
       super.visitMethodInsn(Opcodes.INVOKESTATIC,"com/dfsek/paralithic/eval/PnxArgumentMarker","markIfSafe","([B)[B",false);
       super.visitMethodInsn(op,owner,name,desc,itf);count[0]++;
      }else super.visitMethodInsn(op,owner,name,desc,itf);
     }
    };}
  },0);if(count[0]!=1)throw new IllegalStateException("builder exact count "+count[0]);return w.toByteArray();
 }
 static byte[] sampler(byte[] raw,String c,boolean norm){
  var r=new ClassReader(raw);var w=new ClassWriter(r,ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);int[] count={0,0,0};
  r.accept(new ClassVisitor(Opcodes.ASM9,w){
   @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){if(n.equals(FLAG))count[2]++;return super.visitField(a,n,d,s,v);}
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){var mv=super.visitMethod(a,n,d,sig,ex);
    if(n.equals("<init>"))return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitInsn(int op){if(op==Opcodes.RETURN){
     super.visitVarInsn(Opcodes.ALOAD,0);super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,c,"expression","L"+E+";");
     super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"eligible","(L"+E+";)Z",false);super.visitFieldInsn(Opcodes.PUTFIELD,c,FLAG,"Z");count[0]++;
    }super.visitInsn(op);}};
    boolean target=norm?n.equals("normalize")&&d.equals("(D)D"):n.equals("getNoiseRaw")&&(d.equals("(JDD)D")||d.equals("(JDDD)D"));
    if(!target)return mv;
    return new MethodVisitor(Opcodes.ASM9,mv){@Override public void visitCode(){super.visitCode();Label fallback=new Label();
     super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,c,FLAG,"Z");super.visitJumpInsn(Opcodes.IFEQ,fallback);
     super.visitVarInsn(Opcodes.ALOAD,0);super.visitFieldInsn(Opcodes.GETFIELD,c,"expression","L"+E+";");
     if(norm){super.visitVarInsn(Opcodes.DLOAD,1);super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"normalize","(L"+E+";D)D",false);}
     else{super.visitVarInsn(Opcodes.LLOAD,1);super.visitVarInsn(Opcodes.DLOAD,3);super.visitVarInsn(Opcodes.DLOAD,5);
      if(d.equals("(JDDD)D")){super.visitVarInsn(Opcodes.DLOAD,7);super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"sample3","(L"+E+";JDDD)D",false);}
      else super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"sample2","(L"+E+";JDD)D",false);}
     super.visitInsn(Opcodes.DRETURN);super.visitLabel(fallback);count[1]++;
    }};
   }
   @Override public void visitEnd(){if(count[2]!=0)throw new IllegalStateException("scratch field collision");super.visitField(Opcodes.ACC_PRIVATE|Opcodes.ACC_FINAL,FLAG,"Z",null,null).visitEnd();super.visitEnd();}
  },0);if(count[0]!=1||count[1]!=(norm?1:2)||count[2]!=0)throw new IllegalStateException("sampler "+c+" exact count "+Arrays.toString(count));return w.toByteArray();
 }
}
