import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Exact fixture-only class surgery: defer only the primitive winning-center DDIV. */
public final class Transform772 implements Opcodes {
 static final String C="com/dfsek/terra/addons/noise/samplers/noise/CellularSampler";
 static final String H="com/dfsek/terra/addons/noise/samplers/noise/Stage772Permit";
 static final String R=C+"$ReturnType";
 static final String OLD="getNoiseRaw", ACTIVE="stage772LazyCenter";
 static final String CLASS_SHA="26ac315095d14eacbc73fd8b091847c39bba1f7c618eaa4703bc905e7d884b2a";
 static final String ADDON_SHA="fcca49d956185af70a9cb59494f2b94bb6f76868799a5821274cfca0c7445402";
 static void req(boolean b,String m){ExactClassComposition.require(b,m);}
 static String I(int o){return "i:"+o;}
 static String V(int o,int v){return "v:"+o+":"+v;}
 static String M(int o,String c,String n,String d,boolean itf){return "m:"+o+":"+c+":"+n+":"+d+":"+itf;}
 static String F(int o,String c,String n,String d){return "f:"+o+":"+c+":"+n+":"+d;}
 static String J(int o){return "j:"+o;}
 static final String ORD=M(INVOKEVIRTUAL,R,"ordinal","()I",false);
 static final String DECODE=M(INVOKESTATIC,H,"decode","(DDZ)D",false);
 static final String OBSERVE=M(INVOKESTATIC,H,"observe","(IZ)V",false);
 record Frame(Object[] locals,Object[] stack){}
 static final class Shape {
   final String desc; final int dims,base,total,firstStore; final int[] center,divisions,stores,loads,loadAxes;
   final List<Frame> frames=new ArrayList<>(); int maxStack=-1,originalAccess=-1;
   Shape(String d,int dims,int base,int total,int first,int[] center,int[] div,int[] stores,int[] loads,int[] axes) {
     desc=d;this.dims=dims;this.base=base;this.total=total;firstStore=first;this.center=center;divisions=div;this.stores=stores;this.loads=loads;loadAxes=axes;
   }
   int den(int axis){return base+axis*2;} int won(){return base+dims*2;}
   int divAxis(int i){for(int k=0;k<dims;k++)if(divisions[k]==i)return k;return -1;}
   int loadAxis(int i){for(int k=0;k<loads.length;k++)if(loads[k]==i)return loadAxes[k];return -1;}
   boolean centerSlot(int v){for(int x:center)if(x==v)return true;return false;}
   boolean centerStore(int i){for(int x:stores)if(x==i)return true;return false;}
   int slots(Object[] a){int n=0;for(Object v:a)n+=(v.equals(DOUBLE)||v.equals(LONG))?2:1;return n;}
   Object[] appendLocals(Object[] orig){
      int units=slots(orig);req(units<=base,"original local overflow");
      List<Object> out=new ArrayList<>(Arrays.asList(orig));
      while(units++<base)out.add(TOP);
      for(int k=0;k<dims;k++)out.add(DOUBLE);out.add(INTEGER);return out.toArray();
   }
   List<String> init(){
      List<String> a=new ArrayList<>();for(int k=0;k<dims;k++){a.add(I(DCONST_1));a.add(V(DSTORE,den(k)));}a.add(I(ICONST_0));a.add(V(ISTORE,won()));return a;
   }
   List<String> wrapper(){
      List<String> a=new ArrayList<>(List.of(F(GETSTATIC,H,"ENABLED","Z"),J(IFEQ),V(ALOAD,0),V(LLOAD,1)));
      for(int k=0;k<dims;k++)a.add(V(DLOAD,3+2*k));
      a.add(M(INVOKESPECIAL,C,ACTIVE,desc,false));a.add(I(DRETURN));return a;
   }
 }
 static Shape shape(String d){
   if(d.equals("(JDD)D"))return new Shape(d,2,36,346,150,new int[]{21,23},new int[]{149,163},new int[]{37,39,150,164},new int[]{273,274,292,298,336,342},new int[]{0,1,0,1,1,0});
   if(d.equals("(JDDD)D"))return new Shape(d,3,46,428,205,new int[]{25,27,29},new int[]{204,218,232},new int[]{47,49,51,205,219,233},new int[]{348,349,350,368,374,380,418,424},new int[]{0,1,2,0,1,2,1,0});
   return null;
 }
 /** Each actual JVM instruction goes through one counter; labels/frames/debug are untouched. */
 static abstract class Events extends MethodVisitor {
   Events(MethodVisitor m){super(ASM9,m);}
   abstract void event(String e,Runnable emit);
   @Override public void visitInsn(int op){event(I(op),()->mv.visitInsn(op));}
   @Override public void visitVarInsn(int o,int v){event(V(o,v),()->mv.visitVarInsn(o,v));}
   @Override public void visitMethodInsn(int o,String c,String n,String d,boolean itf){event(M(o,c,n,d,itf),()->mv.visitMethodInsn(o,c,n,d,itf));}
   @Override public void visitFieldInsn(int o,String c,String n,String d){event(F(o,c,n,d),()->mv.visitFieldInsn(o,c,n,d));}
   @Override public void visitJumpInsn(int o,Label l){event(J(o),()->mv.visitJumpInsn(o,l));}
   @Override public void visitIntInsn(int o,int a){event("int:"+o+":"+a,()->mv.visitIntInsn(o,a));}
   @Override public void visitTypeInsn(int o,String a){event("type:"+o+":"+a,()->mv.visitTypeInsn(o,a));}
   @Override public void visitLdcInsn(Object a){event("ldc",()->mv.visitLdcInsn(a));}
   @Override public void visitIincInsn(int v,int d){event("iinc",()->mv.visitIincInsn(v,d));}
   @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... args){event("indy",()->mv.visitInvokeDynamicInsn(n,d,h,args));}
   @Override public void visitTableSwitchInsn(int min,int max,Label d,Label... ls){event("table",()->mv.visitTableSwitchInsn(min,max,d,ls));}
   @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] ls){event("lookup",()->mv.visitLookupSwitchInsn(d,k,ls));}
   @Override public void visitMultiANewArrayInsn(String d,int n){event("multi",()->mv.visitMultiANewArrayInsn(d,n));}
 }
 static void inspectOriginal(byte[] old,Map<String,Shape> shapes){
   new ClassReader(old).accept(new ClassVisitor(ASM9){
     @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
       Shape q=shapes.get(d);if(!n.equals(OLD)||q==null)return null;
       req(q.originalAccess==-1 && a==ACC_PUBLIC,"frozen overload");q.originalAccess=a;
       return new MethodVisitor(ASM9){
         @Override public void visitFrame(int type,int nl,Object[] locals,int ns,Object[] stack){
            req(type==F_NEW,"expanded original frame");Object[] l=nl==0?new Object[0]:Arrays.copyOf(locals,nl),st=ns==0?new Object[0]:Arrays.copyOf(stack,ns);
            for(Object x:l)req(!(x instanceof Label),"uninitialized original frame local");
            for(Object x:st)req(!(x instanceof Label),"uninitialized original frame stack");
            q.frames.add(new Frame(l,st));
         }
         @Override public void visitMaxs(int stack,int locals){req(locals==q.base&&stack>=3+2*q.dims,"frozen local/stack sizes");q.maxStack=stack;}
       };
     }
   },ClassReader.EXPAND_FRAMES);
   for(Shape q:shapes.values())req(q.originalAccess==ACC_PUBLIC&&q.maxStack>0&&!q.frames.isEmpty(),"missing exact overload");
 }
 static final class CloneCode extends Events {
   final Shape q; final boolean reverse; final Deque<String> omit=new ArrayDeque<>(); int index,frame,divs,uses,wonStores,ordinals,stores;
   CloneCode(MethodVisitor m,Shape shape,boolean reverse){super(m);q=shape;this.reverse=reverse;}
   void additions(String... expected){omit.addAll(Arrays.asList(expected));}
   @Override public void visitCode(){
      super.visitCode();
      if(reverse){omit.addAll(q.init());return;}
      for(int i=0;i<q.dims;i++){mv.visitInsn(DCONST_1);mv.visitVarInsn(DSTORE,q.den(i));}
      mv.visitInsn(ICONST_0);mv.visitVarInsn(ISTORE,q.won());
   }
   @Override void event(String e,Runnable emit){
     if(!omit.isEmpty()){req(reverse&&omit.removeFirst().equals(e),"inverse injected instruction at "+index+" "+e);return;}
     int k=index++;
     int axis=q.divAxis(k),use=q.loadAxis(k);
     if(axis>=0){
        req(e.equals(reverse?V(DSTORE,q.den(axis)):I(DDIV)),"exact winning DDIV "+k);
        if(reverse)mv.visitInsn(DDIV);else mv.visitVarInsn(DSTORE,q.den(axis));divs++;return;
     }
     if(use>=0){
        req(e.equals(V(DLOAD,q.center[use])),"exact center read "+k);emit.run();uses++;
        if(reverse)additions(V(DLOAD,q.den(use)),V(ILOAD,q.won()),DECODE);
        else{mv.visitVarInsn(DLOAD,q.den(use));mv.visitVarInsn(ILOAD,q.won());mv.visitMethodInsn(INVOKESTATIC,H,"decode","(DDZ)D",false);}
        return;
     }
     if(e.startsWith("v:")){
       String[] v=e.split(":");int op=Integer.parseInt(v[1]),slot=Integer.parseInt(v[2]);
       if(q.centerSlot(slot) && (op==DLOAD || op==DSTORE)) {
          req(op==DSTORE&&q.centerStore(k),"unexpected center alias/read "+k);stores++;
       }
     }
     emit.run();
     if(k==q.firstStore) {
       req(e.equals(V(DSTORE,q.center[0])),"exact winning first assignment");wonStores++;
       if(reverse)additions(I(ICONST_1),V(ISTORE,q.won()));
       else{mv.visitInsn(ICONST_1);mv.visitVarInsn(ISTORE,q.won());}
     }
     if(e.equals(ORD)){
       ordinals++;
       if(reverse)additions(I(DUP),V(ILOAD,q.won()),OBSERVE);
       else{mv.visitInsn(DUP);mv.visitVarInsn(ILOAD,q.won());mv.visitMethodInsn(INVOKESTATIC,H,"observe","(IZ)V",false);}
     }
   }
   @Override public void visitFrame(int type,int nl,Object[] locals,int ns,Object[] stack){
      req(type==F_NEW&&omit.isEmpty()&&frame<q.frames.size(),"exact frame location");
      Frame before=q.frames.get(frame++);Object[] l=nl==0?new Object[0]:Arrays.copyOf(locals,nl),st=ns==0?new Object[0]:Arrays.copyOf(stack,ns),expected=q.appendLocals(before.locals());
      req(Arrays.equals(st,before.stack()),"stack frame drift");
      req(Arrays.equals(l,reverse?expected:before.locals()),"local frame drift");
      Object[] out=reverse?before.locals():expected;
      mv.visitFrame(F_NEW,out.length,out,ns,stack);
   }
   @Override public void visitMaxs(int max,int loc){
      req(max==(reverse?q.maxStack+5:q.maxStack)&&loc==(reverse?q.won()+1:q.base),"exact clone maxs");
      mv.visitMaxs(reverse?q.maxStack:q.maxStack+5,reverse?q.base:q.won()+1);
   }
   @Override public void visitEnd(){
      req(omit.isEmpty()&&index==q.total&&frame==q.frames.size()&&divs==q.dims&&uses==q.loads.length&&wonStores==1&&ordinals==1&&stores==q.stores.length,"exact clone scope "+q.desc+" "+index+"/"+frame+"/"+divs+"/"+uses+"/"+wonStores+"/"+ordinals+"/"+stores);
      super.visitEnd();
   }
 }
 static MethodVisitor addWrapper(MethodVisitor m,Shape q){
   return new MethodVisitor(ASM9,m){
     @Override public void visitCode(){
       super.visitCode();Label original=new Label();
       super.visitFieldInsn(GETSTATIC,H,"ENABLED","Z");super.visitJumpInsn(IFEQ,original);
       super.visitVarInsn(ALOAD,0);super.visitVarInsn(LLOAD,1);
       for(int i=0;i<q.dims;i++)super.visitVarInsn(DLOAD,3+2*i);
       super.visitMethodInsn(INVOKESPECIAL,C,ACTIVE,q.desc,false);super.visitInsn(DRETURN);
       super.visitLabel(original);super.visitFrame(F_SAME,0,null,0,null);
     }
   };
 }
 static final class UndoWrapper extends Events {
    final List<String> prefix;int i;Label branch;boolean sawBranchLabel,removedFrame;
    UndoWrapper(MethodVisitor v,Shape q){super(v);prefix=q.wrapper();}
    @Override public void visitJumpInsn(int op,Label l){if(i==1){req(op==IFEQ,"wrapper guard");branch=l;}super.visitJumpInsn(op,l);}
    @Override void event(String e,Runnable emit){if(i<prefix.size()){req(prefix.get(i++).equals(e),"wrapper prefix inverse "+e);return;}emit.run();}
    @Override public void visitLabel(Label l){if(l==branch){req(i==prefix.size(),"wrapper branch target");sawBranchLabel=true;}super.visitLabel(l);}
    @Override public void visitFrame(int type,int nl,Object[] locals,int ns,Object[] stack){
      if(sawBranchLabel&&!removedFrame){req(type==F_SAME&&nl==0&&ns==0,"wrapper frame inverse");removedFrame=true;return;}super.visitFrame(type,nl,locals,ns,stack);
    }
    @Override public void visitEnd(){req(i==prefix.size()&&sawBranchLabel&&removedFrame,"wrapper inverse complete");super.visitEnd();}
 }
 static Map<String,byte[]> expandedImages(byte[] in){
   Map<String,ClassWriter> w=new TreeMap<>();
   new ClassReader(in).accept(new ClassVisitor(ASM9){
     @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
       var x=new ClassWriter(0);x.visit(V21,ACC_PUBLIC,"MethodImage",null,"java/lang/Object",null);req(w.put(n+d,x)==null,"duplicate");return x.visitMethod(a,n,d,s,e);
     }
   },ClassReader.EXPAND_FRAMES);
   Map<String,byte[]> out=new TreeMap<>();for(var e:w.entrySet()){e.getValue().visitEnd();out.put(e.getKey(),e.getValue().toByteArray());}return out;
 }
 static byte[] transform(byte[] old) throws Exception {
   var shapes=Map.of("(JDD)D",shape("(JDD)D"),"(JDDD)D",shape("(JDDD)D"));inspectOriginal(old,shapes);
   var reader=new ClassReader(old);var writer=new ClassWriter(reader,0);
   reader.accept(new ClassVisitor(ASM9,writer){
     @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
       var m=super.visitMethod(a,n,d,s,e);Shape q=shapes.get(d);return n.equals(OLD)&&q!=null?addWrapper(m,q):m;
     }
     @Override public void visitEnd(){
       reader.accept(new ClassVisitor(ASM9){
         @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
           Shape q=shapes.get(d);if(!n.equals(OLD)||q==null)return null;
           return new CloneCode(writer.visitMethod(ACC_PRIVATE|ACC_SYNTHETIC,ACTIVE,d,s,e),q,false);
         }
       },ClassReader.EXPAND_FRAMES);
       super.visitEnd();
     }
   },0);
   byte[] out=writer.toByteArray();Set<String> origChanged=Set.of(OLD+"(JDD)D",OLD+"(JDDD)D"),added=Set.of(ACTIVE+"(JDD)D",ACTIVE+"(JDDD)D");
   var a=ExactClassComposition.images(old);var b=ExactClassComposition.images(out);
   var expect=new TreeSet<>(a.keySet());expect.addAll(added);req(b.keySet().equals(expect),"method set");
   for(String k:a.keySet())req(origChanged.contains(k)!=Arrays.equals(a.get(k),b.get(k)),"original method drift "+k);
   var omit=new TreeSet<>(origChanged);omit.addAll(added);
   req(Arrays.equals(ExactClassComposition.canonical(old,omit,0),ExactClassComposition.canonical(out,omit,0)),"non-target class exact");
   var back=new ClassWriter(0);
   new ClassReader(out).accept(new ClassVisitor(ASM9,back){
     @Override public MethodVisitor visitMethod(int access,String n,String d,String s,String[] e){
       Shape q=shapes.get(d);if(n.equals(ACTIVE)&&q!=null)return null;
       var m=super.visitMethod(access,n,d,s,e);return n.equals(OLD)&&q!=null?new UndoWrapper(m,q):m;
     }
   },0);
   req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),0),ExactClassComposition.canonical(back.toByteArray(),Set.of(),0)),"whole original class inverse");
   var inverse=new ClassWriter(0);inverse.visit(V21,ACC_PUBLIC,"MethodImage",null,"java/lang/Object",null);
   new ClassReader(out).accept(new ClassVisitor(ASM9){
     @Override public MethodVisitor visitMethod(int access,String n,String d,String s,String[] e){
       Shape q=shapes.get(d);if(!n.equals(ACTIVE)||q==null)return null;req(access==(ACC_PRIVATE|ACC_SYNTHETIC),"active clone access");
       return new CloneCode(inverse.visitMethod(q.originalAccess,OLD,d,s,e),q,true);
     }
   },ClassReader.EXPAND_FRAMES);
   inverse.visitEnd();var originalImages=expandedImages(old);var reversedImages=expandedImages(inverse.toByteArray());
   req(reversedImages.keySet().equals(origChanged),"clone inverse keys");
   for(String k:origChanged)req(Arrays.equals(originalImages.get(k),reversedImages.get(k)),"full expanded active clone inverse "+k);
   System.out.println("P121_STAGE772_EXACT_INVERSE_PASS wrappers=2 activeClones=2 originalDivisions=5 centerLoads=14 wholeOriginal=true activeCloneInverse=true");
   return out;
 }
 public static void main(String[] args)throws Exception{
   req(args.length==2,"exact original addon, output classes directory");
   byte[] addon=Files.readAllBytes(Path.of(args[0]));req(ExactClassComposition.sha(addon).equals(ADDON_SHA),"exact frozen addon SHA");
   try(var z=new ZipFile(args[0])){
      byte[] old=ExactClassComposition.read(z,C+".class");req(ExactClassComposition.sha(old).equals(CLASS_SHA),"exact frozen CellularSampler SHA");
      byte[] out=transform(old);Path p=Path.of(args[1]).resolve(C+".class");Files.createDirectories(p.getParent());Files.write(p,out);
      System.out.println("P121_STAGE772_CLASS old="+CLASS_SHA+" candidate="+ExactClassComposition.sha(out));
   }
 }
}
