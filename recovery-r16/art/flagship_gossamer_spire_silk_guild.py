"""Gossamer Spire Silk Guild: monumental static loom with hanging tapestry,
dye workshop, winding upper gallery, artisan room and secret pattern archive."""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_gossamer_spire_silk_guild"
CHESTS={
    (-24,1,7):("Gossamer Dyer's Box",[]),
    (24,1,8):("Gossamer Spindle Keeper",[]),
    (0,15,-9):("Gossamer Master Pattern",[]),
    (-3,27,17):("Gossamer High Weavers",[]),
    (0,-5,9):("Gossamer Secret Thread Ledger",[]),
}
SPAWNERS={}
VIOLET="purple_terracotta"; ROSE="pink_terracotta"; BLACK="blackstone"; PALE="calcite"; GOLDGLASS="yellow_stained_glass"; COP="cut_copper"
def gossamer_spire_silk_guild():
    v=Voxels(radius=61,low=-12,high=87)
    for cx,cz,r in ((-26,3,18),(26,4,19),(0,-18,20),(0,21,21)):
        for y in range(-5,1):v.octagon(cx,cz,y,y,r-(y+5)//3,'tuff')
        v.octagon(cx,cz,0,0,r-3,GARDEN)
    v.box(-32,0,-13,32,0,23,PALE)
    # Tall vertical loom: two unequal buttressed towers, deep ribs,
    # enormous frame and carved spindles. Every decorative course is solid.
    for cx,cz,h in ((-13,-8,50),(13,-8,58)):
        v.octagon(cx,cz,0,h,7,BLACK,5)
        v.octagon(cx,cz,1,h-1,4,AIR)
        for x,z in circle_points(cx,cz,6)[::4]:
            pillar(v,x,z,1,h,COLUMN,VIOLET)
            if z>=-14:v.box(x-1,7,z-1,x+1,h-5,z+1,VIOLET)
        for y in range(7,h,9):
            v.octagon(cx,cz,y,y,8,PALE,6)
            for x,z in circle_points(cx,cz,7)[::3]:v.set(x,y+1,z,COP)
        for y in range(h+1,h+11):
            rr=max(1,7-(y-h-1)//2)
            v.octagon(cx,cz,y,y,rr,VIOLET,max(0,rr-2))
        v.box(cx-2,h+9,cz-2,cx+2,h+10,cz+2,PALE)
        finial(v,cx,cz,h+10,GOLD)
    for y in (16,45,48,50):
        v.box(-15,y,-11,15,y+1,-5,WOOD if y==45 else PALE)
    for x in (-9,9):
        v.box(x-1,16,-11,x+1,48,-5,COP)
    # Enormous woven tapestry: curved fabric bands in individual
    # plum, rose, ivory and gold block colours, no actual cloth physics.
    for y in range(19,46):
        for x in range(-8,9):
            z=-7+round(2*math.sin((y-19)*.22+x*.32))
            edge=abs(x)>=7
            motif=abs(x)<=1 or abs((x%6)-3)==0 and y%6<=2
            m=GOLD if edge or y%8 in (0,1) else PALE if motif else ROSE if (x+y)%11<4 else VIOLET
            v.box(x,y,z-1,x,y,z+1,m)
            if y>19:
                zz=-7+round(2*math.sin((y-20)*.22+x*.32))
                v.box(x,y-1,min(z,zz),x,y,max(z,zz),m)
    for x in range(-8,9,2):v.column(x,-7,16,19,COP);v.set(x,15,-7,GOLD)
    # Tall central frame decorated with crossed thread/ribbon motifs.
    for side in (-1,1):
        for y in range(18,44):
            x=side*round(10+2*math.sin((y-18)*.19))
            v.box(x-1,y,-4,x+1,y,-3,PALE)
            if y%5==0:v.set(x,y,-2,GOLD);v.set(x,y,-3,GOLD)
        v.line((side*12,18,-3),(side*8,44,-3),COP,1)
    # Two flowing silk pennants sweep forward toward the guild court.
    # Static layered voxel sculpture, attached at the frame and ending
    # in a tasseled lower arch; not a claim of animation.
    for side in (-1,1):
        for y in range(25,46):
            x=side*round(6+3*math.sin((y-25)*.15))
            z=-3+round((45-y)*.34)
            v.box(x-2,y,z-1,x+2,y,z+1,ROSE)
            v.box(x-2,y,z-1,x-2,y,z+1,PALE);v.box(x+2,y,z,x+2,y,z+1,GOLD)
            if y>25:
                px=side*round(6+3*math.sin((y-26)*.15));pz=-3+round((46-y)*.34)
                v.box(min(x,px)-1,y-1,min(z,pz),max(x,px)+1,y,max(z,pz),ROSE)
        v.box(side*6-2,45,-8,side*6+2,46,-2,PALE)
    for cx in (-13,13):
        for y in range(10,46,5):
            for dx in (-2,2):v.box(cx+dx-1,y,-2,cx+dx+1,y+1,-1,PALE)
            v.box(cx-1,y+2,-2,cx+1,y+3,-1,ROSE)
    # Different ground wings: west dye-room, east spindle shop.
    for cx,cz,h in ((-24,8,9),(24,8,13)):
        v.box(cx-9,0,cz-6,cx+9,h,cz+8,BLACK if cx<0 else PALE)
        v.box(cx-7,1,cz-4,cx+7,h-1,cz+6,AIR)
        side=1 if cx<0 else -1
        fx=cx+side*9
        v.box(min(fx,fx-2*side),1,cz-2,max(fx,fx-2*side),4,cz+2,AIR)
        for x in (cx-9,cx,cx+9):
            for z in (cz-6,cz+8):pillar(v,x,z,1,h+1,COLUMN,VIOLET)
        for x in range(cx-6,cx+7,4):arch(v,x,2,cz+9,2,6,1,PALE,ROSE)
        v.box(cx-9,0,cz+8,cx+9,0,cz+11,CUT)
        v.box(cx-9,6,cz+9,cx+9,6,cz+11,VIOLET)
        v.box(cx-2,1,cz+8,cx+2,4,cz+10,AIR)
        for x in range(cx-11,cx+12):
            y=h+2+round((5 if cx<0 else 8)*(1-abs(x-cx)/11))
            v.box(x,y,cz-8,x,y,cz+10,VIOLET if cx<0 else ROSE)
            if x%3==0:v.box(x,y+1,cz-8,x,y+1,cz+10,PALE)
            v.box(x,h+1,cz-6,x,y-1,cz-6,BLACK if cx<0 else PALE)
        for x in (cx-5,cx+5):
            v.box(x-2,1,cz-3,x+2,1,cz-1,WOOD);v.set(x,2,cz-2,LANTERN)
            if cx<0:v.box(x-1,1,cz+2,x+1,2,cz+4,VIOLET)
            else:v.column(x,cz+3,1,4,COP);v.disk(x,cz+3,2,2,2,PALE)
    # Main pattern hall beneath the hanging tapestry. Raised hall connected
    # to the lower plaza by a continuous stair, with different work benches.
    v.box(-10,14,-16,10,14,-3,CUT)
    v.box(-10,15,-16,10,17,-3,AIR)
    for x in (-9,9):
        for z in (-15,-4):pillar(v,x,z,0,14,COLUMN,BLACK)
        v.box(x-1,15,-14,x+1,17,-11,BOOK)
    for z in range(11,-4,-1):
        y=11-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,14,-6,2,14,-3,CUT);v.box(-2,15,-6,2,17,-3,AIR)
    # Actual second-level exterior weavers gallery at y26, with a
    # freestanding curved stair tower joined to the loom frame.
    v.octagon(-12,10,0,26,6,BLACK,4)
    v.octagon(-12,10,1,25,4,AIR)
    v.box(-14,1,14,-10,5,16,AIR)
    supported_spiral(v,-12,10,0,26,4)
    cells=[(x,-4) for x in range(-4,5)]+[(4,z) for z in range(-3,5)]+[(x,4) for x in range(3,-5,-1)]+[(-4,z) for z in range(3,-4,-1)]
    for i,y in enumerate(range(0,27)):
        dx,dz=cells[i%len(cells)];v.box(-12+dx,y+1,10+dz,-12+dx,y+3,10+dz,AIR)
    v.box(-17,26,9,-7,26,16,CUT)
    v.box(-9,26,14,2,26,19,PALE)
    for x,z in ((-16,15),(-8,15),(1,18)):
        pillar(v,x,z,27,32,COLUMN,VIOLET)
    v.box(-18,33,8,2,33,20,ROSE)
    for x in range(-17,3,4):v.box(x,34,8,x,34,20,PALE)
    for x in (-8,-3):
        v.box(x-1,27,18,x+1,27,19,WOOD);v.set(x,28,18,LANTERN)
    # Secret archive beneath plaza: true descending road, dry room and
    # bookshelves for hidden patterns.
    v.box(-8,-8,4,8,-1,18,SLATE);v.box(-6,-5,6,6,-2,16,AIR)
    v.box(-6,-6,6,6,-6,16,CUT)
    for z in range(25,19,-1):
        y=z-25
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,15,2,-6,20,CUT);v.box(-2,-5,15,2,-2,20,AIR)
    for x in (-5,5):v.box(x,-5,8,x,-3,14,BOOK)
    for x,z in ((-32,21),(32,21),(-29,-18),(29,-18),(-10,24),(12,25)):
        v.column(x,z,0,6,LOG);v.disk(x,z,6,7,3,LEAF);v.disk(x,z,8,8,2,LEAF2)
    for z in range(25,19,-1):
        y=z-25
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    # Restore precise upper spiral clearance and first/last landing.
    for i,y in enumerate(range(0,27)):
        dx,dz=cells[i%len(cells)];v.box(-12+dx,y+1,10+dz,-12+dx,y+3,10+dz,AIR)
    for x in (-29,29):v.box(x-3,-4,-19,x+3,0,-12,STONE)
    v.box(-26,0,17,0,0,20,CUT);v.box(-26,1,17,0,3,20,AIR)
    v.box(-25,0,6,-23,0,17,CUT);v.box(-25,1,6,-23,3,17,AIR)
    for label,x,y,z in [('Guild entrance',5,1,23),('Dye workshop',-24,1,11),('Spindle showroom',24,1,12),('Pattern stair',0,1,11),('Master pattern hall',0,15,-12),('Spiral entry',-16,1,6),('High weave gallery',-3,27,16),('Secret descent',0,1,25),('Hidden archive',0,-5,14)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
