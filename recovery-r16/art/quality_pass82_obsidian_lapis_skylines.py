"""P82: monumental elevated fortress bridges and lapis palace crown."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
BLACK='blackstone';BRICKS='polished_blackstone_bricks';GILDED='gilded_blackstone';RUBY='red_stained_glass'


def protected_routes(v):
    """Snapshot exact old supported walking lanes and their bearings."""
    from collections import deque
    from terrain_clearance import NON_SOLID
    old={(x,y,z):m for x,y,z,m in v.entries()}
    def passable(p):return old.get(p) in (None,'air')
    def walk(p):
        x,y,z=p;m=old.get((x,y-1,z))
        return bool(m and m.split('[')[0] not in NON_SOLID) and passable(p) and passable((x,y+1,z))
    goals={g[0]:tuple(g[1:]) for g in v.goals};start=next(iter(goals.values()));parents={start:None};q=deque([start])
    while q:
        p=q.popleft();x,y,z=p
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            for dy in (0,-1,1):
                n=x+dx,y+dy,z+dz
                if n in parents or not walk(n):continue
                if dy==1 and not passable((x,y+2,z)):continue
                if dy==-1 and not passable((n[0],n[1]+2,n[2])):continue
                parents[n]=p;q.append(n)
    assert all(p in parents for p in goals.values())
    protected=set()
    for pos in goals.values():
        p=pos
        while p is not None:
            x,y,z=p
            protected.update(((x,y-1,z),p,(x,y+1,z)))
            prev=parents[p]
            if prev is not None and prev[1]!=y:
                lower=prev if prev[1]<y else p
                protected.add((lower[0],lower[1]+2,lower[2]))
            p=prev
    return {p:v.at(*p) for p in protected}
def restore(v,protected):
    for (x,y,z),mat in protected.items():v.a[y-v.low,z+v.radius,x+v.radius]=mat

def obsidian(v):
    protected=protected_routes(v)
    from flagship_obsidian_crown import CHESTS,SPAWNERS
    for x,y,z in set(CHESTS)|set(SPAWNERS):
        for dx in (-1,0,1):
            for dz in (-1,0,1):
                for dy in (-1,0,1):
                    q=(x+dx,y+dy,z+dz);protected[q]=v.at(*q)
    # Two tall, distinct rooted gothic watch keeps stand on the existing
    # forge and archive summits. No light added, no guard vault changed.
    for cx,base,top in ((-70,40,82),(70,32,73)):
        cz=8;r=9
        v.octagon(cx,cz,base,top,r,BRICKS,r-2)
        v.octagon(cx,cz,base+1,top-1,r-3,AIR)
        v.octagon(cx,cz,base,base,r,CUT)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,base+1,z),(x,top,z),SLATE,1)
            for y in range(base+8,top-8,11):
                v.box(x-1,y,z-1,x+1,y+5,z+1,RUBY)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,GILDED)
                v.box(x-2,y+6,z-2,x+2,y+6,z+2,IVORY)
        for y in (58,top):
            v.octagon(cx,cz,y,y,r+1,GILDED,r-1)
            v.octagon(cx,cz,y,y,r-2,CUT)
            if y<top:v.octagon(cx,cz,y+1,y+5,r-3,AIR)
        # Contrasting crowns: archive's angular Gothic needle, forge's
        # broad open crucible crown and crenellated copper ring.
        if cx<0:
            for y in range(top+1,top+17):
                rr=max(1,round(r*((top+17-y)/16)**.85))
                v.octagon(cx,cz,y,y,rr,BLACK,max(0,rr-2))
                if y%4==0:v.octagon(cx,cz,y,y,rr+1,GILDED,rr)
            v.column(cx,cz,top,top+17,GILDED)
        else:
            for x,z in circle_points(cx,cz,r)[::4]:
                v.line((x,top-5,z),(x,top+8,z),BRICKS,2)
                v.set(x,top+9,z,GILDED)
            v.octagon(cx,cz,top+3,top+3,8,COPPER,5)
            v.octagon(cx,cz,top+5,top+5,7,SLATE,5)
        v.box(cx-3,59,cz-4,cx-1,59,cz-2,WOOD);v.set(cx-2,60,cz-3,BOOK)
        v.box(cx-2,base+1,cz-r,cx+2,base+4,cz-r+3,AIR)
        ex,ez=supported_spiral(v,cx,cz,base,58,4)
        v.box(ex,59,ez,ex,61,ez,AIR)
        v.box(cx-2,58,cz-8,cx+2,58,cz-4,CUT);v.box(cx-2,59,cz-8,cx+2,61,cz-4,AIR)
        v.goal('West high black archive clockwork registry' if cx<0 else 'East high forge loading survey',cx,59,cz)
        # Ground and lower high tower doors maintain the distinct
        # original archive/forge corridor; lava-bearing floor untouched.
        v.box(cx-2,base,cz-r,cx+2,base,cz-4,CUT)
        v.box(cx-2,base+1,cz-r,cx+2,base+3,cz-4,AIR)
    # Both high bridge spans frame the great crown and its magical heart,
    # deliberately leave the arena center and lower routes untouched.
    for side in (-1,1):
        for i in range(37):
            x=side*(34+i);z=round(8*i/36)
            v.box(x,58,z-2,x,58,z+2,CUT);v.box(x,59,z-2,x,61,z+2,AIR)
            for dz in (-3,3):
                y=58-round(18*math.sin(math.pi*i/36))
                v.box(x,y-2,z+dz,x,y,z+dz,BRICKS)
                v.box(x,57,z+dz,x,59,z+dz,SLATE)
                if i%6==0:
                    v.column(x,z+dz,y,64,COLUMN)
                    v.box(x-1,64,z+dz-1,x+1,65,z+dz+1,GILDED)
            v.box(x,66,z-3,x,66,z+3,BLACK)
        # Massive Gothic supporting towers have external raked ribs
        # grounded beside, not inside, the original lower axis.
        for z in (-6,6):
            v.box(side*33-2,23,z-2,side*33+2,58,z+2,BRICKS)
            v.line((side*39,24,z),(side*34,58,z),SLATE,2)
            v.box(side*33-3,58,z-3,side*33+3,59,z+3,GILDED)
        v.goal('Western monumental high archive bridge' if side<0 else 'Eastern monumental high forge bridge',side*52,59,4)
    for cx,base in ((-70,40),(70,32)):
        ex,ez=supported_spiral(v,cx,8,base,58,4);v.box(ex,59,ez,ex,61,ez,AIR)

    # External western stair is independent of the protected lower map
    # gallery. It begins on the original western archive floor and lands
    # into the new high chamber just outside the original circulation.
    v.box(-81,40,12,-78,40,21,CUT);v.box(-81,41,12,-78,43,21,AIR)
    v.box(-81,40,12,-75,40,14,CUT);v.box(-81,41,12,-75,43,14,AIR)
    v.box(-81,40,20,-79,40,21,CUT)
    supported_stair(v,-80,20,-80,2,40,58,1,CUT)
    v.box(-80,58,1,-69,58,3,CUT);v.box(-80,59,1,-69,61,3,AIR)
    for z in (4,8,12,16,20):
        y=60-z;v.line((-80,y-4,z),(-80,y,z),COLUMN,1)
    supported_stair(v,-80,20,-80,2,40,58,1,CUT)
    v.box(-79,58,1,-69,58,3,CUT);v.box(-79,59,1,-69,61,3,AIR)
    for side in (-1,1):
        for z in (-1,5):
            v.line((side*43,41,z),(side*43,58,z),BRICKS,1)
    v.line((-67,53,4),(-62,53,4),BRICKS,1)
    restore(v,protected)

def lapis(v):
    protected=protected_routes(v)
    # The upper palace reads as a regal city rather than two tall
    # cylinders: two distinctly shaped elevated gardens wrap the towers
    # and connect by real upper arched bridge above the middle hall.
    for cx,deck in ((-16,46),(16,39)):
        cz=-25
        v.octagon(cx,cz,24,24,5,CUT);v.octagon(cx,cz,25,28,5,AIR)
        v.octagon(cx,cz,deck,deck,8,CUT);v.octagon(cx,cz,deck+1,deck+5,6,AIR)
        ex,ez=supported_spiral(v,cx,cz,24,deck,4)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        for x,z in ((cx-5,cz-4),(cx+5,cz-4),(cx-5,cz+4),(cx+5,cz+4)):
            v.box(x-1,deck+1,z-1,x+1,deck+1,z+1,GARDEN)
            v.column(x,z,deck+2,deck+5,LOG);v.disk(x,z,deck+5,deck+6,2,LEAF2)
        v.box(cx-2,deck+1,cz-4,cx+2,deck+1,cz-3,WOOD);v.set(cx,deck+2,cz-4,BOOK)
        v.box(cx-2,24,cz+5,cx+2,24,cz+8,CUT);v.box(cx-2,25,cz+5,cx+2,27,cz+8,AIR)
        v.goal('West high royal water garden court' if cx<0 else 'East high botanical sky gallery',cx,deck+1,cz)
    for x in range(-16,17):
        y=46-round((x+16)*7/32);z=-25
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for zz in (z-3,z+3):
            v.box(x,y,zz,x,y+1,zz,IVORY)
            if x%4==0:
                v.line((x,y-6,zz),(x,y,zz),PRISM,1)
                pillar(v,x,zz,y+2,y+5,COLUMN,TEAL)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL)
    v.goal('High lapis palace suspended garden avenue',0,43,-25)
    for cx,deck in ((-16,46),(16,39)):
        ex,ez=supported_spiral(v,cx,-25,24,deck,4);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    # Great side retaining arches now carry tall dry terraced gardens
    # and additional sculpted blue-white depth. All pools unchanged.
    for side in (-1,1):
        x=side*25
        for z in (-30,-24,-18):
            v.line((x+side*4,25,z),(x+side*2,36,z),PRISM,1)
            v.box(x+side*2,36,z-2,x+side*5,36,z+2,IVORY)
            for zz in (z-2,z+2):pillar(v,x+side*3,zz,37,42,COLUMN,TEAL)
            v.box(x+side*1,43,z-3,x+side*5,43,z+3,TEAL)

    restore(v,protected)
