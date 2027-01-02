import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

public final class InjectStage779 implements Opcodes {
 static final String P="org/powernukkitx/terra/crosschunk/finalize/";
 static final String C=P+"ChunkFinalizationCoordinator",F=P+"PnxCrossChunkFinalizer",H=P+"OwnerPersistence779";
 static final String R="org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime";
 static final String POS="org/powernukkitx/terra/crosschunk/journal/ChunkPos";
 static final String D="(L"+R+";Lorg/powernukkitx/level/Level;Lorg/powernukkitx/level/format/IChunk;)V";
 static final String CD="(L"+C+"$Prepared;Ljava/util/function/Supplier;)V";
 static final String LM="lambda$publishAfterStorageComplete$1(L"+R+";Lorg/powernukkitx/level/Level;Lorg/powernukkitx/level/format/IChunk;L"+POS+";Ljava/util/concurrent/CompletableFuture;)V";
 static final Set<String> MARKS=Set.of("coordinatorEntry","save","entity","blockEntity","physics","ack","ackReturned","returnEarly","returnAck");
 static void req(boolean b,String m){ExactClassComposition.require(b,m);}
 static class Count {final Map<String,Integer> n=new TreeMap<>();void add(String s){n.merge(s,1,Integer::sum);} }
 static byte[] edit(byte[] in,boolean coord,boolean reverse,Count counts){
  var cr=new ClassReader(in);var cw=new ClassWriter(cr,0);
  String method=coord?"persist"+CD:LM;
  cr.accept(new ClassVisitor(ASM9,cw){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var mv=super.visitMethod(a,n,d,s,e);
    if(!(n+d).equals(method))return mv;
    return new MethodVisitor(ASM9,mv){
     int journal,returns;
     void mark(String m){counts.add(m);super.visitMethodInsn(INVOKESTATIC,H,m,"()V",false);}
     @Override public void visitCode(){super.visitCode();if(coord&&!reverse)mark("coordinatorEntry");}
     @Override public void visitMethodInsn(int op,String o,String m,String md,boolean itf){
      if(coord){
       if(reverse&&o.equals(H)&&MARKS.contains(m)&&md.equals("()V")&&op==INVOKESTATIC&&!itf){counts.add(m);return;}
       if(!reverse){
        String q=null;boolean postAck=false;
        if(op==INVOKEINTERFACE&&o.equals(C+"$ChunkHandle")&&md.equals("()V")){
         q=switch(m){case "saveDurably"->"save";case "confirmEntitySpawnIntents"->"entity";case "confirmBlockEntityIntents"->"blockEntity";default->null;};
        }
        if(op==INVOKEINTERFACE&&o.equals("java/util/List")&&m.equals("isEmpty")&&md.equals("()Z"))q="physics";
        if(op==INVOKESTATIC&&o.equals("org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler")&&m.equals("journalOperation")){
         if(++journal==2){q="ack";postAck=true;}
        }
        if(q!=null)mark(q);
        super.visitMethodInsn(op,o,m,md,itf);
        if(postAck)mark("ackReturned");
        return;
       }
      } else {
       if(op==INVOKESTATIC&&!itf&&md.equals(D)&&o.equals(reverse?H:F)&&m.equals(reverse?"scheduled":"persistTarget")){
        counts.add("scheduled");
        super.visitMethodInsn(INVOKESTATIC,reverse?F:H,reverse?"persistTarget":"scheduled",md,false);return;
       }
      }
      super.visitMethodInsn(op,o,m,md,itf);
     }
     @Override public void visitInsn(int op){
      if(coord&&!reverse&&op==RETURN){returns++;mark(returns==1?"returnEarly":"returnAck");}
      super.visitInsn(op);
     }
     @Override public void visitEnd(){if(coord&&!reverse)req(journal==2&&returns==2,"exact native journal/return sites");super.visitEnd();}
    };
   }
  },0);
  return cw.toByteArray();
 }
 static void prove(byte[] old,Path dst,boolean coord)throws Exception{
  String target=coord?"persist"+CD:LM;
  Count f=new Count(),r=new Count();byte[] n=edit(old,coord,false,f),back=edit(n,coord,true,r);
  Map<String,Integer> expected=new TreeMap<>();for(String m:coord?MARKS:Set.of("scheduled"))expected.put(m,1);
  req(f.n.equals(expected)&&r.n.equals(expected),"exact marker edit and inverse "+f.n+"/"+r.n);
  req(ExactClassComposition.changed(old,n).equals(Set.of(target)),"non-target method change");
  req(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(n)),"method parameter drift");
  req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(target),0),ExactClassComposition.canonical(n,Set.of(target),0)),"non-target full class change");
  req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),0),ExactClassComposition.canonical(back,Set.of(),0)),"exact canonical inverse red");
  Files.createDirectories(dst.getParent());Files.write(dst,n);
  System.out.println("P121_STAGE779_INVERSE exact target="+target+" old="+ExactClassComposition.sha(old)+" new="+ExactClassComposition.sha(n)+" inverse="+ExactClassComposition.sha(back)+" markers="+expected);
 }
 public static void main(String[] args)throws Exception{
  req(args.length==2,"Stage712 exact entry overlay and out directory");
  try(var z=new ZipFile(args[0])){
   byte[] c=ExactClassComposition.read(z,C+".class"),f=ExactClassComposition.read(z,F+".class");
   req(ExactClassComposition.sha(c).equals("0b0ad678cc4b43d02084a281c6d58326e8c967e62168a28d1705b92bf01401c6"),"frozen coordinator");
   req(ExactClassComposition.sha(f).equals("76eb95021a1988a1df12c49c6545205ac7b38d5982646f0593108d5fd94cbc18"),"frozen finalizer");
   prove(c,Path.of(args[1],C+".class"),true);
   prove(f,Path.of(args[1],F+".class"),false);
  }
 }
}
