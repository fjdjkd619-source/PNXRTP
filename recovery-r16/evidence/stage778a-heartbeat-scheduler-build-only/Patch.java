package stage778;
import java.nio.file.*;
import org.objectweb.asm.*;

/** Replaces exactly one original invocation in each pinned method; stack-equivalent except extra receiver identity. */
public final class Patch {
    private static final String P="org/powernukkitx/", S=P+"scheduler/ServerScheduler", H=P+"scheduler/TaskHandler", A=P+"scheduler/AsyncTask", L=P+"level/Level";
    private static final String HELPER="stage778/HeartbeatProbe";
    public static void main(String[] args)throws Exception {
        if(args.length!=3)throw new IllegalArgumentException("expected original class, output class, pinned frozen core path");
        Path pinnedCore=Path.of(args[2]).toRealPath();
        for(Class<?> c:new Class<?>[]{ClassReader.class,ClassWriter.class,Opcodes.class,ClassVisitor.class,MethodVisitor.class}) {
            var codeSource=c.getProtectionDomain().getCodeSource();
            if(codeSource==null || !Path.of(codeSource.getLocation().toURI()).toRealPath().equals(pinnedCore))
                throw new IllegalStateException("ASM origin mismatch: "+c.getName());
        }
        if(Opcodes.V25!=69 || Opcodes.ASM8!=(8<<16))throw new IllegalStateException("unexpected ASM API constants");
        System.out.println("PASS: frozen core ASM code-source, ASM8 visitor and V25 class-file constants");
        byte[] raw=Files.readAllBytes(Path.of(args[0]));
        ClassReader cr=new ClassReader(raw); String type=cr.getClassName();
        if(!type.equals(L)&&!type.equals(S))throw new IllegalArgumentException(type);
        ClassWriter cw=new ClassWriter(cr,0);
        int[] counts=new int[3];
        cr.accept(new ClassVisitor(Opcodes.ASM8,cw){
            @Override public MethodVisitor visitMethod(int access,String name,String desc,String sig,String[] ex) {
                MethodVisitor mv=super.visitMethod(access,name,desc,sig,ex);
                int target=type.equals(L)&&name.equals("doTick")&&desc.equals("(I)V")?0:
                  type.equals(S)&&name.equals("runTasks")&&desc.equals("(I)V")?1:
                  type.equals(S)&&name.equals("mainThreadHeartbeat")&&desc.equals("(I)V")?2:-1;
                if(target<0)return mv;
                return new MethodVisitor(Opcodes.ASM8,mv){
                    @Override public void visitMethodInsn(int op,String owner,String n,String d,boolean itf) {
                        String helperName=null, helperDesc=null;
                        if(target==0&&op==Opcodes.INVOKEVIRTUAL&&owner.equals(S)&&n.equals("mainThreadHeartbeat")&&d.equals("(I)V")) {
                            helperName="ownerHeartbeat";helperDesc="(L"+S+";IL"+L+";)V";
                        } else if(target==1&&op==Opcodes.INVOKEVIRTUAL&&owner.equals(H)&&n.equals("run")&&d.equals("(I)V")){
                            helperName="sync";helperDesc="(L"+H+";IL"+S+";)V";
                        } else if(target==2&&op==Opcodes.INVOKESTATIC&&owner.equals(A)&&n.equals("collectTask")&&d.equals("()V")){
                            helperName="collect";helperDesc="(L"+S+";)V";
                        }
                        if(helperName==null){super.visitMethodInsn(op,owner,n,d,itf);return;}
                        if(itf)throw new IllegalStateException("unexpected interface");
                        counts[target]++;
                        super.visitVarInsn(Opcodes.ALOAD,0);
                        super.visitMethodInsn(Opcodes.INVOKESTATIC,HELPER,helperName,helperDesc,false);
                    }
                    @Override public void visitMaxs(int stack,int locals){super.visitMaxs(stack+1,locals);}
                };
            }
        },0);
        if(type.equals(L)?counts[0]!=1||counts[1]!=0||counts[2]!=0:counts[0]!=0||counts[1]!=1||counts[2]!=1)
            throw new IllegalStateException(java.util.Arrays.toString(counts));
        Files.write(Path.of(args[1]),cw.toByteArray());
    }
}
