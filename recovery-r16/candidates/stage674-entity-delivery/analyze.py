#!/usr/bin/env python3
"""Read only Stage674 accepted native send rows; never interpret announcements as client terrain receipt."""
import argparse,collections,json,re
def parse(s):
    rows=[]
    for l in s.splitlines():
        p=l.find("P121_STAGE674_SEND ")
        if p<0:continue
        row=dict(x.split("=",1) for x in l[p+len("P121_STAGE674_SEND "):].split());rows.append(row)
    if not rows:return {"observed":False,"releaseAccepted":False}
    expect=list(range(1,len(rows)+1));got=[int(x["seq"]) for x in rows]
    if got!=expect:raise ValueError("incomplete or duplicated accepted-send trace")
    current={};stats=collections.Counter();arms=set();stop=[]
    for r in rows:
        kind=r["kind"];p=r.get("player")
        if kind=="LEVEL":
            current.pop(p,None);current[p]={}
        elif kind=="LEVEL_CHUNK":
            col=current.setdefault(p,{})
            req=r["request"]=="true";inline=r["inlineArm"]=="true";arms.add(inline)
            if inline and req:raise ValueError("full-inline arm emitted request-mode chunk")
            if req and int(r["subchunks"])!=0:raise ValueError("unexpected request-mode subchunk count")
            col[r["column"]]=r
            stats["requestAnnouncements" if req else "inlineAnnouncements"]+=1
        elif kind=="SUBCHUNK_PACKET":stats["observedSubchunkResponsePackets"]+=1
        elif kind=="ACTOR":
            stats["acceptedActorPackets"]+=1
            if r["nativeUsed"]=="false":stats["actorWithNativeUsedFalse"]+=1
            c=current.get(p,{}).get(r["column"])
            if c is None:
                if r["lastMode"]!="unknown":raise ValueError("actor claimed missing announcement")
                stats["actorWithoutObservedAnnouncement"]+=1
            else:
                mode="request" if c["request"]=="true" else "inline"
                if r["lastMode"]!=mode:raise ValueError("actor announcement mismatched")
                stats["actorAfter"+mode.title()+"Announcement"]+=1
                if mode=="request" and r["anyObservedSubResponseSinceAnnouncement"]=="false":
                    stats["actorAfterRequestBeforeAnyObservedSubResponse"]+=1
        elif kind=="ACTOR_UNKNOWN":stats["actorUnknownPosition"]+=1
        elif kind=="STOP":stop.append(r["reason"])
        else:raise ValueError("unknown Stage674 row kind")
    if len(arms)>1:raise ValueError("mixed A/B transport in single process")
    return {"observed":True,"rows":len(rows),"fullInlineArm":next(iter(arms),None),"counts":dict(stats),"stopReasons":stop,
            "scope":"Actual server session-queue acceptance order only. SubChunk responses may use other send path; no client receipt or renderer proof.",
            "releaseAccepted":False}
def test():
    s="""P121_STAGE674_SEND seq=1 kind=LEVEL player=P1
P121_STAGE674_SEND seq=2 kind=LEVEL_CHUNK player=P1 column=C1 request=true subchunks=0 bytes=200 inlineArm=false resend=false
P121_STAGE674_SEND seq=3 kind=ACTOR player=P1 actorType=actor column=C1 nativeUsed=true lastMode=request subchunks=0 anyObservedSubResponseSinceAnnouncement=false"""
    a=parse(s);assert a["counts"]["actorAfterRequestBeforeAnyObservedSubResponse"]==1
    try:parse(s.replace("seq=3","seq=4"));raise AssertionError("gap passed")
    except ValueError:pass
    try:parse(s.replace("inlineArm=false","inlineArm=true"));raise AssertionError("wrong mode passed")
    except ValueError:pass
    assert parse(s.replace("request=true subchunks=0 bytes=200 inlineArm=false","request=false subchunks=8 bytes=8000 inlineArm=true").replace("lastMode=request subchunks=0","lastMode=inline subchunks=8"))["counts"]["actorAfterInlineAnnouncement"]==1
    print("P121_STAGE674_ANALYZER_CONTRACT_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("log",nargs="?");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    if a.selftest:test()
    else:print(json.dumps(parse(open(a.log).read()),indent=2))
