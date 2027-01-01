"""Only actual native phase observations; no strict-release promotion here."""
from pathlib import Path
import json,re,collections
root=Path("pair-evidence")
phase_re=re.compile(r"P121_PACK_BOOT_PHASE scope=(\S+) phase=(\S+) wallNs=(\d+) cpuNs=(-?\d+)")
memo_re=re.compile(r"P121_GUARD_CHAIN_MEMO enabled=(true|false) calls=(\d+) hits=(\d+) bypass=(\d+) shadows=(\d+) slots=(\d+) maxChars=(\d+)")
phases=("construct","identity-before","platform-load","reach-before","pack-identity-before","native-initialization-event","reach-verify","identity-finish","publish-instance")
out={}
for mode in ("off","on"):
    out[mode]={}
    result=json.loads((root/mode/"result.json").read_text())
    for label,filename in (("Fresh","server.log"),("Frontier","cold-server.log"),("Stationary","stationary-server.log")):
        s=(root/mode/filename).read_text(errors="replace")
        assert "P121_PACK_BOOT_TRACE_ERROR" not in s and "P121_PACK_BOOT_STACK " not in s
        assert "Stage622 guard memo exact mismatch" not in s
        by_scope=collections.defaultdict(list);rows=[]
        for line in s.splitlines():
            if "P121_PACK_BOOT_PHASE " in line:
                m=phase_re.search(line);assert m,(mode,label,line)
                scope,phase,wall,cpu=m.groups();wall=int(wall);cpu=int(cpu)
                assert wall>0 and cpu>=-1
                by_scope[scope].append({"phase":phase,"wallMs":wall/1e6,"cpuMs":cpu/1e6 if cpu>=0 else None})
            if "P121_GUARD_CHAIN_MEMO " in line:
                m=memo_re.search(line);assert m,(mode,label,line)
                enabled,calls,hits,bypass,shadows,slots,maxchars=m.groups()
                assert (enabled=="true")== (mode=="on") and (int(slots),int(maxchars))==(128,16384)
                rows.append(dict(zip(("calls","hits","bypass","shadows"),map(int,(calls,hits,bypass,shadows)))))
        assert tuple(x["phase"] for x in by_scope["platform"])==phases,(mode,label,by_scope)
        assert any(x["phase"]=="identity-revalidate" for x in by_scope["revalidate"])
        assert rows,(mode,label,"native guard class never called")
        lower={k:max(r[k] for r in rows) for k in rows[0]}
        assert lower["calls"]>0
        if mode=="on":assert min(lower[k] for k in ("hits","bypass","shadows"))>0,(mode,label,lower)
        else:assert not any(lower[k] for k in ("hits","bypass","shadows")),(mode,label,lower)
        native=result["stationaryReconnect"]["nativeBoot"+label]
        out[mode][label]={"native":native,"phases":dict(by_scope),"guardLowerBounds":lower,"observedRows":len(rows)}
(root/"stage622-guard-startup-attribution.json").write_text(json.dumps(out,indent=2))
print("P121_STAGE622_GUARD_STARTUP_ATTRIBUTION",json.dumps(out,indent=2))
