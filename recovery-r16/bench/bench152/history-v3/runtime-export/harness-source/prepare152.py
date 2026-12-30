"""Build a fresh loopback-only 1.5.2 bench without editing accepted bench results."""
from pathlib import Path
import hashlib
import os
import shutil
import tarfile
import zipfile

base = Path("/workspace")
src = base / "bench-results"
variant = os.environ.get("BENCH_VARIANT", "")
assert variant in {"", "r16", "history-fixed"}
radius = 16 if variant == "r16" else 100
dst = base / ({"r16": "srv152r16", "history-fixed": "srv152history"}.get(variant, "srv152"))
out = base / "bench152" / variant
assert not dst.exists(), "Never overwrite a prior bench world"
out.mkdir(exist_ok=True)
dst.mkdir()
for name in ["powernukkitx.jar", "pnx.yml", "server.properties"]:
    shutil.copy2(src / name, dst / name)
with tarfile.open(src / "runtime-support.tar.gz") as tf:
    # The accepted 1.5.1 support bundle contains old plugin progress/config too.
    # They are not world data, and must not override the requested r100 geometry.
    members = [
        member for member in tf.getmembers()
        if not member.name.lstrip("./").startswith("plugins/PNXRTP")
    ]
    tf.extractall(dst, members=members, filter="data")
(dst / "plugins").mkdir(exist_ok=True)
for name in ["PNX-Terra-1.0.0-BENCH-ONLY.jar", "R16StructureRegistry.jar"]:
    shutil.copy2(src / name, dst / "plugins" / name)
jar = base / "bench152/PNXRTP-1.5.2.jar"
assert hashlib.sha256(jar.read_bytes()).hexdigest() == "1f8e7e044a2af067a5fba653b733d4f76e164a765b9cc82a811149fa3d9d85cc"
shutil.copy2(jar, dst / "plugins" / jar.name)
packs = dst / "plugins/PNX-Terra/packs"
assert not packs.exists(), "Support archive unexpectedly includes packs"
pack = packs / "OVERWORLD"
pack.mkdir(parents=True)
with zipfile.ZipFile(src / "OVERWORLD-r16-fixed.zip") as z:
    z.extractall(pack)
world = dst / "worlds/world"
world.mkdir(parents=True)
shutil.copy2(src / "world-config.json", world / "config.json")
props = (dst / "server.properties").read_text()
props = "\n".join(line for line in props.splitlines() if not line.startswith(("server-port=", "server-portv6=")))
(dst / "server.properties").write_text(props + "\nserver-port=27053\nserver-portv6=27054\n")
assert "  ip: 127.0.0.1" in (dst / "pnx.yml").read_text()
config = dst / "plugins/PNXRTP"
config.mkdir(exist_ok=True)
(config / "config.properties").write_text(
    f"generator.auto-start=false\ngenerator.radius={radius}\ngenerator.speed=1\n"
    "generator.max-pending=1\ngenerator.region.shape=circle\n"
    "generator.region.custom-center=true\ngenerator.region.center-x=0\n"
    "generator.region.center-z=0\ngenerator.world=world\n")
# Preserve the accepted probe and add read-only queue telemetry in a separate JAR.
probe = (src / "Probe.java").read_text()
probe = probe.replace('case "psnap"->', 'case "pmonitor"->monitor(a[0]);\n      case "psnap"->', 1)
probe = probe[:-2] + r'''
  Object field(Object obj,String name)throws Exception{
    var f=obj.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(obj);
  }
  java.io.PrintWriter telemetry;
  void event(String row){synchronized(this){telemetry.println(System.currentTimeMillis()+"\t"+row);telemetry.flush();}}
  void monitor(String phase)throws Exception{
    if(!phase.matches("[a-zA-Z0-9_-]+"))throw new IllegalArgumentException("phase");
    if(telemetry!=null)throw new IllegalStateException("already monitoring");
    telemetry=new java.io.PrintWriter("../bench152/telemetry-"+phase+".tsv");
    event("HEADER\tevent\tdata");
    Object plugin=getServer().getPluginManager().getPlugin("PNXRTP");
    Object queue=field(plugin,"generationQueue");
    Set<Object> seen=java.util.Collections.newSetFromMap(new IdentityHashMap<>());
    final String[] last={""};final int[] ticks={0};
    getServer().getScheduler().scheduleRepeatingTask(this,()->{
      try{
        Map<?,?> pending=(Map<?,?>)field(queue,"pending");
        for(var e:pending.entrySet()){
          Object value=e.getValue();if(!seen.add(value))continue;
          long key=((Number)e.getKey()).longValue();int x=(int)(key>>32),z=(int)key;
          Object checkpoint=field(value,"checkpoint");
          event("submit\t"+x+"\t"+z+"\t"+checkpoint);
          var future=(java.util.concurrent.CompletableFuture<?>)field(value,"future");
          future.whenComplete((ch,err)->{
            String state=ch instanceof IChunk c?c.getGenerationState()+"/"+c.getFinalizationState():"null";
            event("complete\t"+x+"\t"+z+"\t"+state+"\t"+(err==null?"OK":err));
          });
        }
        String m="generating="+field(plugin,"generating")+" pending="+pending.size()
          +" attempts="+field(plugin,"requestAttempts")+" accepted="+field(plugin,"acceptedRequests")
          +" finished="+field(plugin,"finishedQueueEntries")+" rejected="+field(plugin,"rejectedRequests")
          +" ring="+field(plugin,"ring")+" side="+field(plugin,"side")+" offset="+field(plugin,"offset");
        if(!m.equals(last[0])||++ticks[0]%100==0){event("metrics\t"+m);last[0]=m;}
      }catch(Throwable e){log("monitor failure="+e);}
    },1);
    log("monitor started "+phase);
  }
}
'''
if variant:
    probe = probe.replace("../bench152/telemetry-", f"../bench152/{variant}/telemetry-")
(out / "Probe.java").write_text(probe)
(out / "plugin.yml").write_text((src / "plugin.yml").read_text() + "  pmonitor: {description: read only queue monitor}\n")
print(f"PASS fresh server, fixed pack, pinned 1.5.2 JAR, r{radius}, loopback ports 27053/27054")
