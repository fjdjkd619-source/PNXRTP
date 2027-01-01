import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Exact method-only overlay: reorder first acquisition iterator;
 * enqueue hook is diagnostic and leaves native boolean/queue unchanged. */
public final class InjectStage707 implements Opcodes {
    static final String P="org/powernukkitx/level/PlayerChunkManager";
    static final String M="org/powernukkitx/level/generator/ChunkGenerationManager";
    static final String H="org/powernukkitx/level/ViewAcquisitionOrder707";
    static final String SET="it/unimi/dsi/fastutil/longs/LongOpenHashSet";
    static final String ITER="()Lit/unimi/dsi/fastutil/longs/LongIterator;";
    static final String UPDATE="updateServerViewChunks(IIZ)V";
    static final String ENQUEUE="enqueueLocked(L"+M+"$GenerationRequest;)V";
    static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
    static void eq(byte[] a,byte[] b,String m){need(Arrays.equals(a,b),m);}
    static byte[] reorder(byte[] body){
        ClassReader r=new ClassReader(body);ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
        int[] hits={0},methods={0};
        r.accept(new ClassVisitor(ASM9,w){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                MethodVisitor out=super.visitMethod(a,n,d,s,e);
                if(!(n+d).equals(UPDATE))return out;
                methods[0]++;
                return new MethodVisitor(ASM9,out){
                    String lastField="";
                    @Override public void visitFieldInsn(int op,String owner,String name,String desc){
                        lastField=op==GETFIELD&&owner.equals(P)&&desc.equals("L"+SET+";")?name:"";
                        super.visitFieldInsn(op,owner,name,desc);
                    }
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        if(owner.equals(SET)&&name.equals("longIterator")&&desc.equals(ITER)){
                            need(op==INVOKEVIRTUAL&&!itf,"native iterator opcode");
                            int i=++hits[0];
                            if(i==1){
                                need(lastField.equals("serverViewScratch"),"first iterator exact acquisition set");
                                super.visitVarInsn(ILOAD,1);super.visitVarInsn(ILOAD,2);
                                super.visitVarInsn(ALOAD,0);
                                super.visitFieldInsn(GETFIELD,P,"lastServerViewChunkX","I");
                                super.visitVarInsn(ALOAD,0);
                                super.visitFieldInsn(GETFIELD,P,"lastServerViewChunkZ","I");
                                super.visitVarInsn(ILOAD,3);
                                super.visitMethodInsn(INVOKESTATIC,H,"ordered","(L"+SET+";IIIIZ)Lit/unimi/dsi/fastutil/longs/LongIterator;",false);
                                lastField="";return;
                            }
                            need(i==2&&lastField.equals("serverViewChunks"),"second release iterator remains native");
                        }
                        super.visitMethodInsn(op,owner,name,desc,itf);
                        lastField="";
                    }
                };
            }
        },0);
        need(methods[0]==1&&hits[0]==2,"exact one acquisition and unchanged release iterator");
        return w.toByteArray();
    }
    static byte[] witness(byte[] body){
        ClassReader r=new ClassReader(body);ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
        int[] hits={0},methods={0};
        r.accept(new ClassVisitor(ASM9,w){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                MethodVisitor out=super.visitMethod(a,n,d,s,e);
                if(!(n+d).equals(ENQUEUE))return out;
                methods[0]++;
                return new MethodVisitor(ASM9,out){
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        super.visitMethodInsn(op,owner,name,desc,itf);
                        if(owner.equals("java/util/ArrayDeque")&&name.equals("offerLast")&&desc.equals("(Ljava/lang/Object;)Z")){
                            need(op==INVOKEVIRTUAL&&!itf,"exact native queue append");
                            hits[0]++;
                            // Preserve original returned boolean (the following POP stays).
                            super.visitInsn(DUP);
                            super.visitVarInsn(ALOAD,1);
                            super.visitFieldInsn(GETFIELD,M+"$GenerationRequest","chunkHash","J");
                            super.visitMethodInsn(INVOKESTATIC,H,"noteEnqueue","(ZJ)V",false);
                        }
                    }
                };
            }
        },0);
        need(methods[0]==1&&hits[0]==1,"exact native queue witness callsite");
        return w.toByteArray();
    }
    static List<String> nativeAcquisitionCalls(byte[] b){
        List<String> calls=new ArrayList<>();
        new ClassReader(b).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                if(!(n+d).equals(UPDATE))return null;
                return new MethodVisitor(ASM9){
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        if(owner.equals("org/powernukkitx/level/Level")&&(name.contains("ChunkView")||name.equals("completeChunkViewAcquisition")))
                            calls.add(op+" "+owner+" "+name+desc);
                    }
                };
            }
        },0);
        return calls;
    }
    static void only(byte[] before,byte[] after,String method,String label){
        need(ExactClassComposition.changed(before,after).equals(Set.of(method)),label+" exact changed method set");
        eq(ExactClassComposition.canonical(before,Set.of(method),0),ExactClassComposition.canonical(after,Set.of(method),0),
            label+" unchanged non-target class image");
        need(ExactClassComposition.methodParameters(before).equals(ExactClassComposition.methodParameters(after)),label+" method parameters");
    }
    public static void main(String[] args)throws Exception{
        need(args.length==3,"Stage680 core, Stage703b core, output classes");
        need(ExactClassComposition.sha(Files.readAllBytes(Path.of(args[0]))).equals("4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569"),"Stage680 core pin");
        need(ExactClassComposition.sha(Files.readAllBytes(Path.of(args[1]))).equals("89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"),"Stage703b core pin");
        try(ZipFile a=new ZipFile(args[0]);ZipFile b=new ZipFile(args[1])){
            byte[] oldP=ExactClassComposition.read(a,P+".class"),oldM=ExactClassComposition.read(a,M+".class");
            byte[] p=ExactClassComposition.read(b,P+".class"),m=ExactClassComposition.read(b,M+".class");
            need(ExactClassComposition.sha(oldP).equals("d89d44a5ad01eb88cc119e3a091350bb34193d440f83c3980d03a02ff535b626"),"Stage680 PCM pin");
            need(ExactClassComposition.sha(p).equals("3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c"),"Stage703b PCM pin");
            eq(ExactClassComposition.images(oldP).get(UPDATE),ExactClassComposition.images(p).get(UPDATE),"exact audited Stage680 acquisition method");
            eq(ExactClassComposition.images(oldM).get(ENQUEUE),ExactClassComposition.images(m).get(ENQUEUE),"exact audited Stage680 append method");
            byte[] newP=reorder(p),newM=witness(m);
            only(p,newP,UPDATE,"PCM");
            only(m,newM,ENQUEUE,"manager witness");
            need(nativeAcquisitionCalls(p).equals(nativeAcquisitionCalls(newP)),"identical native retain/reacquire/release/batch callsites");
            need(nativeAcquisitionCalls(p).size()==6,"expected role-aware acquisition and release sequence");
            for(var e:Map.of(P+".class",newP,M+".class",newM).entrySet()){
                Path out=Path.of(args[2],e.getKey());Files.createDirectories(out.getParent());Files.write(out,e.getValue());
            }
            System.out.println("P121_STAGE707_EXACT_OVERLAY PCM old="+ExactClassComposition.sha(p)+" new="+ExactClassComposition.sha(newP)
                +" manager old="+ExactClassComposition.sha(m)+" new="+ExactClassComposition.sha(newM)+" only two methods; callbacks="+nativeAcquisitionCalls(p));
        }
    }
}
