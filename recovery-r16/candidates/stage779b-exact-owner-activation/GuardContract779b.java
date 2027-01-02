package org.powernukkitx.terra.crosschunk.finalize;
import java.nio.file.*;
public final class GuardContract779b {
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toRealPath();
  Class<?> probe=Class.forName(OwnerPersistenceGuard779b.PROBE,false,GuardContract779b.class.getClassLoader());
  Path marker=root.resolve(".pnxterra-stage779-owner-persist");
  String good=OwnerPersistenceGuard779b.markerText(root);
  req(OwnerPersistenceGuard779b.exactLayout(root,probe),"exact actual metrics/traced engine/adapter layout");
  Files.writeString(marker,"bad\n");req(!OwnerPersistenceGuard779b.exactLayout(root,probe),"bad marker");
  Files.delete(marker);req(!OwnerPersistenceGuard779b.exactLayout(root,probe),"missing marker");
  Path donor=root.resolve(".stage779-contract-marker");Files.writeString(donor,good);Files.createSymbolicLink(marker,donor);
  req(!OwnerPersistenceGuard779b.exactLayout(root,probe),"symlink marker");
  Files.delete(marker);Files.delete(donor);Files.writeString(marker,good);
  Path neg=root.getParent().resolve("paired-neg");Files.createDirectories(neg);
  req(!OwnerPersistenceGuard779b.exactLayout(neg.toRealPath(),probe),"wrong root name");Files.delete(neg);
  req(OwnerPersistenceGuard779b.exactLayout(root,probe),"restored exact layout");
  req(!OwnerPersistenceGuard779b.permit(null),"no active server/level cannot arm");
  System.out.println("P121_STAGE779B_GUARD_CONTRACT valid=2 negative=5 noServerOrLevelStarted=true");
 }
}
