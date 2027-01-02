import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Stage764 fixture-only allocation experiment. Original methods stay exact except four
 * descriptor-identical dispatch references; no differs in authority or state reads. */
public final class Transform764 implements Opcodes {
 static final String BM="org/powernukkitx/level/generator/object/BlockManager";
 static final String BV="org/powernukkitx/math/BlockVector3";
 static final String MAP="it/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap";
 static final String W="org/powernukkitx/terra/delegate/PNXServerWorld";
 static final String T=W+"$PlacementTransaction";
 static final String P="org/powernukkitx/terra/delegate/Stage764CoordinatePermit";
 static final String TRACE="org/powernukkitx/level/generator/object/Stage764CoordinateTrace";
 static final String BSTATE="Lorg/powernukkitx/block/BlockState;";
 static final String D="(L"+T+";IIII)"+BSTATE;
 static final String STABLE="stableLayer", CLONE="stage764StableLayerPrimitive", DISPATCH="stage764StableLayerDispatch";
 static final String PRIM="stage764IsCachedCoordinates", PD="(IIII)Z", OD="(L"+BV+";I)Z";
 static final String CORE_SHA="7dbec424aab149e0a2e80baa1849e7dcef7aa0376c624817f82ac4210fbf9d11";
 static final String WORLD_SHA="72d2dd58fa110bdc113c79365889af05d99c81001f3ee7d48ba93ef2206a4732";
 static final String VECTOR_SHA="f6f399446a372f20dbaeeabcd4022748900a26771b2614c0f613b7c799bb50e5";
 static final String TX_SHA="8279590f8186b285cc82786cc8a824a81893c3692652b917150e84ed6d84d409";
 static final Map<String,Integer> CALLERS=Map.of("setBlockState(IIILcom/dfsek/terra/api/block/state/BlockState;Z)V",1,
    "readOldBlock(L"+T+";III)Lorg/powernukkitx/block/Block;",1,
    "getBlockState(III)Lcom/dfsek/terra/api/block/state/BlockState;",2);
 static void req(boolean x,String m){ExactClassComposition.require(x,m);}
 static void pin(ZipFile jar,String name,String sha)throws Exception{
    req(ExactClassComposition.sha(ExactClassComposition.read(jar,name+".class")).equals(sha),"exact native class "+name);
 }
 static void unchanged(byte[] old,byte[] out,Set<String> added,Set<String> changed){
    var a=ExactClassComposition.images(old);var b=ExactClassComposition.images(out);
    var expected=new TreeSet<>(a.keySet());expected.addAll(added);
    req(b.keySet().equals(expected),"unexpected method set");
    for(String k:a.keySet())req(changed.contains(k)!=Arrays.equals(a.get(k),b.get(k)),"original method drift "+k);
    var oa=ExactClassComposition.methodParameters(old);var ob=ExactClassComposition.methodParameters(out);
    for(String k:oa.keySet())req(oa.get(k).equals(ob.get(k)),"parameter drift "+k);
    var omit=new TreeSet<>(added);omit.addAll(changed);
    req(Arrays.equals(ExactClassComposition.canonical(old,omit,0),ExactClassComposition.canonical(out,omit,0)),"non-target class drift");
 }
 static byte[] core(byte[] old){
    var r=new ClassReader(old);var w=new ClassWriter(r,0);
    r.accept(new ClassVisitor(ASM9,w){
       @Override public void visitEnd(){
          var m=super.visitMethod(ACC_PUBLIC|ACC_FINAL|ACC_SYNTHETIC,PRIM,PD,null,null);
          m.visitCode();
          // New helper only: exact receiver uses same native private hash and map containsKey.
          // An external call to this new API with a subtype preserves that subtype's virtual check.
          Label exact=new Label();
          m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKEVIRTUAL,"java/lang/Object","getClass","()Ljava/lang/Class;",false);
          m.visitLdcInsn(Type.getObjectType(BM));m.visitJumpInsn(IF_ACMPEQ,exact);
          m.visitVarInsn(ALOAD,0);m.visitTypeInsn(NEW,BV);m.visitInsn(DUP);
          for(int i=1;i<=3;i++)m.visitVarInsn(ILOAD,i);
          m.visitMethodInsn(INVOKESPECIAL,BV,"<init>","(III)V",false);m.visitVarInsn(ILOAD,4);
          m.visitMethodInsn(INVOKEVIRTUAL,BM,"isCached",OD,false);m.visitInsn(IRETURN);
          m.visitLabel(exact);m.visitFrame(F_SAME,0,null,0,null);
          m.visitVarInsn(ALOAD,0);for(int i=1;i<=4;i++)m.visitVarInsn(ILOAD,i);
          m.visitMethodInsn(INVOKEVIRTUAL,BM,"hashXYZ","(IIII)J",false);m.visitVarInsn(LSTORE,5);
          m.visitVarInsn(ALOAD,0);m.visitFieldInsn(GETFIELD,BM,"caches","L"+MAP+";");
          m.visitVarInsn(LLOAD,5);m.visitMethodInsn(INVOKEVIRTUAL,MAP,"containsKey","(J)Z",false);
          m.visitInsn(DUP);m.visitMethodInsn(INVOKESTATIC,TRACE,"observed","(Z)V",false);m.visitInsn(IRETURN);
          m.visitMaxs(6,7);m.visitEnd();super.visitEnd();
       }
    },0);
    byte[] out=w.toByteArray();unchanged(old,out,Set.of(PRIM+PD),Set.of());return out;
 }
 /** Exact 97-instruction frozen method clone. Counts indices only for real bytecode
  * instructions, not labels, frames or line numbers. Reverse restores every original
  * instruction in-place before canonical method-image compare. */
 static final class CloneCode extends MethodVisitor{
    final boolean reverse;int i,alloc,load,contains;
    CloneCode(MethodVisitor m,boolean reverse){super(ASM9,m);this.reverse=reverse;}
    int next(){return i++;}
    @Override public void visitInsn(int op){
       int n=next();
       if(!reverse&&n==11){req(op==DUP,"vector DUP");return;}
       if(reverse&&n==10){req(op==ACONST_NULL,"vector null inverse");
          super.visitTypeInsn(NEW,BV);super.visitInsn(DUP);for(int k=2;k<=4;k++)super.visitVarInsn(ILOAD,k);
          super.visitMethodInsn(INVOKESPECIAL,BV,"<init>","(III)V",false);alloc++;return;}
       super.visitInsn(op);
    }
    @Override public void visitTypeInsn(int op,String t){
       int n=next();
       if(!reverse&&n==10){req(op==NEW&&t.equals(BV),"vector allocation");super.visitInsn(ACONST_NULL);alloc++;return;}
       super.visitTypeInsn(op,t);
    }
    @Override public void visitVarInsn(int op,int v){
       int n=next();
       if(!reverse&&n>=12&&n<=14){req(op==ILOAD&&v==n-10,"vector ctor arg");return;}
       if(!reverse&&(n==23||n==41)){req(op==ALOAD&&v==6,"vector only lookup use");for(int k=2;k<=4;k++)super.visitVarInsn(ILOAD,k);load++;return;}
       if(reverse&&(n>=18&&n<=20||n>=38&&n<=40)){
          int base=n<=20?18:38;req(op==ILOAD&&v==n-base+2,"coordinate inverse");
          if(n==base){super.visitVarInsn(ALOAD,6);load++;}return;
       }
       if(op==ALOAD&&v==6)req(false,"unexpected vector alias or read");
       super.visitVarInsn(op,v);
    }
    @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){
       int p=next();
       if(!reverse&&p==15){req(op==INVOKESPECIAL&&o.equals(BV)&&n.equals("<init>")&&d.equals("(III)V")&&!itf,"exact vector ctor");return;}
       if(!reverse&&(p==25||p==43)){req(op==INVOKEVIRTUAL&&o.equals(BM)&&n.equals("isCached")&&d.equals(OD)&&!itf,"native contains");
          super.visitMethodInsn(op,o,PRIM,PD,false);contains++;return;}
       if(reverse&&(p==22||p==42)){req(op==INVOKEVIRTUAL&&o.equals(BM)&&n.equals(PRIM)&&d.equals(PD)&&!itf,"primitive contains inverse");
          super.visitMethodInsn(op,o,"isCached",OD,false);contains++;return;}
       super.visitMethodInsn(op,o,n,d,itf);
    }
    @Override public void visitFieldInsn(int op,String o,String n,String d){next();super.visitFieldInsn(op,o,n,d);}
    @Override public void visitJumpInsn(int op,Label l){next();super.visitJumpInsn(op,l);}
    @Override public void visitIntInsn(int op,int v){next();super.visitIntInsn(op,v);}
    @Override public void visitLdcInsn(Object v){next();super.visitLdcInsn(v);}
    @Override public void visitIincInsn(int v,int d){next();super.visitIincInsn(v,d);}
    @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... arg){next();super.visitInvokeDynamicInsn(n,d,h,arg);}
    @Override public void visitTableSwitchInsn(int min,int max,Label d,Label... ls){next();super.visitTableSwitchInsn(min,max,d,ls);}
    @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] ls){next();super.visitLookupSwitchInsn(d,k,ls);}
    @Override public void visitMultiANewArrayInsn(String d,int dims){next();super.visitMultiANewArrayInsn(d,dims);}
    @Override public void visitEnd(){req(i==(reverse?96:97)&&alloc==1&&load==2&&contains==2,"exact clone instruction scope "+i+"/"+alloc+"/"+load+"/"+contains);super.visitEnd();}
 }
 static MethodVisitor caller(MethodVisitor m,String key,boolean reverse,Map<String,Integer> calls){
    return new MethodVisitor(ASM9,m){
       @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){
          if(o.equals(W)&&n.equals(reverse?DISPATCH:STABLE)&&d.equals(D)){
             req(op==INVOKEVIRTUAL&&!itf&&CALLERS.containsKey(key),"unexpected native caller "+key);
             calls.merge(key,1,Integer::sum);n=reverse?STABLE:DISPATCH;
          }
          super.visitMethodInsn(op,o,n,d,itf);
       }
    };
 }
 static byte[] world(byte[] old){
    var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
    Map<String,Integer> calls=new TreeMap<>();
    r.accept(new ClassVisitor(ASM9,w){
       @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
          var m=super.visitMethod(a,n,d,s,e);
          return CALLERS.containsKey(n+d)?caller(m,n+d,false,calls):m;
       }
       @Override public void visitEnd(){
          int[] clone={0};
          r.accept(new ClassVisitor(ASM9){
             @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                if(!n.equals(STABLE)||!d.equals(D))return null;
                req(a==ACC_PRIVATE,"stableLayer visibility");clone[0]++;
                return new CloneCode(w.visitMethod(a,CLONE,d,s,e),false);
             }
          },0);
          req(clone[0]==1,"exact stable clone");
          var m=super.visitMethod(ACC_PRIVATE|ACC_SYNTHETIC,DISPATCH,D,null,null);
          m.visitCode();Label original=new Label();
          m.visitFieldInsn(GETSTATIC,P,"ENABLED","Z");m.visitJumpInsn(IFEQ,original);
          m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,1);for(int k=2;k<=5;k++)m.visitVarInsn(ILOAD,k);
          m.visitMethodInsn(INVOKEVIRTUAL,W,CLONE,D,false);m.visitInsn(ARETURN);
          m.visitLabel(original);m.visitFrame(F_SAME,0,null,0,null);
          m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,1);for(int k=2;k<=5;k++)m.visitVarInsn(ILOAD,k);
          m.visitMethodInsn(INVOKEVIRTUAL,W,STABLE,D,false);m.visitInsn(ARETURN);m.visitMaxs(6,6);m.visitEnd();
          super.visitEnd();
       }
    },0);
    req(calls.equals(CALLERS),"exact 4 native callsites "+calls);
    byte[] out=w.toByteArray();
    unchanged(old,out,Set.of(CLONE+D,DISPATCH+D),CALLERS.keySet());
    // Bytecode inverse of original class: remove exactly added methods, reverse
    // four descriptor-identical names, compare complete canonical class incl debug/frames.
    var back=new ClassWriter(0);Map<String,Integer> reversed=new TreeMap<>();
    new ClassReader(out).accept(new ClassVisitor(ASM9,back){
       @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
          if((n.equals(CLONE)||n.equals(DISPATCH))&&d.equals(D))return null;
          var m=super.visitMethod(a,n,d,s,e);return CALLERS.containsKey(n+d)?caller(m,n+d,true,reversed):m;
       }
    },0);
    req(reversed.equals(CALLERS),"exact caller inverse");
    req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),0),ExactClassComposition.canonical(back.toByteArray(),Set.of(),0)),"whole original adapter class inverse");
    // Active clone inverse is a full method image, including source/debug metadata and frame layout.
    var inverse=new ClassWriter(ClassWriter.COMPUTE_MAXS);inverse.visit(V21,ACC_PUBLIC,"MethodImage",null,"java/lang/Object",null);
    int[] n={0};
    new ClassReader(out).accept(new ClassVisitor(ASM9){
       @Override public MethodVisitor visitMethod(int a,String key,String d,String s,String[] e){
          if(!key.equals(CLONE)||!d.equals(D))return null;n[0]++;
          return new CloneCode(inverse.visitMethod(a,STABLE,d,s,e),true);
       }
    },0);inverse.visitEnd();
    req(n[0]==1&&Arrays.equals(ExactClassComposition.images(old).get(STABLE+D),ExactClassComposition.images(inverse.toByteArray()).get(STABLE+D)),"active exact clone inverse");
    return out;
 }
 static void save(Path root,String n,byte[] old,byte[] out)throws Exception{
    Path p=root.resolve(n+".class");Files.createDirectories(p.getParent());Files.write(p,out);
    System.out.println("P121_STAGE764_CLASS "+n+" original="+ExactClassComposition.sha(old)+" candidate="+ExactClassComposition.sha(out));
 }
 public static void main(String[] args)throws Exception{
    req(args.length==4,"original-core original-adapter output-core output-adapter");
    try(var c=new ZipFile(args[0]);var a=new ZipFile(args[1])){
       pin(c,BM,CORE_SHA);pin(c,BV,VECTOR_SHA);pin(a,W,WORLD_SHA);pin(a,T,TX_SHA);
       byte[] bm=ExactClassComposition.read(c,BM+".class"),w=ExactClassComposition.read(a,W+".class");
       byte[] cb=core(bm),cw=world(w);save(Path.of(args[2]),BM,bm,cb);save(Path.of(args[3]),W,w,cw);
       System.out.println("P121_STAGE764_EXACT_INVERSE_PASS changedOriginalCore=0 addedCore=1 changedOriginalAdapter=3 addedAdapter=2 redirectedCalls=4 cloneInverse=true");
    }
 }
}
