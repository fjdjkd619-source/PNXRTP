import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Transform only exact frozen PlacementDigest; untouched method images are copied. */
public final class Transform731 implements Opcodes {
 static final String P="org/powernukkitx/terra/crosschunk/journal/", C=P+"PlacementDigest";
 static final String W="(Ljava/io/DataOutputStream;L"+P+"PlacementRecord;L"+P+"ChunkPos;)V";
 static final String NEW_W="(Ljava/io/DataOutputStream;L"+P+"PlacementRecord;L"+P+"ChunkPos;Ljava/lang/String;)V";
 static final String L="lambda$computeStreaming$0([Ljava/lang/String;L"+P+"ChunkPos;Ljava/io/DataOutputStream;[IL"+P+"PlacementRecord;)V";
 static final String REUSE="FIXTURE_REUSE_CHECKED_ID", TRACE="FIXTURE_REUSE_TRACE", COUNT="FIXTURE_ID_WRITES";
 static final String ATOMIC="java/util/concurrent/atomic/AtomicLong", ATOMIC_DESC="L"+ATOMIC+";";
 static final String REPORT="traceCheckedId731";
 static final Set<String> OMIT=Set.of("writeRecord"+W,"writeRecord"+NEW_W,L,"<clinit>()V",REPORT+"()V");
 static final Set<String> FIELDS=Set.of(REUSE+"Z",TRACE+"Z",COUNT+ATOMIC_DESC);
 static void req(boolean x,String m){if(!x)throw new IllegalStateException(m);}
 static byte[] stripped(byte[] in) {
  var writer=new ClassWriter(0);
  new ClassReader(in).accept(new ClassVisitor(ASM9,writer) {
   public FieldVisitor visitField(int a,String n,String d,String s,Object v){return FIELDS.contains(n+d)?null:super.visitField(a,n,d,s,v);}
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return OMIT.contains(n+d)?null:super.visitMethod(a,n,d,s,e);}
   public void visitAttribute(Attribute a){throw new IllegalStateException("unknown "+a.type);}
  },ClassReader.SKIP_DEBUG);
  return writer.toByteArray();
 }
 static Set<String> fieldNames(byte[] in){var out=new TreeSet<String>();new ClassReader(in).accept(new ClassVisitor(ASM9){
  public FieldVisitor visitField(int a,String n,String d,String s,Object v){req(out.add(n+d),"duplicate field");return null;}
 },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);return out;}
 static void init(ClassWriter donor){
  var m=donor.visitMethod(ACC_STATIC,"<clinit>","()V",null,null);m.visitCode();
  m.visitLdcInsn("pnxterra.fixture.stage731.reuseCheckedId");m.visitMethodInsn(INVOKESTATIC,"java/lang/Boolean","getBoolean","(Ljava/lang/String;)Z",false);m.visitFieldInsn(PUTSTATIC,C,REUSE,"Z");
  m.visitLdcInsn("pnxterra.fixture.stage731.reuseTrace");m.visitMethodInsn(INVOKESTATIC,"java/lang/Boolean","getBoolean","(Ljava/lang/String;)Z",false);m.visitFieldInsn(PUTSTATIC,C,TRACE,"Z");
  m.visitTypeInsn(NEW,ATOMIC);m.visitInsn(DUP);m.visitMethodInsn(INVOKESPECIAL,ATOMIC,"<init>","()V",false);m.visitFieldInsn(PUTSTATIC,C,COUNT,ATOMIC_DESC);
  m.visitInsn(RETURN);m.visitMaxs(0,0);m.visitEnd();
 }
 static void report(ClassWriter donor){
  var m=donor.visitMethod(ACC_PRIVATE|ACC_STATIC,REPORT,"()V",null,null);m.visitCode();
  Label end=new Label(),print=new Label();
  m.visitFieldInsn(GETSTATIC,C,TRACE,"Z");m.visitJumpInsn(IFEQ,end);
  m.visitFieldInsn(GETSTATIC,C,COUNT,ATOMIC_DESC);m.visitMethodInsn(INVOKEVIRTUAL,ATOMIC,"incrementAndGet","()J",false);m.visitVarInsn(LSTORE,0);
  m.visitVarInsn(LLOAD,0);m.visitLdcInsn(8L);m.visitInsn(LCMP);m.visitJumpInsn(IFLE,print);
  m.visitVarInsn(LLOAD,0);m.visitLdcInsn(4095L);m.visitInsn(LAND);m.visitInsn(LCONST_0);m.visitInsn(LCMP);m.visitJumpInsn(IFNE,end);
  m.visitLabel(print);m.visitFieldInsn(GETSTATIC,"java/lang/System","out","Ljava/io/PrintStream;");
  m.visitLdcInsn("P121_STAGE731_CHECKED_ID n=%d reuse=%b tid=%d%n");m.visitInsn(ICONST_3);m.visitTypeInsn(ANEWARRAY,"java/lang/Object");
  m.visitInsn(DUP);m.visitInsn(ICONST_0);m.visitVarInsn(LLOAD,0);m.visitMethodInsn(INVOKESTATIC,"java/lang/Long","valueOf","(J)Ljava/lang/Long;",false);m.visitInsn(AASTORE);
  m.visitInsn(DUP);m.visitInsn(ICONST_1);m.visitFieldInsn(GETSTATIC,C,REUSE,"Z");m.visitMethodInsn(INVOKESTATIC,"java/lang/Boolean","valueOf","(Z)Ljava/lang/Boolean;",false);m.visitInsn(AASTORE);
  m.visitInsn(DUP);m.visitInsn(ICONST_2);m.visitMethodInsn(INVOKESTATIC,"java/lang/Thread","currentThread","()Ljava/lang/Thread;",false);m.visitMethodInsn(INVOKEVIRTUAL,"java/lang/Thread","threadId","()J",false);m.visitMethodInsn(INVOKESTATIC,"java/lang/Long","valueOf","(J)Ljava/lang/Long;",false);m.visitInsn(AASTORE);
  m.visitMethodInsn(INVOKEVIRTUAL,"java/io/PrintStream","printf","(Ljava/lang/String;[Ljava/lang/Object;)Ljava/io/PrintStream;",false);m.visitInsn(POP);
  m.visitLabel(end);m.visitInsn(RETURN);m.visitMaxs(0,0);m.visitEnd();
 }
 static byte[] transform(byte[] old)throws Exception{
  req(ExactClassComposition.sha(old).equals("4f21ad2d8f08af80f02275ef7eab3bb8fc59e51754918a687fb1d54ff6c6fe73"),"exact frozen digest class");
  var cr0=new ClassReader(old);req(cr0.getClassName().equals(C),"exact class owner");
  var members=ExactClassComposition.methodParameters(old);
  req(Collections.disjoint(fieldNames(old),FIELDS)&&!members.containsKey("<clinit>()V")&&!members.containsKey(REPORT+"()V")&&!members.containsKey("writeRecord"+NEW_W),"candidate member collision");
  req(members.containsKey(L)&&members.containsKey("writeRecord"+W),"exact methods present");
  // Only donor methods compute frames; unrelated original ClassWriter methods
  // are copied directly from the frozen class, preserving full method images.
  var dw=new ClassWriter(ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
  int[] scope={0,0};
  cr0.accept(new ClassVisitor(ASM9){
   public void visit(int v,int a,String n,String s,String parent,String[] itf){dw.visit(v,a,n,s,parent,itf);}
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    if((n+d).equals(L)){
     scope[0]++;var m=dw.visitMethod(a,n,d,s,e);
     return new MethodVisitor(ASM9,m){
      int idCalls,stores,writes;boolean pending;
      public void visitVarInsn(int op,int v){
       if(pending){req(op==ASTORE&&v==5,"exact immutable ID local");pending=false;stores++;}
       super.visitVarInsn(op,v);
      }
      public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&owner.equals(P+"PlacementKey")&&name.equals("stableId")&&desc.equals("()Ljava/lang/String;")){idCalls++;pending=true;}
       if(op==INVOKESTATIC&&owner.equals(C)&&name.equals("writeRecord")&&desc.equals(W)){
        req(idCalls==1&&stores==1&&!pending,"checked ID must already exist");super.visitVarInsn(ALOAD,5);desc=NEW_W;writes++;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
      public void visitEnd(){req(idCalls==1&&stores==1&&writes==1&&!pending,"exact lambda anchors");super.visitEnd();}
     };
    }
    if((n+d).equals("writeRecord"+W)){
     scope[1]++;req(s==null,"writer descriptor metadata changed");var m=dw.visitMethod(a,n,NEW_W,s,e);
     return new MethodVisitor(ASM9,m){
      int state,returns,parameters;Label legacy=new Label(),done=new Label();
      public void visitParameter(String name,int flags){parameters++;super.visitParameter(name,flags);}
      public void visitCode(){if(parameters!=0){req(parameters==3,"writer parameters");super.visitParameter("checkedId",0);}super.visitCode();}
      public void visitAnnotableParameterCount(int n,boolean visible){throw new IllegalStateException("unsupported writer parameter annotation");}
      public AnnotationVisitor visitParameterAnnotation(int n,String d,boolean visible){throw new IllegalStateException("unsupported writer parameter annotation");}
      public AnnotationVisitor visitLocalVariableAnnotation(int ref,TypePath path,Label[] start,Label[] end,int[] index,String desc,boolean visible){throw new IllegalStateException("unsupported writer local annotation");}
      public void visitVarInsn(int op,int v){
       if(state==0){req(op==ALOAD&&v==0,"writeUTF receiver");state=1;super.visitVarInsn(op,v);return;}
       if(state==1){
        req(op==ALOAD&&v==1,"original stableId receiver");state=2;
        super.visitFieldInsn(GETSTATIC,C,REUSE,"Z");super.visitJumpInsn(IFEQ,legacy);super.visitVarInsn(ALOAD,3);super.visitJumpInsn(GOTO,done);super.visitLabel(legacy);
        super.visitVarInsn(op,v);return;
       }
       req(state==5,"unexpected local in ID preamble");super.visitVarInsn(op,v>=3?v+1:v);
      }
      public void visitMethodInsn(int op,String owner,String n,String d,boolean itf){
       if(state==2){req(op==INVOKEVIRTUAL&&owner.equals(P+"PlacementRecord")&&n.equals("key")&&d.equals("()L"+P+"PlacementKey;"),"exact key call");state=3;}
       else if(state==3){req(op==INVOKEVIRTUAL&&owner.equals(P+"PlacementKey")&&n.equals("stableId")&&d.equals("()Ljava/lang/String;"),"exact stableId call");state=4;super.visitMethodInsn(op,owner,n,d,itf);super.visitLabel(done);return;}
       else if(state==4){req(op==INVOKEVIRTUAL&&owner.equals("java/io/DataOutputStream")&&n.equals("writeUTF")&&d.equals("(Ljava/lang/String;)V"),"exact writeUTF call");state=5;}
       else req(state==5,"unexpected invoke in ID preamble");
       super.visitMethodInsn(op,owner,n,d,itf);
      }
      public void visitIincInsn(int var,int inc){req(state==5,"preamble increment");super.visitIincInsn(var>=3?var+1:var,inc);}
      public void visitInsn(int op){req(state==5,"unexpected preamble instruction");if(op==RETURN){returns++;super.visitMethodInsn(INVOKESTATIC,C,REPORT,"()V",false);}super.visitInsn(op);}
      public void visitLocalVariable(String n,String d,String s,Label start,Label end,int idx){super.visitLocalVariable(n,d,s,start,end,idx>=3?idx+1:idx);}
      public void visitEnd(){req(state==5&&returns==1,"exact writer return");super.visitEnd();}
     };
    }
    return null;
   }
   public void visitEnd(){
    req(scope[0]==1&&scope[1]==1,"exact target scope");
    dw.visitField(ACC_PRIVATE|ACC_STATIC|ACC_FINAL,REUSE,"Z",null,null).visitEnd();
    dw.visitField(ACC_PRIVATE|ACC_STATIC|ACC_FINAL,TRACE,"Z",null,null).visitEnd();
    dw.visitField(ACC_PRIVATE|ACC_STATIC|ACC_FINAL,COUNT,ATOMIC_DESC,null,null).visitEnd();
    init(dw);report(dw);dw.visitEnd();
   }
  },ClassReader.SKIP_FRAMES);
  byte[] donorBytes=dw.toByteArray();
  var cr=new ClassReader(old);var out=new ClassWriter(cr,0);
  cr.accept(new ClassVisitor(ASM9,out){
   public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return (n+d).equals(L)||(n+d).equals("writeRecord"+W)?null:super.visitMethod(a,n,d,s,e);}
   public void visitEnd(){
    new ClassReader(donorBytes).accept(new ClassVisitor(ASM9){
     public FieldVisitor visitField(int a,String n,String d,String s,Object v){return out.visitField(a,n,d,s,v);}
     public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return out.visitMethod(a,n,d,s,e);}
    },0);
    super.visitEnd();
   }
  },0);
  byte[] result=out.toByteArray();
  req(Arrays.equals(stripped(old),stripped(result)),"unrelated class canonical semantic change");
  var before=fieldNames(old);var after=fieldNames(result);req(after.containsAll(before),"existing field lost");after.removeAll(before);req(after.equals(FIELDS),"field scope");
  var bm=ExactClassComposition.methodParameters(old);var nm=ExactClassComposition.methodParameters(result);
  var removed=new TreeSet<>(bm.keySet());removed.removeAll(nm.keySet());var added=new TreeSet<>(nm.keySet());added.removeAll(bm.keySet());
  req(removed.equals(Set.of("writeRecord"+W))&&added.equals(Set.of("writeRecord"+NEW_W,"<clinit>()V",REPORT+"()V")),"method signature scope");
  for(var e:bm.entrySet())if(!removed.contains(e.getKey()))req(e.getValue().equals(nm.get(e.getKey())),"existing method parameters changed "+e.getKey());
  var imagesBefore=ExactClassComposition.images(old);var imagesAfter=ExactClassComposition.images(result);
  for(var e:imagesBefore.entrySet())if(!OMIT.contains(e.getKey()))req(Arrays.equals(e.getValue(),imagesAfter.get(e.getKey())),"unrelated exact method image "+e.getKey());
  req(!Arrays.equals(imagesBefore.get(L),imagesAfter.get(L)),"lambda unchanged unexpectedly");
  System.out.println("P121_STAGE731_EXACT_FROZEN_METHOD_OVERLAY old="+ExactClassComposition.sha(old)+" new="+ExactClassComposition.sha(result)+" exactScope=lambda+writer+optionalTrace");
  return result;
 }
 public static void main(String[] args)throws Exception{
  req(args.length==2,"frozen adapter and candidate class dir");
  try(var z=new ZipFile(args[0])){
   req(ExactClassComposition.sha(ExactClassComposition.read(z,P+"PlacementKey.class")).equals("1c0b386708257d26ae0da9d5d1548de3f02189545848303ec6ba30cd2a4f81f7"),"exact immutable key");
   req(ExactClassComposition.sha(ExactClassComposition.read(z,P+"PlacementRecord.class")).equals("351b47d3d83159c6f43de439102e42c3f781333e4cb8c9363da57c7fa25f492f"),"exact immutable record");
   byte[] result=transform(ExactClassComposition.read(z,C+".class"));
   var p=Path.of(args[1]).resolve(C+".class");Files.createDirectories(p.getParent());Files.write(p,result);
  }
 }
}
