import org.objectweb.asm.*;
import java.util.*;
import java.nio.file.*;
import java.util.zip.ZipFile;

/** Transplant two reviewed donor methods only, and insert exact calls at native active-load/worker entry.
 * Reverse-instruction proof restores the complete original class image (except debug metadata). */
public final class InjectStage691 implements Opcodes {
    static final String P="org/powernukkitx/level/generator/";
    static final String C=P+"ChunkGenerationManager",R=C+"$GenerationRequest",D=C+"$Candidate";
    static final String H=P+"ReadyNearLightingReserve",CH="org/powernukkitx/level/format/Chunk";
    static final String RUN="(L"+R+";L"+CH+";L"+P+"ChunkGenerationTask;)V";
    static final String POLL="pollReservedLighting(J)L"+R+";";
    static final String RESERVE="tryReserveReadyNearLighting(I)V";
    static final Set<String> ADDED=Set.of(POLL,RESERVE);
    static final Set<String> CHANGED=Set.of("refill()V","runTask"+RUN);
    static final Map<String,String> PINS=Map.of(
            C,"af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35",
            R,"1c56869c06f29b94a9fa633c52e75741868f9eb8e570698c2e18b1583e95d5a2",
            D,"4758de66f03a5c4165520e9553ca6cdcadec2dd07bbee01cf700d9f571d719cf",
            P+"ScopedViewReadinessPriority","63c8123e2ef91dd38e9901045924ced2e34b188caf6ab0bbb17b5d09b05c4f4d",
            P+"ScopedViewReadinessPriority$Snapshot","c64a81fe235ece0ec74b3da8f360c6b1ed92697a32341539702c175e7919222c",
            P+"ChunkGenerationState","4011fa46661dfe979092f6974169a12c6824505a3cbd72d2d4dae1f4e755451a",
            P+"ChunkGenerationTask","8b5ea21cceff8cdd159b89f6c71630fd90b5dbf240c60d730661bce259ecd0fe");
    static void req(boolean b,String m){if(!b)throw new IllegalStateException(m);}
    static String entryDesc(){return "(Ljava/lang/Object;L"+CH+";)V";}
    static byte[] reverse(byte[] candidate){
        var cw=new ClassWriter(0);int[] counts={0,0};
        new ClassReader(candidate).accept(new ClassVisitor(ASM9,cw){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                String k=n+d;if(ADDED.contains(k))return null;
                MethodVisitor mv=super.visitMethod(a,n,d,s,e);
                if(k.equals("refill()V")){
                    return new MethodVisitor(ASM9,mv){
                        int skip;
                        @Override public void visitVarInsn(int op,int v){
                            if(skip==1){req(op==ALOAD&&v==0,"reverse reserve aload0");skip=2;return;}
                            if(skip==2){req(op==ILOAD&&v==1,"reverse reserve iload1");skip=3;return;}
                            req(skip==0,"unexpected variable in reserve insertion");
                            super.visitVarInsn(op,v);
                            if(op==ISTORE&&v==1){counts[0]++;skip=1;}
                        }
                        @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                            if(skip==3){req(op==INVOKEVIRTUAL&&owner.equals(C)&&name.equals("tryReserveReadyNearLighting")&&desc.equals("(I)V")&&!itf,"reverse exact reserve call");skip=0;return;}
                            req(skip==0,"unexpected invoke in reserve insertion");
                            super.visitMethodInsn(op,owner,name,desc,itf);
                        }
                        @Override public void visitEnd(){req(skip==0,"incomplete reserve reverse");super.visitEnd();}
                    };
                }
                if(k.equals("runTask"+RUN)){
                    return new MethodVisitor(ASM9,mv){
                        int skip=1;
                        @Override public void visitVarInsn(int op,int v){
                            if(skip==1){req(op==ALOAD&&v==1,"reverse entry aload1");skip=2;return;}
                            if(skip==2){req(op==ALOAD&&v==2,"reverse entry aload2");skip=3;return;}
                            req(skip==0,"unexpected variable in entry insertion");
                            super.visitVarInsn(op,v);
                        }
                        @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                            if(skip==3){req(op==INVOKESTATIC&&owner.equals(H)&&name.equals("entry")&&desc.equals(entryDesc())&&!itf,"reverse exact entry call");skip=0;counts[1]++;return;}
                            req(skip==0,"unexpected invoke in entry insertion");
                            super.visitMethodInsn(op,owner,name,desc,itf);
                        }
                        @Override public void visitEnd(){req(skip==0,"incomplete entry reverse");super.visitEnd();}
                    };
                }
                return mv;
            }
            @Override public void visitAttribute(Attribute a){throw new IllegalStateException("unknown class attribute "+a.type);}
        },ClassReader.SKIP_DEBUG);
        req(Arrays.equals(counts,new int[]{1,1}),"reverse anchors "+Arrays.toString(counts));
        return cw.toByteArray();
    }
    public static void main(String[] args)throws Exception{
        req(args.length==3,"frozen core compiled donor manager class output-dir");
        byte[] old;
        try(var jar=new ZipFile(args[0])){
            for(var p:PINS.entrySet())req(ExactClassComposition.sha(ExactClassComposition.read(jar,p.getKey()+".class")).equals(p.getValue()),"native preimage "+p.getKey());
            old=ExactClassComposition.read(jar,C+".class");
        }
        byte[] donor=Files.readAllBytes(Path.of(args[1]));
        req(new ClassReader(donor).getClassName().equals(C),"donor identity");
        var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);
        int[] anchors=new int[7];var copied=new TreeSet<String>();
        cr.accept(new ClassVisitor(ASM9,cw){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                String k=n+d;req(!ADDED.contains(k),"native unexpected method "+k);
                MethodVisitor mv=super.visitMethod(a,n,d,s,e);
                if(k.equals("refill()V")){
                    anchors[0]++;
                    return new MethodVisitor(ASM9,mv){
                        @Override public void visitVarInsn(int op,int v){
                            super.visitVarInsn(op,v);
                            if(op==ISTORE&&v==1){
                                anchors[1]++;
                                super.visitVarInsn(ALOAD,0);super.visitVarInsn(ILOAD,1);
                                super.visitMethodInsn(INVOKEVIRTUAL,C,"tryReserveReadyNearLighting","(I)V",false);
                            }
                        }
                        @Override public void visitFieldInsn(int op,String owner,String name,String desc){
                            if(op==GETFIELD&&owner.equals(C)&&name.equals("refillLowWater")&&desc.equals("I"))anchors[2]++;
                            super.visitFieldInsn(op,owner,name,desc);
                        }
                        @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                            if(owner.equals(C)&&name.equals("launch")&&desc.equals("(L"+D+";)Z"))anchors[3]++;
                            if(owner.equals(P+"ScopedViewReadinessPriority")&&name.equals("interleave")&&desc.equals("(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;"))anchors[4]++;
                            if(owner.equals(C)&&name.equals("processReevaluations")&&desc.equals("()V"))anchors[5]++;
                            super.visitMethodInsn(op,owner,name,desc,itf);
                        }
                    };
                }
                if(k.equals("runTask"+RUN)){
                    anchors[6]++;
                    return new MethodVisitor(ASM9,mv){@Override public void visitCode(){
                        super.visitCode();
                        super.visitVarInsn(ALOAD,1);super.visitVarInsn(ALOAD,2);
                        super.visitMethodInsn(INVOKESTATIC,H,"entry",entryDesc(),false);
                    }};
                }
                return mv;
            }
            @Override public void visitEnd(){
                new ClassReader(donor).accept(new ClassVisitor(ASM9){
                    @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                        String k=n+d;
                        if(!ADDED.contains(k))return null;
                        req((a&ACC_PRIVATE)!=0&&(a&(ACC_STATIC|ACC_SYNTHETIC|ACC_NATIVE|ACC_ABSTRACT))==0,"donor private instance method "+k);
                        req(copied.add(k),"duplicate donor method");
                        return cw.visitMethod(a,n,d,s,e);
                    }
                },0);
                super.visitEnd();
            }
        },0);
        req(Arrays.equals(anchors,new int[]{1,1,1,1,1,1,1}),"native anchor mismatch "+Arrays.toString(anchors));
        req(copied.equals(ADDED),"donor method scope "+copied);
        byte[] next=cw.toByteArray();
        var before=ExactClassComposition.images(old);var after=ExactClassComposition.images(next);var di=ExactClassComposition.images(donor);
        var added=new TreeSet<>(after.keySet());added.removeAll(before.keySet());req(added.equals(ADDED),"unexpected new methods "+added);
        var changed=new TreeSet<String>();for(var e:before.entrySet()){
            req(after.containsKey(e.getKey()),"native method removed");
            if(!Arrays.equals(e.getValue(),after.get(e.getKey())))changed.add(e.getKey());
        }
        req(changed.equals(CHANGED),"unrelated native method change "+changed);
        for(String k:ADDED)req(Arrays.equals(di.get(k),after.get(k)),"donor method image mismatch "+k);
        var oldParams=ExactClassComposition.methodParameters(old);var newParams=ExactClassComposition.methodParameters(next);
        for(var e:oldParams.entrySet())req(e.getValue().equals(newParams.get(e.getKey())),"native method parameters changed "+e.getKey());
        req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),ClassReader.SKIP_DEBUG),reverse(next)),"full reconstructed native class image mismatch");
        Path out=Path.of(args[2],C+".class");Files.createDirectories(out.getParent());Files.write(out,next);
        System.out.println("P121_STAGE691_EXACT_NATIVE pre="+ExactClassComposition.sha(old)+" post="+ExactClassComposition.sha(next)
                +" changed="+changed+" added="+added+" reverseNativeExact=true anchorCounts="+Arrays.toString(anchors));
    }
}
