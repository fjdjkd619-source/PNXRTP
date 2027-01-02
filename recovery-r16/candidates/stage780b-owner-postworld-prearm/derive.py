#!/usr/bin/env python3
import pathlib,sys,json,hashlib
source,proof,out=map(pathlib.Path,sys.argv[1:]);s=source.read_text();original=s
pr=json.loads(proof.read_text())
r=[
  [
    "import org.powernukkitx.level.Level;",
    "import org.powernukkitx.level.Level;\nimport org.powernukkitx.plugin.Plugin;"
  ],
  [
    "static final String METRICS_SHA=\"2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a\";",
    "static final String METRICS_SHA=\"@METRICS_SHA@\";"
  ],
  [
    "static final String MAIN_SHA=\"761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21\";",
    "static final String MAIN_SHA=\"@MAIN_SHA@\";\n    static final String BRIDGE_SHA=\"@BRIDGE_SHA@\";\n    static final String BRIDGE=\"org.powernukkitx.terra.probe.Stage780bPersistPrepareBridge\";\n    static final String GUARDED_ARTIFACT=\"c71984495f4f34253d1bcfb2858c163ba4988067cd4ad8bf6612e7eb72513f48\";"
  ],
  [
    "    static String markerText(Path p){return \"PNXRTP-STAGE779B-OWNER-PERSIST-v1\\n\"+p+\"\\n\"+OLD_ARTIFACT+\"\\n\"+METRICS_SHA+\"\\n\";}",
    "    static String expectedAdapter(){return System.getProperty(\"pnxterra.stage780b.adapterSHA\",\"\");}\n    static String markerText(Path p){return \"PNXRTP-STAGE780B-OWNER-PERSIST-v1\\n\"+p+\"\\n\"+OLD_ARTIFACT+\"\\n\"+GUARDED_ARTIFACT+\"\\n\"+METRICS_SHA+\"\\n\"+expectedAdapter()+\"\\n\";}"
  ],
  [
    "!java.util.Set.of(\"paired-on\",\"paired-off\").contains(p.getFileName().toString())||!marker(p.resolve(\".pnxterra-stage779-owner-persist\"),markerText(p)))return false;",
    "!java.util.Set.of(\"paired-on\",\"paired-off\").contains(p.getFileName().toString())||!expectedAdapter().matches(\"[0-9a-f]{64}\")||!marker(p.resolve(\".pnxterra-stage779-owner-persist\"),markerText(p)))return false;"
  ],
  [
    "!source(OwnerPersistence779.class).equals(adapter)||!source(OwnerPersistenceGuard779b.class).equals(adapter))return false;",
    "!source(OwnerPersistence779.class).equals(adapter)||!source(OwnerPersistenceGuard779b.class).equals(adapter)||!expectedAdapter().equals(sha(Files.newInputStream(adapter))))return false;"
  ],
  [
    "        Class<?> helper=Class.forName(HELPER,false,probe.getClassLoader());",
    "        Class<?> bridge=Class.forName(BRIDGE,false,probe.getClassLoader());\n        if(bridge.getClassLoader()!=probe.getClassLoader()||!origin(bridge,metrics,BRIDGE_SHA))return false;\n        Class<?> helper=Class.forName(HELPER,false,probe.getClassLoader());"
  ],
  [
    "    static boolean permit(Level level){",
    "    /** Existing exact POSTWORLD onEnable hook; hashes only before motion, never schedules. */\n    public static boolean prepare(Server server,Plugin plugin){\n        if(!OwnerPersistence779.ENABLED||done)return false;\n        try{\n            if(ready!=null)return refuse(\"duplicate-setup\");\n            if(server==null||plugin==null||plugin.getServer()!=server||!server.isPrimaryThread()||!plugin.isEnabled()||\n               server.getPluginManager().getPlugin(\"R16NetworkReadinessProbe\")!=plugin)return refuse(\"actual-setup-plugin\");\n            // Native default Level and generator accessors are field-only; no world load/attach.\n            Level level=server.getDefaultLevel();Path p=Path.of(\".\").toAbsolutePath().normalize();\n            if(level==null||level.getGenerator()==null||!sameOwner(server,level))return refuse(\"setup-default-level\");\n            if(level.isTickPhaseProfiling()||Files.exists(p.resolve(\".begin-native-motion\"),LinkOption.NOFOLLOW_LINKS))return refuse(\"late-setup\");\n            if(!exactLayout(p,plugin.getClass()))return refuse(\"layout-or-loader\");\n            if(server.getDefaultLevel()!=level||!sameOwner(server,level)||level.isTickPhaseProfiling()||Files.exists(p.resolve(\".begin-native-motion\"),LinkOption.NOFOLLOW_LINKS))return refuse(\"setup-raced\");\n            ready=new WeakReference<>(level);root=p;owner=Thread.currentThread();\n            long at=System.currentTimeMillis();int tick=server.getTick();\n            System.out.println(\"P121_STAGE780B_PREPARE_READY atMs=\"+at+\" serverTick=\"+tick+\" exactDefaultLevel=true\");\n            System.out.println(\"P121_STAGE779B_READY atMs=\"+at+\" serverTick=\"+tick+\" exact775b=true levelOwner=true\");\n            return true;\n        }catch(Exception|LinkageError failure){return refuse(\"setup-\"+failure.getClass().getSimpleName());}\n    }\n    static boolean permit(Level level){"
  ],
  [
    "            if(ready==null){\n                // Expensive exact image guard must run before actual motion and before native profiler arm.\n                Path p=Path.of(\".\").toAbsolutePath().normalize();\n                if(level.isTickPhaseProfiling()||Files.exists(p.resolve(\".begin-native-motion\"),LinkOption.NOFOLLOW_LINKS))return refuse(\"late-prearm\");\n                var plugin=server.getPluginManager().getPlugin(\"R16NetworkReadinessProbe\");\n                if(plugin==null||!plugin.isEnabled()||!exactLayout(p,plugin.getClass()))return refuse(\"layout-or-loader\");\n                if(level.isTickPhaseProfiling()||Files.exists(p.resolve(\".begin-native-motion\"),LinkOption.NOFOLLOW_LINKS))return refuse(\"prearm-raced\");\n                ready=new WeakReference<>(level);root=p;owner=Thread.currentThread();\n                System.out.println(\"P121_STAGE779B_READY atMs=\"+System.currentTimeMillis()+\" serverTick=\"+server.getTick()+\" exact775b=true levelOwner=true\");\n                return false;\n            }\n",
    "            if(ready==null)return refuse(\"postworld-prepare-missing\");\n"
  ],
  [
    "if(ready.get()!=level||owner!=Thread.currentThread())return refuse(\"level-or-owner-changed\");",
    "if(ready.get()!=level||owner!=Thread.currentThread()||server.getDefaultLevel()!=level)return refuse(\"level-or-owner-changed\");"
  ]
]
def substitute(v):
 for k in ('METRICS_SHA','MAIN_SHA','BRIDGE_SHA'):
  x=pr[k];assert len(x)==64 and all(c in '0123456789abcdef' for c in x);v=v.replace('@'+k+'@',x)
 return v
r=[(a,substitute(b)) for a,b in r]
for a,b in r:assert s.count(a)==1,a;s=s.replace(a,b,1)
back=s
for a,b in reversed(r):assert back.count(b)==1,b;back=back.replace(b,a,1)
assert back==original
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s)
print('P121_STAGE780B_GUARD_SOURCE_INVERSE exact changes='+str(len(r))+' newSHA='+hashlib.sha256(s.encode()).hexdigest())
