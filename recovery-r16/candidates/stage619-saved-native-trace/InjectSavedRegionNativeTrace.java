import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;

/** Native fixture-only observational instrumentation. Prior exact overlay and
 * class-byte witness retained. No replacement branch, stage or future logic. */
public final class InjectSavedRegionNativeTrace {
    static final String P="org/powernukkitx/level/generator/";
    static final String M=P+"ChunkGenerationManager", R=M+"$GenerationRequest";
    static final String T="L"+P+"ChunkGenerationTask;", S="L"+P+"ChunkGenerationState;";
    static final String C="Lorg/powernukkitx/level/format/Chunk;", I="Lorg/powernukkitx/level/format/IChunk;";
    static final String LP="org/powernukkitx/level/format/LevelProvider", LM="org/powernukkitx/level/lighting/InitialLightingManager";
    static final String H=P+"SavedRegionNativeTrace", REQ="L"+R+";";
    public static void main(String[] args)throws Exception{
        byte[] old; try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(M+".class")).readAllBytes();}
        String hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
        if(!hash.equals(args[2]))throw new IllegalStateException("wrong exact fixture manager preimage "+hash);
        int[] counts=new int[5];
        var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
        reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
                var mv=super.visitMethod(a,n,d,sig,e);
                boolean entry=n.equals("runTask")&&d.equals("("+REQ+C+T+")V");
                boolean finish=n.equals("finishTaskExecution")&&d.equals("("+REQ+C+T+S+"Ljava/lang/Throwable;Z)V");
                boolean execute=n.equals("executeTaskAsync")&&d.equals("("+C+T+")Ljava/util/concurrent/CompletableFuture;");
                if(!entry&&!finish&&!execute)return mv;
                if(execute)counts[4]++;
                return new MethodVisitor(Opcodes.ASM9,mv){
                    @Override public void visitCode(){
                        super.visitCode();
                        if(!entry&&!finish)return;
                        counts[entry?0:1]++;
                        super.visitVarInsn(Opcodes.ALOAD,2);
                        super.visitVarInsn(Opcodes.ALOAD,3);
                        super.visitVarInsn(Opcodes.ALOAD,1);
                        super.visitFieldInsn(Opcodes.GETFIELD,R,"createdNanos","J");
                        if(finish){
                            super.visitVarInsn(Opcodes.ALOAD,4);super.visitVarInsn(Opcodes.ALOAD,5);super.visitVarInsn(Opcodes.ILOAD,6);
                            super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"finish","("+C+T+"J"+S+"Ljava/lang/Throwable;Z)V",false);
                        }else super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"entry","("+C+T+"J)V",false);
                    }
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        if(execute&&owner.equals(LP)&&name.equals("loadPersistentChunk")&&desc.equals("("+I+")Z")){
                            if(op!=Opcodes.INVOKEINTERFACE||!itf)throw new IllegalStateException("wrong storage opcode");
                            counts[2]++;super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"storage","(L"+LP+";"+I+")Z",false);return;
                        }
                        if(execute&&owner.equals(LM)&&name.equals("process")&&desc.equals("("+C+")Z")){
                            if(op!=Opcodes.INVOKEVIRTUAL||itf)throw new IllegalStateException("wrong lighting opcode");
                            counts[3]++;super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"lighting","(L"+LM+";"+C+")Z",false);return;
                        }
                        super.visitMethodInsn(op,owner,name,desc,itf);
                    }
                };
            }
        },0);
        if(!Arrays.equals(counts,new int[]{1,1,1,1,1}))throw new IllegalStateException("wrong exact native trace method/call count "+Arrays.toString(counts));
        Path out=Path.of(args[1],M+".class");Files.createDirectories(out.getParent());Files.write(out,writer.toByteArray());
        System.out.println("P121_SAVED_NATIVE_TRACE_INJECT exact="+hash+" calls="+Arrays.toString(counts));
    }
}