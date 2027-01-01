from pathlib import Path
import json,re,sys
MARK="P121_STAGE662_PAIR"
PAT=re.compile(r"(P121_STAGE662_PAIR(?:_SECOND)?) id=(\d+) n=(\d+) exact=true shadowed=(\d+) skipped=(\d+) secondary=(true|false)")
def read(lines,enabled):
    maxima={MARK:{},MARK+"_SECOND":{}}
    counts={label:0 for label in maxima}
    for line in lines:
        if MARK not in line: continue
        row=PAT.fullmatch(line)
        assert row,("bad serialized native marker",line)
        label,i,n,shadowed,skipped,mode=row.groups()
        i,n,shadowed,skipped=map(int,(i,n,shadowed,skipped))
        assert (mode=="true")==enabled and (enabled or label==MARK),line
        assert i>0 and n>0 and (n<=4 or n%4096==0),line
        prev,old_shadow,_=maxima[label].get(i,(0,0,0))
        expected=prev+1 if prev<4 else 4096 if prev==4 else prev+4096
        assert n==expected,("missing, duplicate, reordered marker",prev,line)
        assert min(n,4)+n//4096<=shadowed<=n and 1<=shadowed-old_shadow<=n-prev,line
        assert skipped==2*(n-shadowed),line
        if not enabled: assert shadowed==min(n,4)+n//4096,line
        maxima[label][i]=(n,shadowed,skipped)
        counts[label]+=1
    for i,(n,shadowed,skipped) in maxima[MARK+"_SECOND"].items():
        assert i in maxima[MARK],("secondary marker without total marker",i)
        total_n,total_shadow,total_skipped=maxima[MARK][i]
        # Last subordinate sample may be after the last total sample by <=4095 hits.
        assert n<=total_n+4095 and shadowed<=total_shadow+4095 and skipped<=total_skipped+8190
    return {label:{"anchors":len(rows),"shadowRecords":counts[label],
                   "minimumHits":sum(n for n,_,_ in rows.values()),
                   "minimumShadowed":sum(s for _,s,_ in rows.values()),
                   "minimumMapGetsAvoided":sum(k for _,_,k in rows.values())}
            for label,rows in maxima.items()}
def selftest():
    def row(label,n,s,enabled):
        return f"{label} id=7 n={n} exact=true shadowed={s} skipped={2*(n-s)} secondary={str(enabled).lower()}"
    total=[row(MARK,n,min(n,4)+n//4096,False) for n in (1,2,3,4,4096)]
    assert read(total,False)[MARK]["minimumMapGetsAvoided"]==8182
    total_on=[row(MARK,n,s,True) for n,s in ((1,1),(2,2),(3,3),(4,4),(4096,9),(8192,10))]
    secondary=[row(MARK+"_SECOND",n,min(n,4)+n//4096,True) for n in (1,2,3,4,4096)]
    assert read(total_on+secondary,True)[MARK+"_SECOND"]["minimumMapGetsAvoided"]==8182
    for rows,enabled in ((total,True),(total+[total[0]],False),([total[1]],False),
                         ([total[0]+" trailing"],False),([total[0].replace("skipped=0","skipped=2")],False),
                         (secondary,True),(total+[secondary[0]],False)):
        try:read(rows,enabled)
        except AssertionError: pass
        else:raise AssertionError(("false admission",rows,enabled))
    print("P121_STAGE662_SECONDARY_ANALYZER_CONTRACT_PASS")
def main(root):
    out={}
    for mode in ("off","on"):
        out[mode]={}
        for phase,name in (("fresh","server.log"),("cold","cold-server.log")):
            p=root/mode/name
            assert p.is_file(),("actual log missing",p)
            out[mode][phase]=read(p.read_text(errors="replace").splitlines(),mode=="on")
    summary={"scope":"Per-process lower bounds across complete owner-world sampled prefixes; no CPU or wall gain claimed",**out}
    print("P121_STAGE662_SECONDARY_ACTUAL",json.dumps(summary,sort_keys=True))
    (root/"secondary-hot-pair-actual.json").write_text(json.dumps(summary,indent=2,sort_keys=True))
    for mode in ("off","on"):assert out[mode]["fresh"][MARK]["minimumMapGetsAvoided"]>0
    assert out["on"]["fresh"][MARK+"_SECOND"]["minimumMapGetsAvoided"]>0,("no actual additional identity map avoidance witness",out)
if __name__=="__main__":
    if sys.argv[1:]==["--selftest"]:selftest()
    else:main(Path(sys.argv[1]))
