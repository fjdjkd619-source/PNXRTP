import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.ClassReader;

public final class Prove724 {
    private static final String C="com/dfsek/terra/addons/chunkgenerator/generation/math/interpolation/ChunkInterpolator.class";
    private static final String CTOR="<init>(JIILcom/dfsek/terra/api/world/biome/generation/BiomeProvider;IILcom/dfsek/terra/api/properties/PropertyKey;I)V";
    public static void main(String[] args)throws Exception {
        byte[] frozen;try(var zip=new ZipFile(args[0])) {frozen=ExactClassComposition.read(zip,C);}
        byte[] base=Files.readAllBytes(Path.of(args[1]).resolve(C));
        byte[] donor=Files.readAllBytes(Path.of(args[2]).resolve(C));
        ExactClassComposition.require(ExactClassComposition.sha(frozen).equals("16145d8c7a21b2dbf838f9cc30e59ee93908f88faaa9e52717d88c71fc673a5a"),"native preimage");
        ExactClassComposition.require(ExactClassComposition.methodParameters(frozen).equals(ExactClassComposition.methodParameters(base)),"native source method parameters");
        ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(frozen,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(base,Set.of(),ClassReader.SKIP_DEBUG)),"source does not reproduce exact native semantic class");
        ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(base,Set.of(CTOR),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(donor,Set.of(CTOR),ClassReader.SKIP_DEBUG)),"donor non-target change");
        var output=ExactClassComposition.merge(frozen,donor,CTOR);
        ExactClassComposition.require(ExactClassComposition.changed(frozen,output).equals(Set.of(CTOR)),"native method delta");
        ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(frozen,Set.of(CTOR),0),ExactClassComposition.canonical(output,Set.of(CTOR),0)),"native non-target class delta");
        ExactClassComposition.require(Arrays.equals(ExactClassComposition.images(donor).get(CTOR),ExactClassComposition.images(output).get(CTOR)),"donor constructor not exact");
        var restored=ExactClassComposition.merge(output,frozen,CTOR);
        ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(frozen,Set.of(),0),ExactClassComposition.canonical(restored,Set.of(),0)),"native inverse not exact");
        Path out=Path.of(args[3]).resolve(C);Files.createDirectories(out.getParent());Files.write(out,output);
        System.out.println("P121_STAGE724_EXACT_NATIVE_SOURCE original="+ExactClassComposition.sha(frozen)+" compiled="+ExactClassComposition.sha(base)+" overlay="+ExactClassComposition.sha(output)+" only="+CTOR);
    }
}
