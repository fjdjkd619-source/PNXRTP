#!/usr/bin/env python3
"""Independent Stage670 attribution. Never converts an unsafe position into a pass."""
from pathlib import Path
import json,re,sys

NAMES={"R16FixtureA","R16FixtureB"}
def vec(s):
    if s=="null":return None
    v=tuple(map(float,s.split(",")))
    assert len(v)==3
    return v
def snapshot(s):
    if s=="null":return None
    q=s.split(",")
    assert len(q)==13, q
    def tri(v):
        assert v in {"true","false","unknown"},v
        return None if v=="unknown" else v=="true"
    return dict(minY=int(q[0]),maxY=int(q[1]),state=q[2],height=None if q[3]=="unknown" else int(q[3]),
        **dict(zip(("storage","init","complete","pending","lighting","available","discarded","ready","standable"),map(tri,q[4:]))))
def fields(line):
    out={}
    for token in line.split():
        k,v=token.split("=",1)
        assert k not in out
        out[k]=v
    return out
def parse(log):
    trace=[];native=[]
    for i,line in enumerate(log.splitlines()):
        if "P121_STAGE670 " in line:
            assert line.startswith("P121_STAGE670 "),("interleaved marker",i+1,line[:200])
            row=fields(line.removeprefix("P121_STAGE670 "))
            assert {"kind","seq","tid","atMs"}<=row.keys(),row
            row.update(line=i+1,seq=int(row["seq"]),tid=int(row["tid"]),atMs=int(row["atMs"]))
            if row["kind"]=="TRACE_ERROR": raise ValueError(f"native trace error: {row}")
            for k in ("input","current","cache"):
                if k in row:row[k]=vec(row[k])
            if "resultState" in row:row["result"]=vec(row["result"])
            for k in ("now","cached","inputState","resultState"):
                if k in row:row[k]=snapshot(row[k])
            if "highest" in row:row["highest"]=int(row["highest"])
            if "player" in row:
                assert row["player"] in NAMES,row
                for k in ("sent","threshold","gamemode"):row[k]=int(row[k])
                row["health"]=float(row["health"])
                for k in ("played","logged","spawned","setting","ready"):
                    assert row[k] in {"true","false"},row;row[k]=row[k]=="true"
                if row["kind"]=="AREA_RETURN":row["result"]=(row["result"]=="true")
            trace.append(row)
        if line.startswith("P121_SURVIVAL_STATE "):
            n=fields(line.removeprefix("P121_SURVIVAL_STATE "))
            n.update(line=i+1,atMs=int(n["atMs"]),pos=tuple(float(n[a]) for a in ("x","y","z")),health=float(n["health"]))
            native.append(n)
    assert len({r["seq"] for r in trace})==len(trace),"duplicate trace sequence"
    return trace,native

def below(v,state):
    return v is not None and state is not None and v[1]<state["minY"]
def premature(v,state):
    return v is not None and (state is None or state["ready"] is not True)
def exact_support(v,state):
    return v is not None and state is not None and state["ready"] is True and state["standable"] is True
def analyze(trace,native,names):
    players={}
    for n in names:
        rows=[r for r in trace if r.get("player")==n]
        ns=[r for r in native if r["name"]==n]
        resolution=[r for r in rows if r["kind"].startswith("RESOLVE_RETURN_")]
        first=[r for r in rows if r["kind"]=="FIRST_RETURN"]
        login=[r for r in rows if r["kind"].startswith("LOGIN_RETURN_") and r["logged"]]
        init=[r for r in rows if r["kind"]=="INIT_RETURN"]
        ready=[r for r in rows if r["kind"].startswith("READY_RETURN_") and r["ready"]]
        area=[r for r in rows if r["kind"]=="AREA_RETURN" and r["result"]]
        positive=[]
        for r in resolution:
            if below(r.get("result"),r.get("resultState")):positive.append({"reason":"resolved_below_dimension","row":r})
        for r in first:
            if below(r["current"],r["now"]):positive.append({"reason":"native_first_spawn_below_dimension","row":r})
        mutation=[]
        levels=[r for r in trace if r.get("livePlayer")==n and r["kind"].startswith("SAFE_RECURSIVE_")]
        for i,r in enumerate(levels):
            if r["kind"]!="SAFE_RECURSIVE_HIGHEST":continue
            later=next((x for x in levels[i+1:] if x["tid"]==r["tid"] and x["kind"] in {"SAFE_RECURSIVE_AFTER_SET_Y","SAFE_RECURSIVE_ENTRY","SAFE_RECURSIVE_HIGHEST"}),None)
            if later and later["kind"]=="SAFE_RECURSIVE_AFTER_SET_Y" and r["input"] and later["input"]:
                a,b=r["input"],later["input"]
                if a[0]==b[0] and a[2]==b[2] and a[1]!=b[1] and b[1]==r["highest"]:
                    mutation.append({"before":r,"after":later,"belowDimension":below(b,later["inputState"])})
        cached=[]
        for i,r in enumerate(resolution):
            # Return 1 is the pinned cache fast path, return 2 newly assigned cache.
            if r["kind"]!="RESOLVE_RETURN_2" or r["result"] is None:continue
            later=next((x for x in resolution[i+1:] if x["kind"]=="RESOLVE_RETURN_1" and x["result"]==r["result"]),None)
            if later and (below(r["result"],r["resultState"]) or premature(r["result"],r["resultState"])):
                cached.append({"initial":r,"reuse":later})
        data=[]
        for r in trace:
            if not r["kind"].startswith("SAFE_ZERO_RETURN_"): continue
            if r.get("caller")!="Server.newPlayerData" or r.get("result") is None:continue
            # Same native login thread and matching exact initial coords; no UUID logging.
            if any(l["tid"]==r["tid"] and l["line"]>r["line"] and l["current"]==r["result"] for l in init+login):
                data.append({"row":r,"belowDimension":below(r["result"],r["resultState"]),"premature":premature(r["result"],r["resultState"])})
        players[n]={"hasTrace":bool(rows),"login":login,"init":init,"areaTrue":area,"readyPackets":ready,"resolve":resolution,
            "firstNative":first,"firstSupportProven":[exact_support(r["current"],r["now"]) for r in first],
            "firstNativeSample":ns[0] if ns else None,"firstSampleAfterFirstSpawn":next((k for k in ns if first and k["line"]>=first[0]["line"]),None),
            "minimumNativeY":min((r["pos"][1] for r in ns),default=None),"minimumHealth":min((r["health"] for r in ns),default=None),
            "prematureAreaTrue":any(premature(r["current"],r["now"]) for r in area),
            "livePlayerSetYMutations":mutation,"unsafeOrPrematureCacheReuse":cached,"matchedNewPlayerData":data,"invalidPositionWitness":positive}
    level_returns=[r for r in trace if r["kind"].startswith("SAFE_ZERO_RETURN_") and r.get("caller")=="Server.newPlayerData"]
    return {"traceRows":len(trace),"nativeSamples":len(native),"players":players,
        "newPlayerDataNativeSafeSpawn":level_returns,
        "newPlayerDataBelowDimension":[r for r in level_returns if below(r["result"],r["resultState"])],
        "positiveInvalid":any(p["invalidPositionWitness"] for p in players.values()),
        "positiveLiveMutation":any(p["livePlayerSetYMutations"] for p in players.values()),
        "positivePrematureCache":any(p["unsafeOrPrematureCacheReuse"] for p in players.values())}

