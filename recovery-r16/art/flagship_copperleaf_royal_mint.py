"""Copperleaf Royal Mint: ornate guild courtyard and colossal coin-press
sculpture linked to workshops, upper counting gallery and hidden treasury."""
from architecture import *
ROOT="fantasy_copperleaf_royal_mint"
CHESTS={
    (-23,1,7):("Copperleaf Die Engraver",[]),
    (23,1,7):("Copperleaf Assayer",[]),
    (0,10,-10):("Copperleaf Royal Ledger",[]),
    (0,-5,9):("Copperleaf Sealed Bullion",[]),
}
SPAWNERS={}
COP="cut_copper"; PATINA="oxidized_copper"; GOLDGLASS="yellow_stained_glass"; BLACK="blackstone"; PALE="calcite"
def copperleaf_royal_mint():
    v=Voxels(radius=54,low=-12,high=60)
    # Symmetric ceremonial core with asymmetrical shaped workshop wings
    # and gardens, softened by rock ledges and irregular green skirts.
    for cx,cz,r in ((-24,0,18),(24,0,18),(0,-18,20),(0,18,18)):
        for y in range(-5,1):v.octagon(cx,cz,y,y,r-(y+5)//3,'tuff')
        v.octagon(cx,cz,0,0,r-3,GARDEN)
    v.box(-30,0,-15,30,0,20,CUT)
    mosaic(v,0,7,0,11,BLACK,COP)
    # Royal counting hall: carved vertical arcade beneath copper pediment,
    # separate tall towers, deep window reveals and split roof volumes.
    v.box(-12,0,-24,12,0,-6,STONE)
    v.box(-12,1,-24,12,18,-6,PALE);v.box(-10,1,-22,10,17,-8,AIR)
    v.box(-3,1,-8,3,5,-5,AIR)
    for x in (-11,-6,6,11):
        for z in (-25,-5):pillar(v,x,z,1,19,COLUMN,BLACK)
    for x in (-8,0,8):
        arch(v,x,2,-5,4,9,1,PALE,COP)
        if x:v.box(x-1,4,-6,x+1,8,-6,GOLDGLASS)
    v.box(-3,1,-6,3,5,-5,AIR)
    for x in range(-14,15):
        y=20+round(8*(1-abs(x)/14))
        v.box(x,y,-26,x,y+1,-4,PATINA)
        if x%4==0:v.box(x,y+2,-26,x,y+2,-4,COP)
        v.box(x,19,-24,x,y-1,-24,PALE);v.box(x,19,-6,x,y-1,-6,PALE)
    # Distinct offset stair turrets and decorative mint seals.
    for cx,cz,h in ((-14,-19,25),(14,-11,29)):
        v.octagon(cx,cz,0,h,5,BLACK,3);v.octagon(cx,cz,1,h-1,3,AIR)
        for y in (5,12,18,h):v.octagon(cx,cz,y,y,6,COP,4)
        for x,z in circle_points(cx,cz,4)[::4]:pillar(v,x,z,1,h,PALE,BLACK)
        for y in range(h+1,h+7):
            r=max(1,6-(y-h-1))
            v.octagon(cx,cz,y,y,r,PATINA,max(0,r-2))
        finial(v,cx,cz,h+7,GOLD)
    # Deep carved pilaster bays and stone/bronze cornices along the
    # counting hall's sides; narrow stained-glass wells articulate mass.
    for side in (-1,1):
        x=side*12
        for z in (-22,-16,-10):
            v.box(x,4,z-1,x,8,z+1,GOLDGLASS)
            v.box(x,12,z-1,x,16,z+1,GOLDGLASS)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,18,COLUMN,BLACK)
            for y in (3,9,11,17):v.box(min(x,x+2*side),y,z-2,max(x,x+2*side),y,z+2,COP)
        v.box(min(x,x+2*side),18,-24,max(x,x+2*side),19,-6,PALE)
    for cx,cz,h in ((-14,-19,25),(14,-11,29)):
        for y in (8,16,23):
            if y<h:
                for x,z in circle_points(cx,cz,5)[::4]:
                    v.box(x-1,y,z-1,x+1,y+1,z+1,PALE)
                    v.set(x,y+2,z,GOLD)
    # Upper counting gallery with actual stair and private office furniture.
    v.box(-10,9,-22,10,9,-10,WOOD)
    v.box(-10,10,-22,10,14,-10,AIR)
    for x in (-7,7):
        v.box(x-2,10,-19,x+2,10,-17,WOOD);v.set(x,11,-18,LANTERN)
        v.box(x-2,10,-22,x+2,13,-21,BOOK)
    for z in range(0,-10,-1):
        y=-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,9,-13,2,9,-9,CUT);v.box(-2,10,-13,2,12,-9,AIR)
    v.box(-12,0,-5,12,0,-2,PALE);v.box(-12,7,-5,12,8,-3,PALE)
    # Two distinct die workshop rooms: low smithing wing and taller assay
    # gallery, carved pilasters and functional open routes.
    for cx,cz,h in ((-23,8,7),(23,8,11)):
        v.box(cx-8,0,cz-6,cx+8,0,cz+8,STONE)
        v.box(cx-8,1,cz-6,cx+8,h,cz+8,PALE);v.box(cx-6,1,cz-4,cx+6,h-1,cz+6,AIR)
        v.box(cx-2,1,cz+6,cx+2,4,cz+9,AIR)
        for x in (cx-8,cx,cx+8):
            for z in (cz-6,cz+8):pillar(v,x,z,1,h+1,COLUMN,BLACK)
        for x in range(cx-6,cx+7,4):arch(v,x,2,cz+9,2,5,1,PALE,COP)
        v.box(cx-8,0,cz+8,cx+8,0,cz+11,STONE)
        v.box(cx-8,5,cz+9,cx+8,5,cz+11,PALE)
        v.box(cx-2,1,cz+8,cx+2,4,cz+10,AIR)
        for x in range(cx-9,cx+10):
            y=h+2+round((5 if cx<0 else 8)*(1-abs(x-cx)/9))
            v.box(x,y,cz-8,x,y,cz+10,BLACK if cx<0 else PATINA)
            if x%3==0:v.box(x,y+1,cz-8,x,y+1,cz+10,COP)
            v.box(x,h+1,cz-6,x,y-1,cz-6,PALE)
        for dx in (-4,4):
            v.box(cx+dx-2,1,cz-3,cx+dx+2,1,cz-1,WOOD);v.set(cx+dx,2,cz-2,LANTERN)
    # Massive coin relief and static mechanical press in forecourt.
    for x in (-6,6):
        v.box(x-2,0,8,x+2,15,12,BLACK)
        for y in (4,8,12,15):v.box(x-3,y,7,x+3,y,13,COP)
    v.box(-8,15,7,8,17,13,BLACK)
    v.box(-6,18,7,6,19,13,COP)
    v.column(0,10,10,19,BLACK)
    v.disk(0,10,8,9,5,COP)
    v.disk(0,10,2,2,5,GOLD);v.disk(0,10,1,1,6,BLACK)
    # Coin emblem with full 3D ring and central leaf icon standing upright.
    for y in range(20,40):
        for x in range(-10,11):
            rr=x*x+(y-30)*(y-30)
            if rr<=100:
                v.box(x,y,9,x,y,11,COP if rr<=72 else GOLD)
                if rr>80:v.set(x,y,12,GOLD)
        if y%3==0:
            w=max(1,4-abs(y-30)//3);v.box(-w,y,12,w,y,12,PALE)
    v.column(0,12,24,36,PATINA)
    for y,dx in ((26,-3),(29,3),(32,-4),(35,3)):
        v.line((0,y,12),(dx,y+2,12),PATINA,1)
    # Hidden bullion treasury under courtyard and genuine descending stairs.
    v.box(-8,-8,4,8,-1,18,BLACK);v.box(-6,-5,6,6,-2,16,AIR)
    v.box(-6,-6,6,6,-6,16,COP)
    for z in range(23,17,-1):
        y=z-23
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,15,2,-6,18,CUT);v.box(-2,-5,15,2,-2,18,AIR)
    for x in (-5,5):
        v.box(x,-5,8,x,-3,13,BOOK);v.box(x,-5,14,x,-4,15,GOLD)
    for x,z in ((-15,21),(15,21),(-30,-18),(30,-19),(-34,3),(34,3)):
        v.column(x,z,0,6,LOG);v.disk(x,z,6,7,3,LEAF);v.disk(x,z,8,8,2,LEAF2)
    v.box(22,-4,-19,30,0,-15,STONE)
    v.box(-2,0,20,5,0,23,CUT)
    for z in range(23,17,-1):
        y=z-23
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for z in range(0,-10,-1):
        y=-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,9,-13,2,9,-9,CUT);v.box(-2,10,-13,2,12,-9,AIR)
    for label,x,y,z in [('Mint entrance',5,1,20),('Press plaza',0,1,3),('Die workshop',-23,1,11),('Assay hall',23,1,11),('Counting stair',0,1,0),('Royal office',0,10,-13),('Treasury descent',0,1,23),('Treasury aisle',0,-5,14)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
