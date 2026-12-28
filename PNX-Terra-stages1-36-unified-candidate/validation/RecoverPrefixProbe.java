import java.nio.file.*;
import java.util.*;
import java.security.*;
import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;
import java.time.Duration;
import org.powernukkitx.terra.crosschunk.journal.PlacementJournal;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
/** Internal fixture consumer; NEVER use on live WALs. Writes restricted to a fresh, test-created prefixed directory. */
public class RecoverPrefixProbe {
  static PlacementJournal open(Path wal)throws Exception{
    return openMode(wal,Boolean.getBoolean("pnxterra.probe.groupDerived"));
  }
  static PlacementJournal openMode(Path wal, boolean grouped)throws Exception{
    var ctor=PlacementJournal.class.getDeclaredConstructor(Path.class,boolean.class);ctor.setAccessible(true);
    try{return ctor.newInstance(wal,grouped);}catch(java.lang.reflect.InvocationTargetException x){
        if(x.getCause() instanceof Exception e)throw e;if(x.getCause() instanceof Error e)throw e;throw x;
    }
  }
  static String sha(Path p)throws Exception{
    var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];int n;while((n=in.read(b))>=0)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());
  }
  public static void main(String[] args)throws Exception{
    if(args.length!=6)throw new IllegalArgumentException("dir records prefixBytes prefixSHA tailBytes tailSHA|-bad-");
    Path dir=Path.of(args[0]).toRealPath();Path wal=dir.resolve("fixture.pnxterra.wal");
    if(!dir.getFileName().toString().startsWith("copied-wal-")||!Files.isRegularFile(wal,LinkOption.NOFOLLOW_LINKS)||
       !Files.readString(dir.resolve("fixture-marker")).equals("isolated-prefix-probe-v1\n"+dir+"\n"))throw new IllegalArgumentException("fresh test folder required");
    long events=Long.parseLong(args[1]),size=Long.parseLong(args[2]),cut=Long.parseLong(args[4]);
    if(Files.size(wal)>4L*1024*1024||Files.size(wal)!=size+cut)throw new IllegalArgumentException("bounded fixture size mismatch");
    if(args[5].equals("-bad-")){
      String initial=sha(wal);try(var j=open(wal)){throw new AssertionError("complete corrupt frame accepted");}
      catch(java.io.IOException expected){if(!expected.getMessage().contains("CRC32C mismatch"))throw expected;}
      if(!sha(wal).equals(initial))throw new AssertionError("interior damage incorrectly truncated");
      System.out.println("PASS interior CRC corruption rejected without mutating WAL");return;
    }
    boolean append=Boolean.getBoolean("pnxterra.probe.exerciseLiveAppend");
    var controlPos=new ChunkPos(-72190,81367);String controlWorld="isolated-migration-control";
    boolean profile=Boolean.getBoolean("pnxterra.probe.profileForce");
    try(var r=profile?new Recording():null){
    if(r!=null){r.enable("jdk.FileForce").withThreshold(Duration.ZERO);r.setMaxSize(16*1024*1024L);r.start();}
    long begin=System.nanoTime();
    try(var j=open(wal)){
      long totalOpenMillis=(System.nanoTime()-begin)/1000000;
      if(Boolean.getBoolean("pnxterra.probe.pauseAfterOpen")){Files.writeString(dir.resolve("ready-from-process"),"open");Thread.sleep(15000);}
      var st=j.stats();
      if(st.eventCount()!=events||st.lastSequence()!=events||st.walBytes()!=size||st.recoveredTailBytes()!=cut||!sha(wal).equals(args[3]))throw new AssertionError("recovery mismatch: "+st);
      if(cut>0){try(var files=Files.list(dir)){
        var a=files.filter(p->p.getFileName().toString().startsWith("fixture.pnxterra.wal.torn-")).toList();
        if(a.size()!=1||Files.size(a.get(0))!=cut||!sha(a.get(0)).equals(args[5]))throw new AssertionError("wrong preserved tail");}}
      System.out.printf("PASS retained=%d events=%d sequence=%d tornBytes=%d recoveryMillis=%d totalOpenMillis=%d%n",size,events,st.lastSequence(),cut,st.recoveryDurationNanos()/1000000,totalOpenMillis);
      if(append){
        try(var live=new Recording()){
          live.enable("jdk.FileForce").withThreshold(Duration.ZERO);live.start();
          if(j.appendAnchorStarted(controlWorld,controlPos)!=events+1||!j.isAnchorStarted(controlWorld,controlPos))
            throw new AssertionError("post-publication append or lookup failed");
          live.stop();Path f=dir.resolve("live-append.jfr");live.dump(f);int walForce=0,readyForces=0;
          try(var rec=new RecordingFile(f)){while(rec.hasMoreEvents()){var ev=rec.readEvent();
            if(!ev.getEventType().getName().equals("jdk.FileForce"))continue;
            String name=ev.getString("path");if(name!=null&&Path.of(name).equals(wal))walForce++;
            if(name!=null&&name.contains(".indexes/.ready/"))readyForces++;}}
          if(walForce<1||readyForces<2)throw new AssertionError("post-publish durability bypass: "+walForce+"/"+readyForces);
          System.out.printf("PASS live append forced authoritative WAL=%d and ordinary published derived files/dirs=%d%n",walForce,readyForces);
        }
      }
    }
    if(append){
      try(var normal=openMode(wal,false)){
        if(normal.stats().lastSequence()!=events+1||!normal.isAnchorStarted(controlWorld,controlPos))throw new AssertionError("normal reopen failed to recover grouped-to-live append");
      }
      System.out.println("PASS ordinary ungated reopen recovered extra live record and discarded experimental indexes");
    }
    if(r!=null){
      r.stop();Path out=dir.resolve("file-force.jfr");r.dump(out);
      long derived=0,other=0,spent=0;
      try(var ev=new RecordingFile(out)){
        while(ev.hasMoreEvents()){var e=ev.readEvent();if(!e.getEventType().getName().equals("jdk.FileForce"))continue;
          String file=e.getString("path");if(file!=null&&file.contains(".indexes"))derived++;else other++;
          spent+=e.getDuration().toNanos();}
      }
      if(derived==0)throw new AssertionError("no derived FileForce events observed");
      System.out.printf("JFR FileForce derived=%d other=%d summedMillis=%d%n",derived,other,spent/1000000);
    }}
  }
}
