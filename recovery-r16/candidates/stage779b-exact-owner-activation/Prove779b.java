import java.nio.file.*;
import java.util.*;
import static java.util.Arrays.equals;
public final class Prove779b {
 public static void main(String[] args)throws Exception{
  var old=Files.readAllBytes(Path.of(args[0]));var next=Files.readAllBytes(Path.of(args[1]));
  String target="scheduled(Lorg/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime;Lorg/powernukkitx/level/Level;Lorg/powernukkitx/level/format/IChunk;)V";
  ExactClassComposition.require(ExactClassComposition.changed(old,next).equals(Set.of(target)),"not exact single helper method");
  ExactClassComposition.require(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(next)),"parameter drift");
  ExactClassComposition.require(equals(ExactClassComposition.canonical(old,Set.of(target),0),ExactClassComposition.canonical(next,Set.of(target),0)),"non-target helper drift");
  System.out.println("P121_STAGE779B_HELPER_EXACT scheduled only old="+ExactClassComposition.sha(old)+" new="+ExactClassComposition.sha(next));
 }
}
