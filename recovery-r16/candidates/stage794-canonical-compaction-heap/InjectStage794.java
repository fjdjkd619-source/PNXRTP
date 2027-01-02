import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Exact Stage703 class adapter; no code source reconstruction. */
public final class InjectStage794 implements Opcodes {
 static final String P="org/powernukkitx/terra/crosschunk/journal/";
 static final String J=P+"PlacementJournal", S=P+"JournalEventSpool";
 static final String G=P+"JournalMaintenanceGate", L=G+"$Lease", H=P+"CanonicalCompactionAdmission794";
 static final String F="stage794MaxFrameBytes", GET="stage794MaxFrameBytes";
 static final String PATH="Ljava/nio/file/Path;";
 static final String CLAIM="("+PATH+")L"+L+";";
 static final String CAN="(L"+L+";"+PATH+"II)V";
 static final String LEG="(L"+L+";"+PATH+")V";
 static final String LOCK_ONLY="stage794TryAcquireLockOnly", PRIVATE_TRY="tryAcquireInternal";
 static final String COMPACT="compact(Z)V", APPEND="appendEncoded([BII)V";
 static final String EACH="forEachLocated(L"+P+"JournalCheckpoint$EventConsumer;L"+S+"$LocationConsumer;)V";
 static final String WRITE="("+PATH+"JL"+S+";)V";
 static final String PIN="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0";
 static void req(boolean b,String m){ExactClassComposition.require(b,m);}
 static String v(int op,int i){return "v:"+op+":"+i;}
 static String f(int op,String o,String n,String d){return "f:"+op+":"+o+":"+n+":"+d;}
 static String m(int op,String o,String n,String d,boolean i){return "m:"+op+":"+o+":"+n+":"+d+":"+i;}
 static void addCanonical(MethodVisitor mv) {
  mv.visitVarInsn(ALOAD,3);mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,J,"path",PATH);
  mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,J,"history","L"+S+";");
  mv.visitMethodInsn(INVOKEVIRTUAL,S,GET,"()I",false);
  mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,J,"history","L"+S+";");
  mv.visitMethodInsn(INVOKEVIRTUAL,S,"eventCount","()I",false);
  mv.visitMethodInsn(INVOKESTATIC,H,"reserveCanonical",CAN,false);
 }
 static void addLegacy(MethodVisitor mv) {
  mv.visitVarInsn(ALOAD,3);mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,J,"path",PATH);
  mv.visitMethodInsn(INVOKESTATIC,H,"reserveLegacy",LEG,false);
 }
 static void addLatchCheck(MethodVisitor mv) {
  mv.visitVarInsn(ALOAD,4);
  mv.visitMethodInsn(INVOKESTATIC,H,"shouldLatch","(ZLjava/io/IOException;)Z",false);
 }
 static void addTrack(MethodVisitor mv) {
  mv.visitVarInsn(ALOAD,0);mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,S,F,"I");mv.visitVarInsn(ILOAD,3);
  mv.visitMethodInsn(INVOKESTATIC,H,"recordMax","(II)I",false);mv.visitFieldInsn(PUTFIELD,S,F,"I");
 }
 static void addBoundCheck(MethodVisitor mv) {
  mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,S,F,"I");mv.visitVarInsn(ILOAD,7);
  mv.visitMethodInsn(INVOKESTATIC,H,"requireTrackedFrame","(II)V",false);
 }
 static List<String> canonicalInsert=List.of(v(ALOAD,3),v(ALOAD,0),f(GETFIELD,J,"path",PATH),
   v(ALOAD,0),f(GETFIELD,J,"history","L"+S+";"),m(INVOKEVIRTUAL,S,GET,"()I",false),
   v(ALOAD,0),f(GETFIELD,J,"history","L"+S+";"),m(INVOKEVIRTUAL,S,"eventCount","()I",false),
   m(INVOKESTATIC,H,"reserveCanonical",CAN,false));
 static List<String> legacyInsert=List.of(v(ALOAD,3),v(ALOAD,0),f(GETFIELD,J,"path",PATH),
   m(INVOKESTATIC,H,"reserveLegacy",LEG,false));
 static List<String> latchInsert=List.of(v(ALOAD,4),m(INVOKESTATIC,H,"shouldLatch","(ZLjava/io/IOException;)Z",false));
 static List<String> trackInsert=List.of(v(ALOAD,0),v(ALOAD,0),f(GETFIELD,S,F,"I"),v(ILOAD,3),
   m(INVOKESTATIC,H,"recordMax","(II)I",false),f(PUTFIELD,S,F,"I"));
 static List<String> boundInsert=List.of(v(ALOAD,0),f(GETFIELD,S,F,"I"),v(ILOAD,7),
   m(INVOKESTATIC,H,"requireTrackedFrame","(II)V",false));

 static byte[] transform(byte[] old,boolean journal) {
  var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);
  int[] count=new int[7];
  cr.accept(new ClassVisitor(ASM9,cw) {
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var mv=super.visitMethod(a,n,d,sig,ex);
    if(journal && (n+d).equals(COMPACT))return new MethodVisitor(ASM9,mv){
      @Override public void visitMethodInsn(int op,String o,String name,String desc,boolean itf) {
       if(op==INVOKESTATIC&&o.equals(G)&&desc.equals(CLAIM)&&(name.equals("tryAcquire")||name.equals("acquire"))){
        count[name.equals("tryAcquire")?0:1]++;super.visitMethodInsn(op,H,name,desc,itf);return;
       }
       if(op==INVOKEVIRTUAL&&o.equals(J)&&name.equals("writeCompressedCheckpointWithAdmission")&&desc.equals(WRITE)){
        if(count[2]++==0)addCanonical(mv); // second call is the unchanged external-sort result
       }
       if(op==INVOKEVIRTUAL&&o.equals(J)&&name.equals("createScratchSpoolPath")&&desc.equals("()"+PATH)){
        count[3]++;addLegacy(mv);
       }
       super.visitMethodInsn(op,o,name,desc,itf);
      }
      @Override public void visitVarInsn(int op,int i){
       super.visitVarInsn(op,i);
       if(op==ILOAD&&i==1){count[4]++;addLatchCheck(mv);}
      }
    };
    if(!journal && (n+d).equals(APPEND))return new MethodVisitor(ASM9,mv){
      @Override public void visitFieldInsn(int op,String o,String name,String desc){
       super.visitFieldInsn(op,o,name,desc);
       if(op==PUTFIELD&&o.equals(S)&&name.equals("eventCount")&&desc.equals("I")){count[5]++;addTrack(mv);}
      }
    };
    if(!journal && (n+d).equals(EACH))return new MethodVisitor(ASM9,mv){
      @Override public void visitMethodInsn(int op,String o,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&o.equals("java/io/DataInputStream")&&name.equals("readNBytes")&&desc.equals("(I)[B")){
        count[6]++;addBoundCheck(mv);
       }
       super.visitMethodInsn(op,o,name,desc,itf);
      }
    };
    return mv;
   }
   @Override public void visitEnd(){
    if(!journal){
     super.visitField(ACC_PRIVATE|ACC_SYNTHETIC,F,"I",null,null).visitEnd();
     var mv=super.visitMethod(ACC_SYNTHETIC,GET,"()I",null,null);
     mv.visitCode();mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,S,F,"I");mv.visitInsn(IRETURN);
     mv.visitMaxs(1,1);mv.visitEnd();
    }
    super.visitEnd();
   }
  },0);
  req(Arrays.equals(count,journal?new int[]{1,1,2,1,1,0,0}:new int[]{0,0,0,0,0,1,1}),"injection counts "+Arrays.toString(count));
  return cw.toByteArray();
 }

 /** Clone the exact existing nonblocking gate body into a dedicated entry. Original
  * tryAcquireInternal(null) still reserves 1060 MiB and is deliberately untouched.
  * The new clone forces its Path argument null and supplies a null heap lease
  * instead of reserving; original nonblocking semaphore ownership/catch cleanup replay. */
 static byte[] transformGate(byte[] old){
  var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);int[] counts={0,0};
  cr.accept(new ClassVisitor(ASM9,cw){
   @Override public void visitEnd(){
    cr.accept(new ClassVisitor(ASM9){
     @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
      if(!n.equals(PRIVATE_TRY)||!d.equals(CLAIM))return null;
      req((a&ACC_STATIC)!=0&&(a&ACC_PRIVATE)!=0,"exact private gate signature");
      counts[0]++;
      // No synthetic flag: package-private method must be visible to Java helper compiler.
      var mv=cw.visitMethod(ACC_STATIC,LOCK_ONLY,d,sig,ex);
      return new MethodVisitor(ASM9,mv){
       @Override public void visitCode(){super.visitCode();super.visitInsn(ACONST_NULL);super.visitVarInsn(ASTORE,0);}
       @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){
        if(op==INVOKESTATIC&&o.equals(P+"JournalHeapBudget")&&n.equals("reserve")&&d.equals("(J)L"+P+"JournalHeapBudget$Lease;")){
         counts[1]++;super.visitInsn(POP2);super.visitInsn(ACONST_NULL);return;
        }
        super.visitMethodInsn(op,o,n,d,itf);
       }
      };
     }
    },0);
    super.visitEnd();
   }
  },0);
  req(Arrays.equals(counts,new int[]{1,1}),"dedicated gate clone counts "+Arrays.toString(counts));
  return cw.toByteArray();
 }

 /** Structural inverse includes original labels, branches, exception ranges, frames, debug
  * locals/line anchors. Changed max-stack is intentionally not an instruction. */
 static final class Tokens extends MethodVisitor {
  final List<String> t=new ArrayList<>();final IdentityHashMap<Label,Integer> labels=new IdentityHashMap<>();
  Tokens(){super(ASM9);}
  String l(Label x){return "L"+labels.computeIfAbsent(x,k->labels.size());}
  String frame(Object[] x,int n){if(x==null)return "<null:"+n+">";List<String> a=new ArrayList<>();for(int i=0;i<n;i++)a.add(x[i] instanceof Label y?l(y):String.valueOf(x[i]));return a.toString();}
  @Override public void visitInsn(int op){t.add("i:"+op);}
  @Override public void visitIntInsn(int op,int n){t.add("ii:"+op+":"+n);}
  @Override public void visitVarInsn(int op,int i){t.add(v(op,i));}
  @Override public void visitTypeInsn(int op,String type){t.add("ty:"+op+":"+type);}
  @Override public void visitFieldInsn(int op,String o,String n,String d){t.add(f(op,o,n,d));}
  @Override public void visitMethodInsn(int op,String o,String n,String d,boolean i){t.add(m(op,o,n,d,i));}
  @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... arg){t.add("dy:"+n+":"+d+":"+h+":"+Arrays.deepToString(arg));}
  @Override public void visitJumpInsn(int op,Label x){t.add("j:"+op+":"+l(x));}
  @Override public void visitLabel(Label x){t.add("label:"+l(x));}
  @Override public void visitLdcInsn(Object x){t.add("ldc:"+x.getClass().getName()+":"+x);}
  @Override public void visitIincInsn(int i,int n){t.add("inc:"+i+":"+n);}
  @Override public void visitTableSwitchInsn(int min,int max,Label d,Label... ls){t.add("ts:"+min+":"+max+":"+l(d)+":"+Arrays.stream(ls).map(this::l).toList());}
  @Override public void visitLookupSwitchInsn(Label d,int[] ks,Label[] ls){t.add("ls:"+l(d)+":"+Arrays.toString(ks)+":"+Arrays.stream(ls).map(this::l).toList());}
  @Override public void visitMultiANewArrayInsn(String d,int dims){t.add("multi:"+d+":"+dims);}
  @Override public void visitTryCatchBlock(Label a,Label b,Label h,String type){t.add("try:"+l(a)+":"+l(b)+":"+l(h)+":"+type);}
  @Override public void visitFrame(int type,int n,Object[] a,int ns,Object[] s){t.add("frame:"+type+":"+frame(a,n)+":"+frame(s,ns));}
  @Override public void visitLineNumber(int n,Label x){t.add("line:"+n+":"+l(x));}
  @Override public void visitLocalVariable(String n,String d,String s,Label a,Label b,int i){t.add("local:"+n+":"+d+":"+s+":"+l(a)+":"+l(b)+":"+i);}
 }
 static List<String> tokens(byte[] cls,String key){
  Tokens out=new Tokens();int[] found={0};
  new ClassReader(cls).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    if(!(n+d).equals(key))return null;found[0]++;return out;
   }
  },0);
  req(found[0]==1,"missing method "+key);return out.t;
 }
 static void removeExact(List<String> list,List<String> seq) {
  int at=Collections.indexOfSubList(list,seq);
  req(at>=0&&at==Collections.lastIndexOfSubList(list,seq),"missing or duplicate inverse segment "+seq);
  list.subList(at,at+seq.size()).clear();
 }
 static void replaceExact(List<String> list,String from,String to){
  int i=list.indexOf(from);req(i>=0&&i==list.lastIndexOf(from),"inverse call anchor "+from);list.set(i,to);
 }
 static void inverse(byte[] a,byte[] b,String key,List<List<String>> inserts,boolean gates) {
  List<String> before=tokens(a,key),after=tokens(b,key);
  for(var seq:inserts)removeExact(after,seq);
  if(gates)for(String n:List.of("acquire","tryAcquire"))
   replaceExact(after,m(INVOKESTATIC,H,n,CLAIM,false),m(INVOKESTATIC,G,n,CLAIM,false));
  req(before.equals(after),"instruction/branch/frame/exception/debug inverse differs "+key);
 }
 static byte[] canonicalOmit(byte[] a,Set<String> methods,boolean field) {
  var cw=new ClassWriter(0);
  new ClassReader(a).accept(new ClassVisitor(ASM9,cw){
   @Override public MethodVisitor visitMethod(int q,String n,String d,String s,String[] e){return methods.contains(n+d)?null:super.visitMethod(q,n,d,s,e);}
   @Override public FieldVisitor visitField(int q,String n,String d,String s,Object v){return field&&n.equals(F)?null:super.visitField(q,n,d,s,v);}
   @Override public void visitAttribute(Attribute a){throw new IllegalStateException("unknown class attribute "+a.type);}
  },0);
  return cw.toByteArray();
 }
 static void prove(byte[] a,byte[] b,boolean journal) {
  Set<String> changed=journal?Set.of(COMPACT):Set.of(APPEND,EACH);
  var old=ExactClassComposition.images(a);var neu=ExactClassComposition.images(b);
  var expectedMethods=new TreeSet<>(old.keySet());
  if(!journal)expectedMethods.add(GET+"()I");
  req(neu.keySet().equals(expectedMethods),"method inventory drift");
  for(String key:old.keySet())req(Arrays.equals(old.get(key),neu.get(key))==!changed.contains(key),"unexpected method difference "+key);
  Set<String> beforeOmit=new HashSet<>(changed),afterOmit=new HashSet<>(changed);
  if(!journal)afterOmit.add(GET+"()I");
  req(Arrays.equals(canonicalOmit(a,beforeOmit,false),canonicalOmit(b,afterOmit,!journal)),"non-target canonical class difference");
  if(journal)inverse(a,b,COMPACT,List.of(canonicalInsert,legacyInsert,latchInsert),true);
  else { inverse(a,b,APPEND,List.of(trackInsert),false);inverse(a,b,EACH,List.of(boundInsert),false); }
 }
 static void proveGate(byte[] a,byte[] b){
  var old=ExactClassComposition.images(a);var neu=ExactClassComposition.images(b);
  var expected=new TreeSet<>(old.keySet());expected.add(LOCK_ONLY+CLAIM);
  req(neu.keySet().equals(expected),"gate method inventory drift");
  for(String k:old.keySet())req(Arrays.equals(old.get(k),neu.get(k)),"original gate method changed "+k);
  req(Arrays.equals(canonicalOmit(a,Set.of(),false),canonicalOmit(b,Set.of(LOCK_ONLY+CLAIM),false)),"gate non-method drift");
  List<String> before=tokens(a,PRIVATE_TRY+CLAIM),after=tokens(b,LOCK_ONLY+CLAIM);
  removeExact(after,List.of("i:"+ACONST_NULL,v(ASTORE,0)));
  List<String> removed=List.of("i:"+POP2,"i:"+ACONST_NULL);
  int at=Collections.indexOfSubList(after,removed);
  req(at>=0&&at==Collections.lastIndexOfSubList(after,removed),"unique heap-call inverse");
  after.subList(at,at+removed.size()).clear();
  after.add(at,m(INVOKESTATIC,P+"JournalHeapBudget","reserve","(J)L"+P+"JournalHeapBudget$Lease;",false));
  req(before.equals(after),"dedicated gate exact source inverse differs");
 }
 public static void main(String[] args)throws Exception{
  req(args.length==2,"exact Stage703 adapter and output dir");Path ad=Path.of(args[0]);
  req(ExactClassComposition.sha(Files.readAllBytes(ad)).equals(PIN),"adapter SHA pin");
  Map<String,String> pins=Map.of(J,"7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731",
    S,"ce3ae895d3a3474a2ec5d089b1991127b78bf92fcc818395ba2d117ab565e910",
    G,"0afcd7d1e2ee24dc663eb4c0b16f6021cc091e27a8c5cb85762eebce7b758ced",
    L,"354e5059d862e1543f44509869e988a6422fb212f73715ebfe9e90b16612ab37",
    P+"JournalHeapBudget","d6f1f56c17a42551f2c23c565c342d11325301232f2f04ecf566e1a0374af925",
    P+"JournalCheckpoint","4307df7930905721e75e1cc5afd77b379600f1274cefed433e56953acab00345");
  try(var z=new ZipFile(ad.toFile())){
   for(var e:pins.entrySet())req(ExactClassComposition.sha(ExactClassComposition.read(z,e.getKey()+".class")).equals(e.getValue()),"class pin "+e.getKey());
   for(String n:List.of(J,S,G)){
    byte[] original=ExactClassComposition.read(z,n+".class");
    byte[] candidate=n.equals(G)?transformGate(original):transform(original,n.equals(J));
    if(n.equals(G))proveGate(original,candidate);else prove(original,candidate,n.equals(J));
    req(Arrays.equals(candidate,n.equals(G)?transformGate(original):transform(original,n.equals(J))),"non-deterministic transform "+n);
    Path out=Path.of(args[1],n+".class");Files.createDirectories(out.getParent());Files.write(out,candidate);
    System.out.println("P121_STAGE794_EXACT_INVERSE "+n+" old="+ExactClassComposition.sha(original)+" new="+ExactClassComposition.sha(candidate));
   }
  }
 }
}
