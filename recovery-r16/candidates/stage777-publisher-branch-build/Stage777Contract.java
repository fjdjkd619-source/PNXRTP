package org.powernukkitx.level;
import java.nio.file.*;
/** No Server/Player/Level instance and no native startup. */
public final class Stage777Contract {
 static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void arithmetic(){
  var r=new Stage777PublisherProbe.Row();
  r.reset(0,1,1,1,1,1);r.empty=1;need(r.conserve(),"empty");
  r.reset(0,1,1,1,1,1);r.empty=0;r.cache=1;need(r.conserve(),"cache");
  r.reset(0,1,1,1,1,1);r.empty=0;r.cache=0;r.grantSeen=1;r.grant=0;need(r.conserve(),"zero grant");
  r.grant=-1;need(r.conserve(),"negative grant");
  r.reset(0,1,1,1,1,1);r.empty=0;r.cache=0;r.grantSeen=1;r.grant=3;r.dequeue=5;r.firstNull=1;r.firstValid=4;r.nullRequeue=1;r.outside=1;r.attempts=3;r.yes=1;r.no=2;r.same=1;r.notSame=1;r.changedRequeue=1;r.reenqueue=2;r.unused=2;r.release=1;
  need(r.conserve(),"full branch row");r.reenqueue--;need(!r.conserve(),"lost defer");r.reenqueue++;r.unused--;need(!r.conserve(),"release mismatch");r.unused++;r.dequeue++;need(!r.conserve(),"dequeue mismatch");r.dequeue--;r.changedRequeue=2;need(!r.conserve(),"duplicate changed requeue");
 }
 public static void main(String[] args)throws Exception{
  need(Runtime.version().feature()==25,"Java25");need(args.length==1,"contract mode");
  need(!Stage777PublisherProbe.prepare(null)&&!Stage777PublisherProbe.begin(null),"null cannot trigger");
  if(args[0].equals("off")){need(!Stage777PublisherProbe.ENABLED,"default OFF");System.out.println("P121_STAGE777_DEFAULT_OFF_PASS");return;}
  need(Stage777PublisherProbe.ENABLED&&!Stage777PublisherProbe.State.layoutChecked,"explicit flag alone cannot arm");arithmetic();
  Class<?> pcm=Class.forName("org.powernukkitx.level.PlayerChunkManager",false,Stage777Contract.class.getClassLoader());
  pcm.getDeclaredMethod("tick");pcm.getDeclaredMethod("stage777Dispatch");pcm.getDeclaredMethod("stage777Active");
  need(Stage777PublisherProbe.classHash(pcm,Stage777PublisherProbe.PCM),"candidate PCM actual image");
  need(pcm.getClassLoader()==Stage777PublisherProbe.class.getClassLoader()&&Stage777PublisherProbe.image(pcm).equals(Stage777PublisherProbe.image(Stage777PublisherProbe.class)),"same engine loader and source");
  Path root=Path.of(".").toAbsolutePath().normalize(),source=Stage777PublisherProbe.image(pcm);
  need(Stage777PublisherProbe.validLayout(root,source),"exact layout");
  Path marker=root.resolve(".pnxterra-stage777-publisher");byte[] bytes=Files.readAllBytes(marker);
  Files.delete(marker);need(!Stage777PublisherProbe.validLayout(root,source),"absent marker");
  Files.writeString(marker,"wrong marker\n");need(!Stage777PublisherProbe.validLayout(root,source),"wrong marker");
  Files.delete(marker);Files.createSymbolicLink(marker,root.resolve(".pnxterra-nexuz-bench"));need(!Stage777PublisherProbe.validLayout(root,source),"symlink marker");
  Files.delete(marker);Files.write(marker,bytes);
  String engine=System.getProperty("pnxterra.stage777.engineSHA");System.setProperty("pnxterra.stage777.engineSHA","0".repeat(64));need(!Stage777PublisherProbe.validLayout(root,source),"wrong image binding");System.setProperty("pnxterra.stage777.engineSHA",engine);
  need(!Stage777PublisherProbe.validLayout(root.getParent(),source),"wrong fixture root");need(Stage777PublisherProbe.validLayout(root,source),"restored marker");
  System.out.println("P121_STAGE777_BUILD_CONTRACT_PASS rawClone=true actualCandidateLoader=true layoutPositive=2 layoutNegative=5 rowPositive=5 rowNegative=4 noNative=true");
 }
}