def actual(root):
    out={}
    for mode in ("off","on"):
        arm=root/mode
        r=json.loads((arm/"result.json").read_text())
        names=sorted(r["players"])
        assert names and set(names)<=NAMES
        data={}
        for phase,path in (("fresh","server.log"),("cold","cold-server.log")):
            t,n=parse((arm/path).read_text(errors="replace"))
            data[phase]=analyze(t,n,names)
        out[mode]={"seed":r["seed"],"dual":r["dual"],"functional":r["functionalPass"],"inventory":r["inventoryAcceptance"],"recovery":r["combinedRecoveryAcceptance"],"survival":r["survivalMotionGate"],**data}
    payload={"arms":out,"scope":"Read-only native diagnostic; no teleport, demand, readiness, inventory, terrain or policy edits. Nonreproduction inconclusive."}
    (root/"stage670-spawn-attribution.json").write_text(json.dumps(payload,indent=2))
    print("P121_STAGE670_ACTUAL",json.dumps(payload,separators=(",",":")))
    # A fully started native arm must produce real lifecycle evidence, even if it did not reproduce the bug.
    for arm in out.values():
        for phase in ("fresh","cold"):
            for p in arm[phase]["players"].values():
                if p["firstNativeSample"] is not None and p["minimumHealth"] is not None:
                    assert p["hasTrace"],"actual native sample without spawn trace"
    assert any(a["fresh"]["traceRows"] for a in out.values()),"no actual fresh spawn trace"

def selftest():
    s="-64,320,NEEDS_LIGHTING,-64,true,true,false,false,false,false,false,false,unknown"
    state=snapshot(s)
    assert state["minY"]==-64 and state["ready"] is False
    assert below((.5,-65,.5),state)
    assert not below((.5,65,.5),state)
    assert premature((.5,65,.5),state)
    assert not exact_support((.5,65,.5),state)
    safe=snapshot("-64,320,COMPLETE,67,true,true,true,false,true,true,false,true,true")
    assert exact_support((.5,67,.5),safe)
    p={"kind":"SAFE_RECURSIVE_HIGHEST","tid":7,"input":(.5,70,.5),"inputState":state,"highest":-65,"livePlayer":"R16FixtureA"}
    q={"kind":"SAFE_RECURSIVE_AFTER_SET_Y","tid":7,"input":(.5,-65,.5),"inputState":state,"livePlayer":"R16FixtureA"}
    assert analyze([p,q],[],["R16FixtureA"])["positiveLiveMutation"]
    assert not analyze([p,{**q,"tid":8}],[],["R16FixtureA"])["positiveLiveMutation"]
    assert not analyze([p,{**q,"input":(.5,71,.5)}],[],["R16FixtureA"])["positiveLiveMutation"]
    base={"player":"R16FixtureA","current":(.5,-65,.5),"now":state,"result":(.5,-65,.5),"resultState":state}
    c={**base,"kind":"RESOLVE_RETURN_2"}
    d={**base,"kind":"RESOLVE_RETURN_1"}
    assert analyze([c,d],[],["R16FixtureA"])["positivePrematureCache"]
    assert not analyze([c,{**d,"result":(.5,67,.5),"resultState":safe}],[],["R16FixtureA"])["positivePrematureCache"]
    print("P121_STAGE670_ANALYZER_CONTRACT_PASS")
if __name__=="__main__":
    selftest() if sys.argv[1]=="--selftest" else actual(Path(sys.argv[1]))
