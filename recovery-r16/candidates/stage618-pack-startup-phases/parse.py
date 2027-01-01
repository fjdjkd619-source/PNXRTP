"""Extract actual startup phase observations, no speed/release claim."""
from pathlib import Path
import collections,json,re

root=Path("pair-evidence")
phases=("construct","identity-before","platform-load","reach-before","pack-identity-before",
        "native-initialization-event","reach-verify","identity-finish","publish-instance")
addon=("reach-before","identity-before","native-load-addons","reach-verify","identity-verify")
phase_re=re.compile(r"P121_PACK_BOOT_PHASE scope=(\S+) phase=(\S+) wallNs=(\d+) cpuNs=(-?\d+)")
stack_re=re.compile(r"P121_PACK_BOOT_STACK scope=(\S+) phase=(\S+) count=(\d+) stack=(\S+)")
footer_re=re.compile(r"P121_PACK_BOOT_SAMPLER scope=(\S+) enabled=(true|false) captured=(-?\d+) discarded=(-?\d+) error=(\S+)")
categories={
    "yaml": ("snakeyaml","org.yaml."),
    "config-type-loading": ("tectonic",),
    "script-parsing": ("terrascript",),
    "expression-parsing": ("paralithic",),
    "native-terra": ("com.dfsek.terra",),
    "identity-and-disk": ("GenerationInputFingerprint", "LoadedGenerationInputs", "PinnedPackReach", "java.nio.file", "sun.nio.fs", "MessageDigest"),
    "jar-and-class-loading": ("ClassLoader","java.util.jar", "java.util.zip"),
}
out={}
for mode in ("off","on"):
    result=json.loads((root/mode/"result.json").read_text())
    out[mode]={}
    for label,filename in (("Fresh","server.log"),("Frontier","cold-server.log"),("Stationary","stationary-server.log")):
        text=(root/mode/filename).read_text(errors="replace")
        assert "P121_PACK_BOOT_TRACE_ERROR" not in text, (mode,label)
        by_scope=collections.defaultdict(list)
        stacks=[]
        footers=[]
        for line in text.splitlines():
            if "P121_PACK_BOOT_PHASE " in line:
                m=phase_re.search(line); assert m,(mode,label,line)
                scope,phase,wall,cpu=m.groups()
                wall=int(wall);cpu=int(cpu)
                assert wall>0 and cpu>=-1,(mode,label,line)
                by_scope[scope].append({"phase":phase,"wallMs":wall/1e6,"cpuMs":cpu/1e6 if cpu>=0 else None})
            elif "P121_PACK_BOOT_STACK " in line:
                m=stack_re.search(line); assert m,(mode,label,line)
                scope,phase,count,stack=m.groups()
                assert scope=="platform" and phase in phases and int(count)>0
                stacks.append({"phase":phase,"count":int(count),"stack":stack})
            elif "P121_PACK_BOOT_SAMPLER " in line:
                m=footer_re.search(line); assert m,(mode,label,line)
                scope,enabled,captured,discarded,error=m.groups()
                captured=int(captured);discarded=int(discarded)
                assert error=="none" and 0<=captured+discarded<=1024 and captured>=0 and discarded>=0,line
                assert (enabled=="true")== (mode=="on" and scope=="platform"),line
                footers.append({"scope":scope,"captured":captured,"discarded":discarded,"enabled":enabled})
        assert list(row["phase"] for row in by_scope["platform"])==list(phases),(mode,label,by_scope)
        # Native addon phase timing must be direct, never a reconstructed event
        # estimate. Preserve one actual addon-load call per startup.
        assert list(row["phase"] for row in by_scope["addons"])==list(addon),(mode,label,by_scope)
        assert any(row["phase"]=="identity-revalidate" for row in by_scope["revalidate"]),(mode,label,by_scope)
        assert len([r for r in footers if r["scope"]=="platform"])==1
        assert len([r for r in footers if r["scope"]=="addons"])==1
        native=result["stationaryReconnect"]["nativeBoot"+label]
        total=sum(r["count"] for r in stacks)
        sf=next(r for r in footers if r["scope"]=="platform")
        assert total==sf["captured"],(mode,label,total,sf)
        if mode=="on":
            assert total>0 and any("com.dfsek.terra." in r["stack"] for r in stacks), (mode,label,"no actual Terra stack")
        else:
            assert not stacks and total==0,(mode,label,"control sampled")
        # These category counts deliberately overlap; no exclusive causal or
        # CPU-share estimate is inferred from stack wall observations.
        overlap={category:sum(r["count"] for r in stacks if any(x in r["stack"] for x in needles))
                 for category,needles in categories.items()}
        top_by_phase={}
        for phase in phases:
            top_by_phase[phase]=sorted((r for r in stacks if r["phase"]==phase),
                                      key=lambda row:(-row["count"],row["stack"]))[:3]
        out[mode][label]={"native":native,"phases":dict(by_scope),"stackObservations":total,
                         "categoriesOverlap":overlap,"topByPhase":top_by_phase,"sampler":sf}
(root/"pack-startup-phase-attribution.json").write_text(json.dumps(out,indent=2))
# Full stack distributions remain in the artifact's original server logs.
print("P121_STAGE618_PACK_BOOT_ATTRIBUTION",json.dumps(out,indent=2))
