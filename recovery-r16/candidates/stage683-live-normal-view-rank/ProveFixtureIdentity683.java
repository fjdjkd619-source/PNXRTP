import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;

/** Verify the already-proven Stage378 callsite-only identity transform against
 * exact Stage680 composed Player/Server. Output is a disposable local fixture,
 * not part of the production rank delta or any deployable server kit. */
public final class ProveFixtureIdentity683 {
 static final Map<String,String> PINS=Map.of(
    "org/powernukkitx/Player.class","5f774cb0e0d84a5efac930c6a80db70b7dac5befbcb6040ee33d93630ab621c8",
    "org/powernukkitx/Server.class","8fe96ae9141c2b6139c0a417d5b3af79aa4c6ab387c80b8462f000fec01efc3b");
 static final Map<String,Set<String>> TARGETS=Map.of(
    "org/powernukkitx/Player.class",Set.of("<init>(Lorg/cloudburstmc/protocol/bedrock/BedrockServerSession;Lorg/powernukkitx/Player$PlayerInfo;)V"),
    "org/powernukkitx/Server.class",Set.of("updateName(Lorg/powernukkitx/Player$PlayerInfo;)V"));
 public static void main(String[] args)throws Exception{
    if(args.length!=2)throw new IllegalArgumentException("Stage680 local auth fixture core + identity overlay");
    Path dir=Path.of(args[1]);
    try(var z=new ZipFile(args[0])){
      for(var entry:PINS.entrySet()){
        String n=entry.getKey();
        byte[] old=ExactClassComposition.read(z,n),neo=Files.readAllBytes(dir.resolve(n));
        ExactClassComposition.require(ExactClassComposition.sha(old).equals(entry.getValue()),"native Stage680 fixture preimage changed "+n);
        var target=TARGETS.get(n);
        ExactClassComposition.require(ExactClassComposition.changed(old,neo).equals(target),"fixture identity non-target method changed "+n);
        ExactClassComposition.require(Arrays.equals(ExactClassComposition.canonical(old,target,0),ExactClassComposition.canonical(neo,target,0)),"fixture identity non-target full class changed "+n);
        ExactClassComposition.require(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(neo)),"method parameter drift "+n);
        System.out.println("P121_STAGE683B_FIXTURE_IDENTITY_EXACT class="+n+" pre="+entry.getValue()+" post="+ExactClassComposition.sha(neo)+" methods="+target);
      }
    }
 }
}