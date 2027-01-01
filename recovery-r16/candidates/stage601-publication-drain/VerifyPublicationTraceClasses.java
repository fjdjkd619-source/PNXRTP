import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;

/**
 * Fixture-only guard. Rebuild the classfile constant pool through ASM to compare
 * runtime code, frames, attributes and linkage independently of incidental CP
 * indices. The only omitted visited attribute is each method's LineNumberTable.
 * Original nested classes are always retained byte for byte in the fixture.
 */
public final class VerifyPublicationTraceClasses implements Opcodes {
    private static final Set<String> OUTERS=Set.of(
        "org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.class",
        "org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator.class");
    private static String hash(byte[] b)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    private static byte[] canonical(byte[] bytes,boolean abiOnly){
        // No ClassWriter(reader,...) shortcut: force a fresh, canonical constant pool.
        ClassReader reader=new ClassReader(bytes);
        ClassWriter writer=new ClassWriter(0);
        reader.accept(new ClassVisitor(ASM9,writer){
            @Override public MethodVisitor visitMethod(int access,String name,String descriptor,String signature,String[] exceptions){
                MethodVisitor target=super.visitMethod(access,name,descriptor,signature,exceptions);
                if(target==null)return null;
                return new MethodVisitor(ASM9,target){
                    @Override public void visitLineNumber(int line,Label start) {
                        // Only source line metadata may differ after inserting tracing calls.
                    }
                };
            }
        },abiOnly?ClassReader.SKIP_CODE:0);
        return writer.toByteArray();
    }
    private static boolean owned(String name){
        if(OUTERS.contains(name))return true;
        return OUTERS.stream().anyMatch(outer->name.startsWith(outer.substring(0,outer.length()-6)+"$")&&name.endsWith(".class"));
    }
    private static Map<String,byte[]> classes(Path root)throws IOException{
        Map<String,byte[]> r=new TreeMap<>();
        try(var stream=Files.walk(root)){
            for(Path p:stream.filter(Files::isRegularFile).filter(x->x.toString().endsWith(".class")).toList()){
                String name=root.relativize(p).toString().replace(File.separatorChar,'/');
                byte[] bytes=Files.readAllBytes(p);
                if(!owned(name)||!(new ClassReader(bytes).getClassName()+".class").equals(name)||r.put(name,bytes)!=null)
                    throw new IllegalStateException("Stage601 unexpected recompiled class "+name);
            }
        }
        return r;
    }
    private static void equal(String name,String role,byte[] left,byte[] right,boolean abiOnly)throws Exception{
        byte[] l=canonical(left,abiOnly),r=canonical(right,abiOnly);
        if(!Arrays.equals(l,r))throw new IllegalStateException("Stage601 class mismatch name="+name+" role="+role+
            " leftRaw="+hash(left)+" rightRaw="+hash(right)+" leftCanonical="+hash(l)+" rightCanonical="+hash(r));
        System.out.println("P121_PUBLICATION_CLASS_PROOF name="+name+" role="+role+" rawEqual="+Arrays.equals(left,right)+
            " leftRaw="+hash(left)+" rightRaw="+hash(right)+" canonical="+hash(l));
    }
    private static byte[] synthetic(int line,int literal,String desc){
        ClassWriter w=new ClassWriter(0);w.visit(V21,ACC_PUBLIC,"Check",null,"java/lang/Object",null);
        MethodVisitor m=w.visitMethod(ACC_PUBLIC|ACC_STATIC,"sample",desc,null,null);
        m.visitCode();Label start=new Label();m.visitLabel(start);m.visitLineNumber(line,start);
        m.visitIntInsn(BIPUSH,literal);m.visitInsn(IRETURN);m.visitMaxs(1,desc.equals("()I")?0:1);m.visitEnd();w.visitEnd();
        return w.toByteArray();
    }
    private static void selfTest(){
        byte[] a=synthetic(10,1,"()I"), line=synthetic(99,1,"()I"), code=synthetic(10,2,"()I"), abi=synthetic(10,1,"(I)I");
        if(Arrays.equals(a,line)||!Arrays.equals(canonical(a,false),canonical(line,false))||
            Arrays.equals(canonical(a,false),canonical(code,false))||
            Arrays.equals(canonical(a,true),canonical(abi,true))||
            !Arrays.equals(canonical(a,true),canonical(code,true)))
            throw new IllegalStateException("Stage601 publication class guard self-test failed");
        System.out.println("P121_PUBLICATION_CLASS_GUARD_CONTRACT_PASS line-only equal, code and ABI differences rejected");
    }
    public static void main(String[] args)throws Exception{
        selfTest();
        if(args.length!=3)throw new IllegalArgumentException("production jar, untouched compile directory, traced compile directory");
        Map<String,byte[]> baseline=classes(Path.of(args[1])),trace=classes(Path.of(args[2]));
        if(!baseline.keySet().equals(trace.keySet())||!baseline.keySet().containsAll(OUTERS))
            throw new IllegalStateException("Stage601 compiled class set mismatch baseline="+baseline.keySet()+" trace="+trace.keySet());
        int nested=0,rawNestedDifferences=0;
        try(ZipFile jar=new ZipFile(args[0])){
            for(String name:baseline.keySet()){
                ZipEntry entry=jar.getEntry(name);
                if(entry==null)throw new IllegalStateException("Stage601 compiled class missing from original jar "+name);
                byte[] original;
                try(InputStream in=jar.getInputStream(entry)){original=in.readAllBytes();}
                byte[] b=baseline.get(name),t=trace.get(name);
                // First prove our untouched recompilation corresponds to the actually built production class.
                equal(name,"original-vs-baseline",original,b,false);
                if(OUTERS.contains(name)){
                    // Only traced method bodies may differ; field, method, nest and linkage metadata may not.
                    equal(name,"outer-members",b,t,true);
                }else{
                    // Full code/frames/metadata compare, suppressing only LineNumberTable.
                    equal(name,"nested-original-vs-traced",original,t,false);
                    nested++;if(!Arrays.equals(original,t))rawNestedDifferences++;
                }
            }
        }
        if(nested==0)throw new IllegalStateException("Stage601 missing nested class witnesses");
        System.out.println("P121_PUBLICATION_CLASS_PROOF_PASS outers="+OUTERS.size()+" nested="+nested+
            " nestedRawDifferences="+rawNestedDifferences+" all nested original bytes retained");
    }
}
