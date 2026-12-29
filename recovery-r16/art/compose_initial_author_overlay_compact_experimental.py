#!/usr/bin/env python3
"""Experimental compact exact-guard INITIAL TEST overlay.
Separate entrypoint; the stable composer remains untouched. Requires native
compile/runtime witness and finite bounds admission before deployment.
"""
import argparse,json
from pathlib import Path
import compose_initial_author_overlay as base
from initial_overlay_guard_dispatch import check_materials,exact_partition,require
N6=base.N6;GEO=base.GEO;COVER=base.COVER;box_bounds=base.box_bounds

def mask_boxes(points):
    boxes=base.mask_boxes(points)
    exact_partition(points,boxes)
    return boxes

def guards(cells,mode,swim_cells=()):
    # Exact writes and one-cell shell around every explicitly cleared corridor.
    # No support insertion or fallback geometry. On natural candidates, every
    # ground-level column must bear immediately on approved geology.
    shell={tuple(p[i]+d[i] for i in range(3)) for p,m in cells.items() if m=="air"
           for d in N6 if tuple(p[i]+d[i] for i in range(3)) not in cells}
    points=set(cells)|shell
    low={p for p in points if p[1]<5};high=points-low
    feet={}
    for (x,y,z),m in cells.items():
        if m not in ("air","water") and y<=0:feet[x,z]=min(feet.get((x,z),y),y)
    bearing={(x,y-1,z) for (x,z),y in feet.items() if (x,y-1,z) not in cells}
    if mode=="dry_natural":require(bool(bearing),"natural alias lacks grounded columns")
    # Use direct support, never invent long foundations on unobserved terrain.
    # Wet geometry uses wet-compatible guards and is NEVER naturally attached.
    wet=mode=="wet_lab"
    excavation=mode=="excavation_lab"
    lines=["// Full exact preflight: all checks precede any physical or actor write.","str material=\"minecraft:air\";bool allowed=false;"];plans=[]
    if bearing:
        lines+=check_materials(mask_boxes(bearing),GEO,"bearing",plans)
    if excavation:
        lines+=check_materials(mask_boxes(points),("air",)+GEO+COVER,"excavation",plans)
    else:
        lines+=check_materials(mask_boxes(low),("air",)+GEO+COVER+(("water",) if wet else ()),"low",plans)
        lines+=check_materials(mask_boxes(high),("air","water") if wet else ("air",),"high",plans)
    wet_checks=set(swim_cells)
    if wet_checks:
        require(wet_checks.isdisjoint(cells),"swim route overlaps explicit write")
        lines+=check_materials(mask_boxes(wet_checks),("water",),"swim",plans)
    read=points|bearing|wet_checks
    return lines,dict(bounds=box_bounds(read),read_cells=len(read),shell_cells=len(shell),bearing_cells=len(bearing),wet_route_cells=len(wet_checks),
                      direct_bearing=True,added_support=0,mode=mode,exact_guard_plans=plans)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ("base","output","proof"):parser.add_argument(n,type=Path)
    parser.add_argument("--archive",type=Path)
    args=parser.parse_args()
    require(base.git_blob_sha1(Path(base.__file__).read_bytes())=="dbd6bae4e0d8820bed5e1128c70430cc5be72ebe","stable composer drift")
    require(base.sha((base.ART/"source_profiles.v1.json").read_bytes())=="1a61679e1ec4804e8b91b9482bd226be2a9d3408ff7c74c258ccb857af26ef11","experimental guard audit covers only the exact pinned staging profile manifest; use its immutable commit")
    base.guards=guards
    base.compose(args.base,args.output,args.proof,args.archive)
    (args.proof/"COMPACT_EXPERIMENT.json").write_text(json.dumps(dict(scope="Experimental guard serialization; native parser/runtime pending; exact static position and whitelist equivalence to stable e7eb03cc overlay",stableComposerBlob="dbd6bae4e0d8820bed5e1128c70430cc5be72ebe",authorProfiles=59,guardAudit="initial_overlay_guard_dispatch_audit.json"),indent=2)+"\n")
if __name__=="__main__":main()
