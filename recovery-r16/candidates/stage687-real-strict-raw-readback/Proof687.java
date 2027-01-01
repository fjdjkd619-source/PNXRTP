import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Exact Stage680 preimage. Only capture/verify, added header helper/flags and the separate strict helper may differ. */
public final class Proof687 {
    static final String P="org/powernukkitx/terra/crosschunk/finalize/";
    static final String C=P+"PnxDurableProjectionReadback";
    static final String H=P+"StrictReadbackSection687";
    static final String CAP="capture(Lorg/powernukkitx/terra/crosschunk/journal/ChunkPos;IILjava/util/NavigableMap;)L"+C+"$Proof;";
    static final String VERIFY="verify(L"+C+"$Proof;Ljava/util/function/IntFunction;)V";
    static final String FIELD="field687(Ljava/security/MessageDigest;I[B[B)V";
    static final Set<String> METHODS=Set.of(CAP,VERIFY,FIELD,"<clinit>()V");
    static final Set<String> FIELDS=Set.of("SINGLE687Z","SHADOW687Z","TRACE687Z",
        "VERIFIED687Ljava/util/concurrent/atomic/AtomicLong;",
        "DIRECT687Ljava/util/concurrent/atomic/AtomicLong;",
        "MATCH687Ljava/util/concurrent/atomic/AtomicLong;",
        "FALLBACK687Ljava/util/concurrent/atomic/AtomicLong;");
    static byte[] stripped(byte[] in) {
        ClassWriter writer=new ClassWriter(0);
        new ClassReader(in).accept(new ClassVisitor(Opcodes.ASM9,writer) {
            public FieldVisitor visitField(int a,String n,String d,String s,Object v){
                return FIELDS.contains(n+d)?null:super.visitField(a,n,d,s,v);
            }
            public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                return METHODS.contains(n+d)?null:super.visitMethod(a,n,d,s,e);
            }
            public void visitAttribute(Attribute a){throw new IllegalStateException("unknown "+a.type);}
        },ClassReader.SKIP_DEBUG);
        return writer.toByteArray();
    }
    static Map<String,String> fieldSignatures(byte[] in) {
        Map<String,String> out=new TreeMap<>();
        new ClassReader(in).accept(new ClassVisitor(Opcodes.ASM9) {
            public FieldVisitor visitField(int a,String n,String d,String s,Object v) {
                if(out.put(n+d,a+"|"+s+"|"+v)!=null)throw new IllegalStateException("duplicate field");
                return null;
            }
        },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
        return out;
    }
    static void same(byte[] a,byte[] b,String label) {
        ExactClassComposition.require(Arrays.equals(
            ExactClassComposition.canonical(a,Set.of(),ClassReader.SKIP_DEBUG),
            ExactClassComposition.canonical(b,Set.of(),ClassReader.SKIP_DEBUG)),label);
        ExactClassComposition.require(ExactClassComposition.methodParameters(a).equals(ExactClassComposition.methodParameters(b)),label+" MethodParameters");
    }
    static Set<String> classNames(Path root)throws Exception{
        Set<String> names=new TreeSet<>();
        try(var files=Files.walk(root)){
            for(Path p:files.filter(Files::isRegularFile).toList())names.add(root.relativize(p).toString().replace('\\','/'));
        }
        return names;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("frozen-adapter baseline-classes candidate-classes");
        Path b=Path.of(args[1]),c=Path.of(args[2]);
        var oldNames=Set.of(C+".class",C+"$Proof.class");
        var expected=new TreeSet<String>(oldNames);expected.add(H+".class");expected.add(H+"$RawLayer.class");
        ExactClassComposition.require(classNames(b).equals(oldNames)&&classNames(c).equals(expected),"unexpected compiled set");
        try(ZipFile jar=new ZipFile(args[0])){
            for(String n:oldNames){
                byte[] old=ExactClassComposition.read(jar,n),base=Files.readAllBytes(b.resolve(n)),next=Files.readAllBytes(c.resolve(n));
                same(old,base,"Stage680 source preimage mismatch "+n);
                if(n.equals(C+".class")) {
                    ExactClassComposition.require(Arrays.equals(stripped(base),stripped(next)),"unrelated candidate code/field/class diff");
                    var before=fieldSignatures(base);var after=fieldSignatures(next);
                    for(var e:before.entrySet())ExactClassComposition.require(e.getValue().equals(after.get(e.getKey())),"existing field changed "+e.getKey());
                    after.keySet().removeAll(before.keySet());ExactClassComposition.require(after.keySet().equals(FIELDS),"new field scope "+after.keySet());
                    var bmp=ExactClassComposition.methodParameters(base);var nmp=ExactClassComposition.methodParameters(next);
                    for(var e:bmp.entrySet())ExactClassComposition.require(e.getValue().equals(nmp.get(e.getKey())),"existing MethodParameters changed "+e.getKey());
                    nmp.keySet().removeAll(bmp.keySet());
                    ExactClassComposition.require(nmp.keySet().equals(Set.of(FIELD,"<clinit>()V")),"new method scope "+nmp.keySet());
                }else same(base,next,"Proof semantic difference");
                System.out.println("P121_STAGE687_CLASS "+n+" native="+ExactClassComposition.sha(old)+" baseline="+ExactClassComposition.sha(base)+" candidate="+ExactClassComposition.sha(next));
            }
            ExactClassComposition.require(jar.getEntry(H+".class")==null && jar.getEntry(H+"$RawLayer.class")==null,"helper not new");
            System.out.println("P121_STAGE687_EXACT_NATIVE_PREIMAGE_AND_UNRELATED_CLASS_SCOPE names="+expected);
        }
    }
}
