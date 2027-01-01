import org.objectweb.asm.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;

public final class InjectStage673Writers implements Opcodes {
    private static final String P="org/powernukkitx/level/format/";
    private static final String BS="Lorg/powernukkitx/block/BlockState;";
    private static final String ORIGINAL="(III"+BS+"I"+BS+")V";
    private static final String CALL="(L"+P+"ChunkSection;III"+BS+"I"+BS+"L"+P+"Chunk;ILjava/lang/String;)V";
    private static final String SET="(III"+BS+"I)V",GET="(III"+BS+"I)"+BS;
    static byte[] read(ZipFile zip,String n)throws Exception{var e=zip.getEntry(n);if(e==null)throw new IllegalStateException("Stage673 missing "+n);try(var in=zip.getInputStream(e)){return in.readAllBytes();}}
    static byte[] transform(byte[] original,boolean unsafe){
        ClassReader r=new ClassReader(original);ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] counts={0,0};
        r.accept(new ClassVisitor(ASM9,w){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                MethodVisitor mv=super.visitMethod(a,n,d,sig,ex);
                int k=n.equals("setBlockState")&&d.equals(SET)?0:n.equals("getAndSetBlockState")&&d.equals(GET)?1:-1;
                if(k<0)return mv;
                return new MethodVisitor(ASM9,mv){@Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                    if(op==INVOKEVIRTUAL&&owner.equals(P+"ChunkSection")&&name.equals("setBlockState")&&desc.equals(ORIGINAL)){
                        counts[k]++;super.visitVarInsn(ALOAD,0);
                        if(unsafe)super.visitFieldInsn(GETFIELD,P+"UnsafeChunk","chunk","L"+P+"Chunk;");
                        super.visitVarInsn(ILOAD,2);super.visitLdcInsn((unsafe?"UnsafeChunk.":"Chunk.")+n);
                        super.visitMethodInsn(INVOKESTATIC,P+"Stage673NativeWriteTrace","write",CALL,false);return;
                    }
                    super.visitMethodInsn(op,owner,name,desc,itf);
                }};
            }
        },0);
        if(!Arrays.equals(counts,new int[]{1,1}))throw new IllegalStateException("Stage673 exact native setter anchors "+Arrays.toString(counts));
        return w.toByteArray();
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("frozen.jar candidate.jar output");
        try(var frozen=new ZipFile(args[0]);var candidate=new ZipFile(args[1])){
            for(String n:List.of("Chunk","UnsafeChunk")){
                String path=P+n+".class";byte[] a=read(frozen,path),b=read(candidate,path);
                if(!Arrays.equals(a,b))throw new IllegalStateException("Stage673 unexpected prior core overlay "+n);
                Path out=Path.of(args[2],path);Files.createDirectories(out.getParent());Files.write(out,transform(a,n.equals("UnsafeChunk")));
            }
        }
        System.out.println("P121_STAGE673_WRITER_OVERLAY exactFrozenPreimages=2 exactCallsites=4");
    }
}
