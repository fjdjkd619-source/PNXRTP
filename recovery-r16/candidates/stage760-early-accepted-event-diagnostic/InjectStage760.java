import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Exact, straight-line diagnostic probes only. Native instructions, order, branches,
 * handlers and frames are recovered by removing the declared probe sequences. */
public final class InjectStage760 implements Opcodes {
 static final String M="org/powernukkitx/level/generator/ChunkGenerationManager";
 static final String P="org/powernukkitx/level/PlayerChunkManager";
 static final String S="org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler";
 static final String H="org/powernukkitx/level/generator/EarlyBarrierEvent760";
 static final String L="org/powernukkitx/level/Level", G="org/powernukkitx/level/generator/Generator";
 static final String C=M+"$Candidate", Q=M+"$GenerationRequest";
 static final String J="org/powernukkitx/terra/crosschunk/journal/";
 static final String POS="L"+J+"ChunkPos;", WAL="L"+J+"PlacementJournal;";
 static final String MCTOR="<init>(L"+L+";L"+G+";)V", REFILL="refill()V";
 static final String PCTOR="<init>(Lorg/powernukkitx/Player;)V", UPDATE="updateServerViewChunks(IIZ)V", RELEASE="releasePendingChunkLoaders()V";
 static final String SCTOR="<init>(Ljava/lang/String;"+WAL+"L"+S+"$AnchorRequester;)V";
 static final String REGISTER="registerTarget("+POS+"IIZL"+S+"$AnchorEnvelope;)Ljava/util/concurrent/CompletableFuture;";
 static final String FINISH="("+POS+"Ljava/lang/Object;Z)V";
 static final String OWNER="(ILjava/lang/Object;II)V";
 static final String ADAPTER="(ILjava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;ZZ)V";
 static final String OBSERVE="(Ljava/lang/Object;Ljava/util/List;I)V", ACTION="(Ljava/lang/Object;Z)V", SINGLE="(Ljava/lang/Object;)V";
 static final String LOCK="java/util/concurrent/locks/ReentrantLock";
 static final Map<String,String> PINS=Map.of(
    M,"af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35",
    P,"3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c",
    S,"fc916edd914b025b1e8e4bd1298519cf79c4fdfc9c911936794e245fbe7b79b6");
 static final Map<String,Set<String>> TARGETS=Map.of(M,Set.of(MCTOR,REFILL),P,Set.of(PCTOR,UPDATE,RELEASE),S,Set.of(SCTOR,REGISTER));
 static void req(boolean x,String m){ExactClassComposition.require(x,m);}
 static void call(MethodVisitor mv,String method,String desc){mv.visitMethodInsn(INVOKESTATIC,H,method,desc,false);}
 static void owner(MethodVisitor mv,int mode,boolean coordinates){
    mv.visitInsn(ICONST_0+mode);mv.visitVarInsn(ALOAD,0);
    if(coordinates){mv.visitVarInsn(ILOAD,1);mv.visitVarInsn(ILOAD,2);}else{mv.visitInsn(ICONST_0);mv.visitInsn(ICONST_0);}
    call(mv,"owner",OWNER);
 }
 static void adapter(MethodVisitor mv,int mode){
    mv.visitInsn(ICONST_0+mode);mv.visitVarInsn(ALOAD,0);
    if(mode==0){mv.visitInsn(ACONST_NULL);mv.visitInsn(ACONST_NULL);mv.visitInsn(ACONST_NULL);mv.visitInsn(ICONST_0);mv.visitInsn(ICONST_0);}
    else{mv.visitVarInsn(ALOAD,8);mv.visitVarInsn(ALOAD,11);mv.visitVarInsn(ALOAD,7);mv.visitVarInsn(ILOAD,12);mv.visitVarInsn(ILOAD,9);}
    call(mv,"adapter",ADAPTER);
 }
 static byte[] transform(String cls,byte[] old)throws Exception{
    req(ExactClassComposition.sha(old).equals(PINS.get(cls)),"class pin "+cls);
    var cr=new ClassReader(old);req(cr.getClassName().equals(cls),"class name");
    var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);
    Map<String,Integer> seen=new TreeMap<>();Set<String> refillCallers=new TreeSet<>(),viewCallers=new TreeSet<>();
    // Separate read-only caller scan so untouched method visitors can be copied directly.
    cr.accept(new ClassVisitor(ASM9){
      @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
       String k=n+d;
       return new MethodVisitor(ASM9){
        boolean mon,lock,refillCaller,viewCaller;
        @Override public void visitInsn(int op){if(op==MONITORENTER||op==MONITOREXIT)mon=true;}
        @Override public void visitMethodInsn(int op,String o,String name,String desc,boolean itf){
          if(o.equals(LOCK)&&(name.equals("lock")||name.equals("tryLock")))lock=true;
          if(o.equals(M)&&name.equals("refill")&&desc.equals("()V"))refillCaller=true;
          if(o.equals(P)&&name.equals("updateServerViewChunks")&&desc.equals("(IIZ)V"))viewCaller=true;
        }
        @Override public void visitEnd(){
          if(refillCaller){refillCallers.add(k);req(!mon&&!lock&&(a&ACC_SYNCHRONIZED)==0,"refill caller lock drift");}
          if(viewCaller){viewCallers.add(k);req((a&ACC_SYNCHRONIZED)!=0,"PCM caller not synchronized");}
        }
       };
      }
    },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
    cr.accept(new ClassVisitor(ASM9,cw){
      @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
       String k=n+d;MethodVisitor mv=super.visitMethod(a,n,d,sig,ex);
       boolean target=TARGETS.get(cls).contains(k);
       if(!target)return mv;
       seen.merge(k,1,Integer::sum);
       return new MethodVisitor(ASM9,mv){
        int returns,dispatch,launch,defer,finish,interleave;boolean monitor,lockCall,refillCaller,viewCaller;
        @Override public void visitCode(){
          super.visitCode();
          if(k.equals(REFILL)&&cls.equals(M))call(mv,"begin","()V");
          if(cls.equals(P)&&k.equals(UPDATE))owner(mv,1,true);
          if(cls.equals(P)&&k.equals(RELEASE))owner(mv,1,false);
        }
        @Override public void visitInsn(int op){
          if(op==MONITORENTER||op==MONITOREXIT)monitor=true;
          if(op==RETURN&&target){
            returns++;
            if(cls.equals(M)&&k.equals(MCTOR))call(mv,"initialize","()V");
            if(cls.equals(M)&&k.equals(REFILL))call(mv,"end","()V");
            if(cls.equals(P)&&k.equals(PCTOR))owner(mv,0,false);
            if(cls.equals(P)&&k.equals(UPDATE))owner(mv,2,true);
            if(cls.equals(S)&&k.equals(SCTOR))adapter(mv,0);
          }
          super.visitInsn(op);
        }
        @Override public void visitVarInsn(int op,int v){
          super.visitVarInsn(op,v);
          if(cls.equals(M)&&k.equals(REFILL)&&op==ISTORE&&v==9){
             req(interleave==1,"refill common dispatch join before existing interleave code");dispatch++;
             mv.visitVarInsn(ALOAD,0);mv.visitVarInsn(ALOAD,5);mv.visitVarInsn(ILOAD,2);call(mv,"observe",OBSERVE);
          }
        }
        @Override public void visitFieldInsn(int op,String o,String field,String desc){
          super.visitFieldInsn(op,o,field,desc);
          if(cls.equals(M)&&k.equals(REFILL)&&op==PUTFIELD&&o.equals(Q)&&field.equals("deferrals")&&desc.equals("I")){
             defer++;mv.visitVarInsn(ALOAD,11);call(mv,"deferred",SINGLE);
          }
        }
        @Override public void visitMethodInsn(int op,String o,String name,String desc,boolean itf){
          if(o.equals(LOCK)&&(name.equals("lock")||name.equals("tryLock")))lockCall=true;
          if(o.equals(M)&&name.equals("refill")&&desc.equals("()V"))refillCaller=true;
          if(o.equals(P)&&name.equals("updateServerViewChunks")&&desc.equals("(IIZ)V"))viewCaller=true;
          boolean selected=cls.equals(S)&&k.equals(REGISTER)&&o.equals(S)&&name.equals("finishSubmission")&&desc.equals(FINISH)&&op==INVOKEVIRTUAL;
          if(selected&&++finish==1)adapter(mv,1);
          super.visitMethodInsn(op,o,name,desc,itf);
          if(selected&&finish==1)adapter(mv,2);
          if(cls.equals(M)&&k.equals(REFILL)){
            if(o.equals("org/powernukkitx/level/generator/ScopedViewReadinessPriority")&&name.equals("interleave")
                &&desc.equals("(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;")&&op==INVOKESTATIC)interleave++;
            if(o.equals(M)&&name.equals("launch")&&desc.equals("(L"+C+";)Z")&&op==INVOKEVIRTUAL){
              launch++;mv.visitInsn(DUP);mv.visitVarInsn(ALOAD,10);mv.visitInsn(SWAP);call(mv,"launched",ACTION);
            }
          }
        }
        @Override public void visitEnd(){
          if(refillCaller){refillCallers.add(k);req(!monitor&&!lockCall&&(a&ACC_SYNCHRONIZED)==0,"refill calling lock drift");}
          if(viewCaller){viewCallers.add(k);req((a&ACC_SYNCHRONIZED)!=0,"PCM update caller not synchronized");}
          if(target){
            if(k.equals(MCTOR))req(returns==1&&!monitor&&!lockCall&&(a&ACC_SYNCHRONIZED)==0,"manager constructor drift");
            if(k.equals(REFILL))req(returns==4&&dispatch==1&&launch==1&&defer==1&&interleave==1&&!monitor&&!lockCall&&(a&ACC_SYNCHRONIZED)==0,"refill anchors/lock drift");
            if(k.equals(PCTOR))req(returns==1&&!monitor&&(a&ACC_SYNCHRONIZED)==0,"PCM constructor drift");
            if(k.equals(UPDATE))req(returns==2&&(a&ACC_PRIVATE)!=0,"PCM private update drift");
            if(k.equals(RELEASE))req(returns==1&&(a&ACC_SYNCHRONIZED)!=0,"PCM release drift");
            if(k.equals(SCTOR))req(returns==1&&!monitor&&!lockCall&&(a&ACC_SYNCHRONIZED)==0,"scheduler constructor drift");
            if(k.equals(REGISTER))req(finish==2&&(a&ACC_SYNCHRONIZED)==0,"normal and cleanup finishSubmission anchors");
          }
          super.visitEnd();
        }
       };
      }
    },0);
    req(seen.keySet().equals(TARGETS.get(cls))&&seen.values().stream().allMatch(v->v==1),"method scope "+seen);
    if(cls.equals(M))req(refillCallers.equals(Set.of("runScheduler()V")),"unique actual refill caller "+refillCallers);
    if(cls.equals(P))req(viewCallers.equals(Set.of("tick()V","handleTeleport()V","handleViewDistanceChange()V")),"all actual PCM update callers "+viewCallers);
    byte[] out=cw.toByteArray();
    req(ExactClassComposition.changed(old,out).equals(TARGETS.get(cls)),"unexpected method image change "+cls);
    req(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(out)),"method parameter drift");
    req(Arrays.equals(ExactClassComposition.canonical(old,TARGETS.get(cls),0),
                      ExactClassComposition.canonical(out,TARGETS.get(cls),0)),"non-target class drift");
    byte[] inverse=inverse(cls,out);
    req(Arrays.equals(normal(old),normal(inverse)),"inverse original instruction/frame/handler mismatch "+cls);
    negativeInverse(cls,out);
    System.out.println("P121_STAGE760_INVERSE_EXACT class="+cls+" before="+ExactClassComposition.sha(old)+" after="+ExactClassComposition.sha(out)+" methods="+TARGETS.get(cls));
    return out;
 }
 static void negativeInverse(String cls,byte[] good){
    var r=new ClassReader(good);var w=new ClassWriter(r,0);boolean[] changed={false};
    r.accept(new ClassVisitor(ASM9,w){
      @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
        var m=super.visitMethod(a,n,d,sig,ex);
        if(!TARGETS.get(cls).contains(n+d))return m;
        return new MethodVisitor(ASM9,m){
          @Override public void visitMethodInsn(int op,String o,String name,String desc,boolean itf){
            if(o.equals(H)&&!changed[0]){changed[0]=true;super.visitMethodInsn(op,o,"unexpectedProbe",desc,itf);}
            else super.visitMethodInsn(op,o,name,desc,itf);
          }
        };
      }
    },0);
    req(changed[0],"missing inverse negative control");
    boolean rejected=false;try{inverse(cls,w.toByteArray());}catch(IllegalStateException expected){rejected=true;}
    req(rejected,"inverse accepted unknown probe");
 }
 // Recalculate stack maxima on both sides; no frames recomputed. Canonical full class
 // equality then covers original code, CP refs, fields, labels/frames/handlers/debug.
 static byte[] normal(byte[] b){
    var w=new ClassWriter(ClassWriter.COMPUTE_MAXS);
    new ClassReader(b).accept(w,0);
    return ExactClassComposition.canonical(w.toByteArray(),Set.of(),0);
 }
 static String i(int op){return "i"+op;}
 static String v(int op,int var){return "v"+op+":"+var;}
 static List<String> ownerPrefix(int mode,boolean coords){
    return List.of(i(ICONST_0+mode),v(ALOAD,0),coords?v(ILOAD,1):i(ICONST_0),coords?v(ILOAD,2):i(ICONST_0));
 }
 static List<String> adapterPrefix(int mode){
    if(mode==0)return List.of(i(ICONST_0),v(ALOAD,0),i(ACONST_NULL),i(ACONST_NULL),i(ACONST_NULL),i(ICONST_0),i(ICONST_0));
    return List.of(i(ICONST_0+mode),v(ALOAD,0),v(ALOAD,8),v(ALOAD,11),v(ALOAD,7),v(ILOAD,12),v(ILOAD,9));
 }
 static byte[] inverse(String cls,byte[] in){
    var r=new ClassReader(in);var w=new ClassWriter(ClassWriter.COMPUTE_MAXS);
    Map<String,List<String>> seen=new TreeMap<>();
    r.accept(new ClassVisitor(ASM9,w){
      @Override public MethodVisitor visitMethod(int a,String name,String desc,String sig,String[] ex){
       String k=name+desc;MethodVisitor m=super.visitMethod(a,name,desc,sig,ex);
       if(!TARGETS.get(cls).contains(k))return m;
       record Buffered(String token,Runnable emit){}
       return new MethodVisitor(ASM9,m){
        final Deque<Buffered> q=new ArrayDeque<>();
        final List<String> order=new ArrayList<>();
        void push(String token,Runnable r){q.addLast(new Buffered(token,r));while(q.size()>8)q.removeFirst().emit().run();}
        void flush(){while(!q.isEmpty())q.removeFirst().emit().run();}
        void strip(List<String> seq){for(int n=seq.size()-1;n>=0;n--){req(!q.isEmpty()&&q.removeLast().token().equals(seq.get(n)),"inverse probe operands "+cls+" "+k+" "+seq);}}
        @Override public void visitInsn(int op){push(i(op),()->m.visitInsn(op));}
        @Override public void visitVarInsn(int op,int v){push(v(op,v),()->m.visitVarInsn(op,v));}
        @Override public void visitIntInsn(int op,int arg){flush();m.visitIntInsn(op,arg);}
        @Override public void visitTypeInsn(int op,String t){flush();m.visitTypeInsn(op,t);}
        @Override public void visitFieldInsn(int op,String o,String n,String d){flush();m.visitFieldInsn(op,o,n,d);}
        @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){
          if(!o.equals(H)){flush();m.visitMethodInsn(op,o,n,d,itf);return;}
          req(op==INVOKESTATIC&&!itf,"nonstatic helper");
          switch(n){
           case "initialize","begin","end" -> {req(d.equals("()V"),"void probe signature");order.add(n);}
           case "observe" -> {req(d.equals(OBSERVE),"observe descriptor");strip(List.of(v(ALOAD,0),v(ALOAD,5),v(ILOAD,2)));order.add(n);}
           case "launched" -> {req(d.equals(ACTION),"launch descriptor");strip(List.of(i(DUP),v(ALOAD,10),i(SWAP)));order.add(n);}
           case "deferred" -> {req(d.equals(SINGLE),"defer descriptor");strip(List.of(v(ALOAD,11)));order.add(n);}
           case "owner" -> {
             req(d.equals(OWNER),"owner descriptor");int mode=k.equals(PCTOR)?0:k.equals(RELEASE)?1:order.isEmpty()?1:2;
             strip(ownerPrefix(mode,k.equals(UPDATE)));order.add(n+mode);
           }
           case "adapter" -> {
             req(d.equals(ADAPTER),"adapter descriptor");int mode=k.equals(SCTOR)?0:order.isEmpty()?1:2;
             strip(adapterPrefix(mode));order.add(n+mode);
           }
           default -> throw new IllegalStateException("unknown helper "+n);
          }
        }
        @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... args){flush();m.visitInvokeDynamicInsn(n,d,h,args);}
        @Override public void visitJumpInsn(int op,Label l){flush();m.visitJumpInsn(op,l);}
        @Override public void visitLabel(Label l){flush();m.visitLabel(l);}
        @Override public void visitLdcInsn(Object x){flush();m.visitLdcInsn(x);}
        @Override public void visitIincInsn(int var,int inc){flush();m.visitIincInsn(var,inc);}
        @Override public void visitTableSwitchInsn(int min,int max,Label d,Label... labels){flush();m.visitTableSwitchInsn(min,max,d,labels);}
        @Override public void visitLookupSwitchInsn(Label d,int[] keys,Label[] labels){flush();m.visitLookupSwitchInsn(d,keys,labels);}
        @Override public void visitMultiANewArrayInsn(String d,int dims){flush();m.visitMultiANewArrayInsn(d,dims);}
        @Override public void visitFrame(int type,int nl,Object[] local,int ns,Object[] stack){flush();m.visitFrame(type,nl,local,ns,stack);}
        @Override public void visitLineNumber(int line,Label l){flush();m.visitLineNumber(line,l);}
        @Override public void visitLocalVariable(String n,String d,String s,Label a,Label b,int i){flush();m.visitLocalVariable(n,d,s,a,b,i);}
        @Override public AnnotationVisitor visitInsnAnnotation(int type,TypePath path,String d,boolean vis){flush();return m.visitInsnAnnotation(type,path,d,vis);}
        @Override public void visitMaxs(int maxStack,int maxLocals){flush();m.visitMaxs(maxStack,maxLocals);}
        @Override public void visitEnd(){flush();seen.put(k,List.copyOf(order));m.visitEnd();}
       };
      }
    },0);
    Map<String,List<String>> expected=cls.equals(M)?Map.of(MCTOR,List.of("initialize"),REFILL,List.of("begin","end","end","end","observe","launched","deferred","end"))
      :cls.equals(P)?Map.of(PCTOR,List.of("owner0"),UPDATE,List.of("owner1","owner2","owner2"),RELEASE,List.of("owner1"))
      :Map.of(SCTOR,List.of("adapter0"),REGISTER,List.of("adapter1","adapter2"));
    req(seen.equals(expected),"inverse hook order/count "+cls+" "+seen);
    return w.toByteArray();
 }
 static void pin(ZipFile jar,String name,String sha)throws Exception{
    req(ExactClassComposition.sha(ExactClassComposition.read(jar,name+".class")).equals(sha),"pin "+name);
 }
 public static void main(String[] args)throws Exception{
    req(args.length==4,"core adapter core-class-dir adapter-class-dir");
    req(ExactClassComposition.sha(Files.readAllBytes(Path.of(args[0]))).equals("89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"),"core jar pin");
    req(ExactClassComposition.sha(Files.readAllBytes(Path.of(args[1]))).equals("6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"),"adapter jar pin");
    try(var core=new ZipFile(args[0]);var adapter=new ZipFile(args[1])){
     pin(core,"org/powernukkitx/Player","5f774cb0e0d84a5efac930c6a80db70b7dac5befbcb6040ee33d93630ab621c8");
     pin(core,L,"1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01");
     pin(core,"org/powernukkitx/level/Position","997e53ed3ae3c2e8950836e53b4319bdcc80e6fa1e67ffa089434a5aaf90fad5");
     pin(core,Q,"1c56869c06f29b94a9fa633c52e75741868f9eb8e570698c2e18b1583e95d5a2");
     pin(core,"org/powernukkitx/plugin/PluginClassLoader","d5d4467abfbf11031627e989bcfc5a4e26fda766df247a87fff4808ea58fc7e4");
     pin(core,"org/powernukkitx/plugin/JavaPluginLoader","ed838b296d5ead5272fb99b1f6ade53c9d0806139ad9d3658ae25b3f714030b3");
     pin(core,"org/powernukkitx/SafeInitialSpawn","2fa4f24f8545ecba38fadcabc4cf42e814967d8b994400d012a6e0a937289051");
     pin(adapter,"org/powernukkitx/terra/TerraGenerator","1cfca3ddaa55a671cc2526c7923251470e7889ef62a8fda34252f0a6c80fcac1");
     pin(adapter,"org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime","b00e63edfae06e3437b807639e68540a04c614557bfd3d3da7b658abed3e0d94");
     pin(adapter,"org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime$1","1f7ca3a45afd45d92e4c9f09512ab5651032c7b24b5201a09947f9f5c6625ef8");
     pin(adapter,S+"$TargetBarrier","54884e73879dff8107680394b21e14e770ddbe3e158e50716c08b2b41b576944");
     pin(adapter,S+"$AnchorEnvelope","f8ec0e5ff095d762faa098f5d7d5d57cb89888a1d31dd5479c0bd93b5fffe006");
     pin(adapter,J+"ChunkPos","7afb5acedf359a0f31a475ef991b34807feb9d0f650636ff5e4da55c575926a3");
     for(String cls:List.of(M,P,S)){
       byte[] result=transform(cls,ExactClassComposition.read(cls.equals(S)?adapter:core,cls+".class"));
       Path dst=Path.of(args[cls.equals(S)?3:2]).resolve(cls+".class");Files.createDirectories(dst.getParent());Files.write(dst,result);
     }
    }
 }
}
