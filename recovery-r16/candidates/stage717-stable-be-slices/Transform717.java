import org.objectweb.asm.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import static org.objectweb.asm.Opcodes.*;

/** Only inject after original exact byte conversion at native writeBatch.put, reversible. */
public class Transform717 {
 static final String CLS="org/powernukkitx/level/format/leveldb/LevelDBChunkSerializer.class";
 static final String METHOD="serializeTileAndEntity(Lorg/iq80/leveldb/WriteBatch;Lorg/powernukkitx/level/format/IChunk;Z)V";
 static final String BASE="fb3677c2a1a68ef4e099fc3391a0d9941c2254940d99a3dd204006db5c3f0004";
 static final String UTIL="org/powernukkitx/utils/Utils";
 static final String HELPER="org/powernukkitx/level/format/leveldb/StableBlockEntityOrder717";
 static final String CONVERT="(Lio/netty/buffer/ByteBuf;)[B";
 static final String ORDER="([BLorg/powernukkitx/level/format/IChunk;)[B";
 static void require(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 static byte[] modify(byte[] bytes,boolean inverse){
  var r=new ClassReader(bytes);var w=new ClassWriter(r,0);int[] methods={0};
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var mv=super.visitMethod(a,n,d,s,e);
    if(!(n+d).equals(METHOD))return mv;
    methods[0]++;
    return new MethodVisitor(ASM9,mv){
      int done=0,state=0;
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKESTATIC&&owner.equals(UTIL)&&name.equals("convertByteBuf2Array")&&desc.equals(CONVERT)&&!itf){
        require(state==0&&done==0,"unexpected conversion path");
        super.visitMethodInsn(op,owner,name,desc,itf);
        if(inverse)state=1;else{
         super.visitVarInsn(ALOAD,2);
         super.visitMethodInsn(INVOKESTATIC,HELPER,"order",ORDER,false);
         done++;
        }return;
       }
       if(inverse&&state==2){
        require(op==INVOKESTATIC&&owner.equals(HELPER)&&name.equals("order")&&desc.equals(ORDER)&&!itf,"helper inverse");
        state=0;done++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
      @Override public void visitVarInsn(int op,int var){
       if(inverse&&state==1){require(op==ALOAD&&var==2,"helper original chunk arg");state=2;return;}
       super.visitVarInsn(op,var);
      }
      @Override public void visitMaxs(int maxStack,int maxLocals){
       // Original max stack includes exception logging argument array; injected temporary peak is four references.
       require(maxStack>=4,"original verifier stack insufficient");super.visitMaxs(maxStack,maxLocals);
      }
      @Override public void visitEnd(){require(done==1&&state==0,"exact serializer conversion missing");super.visitEnd();}
    };
   }
  },0);
  require(methods[0]==1,"serializer method set");return w.toByteArray();
 }
 public static void main(String[] args)throws Exception{
  byte[] base;try(var z=new ZipFile(args[0])){base=ExactClassComposition.read(z,CLS);}
  require(ExactClassComposition.sha(base).equals(BASE),"actual Stage703 serializer SHA");
  byte[] out=modify(base,false),back=modify(out,true);var methods=Set.of(METHOD);
  require(ExactClassComposition.changed(base,out).equals(methods),"unexpected method change");
  require(Arrays.equals(ExactClassComposition.canonical(base,methods,0),ExactClassComposition.canonical(out,methods,0)),"unrelated class drift");
  require(Arrays.equals(ExactClassComposition.canonical(base,Set.of(),0),ExactClassComposition.canonical(back,Set.of(),0)),"exact inverse mismatch");
  Files.write(Path.of(args[1]),out);
  System.out.println("P121_STAGE717_EXACT_SERIALIZER_METHOD original="+BASE+" overlay="+ExactClassComposition.sha(out)+" method="+METHOD+" inverseExact=true");
 }
}
