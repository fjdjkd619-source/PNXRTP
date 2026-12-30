import java.nio.file.*;
import java.lang.reflect.*;
import org.powernukkitx.level.DimensionData;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.terra.TerraGenerator;
/** Exercise the packaged safety switch without generating a world. Run only inside a new empty temp directory. */
public class StableTerrainFixtureGuardProbe{
 static Method gate;
 static boolean check(DimensionData dimension)throws Exception{
    try{return (Boolean)gate.invoke(null,dimension);}catch(InvocationTargetException e){
      if(e.getCause() instanceof IllegalStateException expected)return false;throw e;
    }
 }
 static void need(boolean value,String what){if(!value)throw new AssertionError(what);System.out.println("PASS "+what);}
 public static void main(String[] args)throws Exception{
  var root=Path.of(".").toRealPath();var marker=root.resolve(".pnxterra-fresh-world-diagnostic");
  if(args.length!=1||!root.equals(Path.of(args[0]).toRealPath())||!root.getFileName().toString().startsWith("fixture-guard-"))
    throw new IllegalArgumentException("run inside your own new fixture-guard-* temp directory only");
  try(var paths=Files.list(root)){if(paths.findAny().isPresent())throw new IllegalStateException("guard fixture must be empty");}
  gate=TerraGenerator.class.getDeclaredMethod("diagnosticFreshWorldRequested",DimensionData.class);gate.setAccessible(true);
  var dim=DimensionEnum.OVERWORLD.getDimensionData(); var non=DimensionEnum.NETHER.getDimensionData();
  need(!check(dim),"off by default without a marker");
  System.setProperty("pnxterra.testOnly.stableAnchorTerrain","true");
  need(!check(dim),"refuses missing smoke mode");
  System.setProperty("pnx.terra.smoke.generate-neighbors","true");
  need(!check(dim),"refuses absent marker");
  Files.writeString(marker,"pnxterra-fresh-test-v1\n/wrong/location\n",StandardOpenOption.CREATE_NEW);
  need(!check(dim),"refuses copied marker from other absolute path");
  Files.writeString(marker,"pnxterra-fresh-test-v1\n"+root+"\n");
  need(!check(non),"refuses non-overworld");
  need(!check(new DimensionData(0,0,319)),"refuses noncanonical height");
  need(check(dim),"accepts exact disposable fixture with both opt-ins");
  var alt=root.resolve("target");Files.move(marker,alt);Files.createSymbolicLink(marker,alt);
  need(!check(dim),"refuses symbolic-link marker even to matching contents");
 }
}
