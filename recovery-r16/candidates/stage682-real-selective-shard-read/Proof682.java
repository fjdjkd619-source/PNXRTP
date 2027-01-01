import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** The exact Stage680 native preimage is mandatory; preserve baseline nested bytecode. */
public final class Proof682 {
    static final String C="org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex";
    static final Set<String> METHODS=Set.of("get(Ljava/lang/String;Ljava/lang/String;)[B",
            "readShard(Ljava/nio/file/Path;)Ljava/util/TreeMap;",
            "readShard(Ljava/nio/file/Path;Ljava/lang/String;)Ljava/util/TreeMap;",
            "close()V","<clinit>()V");
    static final Set<String> FIELDS=Set.of("SELECTIVE_GETZ","SELECTIVE_TRACEZ","selectiveDiscardScratch[B","selectiveCallsJ");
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
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("frozen-adapter baseline-classes candidate-classes");
        Path b=Path.of(args[1]),c=Path.of(args[2]);
        try(ZipFile jar=new ZipFile(args[0]);var files=Files.walk(b);var candidateFiles=Files.walk(c)){
            Set<String> names=new TreeSet<>();
            for(Path p:files.filter(Files::isRegularFile).toList()){
                String n=b.relativize(p).toString().replace('\\','/');
                if(!(n.equals(C+".class")||n.startsWith(C+"$")&&n.endsWith(".class")))throw new IllegalStateException("unrelated compilation "+n);
                names.add(n);
                byte[] old=ExactClassComposition.read(jar,n),base=Files.readAllBytes(p),next=Files.readAllBytes(c.resolve(n));
                ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(base,Set.of(),ClassReader.SKIP_DEBUG)),"Stage680 source preimage mismatch "+n);
                ExactClassComposition.require(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(base)),"Stage680 baseline parameter mismatch "+n);
                if(n.equals(C+".class")) {
                    ExactClassComposition.require(Arrays.equals(stripped(base),stripped(next)),"unrelated candidate code/field/class diff");
                    var before=fieldSignatures(base);var after=fieldSignatures(next);
                    for(var e:before.entrySet())ExactClassComposition.require(e.getValue().equals(after.get(e.getKey())),"existing field changed "+e.getKey());
                    after.keySet().removeAll(before.keySet());
                    ExactClassComposition.require(after.keySet().equals(FIELDS),"new field scope "+after.keySet());
                    var bmp=ExactClassComposition.methodParameters(base);var nmp=ExactClassComposition.methodParameters(next);
                    for(var e:bmp.entrySet())ExactClassComposition.require(e.getValue().equals(nmp.get(e.getKey())),"existing MethodParameters changed "+e.getKey());
                    nmp.keySet().removeAll(bmp.keySet());
                    ExactClassComposition.require(nmp.keySet().equals(Set.of("readShard(Ljava/nio/file/Path;Ljava/lang/String;)Ljava/util/TreeMap;")),"new method scope "+nmp.keySet());
                }else {
                    ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(base,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(next,Set.of(),ClassReader.SKIP_DEBUG)),"nested compiler semantic difference "+n);
                    ExactClassComposition.require(ExactClassComposition.methodParameters(base).equals(ExactClassComposition.methodParameters(next)),"nested candidate parameter diff "+n);
                }
                System.out.println("P121_STAGE682_CLASS "+n+" native="+ExactClassComposition.sha(old)+" baseline="+ExactClassComposition.sha(base)+" candidate="+ExactClassComposition.sha(next));
            }
            var cn=new TreeSet<String>();
            for(Path p:candidateFiles.filter(Files::isRegularFile).toList())cn.add(c.relativize(p).toString().replace('\\','/'));
            ExactClassComposition.require(cn.equals(names)&&names.contains(C+".class"),"compiled class sets differ");
            System.out.println("P121_STAGE682_EXACT_NATIVE_PREIMAGE_AND_UNRELATED_CLASS_SCOPE names="+names);
        }
    }
}
