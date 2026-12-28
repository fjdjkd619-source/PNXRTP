"""Non-destructive, explicit clearance of authored supported walking routes.
No new supports or terrain policy: this only fills unwritten air on a path that
already has authored solid support and never removes architecture or extends its bounds."""
from collections import deque
from architecture import AIR

NON_SOLID={'air','water','flowing_water','lava','flowing_lava','pink_petals','lantern','bell','lightning_rod'}
def clear_supported_paths(v):
    original={(x,y,z):m for x,y,z,m in v.entries()}
    # Avoid assuming any support from a fictitious flat world. Native verifier
    # still checks actual solidity and two-block clearance on detached terrain.
    def support(p):
        m=original.get(p)
        return bool(m and m.split('[')[0] not in NON_SOLID)
    def passable(p):
        return original.get(p) in (None,'air')
    def walk(p):
        x,y,z=p
        return support((x,y-1,z)) and passable(p) and passable((x,y+1,z))
    goals={g[0]:tuple(g[1:]) for g in v.goals}
    start=next(iter(goals.values())); parents={}
    if walk(start):parents[start]=None
    q=deque(parents)
    while q:
        p=q.popleft();x,y,z=p
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            for dy in (0,-1,1):
                n=(x+dx,y+dy,z+dz)
                if n in parents or not walk(n):continue
                if dy==1 and not passable((x,y+2,z)):continue
                if dy==-1 and not passable((n[0],n[1]+2,n[2])):continue
                parents[n]=p;q.append(n)
    if not all(p in parents for p in goals.values()):
        return {'applied':False,'failed':[label for label,p in goals.items() if p not in parents],'added':0}
    needed=set()
    for g in goals.values():
        p=g
        while p is not None:
            x,y,z=p;needed.update((p,(x,y+1,z)))
            prev=parents[p]
            if prev is not None and prev[1]!=y:
                lower=prev if prev[1]<y else p
                needed.add((lower[0],lower[1]+2,lower[2]))
            p=prev
    bounds=v.bounds()
    for p in needed:
        assert passable(p), 'path would overwrite authored material'
        assert bounds[0]<=p[0]<=bounds[3] and bounds[1]<=p[1]<=bounds[4] and bounds[2]<=p[2]<=bounds[5], 'path escapes owned bounds'
    new=sorted(needed-original.keys())
    for p in new:v.set(*p,AIR)
    after={(x,y,z):m for x,y,z,m in v.entries()}
    assert all(after.get(p)==m for p,m in original.items())
    assert set(after)-set(original)==set(new) and all(after[p]=='air' for p in new)
    return {'applied':True,'failed':[],'added':len(new),'walkable_routes':len(goals),'explicit_path_cells':len(needed)}
