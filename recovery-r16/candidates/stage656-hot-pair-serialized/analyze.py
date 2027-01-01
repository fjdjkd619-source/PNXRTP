from pathlib import Path
import json,re,sys

MARK="P121_STABLE_HOT_PAIR"
PAT=re.compile(r"P121_STABLE_HOT_PAIR id=(\d+) n=(\d+) exact=true skipped=(\d+)")
def read(lines,mode):
    maxima={}
    records=0
    for line in lines:
        if MARK not in line: continue
        row=PAT.fullmatch(line)
        assert row,("malformed actual hot-pair witness",line)
        i,n,skipped=map(int,row.groups())
        assert i>0 and n>0 and (n<=4 or n%4096==0),line
        count=min(n,4)+n//4096
        assert skipped==2*(n-count),line
        previous=maxima.get(i,(0,0))[0]
        expected=previous+1 if previous<4 else 4096 if previous==4 else previous+4096
        assert n==expected,("missing, duplicate or reordered shadow sample",i,previous,n,expected)
        assert mode=="on",("unexpected actual baseline marker",line)
        maxima[i]=(n,skipped)
        records+=1
    return {"anchors":len(maxima),"shadowRecords":records,"minimumHits":sum(n for n,_ in maxima.values()),
            "minimumMapGetsAvoided":sum(s for _,s in maxima.values())}

def selftest():
    valid=[f"{MARK} id=7 n={n} exact=true skipped={2*(n-min(n,4)-n//4096)}" for n in (1,2,3,4,4096)]
    assert read(valid,"on")=={"anchors":1,"shadowRecords":5,"minimumHits":4096,"minimumMapGetsAvoided":8182}
    assert read(["unrelated"],"off")["anchors"]==0
    for rows,mode in ((valid,"off"),([valid[0]+" trailing"],"on"),
                      ([valid[0].replace(" id=7"," id=Jan 01 log")],"on"),
                      ([valid[0],valid[2]],"on"),([valid[0],valid[0]],"on"),
                      ([valid[0].replace("skipped=0","skipped=2")],"on")):
        try:read(rows,mode)
        except AssertionError:pass
        else:raise AssertionError(("false admission",rows,mode))
    print("P121_STAGE656_HOT_PAIR_ANALYZER_CONTRACT_PASS")
def main(root):
    totals={}
    for mode in ("off","on"):
        totals[mode]={}
        for phase,name in (("fresh","server.log"),("cold","cold-server.log")):
            p=root/mode/name
            assert p.is_file(),("actual log missing",p)
            totals[mode][phase]=read(p.read_text(errors="replace").splitlines(),mode)
    out={"scope":"Per-process lower bounds across complete owner-world sampled prefixes; no CPU or wall gain claimed",**totals}
    print("P121_STAGE656_HOT_PAIR_ACTUAL",json.dumps(out,sort_keys=True))
    (root/"hot-pair-serialized-actual.json").write_text(json.dumps(out,indent=2,sort_keys=True))
    assert totals["on"]["fresh"]["minimumMapGetsAvoided"]>0 and totals["on"]["fresh"]["shadowRecords"]>0,("actual candidate skip witness absent",totals)
    assert all(totals["off"][phase]["anchors"]==0 for phase in ("fresh","cold"))
if __name__=="__main__":
    if len(sys.argv)==2 and sys.argv[1]=="--selftest":selftest()
    else:main(Path(sys.argv[1]))
