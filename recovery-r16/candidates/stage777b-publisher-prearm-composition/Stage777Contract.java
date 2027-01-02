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
  need(!Stage777PublisherProbe.prepare(null,null)&&!Stage777PublisherProbe.begin(null),"null cannot trigger");
  if(args[0].equals("off")){need(!Stage777PublisherProbe.ENABLED,"default OFF");System.out.println("P121_STAGE777_DEFAULT_OFF_PASS");return;}
  need(Stage777PublisherProbe.ENABLED&&!Stage777PublisherProbe.State.layoutChecked,"explicit flag alone cannot arm");arithmetic();
  need(Stage777PublisherProbe.flags(),"exact shared diagnostic flags");
  for(String flag:new String[]{"pnxterra.stage771.prearmTrace","pnxterra.stage763.ownerPhaseProfile","pnxterra.stage712.verifyMirror","pnxterra.stage712.verifyTrace"}){String v=System.getProperty(flag);System.setProperty(flag,Boolean.toString(!Boolean.parseBoolean(v)));need(!Stage777PublisherProbe.flags(),"wrong flag "+flag);System.setProperty(flag,v);}
  need(Stage777PublisherProbe.flags(),"restored flags");
  Class<?> pcm=Class.forName("org.powernukkitx.level.PlayerChunkManager",false,Stage777Contract.class.getClassLoader());
  pcm.getDeclaredMethod("tick");pcm.getDeclaredMethod("stage777Dispatch");pcm.getDeclaredMethod("stage777Active");
  need(Stage777PublisherProbe.classHash(pcm,Stage777PublisherProbe.PCM),"candidate PCM actual image");
  need(pcm.getClassLoader()==Stage777PublisherProbe.class.getClassLoader()&&Stage777PublisherProbe.image(pcm).equals(Stage777PublisherProbe.image(Stage777PublisherProbe.class)),"same engine loader and source");
  Path root=Path.of(".").toAbsolutePath().normalize(),source=Stage777PublisherProbe.image(pcm);
  need(Stage777PublisherProbe.validLayout(root,source),"exact layout");
  need(Stage777PublisherProbe.classAt("org.powernukkitx.network.process.handler.LoginHandler","04d9c82899ae8f154f4d38490c0d08fe46bbf67463f9b299125dc11bb220bb57",pcm.getClassLoader(),source),"actual local trace image");
  need(Stage777PublisherProbe.classHash(org.powernukkitx.Player.class,"3a008aee2a97e1d9bf4762e925fff0ff64a1e74cb2b880b432c395488451dadc")&&Stage777PublisherProbe.classHash(org.powernukkitx.Server.class,"e75f7f2b60289ef28a2fbcbd5b3b013c1241aa2909f2f50a3a887c297a701518"),"actual local UUID images");
  Path metrics=root.resolve("plugins/NetworkReadinessProbe.jar");
  try(var loader=new java.net.URLClassLoader(new java.net.URL[]{metrics.toUri().toURL()},pcm.getClassLoader())){
    Class<?> c=Class.forName("org.powernukkitx.terra.probe.R16NetworkReadinessProbe",false,loader);
    need(c.getClassLoader()==loader&&Stage777PublisherProbe.image(c).equals(metrics)&&Stage777PublisherProbe.classHash(c,Stage777PublisherProbe.METRICS_CLASS),"actual separate metrics image/loader");
    c.getDeclaredMethod("onEnable");
    need(Stage777PublisherProbe.class.getDeclaredMethod("prepare",org.powernukkitx.Server.class,org.powernukkitx.plugin.Plugin.class).getReturnType()==boolean.class,"exact prepare link descriptor");
    need(Class.forName("org.powernukkitx.plugin.Plugin",false,loader)==org.powernukkitx.plugin.Plugin.class,"shared core Plugin identity");
  }
  need(Stage777PublisherProbe.ADAPTER.equals(Stage777PublisherProbe.canonicalEntries(root.resolve("plugins/PNX-Terra-1.0.0.jar"))),"full adapter payload class match");
  need(!Stage777PublisherProbe.ADAPTER.equals(Stage777PublisherProbe.canonicalEntries(metrics)),"wrong adapter payload");
  Path marker=root.resolve(".pnxterra-stage777-publisher");byte[] bytes=Files.readAllBytes(marker);
  Files.delete(marker);need(!Stage777PublisherProbe.validLayout(root,source),"absent marker");
  Files.writeString(marker,"wrong marker\n");need(!Stage777PublisherProbe.validLayout(root,source),"wrong marker");
  Files.delete(marker);Files.createSymbolicLink(marker,root.resolve(".pnxterra-nexuz-bench"));need(!Stage777PublisherProbe.validLayout(root,source),"symlink marker");
  Files.delete(marker);Files.write(marker,bytes);
  String engine=System.getProperty("pnxterra.stage777.engineSHA");System.setProperty("pnxterra.stage777.engineSHA","0".repeat(64));need(!Stage777PublisherProbe.validLayout(root,source),"wrong image binding");System.setProperty("pnxterra.stage777.engineSHA",engine);
  String adapter=System.getProperty("pnxterra.stage777.adapterSHA");System.setProperty("pnxterra.stage777.adapterSHA","0".repeat(64));need(!Stage777PublisherProbe.validLayout(root,source),"wrong adapter binding");System.setProperty("pnxterra.stage777.adapterSHA",adapter);
  need(!Stage777PublisherProbe.validLayout(root.getParent(),source),"wrong fixture root");need(Stage777PublisherProbe.validLayout(root,source),"restored marker");
  System.out.println("P121_STAGE777B_BUILD_CONTRACT_PASS rawClone=true actualCandidateLoader=true actualSplitMetricsLoader=true actualAdapterPayload=true flagsPositive=2 flagsNegative=4 layoutPositive=2 layoutNegative=6 rowPositive=5 rowNegative=4 noNative=true");
 }
}
