import org.objectweb.asm.*;
import java.nio.file.*;
import java.util.zip.ZipFile;
import java.util.*;
import java.security.MessageDigest;
/** Exact single refill-call overlay of the unchanged Stage671 baseline manager. */
public final class InjectNearHolePriority implements Opcodes {
    static final String P="org/powernukkitx/level/generator/";
    static final String C=P+"ChunkGenerationManager",S=P+"ScopedViewReadinessPriority", SNAP="L"+S+"$Snapshot;",L="Lorg/powernukkitx/level/Level;";
    static final Map<String,String> PINS=Map.of(C,"5c5db3273999cd00ab9309082ca6972a9b12101396e245f5423a226a91742f6c",S,"63c8123e2ef91dd38e9901045924ced2e34b188caf6ab0bbb17b5d09b05c4f4d",S+"$Snapshot","c64a81fe235ece0ec74b3da8f360c6b1ed92697a32341539702c175e7919222c");
    static byte[] read(ZipFile jar,String n)throws Exception{var e=jar.getEntry(n+".class");if(e==null)throw new IllegalStateException("missing "+n);try(var in=jar.getInputStream(e)){return in.readAllBytes();}}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static Map<String,byte[]> images(byte[] cls){
        var out=new TreeMap<String,byte[]>();var writers=new TreeMap<String,ClassWriter>();new ClassReader(cls).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){var w=new ClassWriter(0);w.visit(V21,ACC_PUBLIC,"NearHoleMethodImage",null,"java/lang/Object",null);String k=n+d;if(writers.put(k,w)!=null)throw new IllegalStateException("duplicate method");return w.visitMethod(a,n,d,sig,ex);}
        },0);writers.forEach((k,w)->{w.visitEnd();out.put(k,w.toByteArray());});return out;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("frozen.jar output-dir");byte[] old;
        try(var j=new ZipFile(args[0])){for(var p:PINS.entrySet())if(!sha(read(j,p.getKey())).equals(p.getValue()))throw new IllegalStateException("unexpected native preimage "+p.getKey());old=read(j,C);}
        var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);int[] counts=new int[4];
        cr.accept(new ClassVisitor(ASM9,cw){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                MethodVisitor mv=super.visitMethod(a,n,d,sig,ex);if(!n.equals("refill")||!d.equals("()V"))return mv;counts[0]++;
                return new MethodVisitor(ASM9,mv){@Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                    super.visitMethodInsn(op,owner,name,desc,itf);
                    if(op==INVOKEVIRTUAL&&owner.equals(S)&&name.equals("live")&&desc.equals("(JLjava/util/function/LongPredicate;)"+SNAP)){
                        counts[1]++;super.visitVarInsn(ALOAD,0);super.visitFieldInsn(GETFIELD,C,"level",L);
                        super.visitMethodInsn(INVOKESTATIC,P+"NearHolePriority","focus","("+SNAP+L+")"+SNAP,false);
                    }
                    if(op==INVOKEVIRTUAL&&owner.equals(S+"$Snapshot")&&name.equals("score")&&desc.equals("(IIII)I"))counts[2]++;
                    if(op==INVOKESTATIC&&owner.equals(S)&&name.equals("interleave")&&desc.equals("(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;"))counts[3]++;
                }};
            }
        },0);
        if(!Arrays.equals(counts,new int[]{1,1,1,1}))throw new IllegalStateException("exact refill anchor mismatch "+Arrays.toString(counts));
        byte[] candidate=cw.toByteArray();var a=images(old);var b=images(candidate);if(!a.keySet().equals(b.keySet()))throw new IllegalStateException("method set changed");
        var changed=new ArrayList<String>();for(var k:a.keySet())if(!Arrays.equals(a.get(k),b.get(k)))changed.add(k);
        if(!changed.equals(List.of("refill()V")))throw new IllegalStateException("other method changed "+changed);
        Path out=Path.of(args[1],C+".class");Files.createDirectories(out.getParent());Files.write(out,candidate);
        System.out.println("P121_STAGE675_EXACT_NATIVE pre="+sha(old)+" post="+sha(candidate)+" changedMethods="+changed+" anchors="+Arrays.toString(counts));
    }
}
