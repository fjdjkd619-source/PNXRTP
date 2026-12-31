import java.nio.file.*;
import java.security.*;
import java.util.HexFormat;
import org.objectweb.asm.*;

/** Exactly one native submit and one worker-entry site; preserves original executor call and body. */
public final class InjectTaskSubmitLatency {
    static final String M="org/powernukkitx/level/generator/ChunkGenerationManager";
    static final String H="org/powernukkitx/level/generator/TaskSubmitLatency";
    static final String CH="Lorg/powernukkitx/level/format/Chunk;";
    static final String TASK="Lorg/powernukkitx/level/generator/ChunkGenerationTask;";
    static final String REQUEST="L"+M+"$GenerationRequest;";
    static final String C=M+"$Candidate";
    static final String DESCRIPTOR="(Ljava/lang/Object;"+CH+TASK+")V";
    public static void main(String[] args)throws Exception{
        Path file=Path.of(args[0]).resolve(M+".class");byte[] old=Files.readAllBytes(file);
        String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
        if(!sha.equals(args[1]))throw new IllegalStateException("Stage599 preimage changed "+sha);
        var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
        int[] counts=new int[2];
        reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
            @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] exceptions){
                var mv=super.visitMethod(access,name,desc,signature,exceptions);
                if(name.equals("launch")&&desc.equals("(L"+C+";)Z"))
                    return new MethodVisitor(Opcodes.ASM9,mv){
                        @Override public void visitMethodInsn(int opcode,String owner,String n,String d,boolean itf){
                            if(opcode==Opcodes.INVOKEVIRTUAL&&owner.equals("java/util/concurrent/ForkJoinPool")&&n.equals("execute")&&d.equals("(Ljava/lang/Runnable;)V")){
                                super.visitVarInsn(Opcodes.ALOAD,1);
                                super.visitMethodInsn(Opcodes.INVOKEVIRTUAL,C,"request","()"+REQUEST,false);
                                super.visitVarInsn(Opcodes.ALOAD,1);
                                super.visitMethodInsn(Opcodes.INVOKEVIRTUAL,C,"chunk","()"+CH,false);
                                super.visitVarInsn(Opcodes.ALOAD,1);
                                super.visitMethodInsn(Opcodes.INVOKEVIRTUAL,C,"task","()"+TASK,false);
                                super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"submit",DESCRIPTOR,false);counts[0]++;
                            }
                            super.visitMethodInsn(opcode,owner,n,d,itf);
                        }
                    };
                if(name.equals("runTask")&&desc.equals("("+REQUEST+CH+TASK+")V"))
                    return new MethodVisitor(Opcodes.ASM9,mv){
                        @Override public void visitCode(){
                            super.visitCode();
                            super.visitVarInsn(Opcodes.ALOAD,1);super.visitVarInsn(Opcodes.ALOAD,2);super.visitVarInsn(Opcodes.ALOAD,3);
                            super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"run",DESCRIPTOR,false);counts[1]++;
                        }
                    };
                return mv;
            }
        },0);
        if(counts[0]!=1||counts[1]!=1)throw new IllegalStateException("Stage599 exact callsites absent ["+counts[0]+","+counts[1]+"]");
        Files.write(file,writer.toByteArray());
        System.out.println("P121_TASK_SUBMIT_TRACE_EXACT_INJECTION preimage="+sha);
    }
}
