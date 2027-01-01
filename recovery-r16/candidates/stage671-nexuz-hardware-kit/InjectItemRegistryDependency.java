import org.objectweb.asm.*;
import java.util.zip.ZipFile;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Arrays;
import java.util.Map;

/** Pinned native Server.startRegistries, adds BLOCK only to ITEM dependencies. */
public final class InjectItemRegistryDependency implements Opcodes {
    private static final String C="java/util/concurrent/CompletableFuture";
    private static final String R="org/powernukkitx/registry/Registries";
    private static final String H="org/powernukkitx/ItemRegistryDependency";
    private static final String SERVER="org/powernukkitx/Server.class";
    private static final String METHOD="(Ljava/util/concurrent/Executor;Lorg/powernukkitx/registry/RegistryCache;ZZ)Ljava/util/concurrent/CompletableFuture;";
    private static final String ALL="([L"+C+";)L"+C+";";
    private static final String THEN="(Ljava/lang/Runnable;Ljava/util/concurrent/Executor;)L"+C+";";
    private static final Map<String,String> PINS=Map.of(
        SERVER,"2890746a6c07c92aa06e1872a13f475e3d270787711befdaf904a113d320be1b",
        "org/powernukkitx/registry/ItemRegistry.class","4fca9c805ec403cbad475bd97e38d9ca7246c5ea061885e6833eac81a478d1b2",
        "org/powernukkitx/registry/BlockRegistry.class","78ba89cabbf825662b079e6ea71c1b4da58f817674c1099696f97555a2f8db7f",
        "org/powernukkitx/item/ItemConcretePowder.class","b6cadebe1aa6a385d763e69366e6499f32b952a065cf441385c42944c13b0e9b");
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static byte[] read(ZipFile jar,String n)throws Exception{
        var e=jar.getEntry(n);if(e==null)throw new IllegalStateException("missing "+n);
        try(var in=jar.getInputStream(e)){return in.readAllBytes();}
    }
    // Independent canonical method images omit unrelated class/constants. They
    // show that the identity overlay did not already alter startRegistries,
    // and that our second overlay retains the previously corrected updateName.
    static byte[] methodImage(byte[] cls,String name,String desc) {
        ClassWriter image=new ClassWriter(0);
        image.visit(V21,ACC_PUBLIC,"RegistryDependencyMethodProof",null,"java/lang/Object",null);
        int[] count={0};
        new ClassReader(cls).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                if(!n.equals(name)||!d.equals(desc))return null;
                count[0]++;
                return image.visitMethod(a,n,d,sig,ex);
            }
        },0);
        if(count[0]!=1)throw new IllegalStateException("exact method image "+name+" "+count[0]);
        image.visitEnd();
        return image.toByteArray();
    }
    private static final String UPDATE_NAME="(Lorg/powernukkitx/Player$PlayerInfo;)V";
    private record MethodKey(String name,String descriptor){}
    private static java.util.List<MethodKey> keys(byte[] cls){
        var keys=new java.util.ArrayList<MethodKey>();
        new ClassReader(cls).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                keys.add(new MethodKey(n,d));return null;
            }
        },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
        return keys;
    }
    private static void assertOtherMethods(byte[] old,byte[] updated){
        var k=keys(old);
        if(!k.equals(keys(updated)))throw new IllegalStateException("changed methods list");
        for(var m:k){
            if(m.name().equals("startRegistries")&&m.descriptor().equals(METHOD))continue;
            if(!Arrays.equals(methodImage(old,m.name(),m.descriptor()),methodImage(updated,m.name(),m.descriptor())))
                throw new IllegalStateException("changed nonregistry method "+m);
        }
    }

    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("frozen.jar candidate.jar out-dir");
        byte[] old;
        try(var frozen=new ZipFile(args[0]);var candidate=new ZipFile(args[1])){
            for(var p:PINS.entrySet()){
                byte[] a=read(frozen,p.getKey()),b=read(candidate,p.getKey());
                if(!sha(a).equals(p.getValue()) || !Arrays.equals(a,b))
                    throw new IllegalStateException("registry original preimage "+p.getKey());
            }
            old=read(frozen,SERVER);
        }
        // No offline identity rewrite: Server must remain exactly frozen until this overlay.

        ClassReader reader=new ClassReader(old);
        ClassWriter writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
        int[] counts=new int[6]; // method, native block slot, allOf count, thenRun count, patch gate, patch continuation
        reader.accept(new ClassVisitor(ASM9,writer){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                MethodVisitor base=super.visitMethod(a,n,d,sig,ex);
                if(!n.equals("startRegistries")||!d.equals(METHOD))return base;
                counts[0]++;
                return new MethodVisitor(ASM9,base){
                    boolean block=false,item=false;
                    @Override public void visitFieldInsn(int op,String owner,String name,String desc){
                        if(op==GETSTATIC&&owner.equals(R)&&name.equals("BLOCK"))block=true;
                        if(op==GETSTATIC&&owner.equals(R)&&name.equals("ITEM"))item=true;
                        super.visitFieldInsn(op,owner,name,desc);
                    }
                    @Override public void visitVarInsn(int op,int slot){
                        if(block&&counts[2]==0&&op==ASTORE&&slot==4)counts[1]++;
                        super.visitVarInsn(op,slot);
                    }
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        if(owner.equals(C)&&name.equals("allOf")&&desc.equals(ALL)&&op==INVOKESTATIC&&++counts[2]==1){
                            if(counts[1]!=1||item)throw new IllegalStateException("unexpected native BLOCK slot/item order");
                            super.visitVarInsn(ALOAD,4);
                            super.visitMethodInsn(INVOKESTATIC,H,"gate","([L"+C+";L"+C+";)L"+C+";",false);counts[4]++;
                            return;
                        }
                        if(owner.equals(C)&&name.equals("thenRunAsync")&&desc.equals(THEN)&&op==INVOKEVIRTUAL&&++counts[3]==1){
                            if(!item||counts[4]!=1)throw new IllegalStateException("unexpected native ITEM continuation");
                            super.visitVarInsn(ALOAD,4);
                            super.visitMethodInsn(INVOKESTATIC,H,"continuation","(L"+C+";Ljava/lang/Runnable;Ljava/util/concurrent/Executor;L"+C+";)L"+C+";",false);counts[5]++;
                            return;
                        }
                        super.visitMethodInsn(op,owner,name,desc,itf);
                    }
                };
            }
        },0);
        // Four allOf sites, seven thenRunAsync in exact pinned startRegistries.
        if(!java.util.Arrays.equals(counts,new int[]{1,1,4,7,1,1}))throw new IllegalStateException("native registry anchors "+java.util.Arrays.toString(counts));
        Path out=Path.of(args[2],SERVER);Files.createDirectories(out.getParent());
        byte[] updated=writer.toByteArray();
        if(!Arrays.equals(methodImage(old,"updateName",UPDATE_NAME),methodImage(updated,"updateName",UPDATE_NAME))
            || Arrays.equals(methodImage(old,"startRegistries",METHOD),methodImage(updated,"startRegistries",METHOD)))
            throw new IllegalStateException("registry overlay method separation");
        assertOtherMethods(old,updated);
        Files.write(out,updated);
        System.out.println("P121_REGISTRY_EXACT_DIRECT frozenServer="+sha(old)+" candidate="+sha(updated)+" counts="+Arrays.toString(counts)+" allOtherMethodsPreserved=true");
    }
}
