import java.nio.file.*;
import java.util.HexFormat;
import java.security.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Stage622 frozen native exact call-site rewrite, no parser bytecode change. */
public final class InjectAuthorGuardChainMemo implements Opcodes {
    static final String C="com/dfsek/terra/addons/terrascript/script/AuthorGuardCompactor";
    static final String H="com/dfsek/terra/addons/terrascript/script/AuthorGuardChainMemo";
    static final String D="(Ljava/lang/String;)Ljava/util/Set;";
    static final String CD="(Ljava/lang/String;Ljava/lang/String;)L"+C+"$Result;";
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("frozen addon, output classes directory");
        Path jar=Path.of(args[0]);String expected="42db739d500a4282805300e307f70e9efd6d6efcfe34bf39b967af27dd34686e";
        if(!sha(Files.readAllBytes(jar)).equals(expected))throw new IllegalStateException("Stage622 exact frozen addon preimage mismatch");
        byte[] bytes;
        try(ZipFile zip=new ZipFile(jar.toFile())){
            bytes=zip.getInputStream(zip.getEntry(C+".class")).readAllBytes();
            if(zip.getEntry(H+".class")!=null)throw new IllegalStateException("unexpected helper");
        }
        String pre=sha(bytes);
        if(!pre.equals("16645d1add47e8f3b470b7b3a24a9aac5d0dd2fa20ea55623b275130e3aad88b"))
            throw new IllegalStateException("Stage622 exact native class preimage "+pre);
        ClassReader reader=new ClassReader(bytes);
        if(!reader.getClassName().equals(C))throw new AssertionError(reader.getClassName());
        ClassWriter writer=new ClassWriter(reader,0);
        int[] counts=new int[4];
        reader.accept(new ClassVisitor(ASM9,writer){
            @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] exceptions){
                MethodVisitor mv=super.visitMethod(access,name,desc,signature,exceptions);
                if(name.equals("pnxStage622GuardNative"))throw new IllegalStateException("unexpected existing bridge");
                if(name.equals("parseGroup")){
                    if(!desc.equals(D)||access!=(ACC_PRIVATE|ACC_STATIC))throw new IllegalStateException("wrong native parser access");
                    counts[0]++;
                    // Keep the entire private parser body, descriptor and access unchanged.
                }
                boolean compact=name.equals("compact")&&desc.equals(CD);
                if(compact)counts[1]++;else return mv;
                return new MethodVisitor(ASM9,mv){
                    @Override public void visitMethodInsn(int opcode,String owner,String method,String descriptor,boolean itf){
                        if(owner.equals(C)&&method.equals("parseGroup")){
                            if(!compact||opcode!=INVOKESTATIC||itf||!descriptor.equals(D))
                                throw new IllegalStateException("unexpected native parser reference");
                            counts[2]++;
                            super.visitMethodInsn(INVOKESTATIC,H,"parseGroup",D,false);
                        }else super.visitMethodInsn(opcode,owner,method,descriptor,itf);
                    }
                };
            }
            @Override public void visitEnd(){
                MethodVisitor mv=super.visitMethod(ACC_STATIC,"pnxStage622GuardNative",D,
                        "(Ljava/lang/String;)Ljava/util/Set<Ljava/lang/String;>;",null);
                mv.visitCode();mv.visitVarInsn(ALOAD,0);
                mv.visitMethodInsn(INVOKESTATIC,C,"parseGroup",D,false);
                mv.visitInsn(ARETURN);mv.visitMaxs(1,1);mv.visitEnd();counts[3]++;
                super.visitEnd();
            }
        },0);
        if(!java.util.Arrays.equals(counts,new int[]{1,1,1,1}))throw new IllegalStateException("exact native call anchors "+java.util.Arrays.toString(counts));
        byte[] out=writer.toByteArray();Path file=Path.of(args[1],C+".class");
        Files.createDirectories(file.getParent());Files.write(file,out);
        System.out.println("P121_GUARD_CHAIN_TRANSFORM source="+pre+" output="+sha(out)+" calls=1,1,1,1");
    }
}
