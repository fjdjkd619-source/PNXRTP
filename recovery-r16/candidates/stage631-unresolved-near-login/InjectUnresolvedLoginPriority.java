import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;

/** Native fixture-only observational instrumentation. Prior exact overlay and
 * class-byte witness retained. No replacement branch, stage or future logic. */
public final class InjectUnresolvedLoginPriority implements Opcodes {
    static final String P="org/powernukkitx/level/generator/";
    static final String M=P+"ChunkGenerationManager", R=M+"$GenerationRequest";
    static final String T="L"+P+"ChunkGenerationTask;", S="L"+P+"ChunkGenerationState;";
    static final String C="Lorg/powernukkitx/level/format/Chunk;", I="Lorg/powernukkitx/level/format/IChunk;";
    static final String LP="org/powernukkitx/level/format/LevelProvider", LM="org/powernukkitx/level/lighting/InitialLightingManager";
    static final String H=P+"SavedRegionNativeTrace", PH=P+"UnresolvedLoginPriority", REQ="L"+R+";";
    static void auditVersionRead(String jar)throws Exception{
        byte[] code;
        try(var z=new ZipFile(jar)){code=z.getInputStream(z.getEntry("org/powernukkitx/level/format/leveldb/LevelDBChunkSerializer.class")).readAllBytes();}
        int[] found={0,0,0};String util="org/powernukkitx/level/util/LevelDBKeyUtil";
        new ClassReader(code).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
                if(!n.equals("deserialize")||!d.equals("(Lorg/iq80/leveldb/DB;Lorg/powernukkitx/level/format/IChunkBuilder;)Z"))return null;
                found[0]++;
                return new MethodVisitor(ASM9){
                    boolean version=false,key=false,first=false;
                    @Override public void visitFieldInsn(int op,String owner,String name,String desc){
                        if(!first&&op==GETSTATIC&&owner.equals(util)&&name.equals("VERSION")&&desc.equals("L"+util+";"))version=true;
                    }
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        if(!first&&op==INVOKEVIRTUAL&&owner.equals(util)&&name.equals("getKey")&&desc.equals("(IILorg/powernukkitx/level/DimensionData;)[B"))key=version;
                        if(!first&&op==INVOKEINTERFACE&&owner.equals("org/iq80/leveldb/DB")&&name.equals("get")&&desc.equals("([B)[B")){
                            first=true;if(version&&key)found[1]++;
                        }
                    }
                    @Override public void visitJumpInsn(int op,Label label){
                        if(first&&found[2]==0&&(op==IFNULL||op==IFNONNULL))found[2]++;
                    }
                };
            }
        },ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
        if(!Arrays.equals(found,new int[]{1,1,1}))throw new IllegalStateException("native serializer VERSION first-read pin refused "+Arrays.toString(found));
        System.out.println("P121_SAVED_STORAGE_VERSION_NATIVE_FIRST_READ sha="+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(code)));
    }
    public static void main(String[] args)throws Exception{
        auditVersionRead(args[0]);
        byte[] old; try(var z=new ZipFile(args[0])){old=z.getInputStream(z.getEntry(M+".class")).readAllBytes();}
        String hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old));
        if(!hash.equals(args[2])||!hash.equals("dc959812b4fa0354ca1a03172094042ca6a35e15456975fbb481aa4850c5b52d"))throw new IllegalStateException("wrong exact fixture manager preimage "+hash);
        int[] counts=new int[9];
        var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
        reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] e){
                var mv=super.visitMethod(a,n,d,sig,e);
    if(n.equals("refill")&&d.equals("()V")){
     return new MethodVisitor(ASM9,mv){
      @Override public void visitCode(){super.visitCode();super.visitMethodInsn(INVOKESTATIC,PH,"reset","()V",false);counts[5]++;}
      @Override public void visitInsn(int op){if(op==RETURN)super.visitMethodInsn(INVOKESTATIC,PH,"reset","()V",false);super.visitInsn(op);}
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       String p="org/powernukkitx/level/generator/ScopedViewReadinessPriority";
       if(op==INVOKEVIRTUAL&&owner.equals(p+"$Snapshot")&&name.equals("score")&&desc.equals("(IIII)I")){
        super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,M,"level","Lorg/powernukkitx/level/Level;");
        super.visitMethodInsn(INVOKESTATIC,PH,"score","(L"+p+"$Snapshot;IIIILorg/powernukkitx/level/Level;)I",false);counts[6]++;return;
       }
       if(op==INVOKESTATIC&&owner.equals(p)&&name.equals("interleave")&&desc.equals("(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;")){
        super.visitMethodInsn(INVOKESTATIC,PH,"interleave",desc,false);counts[7]++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }
    if(n.equals("launch")&&d.equals("(L"+M+"$Candidate;)Z")){
     return new MethodVisitor(ASM9,mv){
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(op==INVOKEVIRTUAL&&owner.equals("java/util/concurrent/ForkJoinPool")&&name.equals("execute")&&desc.equals("(Ljava/lang/Runnable;)V")){
        super.visitVarInsn(ALOAD,1);
        super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKEVIRTUAL,M+"$Candidate","chunk","()"+C,false);
        super.visitVarInsn(ALOAD,1);super.visitMethodInsn(INVOKEVIRTUAL,M+"$Candidate","task","()"+T,false);
        super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,M,"level","Lorg/powernukkitx/level/Level;");
        super.visitMethodInsn(INVOKESTATIC,PH,"submit","(Ljava/lang/Object;"+C+T+"Lorg/powernukkitx/level/Level;)V",false);counts[8]++;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
     };
    }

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
        if(!Arrays.equals(counts,new int[]{1,1,1,1,1,1,1,1,1}))throw new IllegalStateException("wrong exact native trace method/call count "+Arrays.toString(counts));
        Path out=Path.of(args[1],M+".class");Files.createDirectories(out.getParent());Files.write(out,writer.toByteArray());
        System.out.println("P121_UNRESOLVED_LOGIN_TRACE_INJECT exact="+hash+" calls="+Arrays.toString(counts));
    }
}