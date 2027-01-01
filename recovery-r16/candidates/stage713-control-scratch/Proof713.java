import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.ClassReader;
/** Exact frozen class preimage, original methods and nested classes retained. */
public final class Proof713{
 public static void main(String[] args)throws Exception{
  String name="org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.class";
  String prefix=name.substring(0,name.length()-6);
  String method="readControl(Ljava/nio/file/Path;)Ljava/lang/String;";
  var B=Path.of(args[1]);var C=Path.of(args[2]);var out=Path.of(args[3]);
  try(var z=new ZipFile(args[0])){
   byte[] original=ExactClassComposition.read(z,name),baseline=Files.readAllBytes(B.resolve(name)),candidate=Files.readAllBytes(C.resolve(name));
   ExactClassComposition.require(ExactClassComposition.sha(original).equals("d6f1f56c17a42551f2c23c565c342d11325301232f2f04ecf566e1a0374af925"),"exact Stage703 heap budget class");
   for(String n:List.of(name,prefix+"$Lease.class",prefix+"$RecoveryScope.class")){
    byte[] frozen=ExactClassComposition.read(z,n),built=Files.readAllBytes(B.resolve(n)),changed=Files.readAllBytes(C.resolve(n));
    ExactClassComposition.require(ExactClassComposition.methodParameters(frozen).equals(ExactClassComposition.methodParameters(built)),"method parameter drift "+n);
    ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(frozen,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(built,Set.of(),ClassReader.SKIP_DEBUG)),"source preimage semantic drift "+n);
    if(!n.equals(name))ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(built,Set.of(),ClassReader.SKIP_DEBUG),ExactClassComposition.canonical(changed,Set.of(),ClassReader.SKIP_DEBUG)),"nested drift "+n);
   }
   ExactClassComposition.require(ExactClassComposition.changed(baseline,candidate).equals(Set.of(method)),"donor non-readControl method difference");
   ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(baseline,Set.of(method),0),ExactClassComposition.canonical(candidate,Set.of(method),0)),"donor nonmethod difference");
   byte[] merged=ExactClassComposition.merge(original,candidate,method);
   ExactClassComposition.require(ExactClassComposition.changed(original,merged).equals(Set.of(method)),"overlay non-readControl method difference");
   ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(original,Set.of(method),0),ExactClassComposition.canonical(merged,Set.of(method),0)),"overlay nonmethod difference");
   ExactClassComposition.require(Arrays.equals(ExactClassComposition.images(candidate).get(method),ExactClassComposition.images(merged).get(method)),"donor method bytes");
   Files.createDirectories(out.resolve(name).getParent());Files.write(out.resolve(name),merged);
   System.out.println("P121_STAGE713_EXACT_METHOD before="+ExactClassComposition.sha(original)+" after="+ExactClassComposition.sha(merged)+" method="+method+" nestedFrozen=true");
  }
 }
}
