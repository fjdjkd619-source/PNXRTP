import org.objectweb.asm.*;
import java.nio.file.*;
import java.util.Arrays;
import java.util.zip.ZipFile;
import static org.objectweb.asm.Opcodes.*;
public final class InjectStage674LevelTick {
    public static void main(String[] args)throws Exception{
        String path="org/powernukkitx/level/Level.class";
        byte[] base, prior;
        try(var a=new ZipFile(args[0]);var b=new ZipFile(args[1])){
            base=a.getInputStream(a.getEntry(path)).readAllBytes();
            prior=b.getInputStream(b.getEntry(path)).readAllBytes();
        }
        if(!Arrays.equals(base,prior))throw new IllegalStateException("Stage674 Level exact frozen preimage changed");
        ClassReader r=new ClassReader(base);ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);int[] hits={0};
        r.accept(new ClassVisitor(ASM9,w){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                MethodVisitor m=super.visitMethod(a,n,d,sig,ex);
                if(!n.equals("tickAndAdjustTickRate")||!d.equals("(I)V"))return m;
                hits[0]++;
                return new MethodVisitor(ASM9,m){
                    @Override public void visitCode(){
                        super.visitCode();
                        super.visitVarInsn(ALOAD,0);
                        super.visitMethodInsn(INVOKESTATIC,"org/powernukkitx/block/LeafDecayBoundary","drain","(Lorg/powernukkitx/level/Level;)V",false);
                    }
                };
            }
        },0);
        if(hits[0]!=1)throw new IllegalStateException("Stage674 exact Level owner tick anchors "+hits[0]);
        Path out=Path.of(args[2],path);Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());
        System.out.println("P121_STAGE674_OWNER_TICK_OVERLAY exactFrozenPreimage=1 exactCallsite=1");
    }
}
