import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;
public final class InjectStage712 implements Opcodes {
 static final String P="org/powernukkitx/terra/crosschunk/bounds/P121SparseReach";
 static final String H="org/powernukkitx/terra/crosschunk/bounds/SparseVerifyMirror712";
 static final String K=P+"$TargetKey";
 static final String F="stage712Mirror";
 static final String TD="(JII)Ljava/util/Set;";
 static final String VD="(JLorg/powernukkitx/terra/crosschunk/journal/ChunkPos;II)V";
 static void req(boolean b,String m){ExactClassComposition.require(b,m);}
 static void mirror(MethodVisitor mv){mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,P,F,"L"+H+";");}
 static Map<String,String> fields(byte[] bytes){
  Map<String,String> out=new TreeMap<>();
  new ClassReader(bytes).accept(new ClassVisitor(ASM9){public FieldVisitor visitField(int a,String n,String d,String s,Object v){out.put(n,a+":"+d+":"+s+":"+v);return null;}},0);
  return out;
 }
 public static void main(String[] args)throws Exception{
  req(args.length==2,"exact Stage703b adapter and output directory");
  Path ad=Path.of(args[0]);req(ExactClassComposition.sha(Files.readAllBytes(ad)).equals("6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"),"adapter pin");
  byte[] old;try(var z=new ZipFile(ad.toFile())){
   old=ExactClassComposition.read(z,P+".class");
   req(ExactClassComposition.sha(old).equals("3421d3b68ad52e66baab69034fe03b95d00f6b341629661e57dba3efa7fe698a"),"Stage680 exact sparse class");
   req(ExactClassComposition.sha(ExactClassComposition.read(z,"org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler.class")).equals("fc916edd914b025b1e8e4bd1298519cf79c4fdfc9c911936794e245fbe7b79b6"),"immutable fallback exact");
   req(ExactClassComposition.sha(ExactClassComposition.read(z,"org/powernukkitx/terra/crosschunk/journal/ChunkPos.class")).equals("7afb5acedf359a0f31a475ef991b34807feb9d0f650636ff5e4da55c575926a3"),"immutable coordinate exact");
   req(ExactClassComposition.sha(ExactClassComposition.read(z,K+".class")).equals("d68ccdc908ec1a7af999dd584c42985ae0762d685459de579bb630e2a01bc4b9"),"immutable native key exact");
  }
  var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);int[] counts=new int[5];
  cr.accept(new ClassVisitor(ASM9,cw){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var mv=super.visitMethod(a,n,d,s,e);
    if(n.equals("<init>")&&d.equals("(Lcom/dfsek/terra/api/config/ConfigPack;)V"))return new MethodVisitor(ASM9,mv){
      @Override public void visitInsn(int op){if(op==RETURN){counts[0]++;super.visitVarInsn(ALOAD,0);super.visitMethodInsn(INVOKESTATIC,H,"create","()L"+H+";",false);super.visitFieldInsn(PUTFIELD,P,F,"L"+H+";");}super.visitInsn(op);}
    };
    if(n.equals("target")&&d.equals(TD)){
      req((a&ACC_SYNCHRONIZED)!=0,"target native monitor changed");return new MethodVisitor(ASM9,mv){
       @Override public void visitInsn(int op){if(op==ARETURN){counts[1]++;super.visitInsn(DUP);mirror(mv);super.visitVarInsn(LLOAD,1);super.visitVarInsn(ILOAD,3);super.visitVarInsn(ILOAD,4);super.visitMethodInsn(INVOKESTATIC,H,"publish","(Ljava/util/Set;L"+H+";JII)V",false);}super.visitInsn(op);}
       @Override public void visitMethodInsn(int op,String o,String m,String md,boolean itf){
        if(op==INVOKEVIRTUAL&&o.equals("java/util/LinkedHashMap")&&m.equals("remove")&&md.equals("(Ljava/lang/Object;)Ljava/lang/Object;")){
          counts[2]++;super.visitInsn(DUP);super.visitTypeInsn(CHECKCAST,K);super.visitVarInsn(ASTORE,13);
          mirror(mv);super.visitVarInsn(ALOAD,13);super.visitMethodInsn(INVOKEVIRTUAL,K,"seed","()J",false);super.visitVarInsn(ALOAD,13);super.visitMethodInsn(INVOKEVIRTUAL,K,"x","()I",false);super.visitVarInsn(ALOAD,13);super.visitMethodInsn(INVOKEVIRTUAL,K,"z","()I",false);super.visitMethodInsn(INVOKESTATIC,H,"invalidate","(L"+H+";JII)V",false);
        }super.visitMethodInsn(op,o,m,md,itf);
       }
      };
    }
    if(n.equals("verifyTarget")&&d.equals(VD))return new MethodVisitor(ASM9,mv){
      @Override public void visitMethodInsn(int op,String o,String m,String md,boolean itf){
        if(op==INVOKEVIRTUAL&&o.equals(P)&&m.equals("target")&&md.equals(TD)){
          counts[3]++;mirror(mv);super.visitMethodInsn(INVOKESTATIC,H,"lookupOrNative","(L"+P+";JIIL"+H+";)Ljava/util/Set;",false);return;
        }
        if(o.equals("java/util/Set")&&m.equals("contains")&&md.equals("(Ljava/lang/Object;)Z"))counts[4]++;
        super.visitMethodInsn(op,o,m,md,itf);
      }
    };
    return mv;
   }
   @Override public void visitEnd(){super.visitField(ACC_PRIVATE|ACC_FINAL,F,"L"+H+";",null,null).visitEnd();super.visitEnd();}
  },0);
  req(Arrays.equals(counts,new int[]{1,2,1,1,1}),"injection counts "+Arrays.toString(counts));
  byte[] out=cw.toByteArray();var changed=ExactClassComposition.changed(old,out);
  req(changed.equals(Set.of("<init>(Lcom/dfsek/terra/api/config/ConfigPack;)V","target"+TD,"verifyTarget"+VD)),"exact method set "+changed);
  req(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(out)),"parameter drift");
  var before=fields(old);var after=fields(out);req(after.remove(F)!=null&&before.equals(after),"native fields changed");
  Path dst=Path.of(args[1],P+".class");Files.createDirectories(dst.getParent());Files.write(dst,out);
  System.out.println("P121_STAGE712_EXACT_OVERLAY old="+ExactClassComposition.sha(old)+" new="+ExactClassComposition.sha(out)+" changes="+changed+" counts="+Arrays.toString(counts));
 }
}
