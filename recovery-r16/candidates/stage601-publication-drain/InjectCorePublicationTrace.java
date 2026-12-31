import java.nio.file.*;
import java.util.HexFormat;
import java.security.*;
import org.objectweb.asm.*;

/** Exact fixture manager preimage and three native invocation sites; no task/publication reordering. */
public final class InjectCorePublicationTrace {
    static final String M="org/powernukkitx/level/generator/ChunkGenerationManager";
    static final String C="org/powernukkitx/level/format/Chunk";
    static final String T="org/powernukkitx/level/generator/CorePublicationTrace";
    static final String PIN="dc959812b4fa0354ca1a03172094042ca6a35e15456975fbb481aa4850c5b52d";
    public static void main(String[] args)throws Exception{
        Path file=Path.of(args[0]).resolve(M+".class");byte[] old=Files.readAllBytes(file);
        String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
        if(!PIN.equals(sha))throw new IllegalStateException("Stage601 manager preimage changed "+sha);
        ClassReader reader=new ClassReader(old);ClassWriter writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
        int[] counts=new int[3];
        reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
            @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] exceptions){
                MethodVisitor mv=super.visitMethod(access,name,desc,signature,exceptions);
                return new MethodVisitor(Opcodes.ASM9,mv){
                    @Override public void visitMethodInsn(int opcode,String owner,String n,String d,boolean itf){
                        if(owner.equals(C)&&opcode==Opcodes.INVOKEVIRTUAL&&!itf){
                            if(name.equals("completeChunk")&&n.equals("beginGenerationPublication")&&d.equals("()Z")){
                                super.visitMethodInsn(Opcodes.INVOKESTATIC,T,"begin","(L"+C+";)Z",false);counts[0]++;return;
                            }
                            if(name.startsWith("lambda$completeChunk$")&&n.equals("confirmGenerationPublication")&&d.equals("()Z")){
                                super.visitMethodInsn(Opcodes.INVOKESTATIC,T,"confirm","(L"+C+";)Z",false);counts[1]++;return;
                            }
                            if(name.equals("finishPublishedChunk")&&n.equals("setAvailable")&&d.equals("(Z)V")){
                                super.visitMethodInsn(Opcodes.INVOKESTATIC,T,"available","(L"+C+";Z)V",false);counts[2]++;return;
                            }
                        }
                        super.visitMethodInsn(opcode,owner,n,d,itf);
                    }
                };
            }
        },0);
        if(counts[0]!=1||counts[1]!=1||counts[2]!=1)throw new IllegalStateException("Stage601 exact native publication callsites absent "+java.util.Arrays.toString(counts));
        Files.write(file,writer.toByteArray());
        System.out.println("P121_PUBLICATION_TRACE_EXACT_CORE preimage="+sha+" calls=1,1,1");
    }
}
