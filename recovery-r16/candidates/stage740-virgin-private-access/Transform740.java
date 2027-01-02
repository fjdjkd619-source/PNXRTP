import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;

public final class Transform740 {
    static final String LEVEL="org/powernukkitx/level/Level";
    static final String COLD=LEVEL+"$ColdGenerationReservation";
    static final String ENVELOPE=LEVEL+"$ColdNativeEnvelopeReservation";
    static final String HELPER="org/powernukkitx/level/Stage740PrivateAccessFlag";
    static final String MARK="stage740EverEnteredPrivateColdScope";
    static final String ENTRY="stage740EntryReported", BYPASS="stage740BypassReported", INITIALIZED="stage740PrivateAccessInitialized";
    static final String TRACE="pnxterra.fixture.stage740.privateAccessTrace";
    static final String TL="Ljava/lang/ThreadLocal;";
    static final String LEVEL_DESC="L"+LEVEL+";";
    static final String CHECKPOINT="L"+COLD+"$SettlementCheckpoint;";
    static final String PROPERTY="pnxterra.fixture.stage740.privateAccessFastReject";
    static final Map<String,String> SHA=Map.of(
        LEVEL,"1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01",
        COLD,"a43191fc8147b5af611e0a76a32552879fa192e057808dff19ccc07547d56e10",
        ENVELOPE,"f6fb234f2fadba77ca8026c524f6f614793ca581b57ee6102ff0052ed4870b47");
    record Site(String field, int ordinal, int expectedOccurrences){}
    static final Map<String,Map<String,Site>> SITES=Map.of(
        COLD,Map.of(
            "inPrivateRuntime(Ljava/util/concurrent/Callable;)Ljava/lang/Object;",new Site("coldGenerationAccess",2,4),
            "commitSettledInternal(Lorg/powernukkitx/level/OwnedNormalUpdateBatch;"+CHECKPOINT+CHECKPOINT+CHECKPOINT+")V",new Site("coldGenerationAccess",2,4),
            "releaseVerifiedHeldSettlement("+CHECKPOINT+CHECKPOINT+")V",new Site("coldGenerationAccess",2,4)),
        ENVELOPE,Map.of(
            "inDispatchRuntime(Ljava/util/concurrent/Callable;)Ljava/lang/Object;",new Site("nativeEnvelopeAccess",2,4),
            "settleEffectsDurable(Ljava/lang/String;Lorg/powernukkitx/level/OwnedNormalUpdateBatch$BeforeFirstEffect;)Lorg/powernukkitx/level/format/GenerationEnvelopePhaseReceipt;",new Site("nativeEnvelopeAccess",2,4)));
    static void need(boolean yes,String message){if(!yes)throw new IllegalStateException(message);}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static void save(Path root,String owner,byte[] b)throws Exception{
        Path p=root.resolve(owner+".class");Files.createDirectories(p.getParent());Files.write(p,b,StandardOpenOption.CREATE_NEW);
        System.out.println("P121_STAGE740_CLASS "+owner+" sha="+sha(b));
    }
    static byte[] transform(String owner,byte[] original){
        ClassReader cr=new ClassReader(original);
        need(owner.equals(cr.getClassName()),"wrong owner");
        ClassWriter cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);
        Set<String> changed=new HashSet<>();
        ClassVisitor cv=new ClassVisitor(Opcodes.ASM9,cw){
            @Override public FieldVisitor visitField(int access,String name,String desc,String sig,Object value){
                need(!Set.of(MARK,ENTRY,BYPASS,INITIALIZED).contains(name),"field collision");
                return super.visitField(access,name,desc,sig,value);
            }
            @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] exceptions){
                MethodVisitor mv=super.visitMethod(access,name,desc,sig,exceptions);
                String key=name+desc;
                if(owner.equals(LEVEL)&&key.equals("hasPrivateColdAccess()Z")){
                    need((access&Opcodes.ACC_PRIVATE)!=0,"wrong original guard access");
                    need(changed.add(key),"duplicate guard");
                    return new MethodVisitor(Opcodes.ASM9,mv){
                        @Override public void visitCode(){
                            super.visitCode();
                            Label originalStart=new Label();
                            super.visitFieldInsn(Opcodes.GETSTATIC,HELPER,"ENABLED","Z");
                            super.visitJumpInsn(Opcodes.IFEQ,originalStart);
                            super.visitVarInsn(Opcodes.ALOAD,0);
                            super.visitFieldInsn(Opcodes.GETFIELD,LEVEL,INITIALIZED,"Z");
                            super.visitJumpInsn(Opcodes.IFEQ,originalStart);
                            super.visitVarInsn(Opcodes.ALOAD,0);
                            super.visitFieldInsn(Opcodes.GETFIELD,LEVEL,MARK,"Z");
                            super.visitJumpInsn(Opcodes.IFNE,originalStart);
                            Label fastReturn=new Label();
                            super.visitFieldInsn(Opcodes.GETSTATIC,HELPER,"TRACE","Z");
                            super.visitJumpInsn(Opcodes.IFEQ,fastReturn);
                            super.visitVarInsn(Opcodes.ALOAD,0);
                            super.visitFieldInsn(Opcodes.GETFIELD,LEVEL,BYPASS,"Z");
                            super.visitJumpInsn(Opcodes.IFNE,fastReturn);
                            super.visitVarInsn(Opcodes.ALOAD,0);
                            super.visitInsn(Opcodes.ICONST_0);
                            super.visitMethodInsn(Opcodes.INVOKESPECIAL,LEVEL,"stage740TraceOnce","(Z)V",false);
                            super.visitLabel(fastReturn);
                            super.visitFrame(Opcodes.F_SAME,0,null,0,null);
                            super.visitInsn(Opcodes.ICONST_0);
                            super.visitInsn(Opcodes.IRETURN);
                            super.visitLabel(originalStart);
                            // The original method's initial frame is [this], empty operand stack.
                            super.visitFrame(Opcodes.F_SAME,0,null,0,null);
                        }
                    };
                }
                if(owner.equals(LEVEL)&&key.equals("<init>(Lorg/powernukkitx/Server;Ljava/lang/String;Ljava/lang/String;ILorg/powernukkitx/level/format/LevelProviderFactory;Lorg/powernukkitx/level/format/LevelConfig$GeneratorConfig;)V")){
                    need(changed.add(key),"duplicate constructor");
                    return new MethodVisitor(Opcodes.ASM9,mv){
                        int cold=0, envelope=0;
                        @Override public void visitFieldInsn(int op,String actualOwner,String field,String fdesc){
                            super.visitFieldInsn(op,actualOwner,field,fdesc);
                            if(op==Opcodes.PUTFIELD&&actualOwner.equals(LEVEL)&&fdesc.equals(TL)){
                                if(field.equals("coldGenerationAccess"))cold++;
                                if(field.equals("nativeEnvelopeAccess")){
                                    need(cold==1&&envelope==0,"unexpected initialization order");
                                    envelope++;
                                    // Publish initialized ONLY after both ordinary final ThreadLocals.
                                    // A partially constructed or Unsafe-allocated Level falls back.
                                    super.visitVarInsn(Opcodes.ALOAD,0);
                                    super.visitInsn(Opcodes.ICONST_1);
                                    super.visitFieldInsn(Opcodes.PUTFIELD,LEVEL,INITIALIZED,"Z");
                                }
                            }
                        }
                        @Override public void visitEnd(){need(cold==1&&envelope==1,"constructor fields");super.visitEnd();}
                    };
                }
                Site site=SITES.getOrDefault(owner,Map.of()).get(key);
                if(site==null)return mv;
                need(changed.add(key),"duplicate setter site "+key);
                return new MethodVisitor(Opcodes.ASM9,mv){
                    int occurrences=0, state=0, marks=0;
                    @Override public void visitFieldInsn(int op,String actualOwner,String field,String fdesc){
                        if(op==Opcodes.GETFIELD&&LEVEL.equals(actualOwner)&&site.field().equals(field)&&TL.equals(fdesc)){
                            occurrences++;
                            if(occurrences==site.ordinal()){
                                need(state==0,"nested marker state");
                                // The original top stack word is the exact Level receiver.
                                // Preserve it, mark this Level monotonically BEFORE loading the
                                // ThreadLocal and BEFORE original ALOAD_0 / ThreadLocal.set.
                                super.visitInsn(Opcodes.DUP);
                                super.visitInsn(Opcodes.ICONST_1);
                                super.visitFieldInsn(Opcodes.PUTFIELD,LEVEL,MARK,"Z");
                                super.visitInsn(Opcodes.DUP);
                                super.visitMethodInsn(Opcodes.INVOKESTATIC,LEVEL,"stage740TraceEntry","("+LEVEL_DESC+")V",false);
                                marks++;state=1;
                            }
                        }
                        super.visitFieldInsn(op,actualOwner,field,fdesc);
                    }
                    @Override public void visitVarInsn(int op,int v){
                        if(state==1){need(op==Opcodes.ALOAD&&v==0,"unexpected setter argument");state=2;}
                        super.visitVarInsn(op,v);
                    }
                    @Override public void visitMethodInsn(int op,String o,String n,String d,boolean itf){
                        if(state==2){
                            need(op==Opcodes.INVOKEVIRTUAL&&o.equals("java/lang/ThreadLocal")&&n.equals("set")
                                 &&d.equals("(Ljava/lang/Object;)V")&&!itf,"not exact ThreadLocal setter");
                            state=0;
                        } else need(state==0,"missing setter argument");
                        super.visitMethodInsn(op,o,n,d,itf);
                    }
                    @Override public void visitEnd(){
                        need(occurrences==site.expectedOccurrences()&&marks==1&&state==0,"site counts "+owner+" "+key);
                        super.visitEnd();
                    }
                };
            }
            @Override public void visitEnd(){
                if(owner.equals(LEVEL)){
                    need(changed.equals(Set.of("hasPrivateColdAccess()Z","<init>(Lorg/powernukkitx/Server;Ljava/lang/String;Ljava/lang/String;ILorg/powernukkitx/level/format/LevelProviderFactory;Lorg/powernukkitx/level/format/LevelConfig$GeneratorConfig;)V")),"guard/constructor not modified exactly once");
                    // Volatile, instance-local, default JVM false; initialized only after both native fields; no reset.
                    for(String field:List.of(MARK,ENTRY,BYPASS,INITIALIZED))
                        super.visitField(Opcodes.ACC_PRIVATE|Opcodes.ACC_VOLATILE,field,"Z",null,null).visitEnd();
                    MethodVisitor entry=super.visitMethod(Opcodes.ACC_PRIVATE|Opcodes.ACC_STATIC,"stage740TraceEntry","("+LEVEL_DESC+")V",null,null);
                    entry.visitCode();Label done=new Label();
                    entry.visitFieldInsn(Opcodes.GETSTATIC,HELPER,"TRACE","Z");
                    entry.visitJumpInsn(Opcodes.IFEQ,done);
                    entry.visitVarInsn(Opcodes.ALOAD,0);
                    entry.visitFieldInsn(Opcodes.GETFIELD,LEVEL,ENTRY,"Z");
                    entry.visitJumpInsn(Opcodes.IFNE,done);
                    entry.visitVarInsn(Opcodes.ALOAD,0);entry.visitInsn(Opcodes.ICONST_1);
                    entry.visitMethodInsn(Opcodes.INVOKESPECIAL,LEVEL,"stage740TraceOnce","(Z)V",false);
                    entry.visitLabel(done);entry.visitFrame(Opcodes.F_SAME,0,null,0,null);
                    entry.visitInsn(Opcodes.RETURN);entry.visitMaxs(2,1);entry.visitEnd();
                    // Called ONLY in diagnostic mode, once per level per event kind.
                    // Initial volatile check avoids even the monitor after the event.
                    MethodVisitor once=super.visitMethod(Opcodes.ACC_PRIVATE|Opcodes.ACC_SYNCHRONIZED,"stage740TraceOnce","(Z)V",null,null);
                    once.visitCode();Label bypass=new Label(), report=new Label(), ret=new Label();
                    once.visitVarInsn(Opcodes.ILOAD,1);once.visitJumpInsn(Opcodes.IFEQ,bypass);
                    once.visitVarInsn(Opcodes.ALOAD,0);once.visitFieldInsn(Opcodes.GETFIELD,LEVEL,ENTRY,"Z");once.visitJumpInsn(Opcodes.IFNE,ret);
                    once.visitVarInsn(Opcodes.ALOAD,0);once.visitInsn(Opcodes.ICONST_1);once.visitFieldInsn(Opcodes.PUTFIELD,LEVEL,ENTRY,"Z");
                    once.visitJumpInsn(Opcodes.GOTO,report);
                    once.visitLabel(bypass);once.visitFrame(Opcodes.F_SAME,0,null,0,null);
                    once.visitVarInsn(Opcodes.ALOAD,0);once.visitFieldInsn(Opcodes.GETFIELD,LEVEL,BYPASS,"Z");once.visitJumpInsn(Opcodes.IFNE,ret);
                    once.visitVarInsn(Opcodes.ALOAD,0);once.visitInsn(Opcodes.ICONST_1);once.visitFieldInsn(Opcodes.PUTFIELD,LEVEL,BYPASS,"Z");
                    once.visitLabel(report);once.visitFrame(Opcodes.F_SAME,0,null,0,null);
                    once.visitVarInsn(Opcodes.ALOAD,0);once.visitVarInsn(Opcodes.ILOAD,1);
                    once.visitMethodInsn(Opcodes.INVOKESTATIC,HELPER,"report","(Ljava/lang/Object;Z)V",false);
                    once.visitLabel(ret);once.visitFrame(Opcodes.F_SAME,0,null,0,null);
                    once.visitInsn(Opcodes.RETURN);once.visitMaxs(2,2);once.visitEnd();
                } else need(changed.equals(SITES.get(owner).keySet()),"incomplete setter inventory "+owner);
                super.visitEnd();
            }
        };
        cr.accept(cv,0);
        return cw.toByteArray();
    }
    static byte[] helper(){
        ClassWriter cw=new ClassWriter(0);
        cw.visit(Opcodes.V21,Opcodes.ACC_FINAL|Opcodes.ACC_SUPER,HELPER,null,"java/lang/Object",null);
        cw.visitField(Opcodes.ACC_STATIC|Opcodes.ACC_FINAL,"ENABLED","Z",null,null).visitEnd();
        cw.visitField(Opcodes.ACC_STATIC|Opcodes.ACC_FINAL,"TRACE","Z",null,null).visitEnd();
        MethodVisitor mv=cw.visitMethod(Opcodes.ACC_STATIC,"<clinit>","()V",null,null);
        mv.visitCode();
        mv.visitLdcInsn(PROPERTY);
        mv.visitMethodInsn(Opcodes.INVOKESTATIC,"java/lang/Boolean","getBoolean","(Ljava/lang/String;)Z",false);
        mv.visitFieldInsn(Opcodes.PUTSTATIC,HELPER,"ENABLED","Z");
        mv.visitLdcInsn(TRACE);
        mv.visitMethodInsn(Opcodes.INVOKESTATIC,"java/lang/Boolean","getBoolean","(Ljava/lang/String;)Z",false);
        mv.visitFieldInsn(Opcodes.PUTSTATIC,HELPER,"TRACE","Z");
        mv.visitInsn(Opcodes.RETURN);
        mv.visitMaxs(1,0);mv.visitEnd();
        MethodVisitor report=cw.visitMethod(Opcodes.ACC_STATIC,"report","(Ljava/lang/Object;Z)V",null,null);
        report.visitCode();
        report.visitFieldInsn(Opcodes.GETSTATIC,"java/lang/System","out","Ljava/io/PrintStream;");
        report.visitTypeInsn(Opcodes.NEW,"java/lang/StringBuilder");report.visitInsn(Opcodes.DUP);
        report.visitLdcInsn("P121_STAGE740_PRIVATE_ACCESS levelIdentity=");
        report.visitMethodInsn(Opcodes.INVOKESPECIAL,"java/lang/StringBuilder","<init>","(Ljava/lang/String;)V",false);
        report.visitVarInsn(Opcodes.ALOAD,0);
        report.visitMethodInsn(Opcodes.INVOKESTATIC,"java/lang/System","identityHashCode","(Ljava/lang/Object;)I",false);
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","append","(I)Ljava/lang/StringBuilder;",false);
        report.visitLdcInsn(" entry=");
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","append","(Ljava/lang/String;)Ljava/lang/StringBuilder;",false);
        report.visitVarInsn(Opcodes.ILOAD,1);
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","append","(Z)Ljava/lang/StringBuilder;",false);
        report.visitLdcInsn(" atMs=");
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","append","(Ljava/lang/String;)Ljava/lang/StringBuilder;",false);
        report.visitMethodInsn(Opcodes.INVOKESTATIC,"java/lang/System","currentTimeMillis","()J",false);
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","append","(J)Ljava/lang/StringBuilder;",false);
        report.visitLdcInsn(" tid=");
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","append","(Ljava/lang/String;)Ljava/lang/StringBuilder;",false);
        report.visitMethodInsn(Opcodes.INVOKESTATIC,"java/lang/Thread","currentThread","()Ljava/lang/Thread;",false);
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/Thread","threadId","()J",false);
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","append","(J)Ljava/lang/StringBuilder;",false);
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/lang/StringBuilder","toString","()Ljava/lang/String;",false);
        report.visitMethodInsn(Opcodes.INVOKEVIRTUAL,"java/io/PrintStream","println","(Ljava/lang/String;)V",false);
        report.visitInsn(Opcodes.RETURN);report.visitMaxs(4,2);report.visitEnd();cw.visitEnd();
        return cw.toByteArray();
    }
    public static void main(String[] args)throws Exception{
        need(args.length==2,"Usage: Transform740 frozen-core.jar new-empty-output-dir");
        Path root=Path.of(args[1]);
        need(Files.isDirectory(root),"output missing");
        try(var list=Files.list(root)){need(list.findAny().isEmpty(),"output not empty");}
        try(ZipFile jar=new ZipFile(args[0])){
            need(jar.getEntry(HELPER+".class")==null,"helper collision");
            for(String owner:List.of(LEVEL,COLD,ENVELOPE)){
                byte[] original=jar.getInputStream(jar.getEntry(owner+".class")).readAllBytes();
                need(sha(original).equals(SHA.get(owner)),"preimage SHA mismatch "+owner);
                save(root,owner,transform(owner,original));
            }
        }
        save(root,HELPER,helper());
    }
}
