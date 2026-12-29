"""Amber Span: canyon caravanserai with opposing cliff wards and inhabited bridge.

Separate new authoring concept. Not a registered feature or native acceptance.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_amber_span'
SANDSTONE='smooth_sandstone'; AMBER='orange_stained_glass'
CHESTS={
    (-31,1,13):('Amber caravan ledger',[(4,'book',1),(13,'emerald',4),(22,'bread',3)]),
    (31,13,-12):('The bridgewarden cache',[(4,'spyglass',1),(13,'gold_ingot',4),(22,'iron_ingot',3)]),
}

def amber_span():
    v=Voxels(radius=61,low=-18,high=40)
    # Opposing stepped masonry wards. Their foundations are two separate
    # bearing feet, not an arbitrary solid plate across the gorge.
    for cx in (-31,31):
        for y in range(-4,1):
            t=(y+4)/4
            v.octagon(cx,0,y,y,round(10+6*t),SANDSTONE)
        v.box(cx-13,0,-18,cx+13,0,18,CUT)
        for z in (-16,16):
            for x in (cx-12,cx+12):
                pillar(v,x,z,1,12,COLUMN,COPPER)
        # Recessed open colonnades and individual window bays.
        for z in range(-13,15,7):
            for side in (-1,1):
                x=cx+side*12
                pillar(v,x,z,1,10,COLUMN,TEAL)
                v.box(x-1,11,z-1,x+1,12,z+1,COPPER)
        v.box(cx-13,12,-18,cx+13,12,18,SANDSTONE)
    # A double-height inhabited viaduct joins the two settlements. The
    # tapered masonry arch is anchored at the lowest solid shoulder courses.
    v.box(-19,-1,-5,19,0,5,CUT)
    for x in range(-20,21):
        y=-13+round(10*math.sqrt(max(0,1-(x/21)**2)))
        for z in (-4,4):
            v.box(x,y-1,z-1,x,y+1,z+1,SANDSTONE)
            v.box(x,y+2,z,x,y+2,z,COPPER)
            v.column(x,z,y+2,-1,CUT)
    # Upper bridge is a shaded market avenue with varied stalls and an
    # open central through route. Roof rib runs continuously along span.
    for x in range(-20,21,5):
        for z in (-5,5):
            pillar(v,x,z,1,10,COLUMN,COPPER)
        arch(v,x,1,0,1,8,1,IVORY,TEAL)
    v.box(-20,11,-6,20,12,-4,CUT);v.box(-20,11,4,20,12,6,CUT)
    for y in range(13,17):
        r=5-(y-13)
        v.box(-20,y,-r-1,20,y,-r,TEAL)
        v.box(-20,y,r,20,y,r+1,TEAL)
    v.box(-20,17,-2,20,17,2,IVORY)
    v.box(-20,18,0,20,18,0,GOLD)
    for x,z in ((-15,-3),(-7,3),(7,-3),(15,3)):
        v.box(x-1,1,z,x+1,1,z,WOOD);v.set(x,2,z,GOLD if z<0 else AMETHYST)
    v.box(-19,1,-1,19,4,1,AIR)
    # West caravan ward: camel-sized open stalls, spice merchants' store
    # and a furnished sleeping hall with a separate rear opening.
    cx=-31
    for z in (-14,-7,7,14):
        v.box(cx-11,1,z-2,cx-7,1,z+2,WOOD)
        v.box(cx-11,2,z+2,cx-8,3,z+2,CUT)
        v.column(cx-12,z,1,8,WOOD)
    v.box(cx+3,1,7,cx+10,9,16,SANDSTONE)
    v.box(cx+4,1,8,cx+9,8,15,AIR)
    v.box(cx+3,1,9,cx+4,4,13,AIR)
    v.box(cx+6,1,14,cx+9,2,15,BOOK)
    for z in (9,12):
        v.box(cx+8,3,z,cx+10,5,z,AMBER)
    v.box(cx+2,1,-16,cx+11,8,-7,BRICK)
    v.box(cx+3,1,-15,cx+10,7,-8,AIR)
    v.box(cx+2,1,-13,cx+3,4,-10,AIR)
    for z in (-14,-9):
        v.box(cx+7,1,z,cx+9,1,z,WOOD)
        v.set(cx+9,2,z,IVORY)
    # East ward: revenue hall, stairs to an open customs lookout, storage
    # niches and tiered dome. The lower route and roof route are distinct.
    cx=31
    v.box(cx+3,1,-15,cx+11,10,-6,CUT)
    v.box(cx+4,1,-14,cx+10,9,-7,AIR)
    v.box(cx+3,1,-12,cx+4,4,-9,AIR)
    v.box(cx+8,1,-13,cx+10,1,-8,WOOD)
    v.set(cx+9,2,-11,GOLD)
    supported_stair(v,cx-6,14,cx-6,-1,0,12,3,IVORY)
    v.box(cx-7,12,-4,cx-5,12,-1,CUT)
    v.box(cx-7,13,-4,cx-5,15,-1,AIR)
    for z in (-16,-7):
        for x in (cx-5,cx+5):
            pillar(v,x,z,13,22,COLUMN,COPPER)
    v.box(cx-6,22,-17,cx+6,22,-6,IVORY)
    for y in range(23,30):
        r=max(1,round(6*(1-(y-23)/7)**.7))
        v.octagon(cx,-11,y,y,r,TEAL if y%2 else IVORY,max(0,r-2))
    finial(v,cx,-11,30,GOLD)
    v.box(cx-6,12,-16,cx+6,12,-7,CUT)
    v.box(cx-7,13,-12,cx-5,15,-2,AIR)
    # Sculpted outer entrance pylons and a broad ground approach.
    v.box(-4,0,6,4,0,16,CUT)
    v.box(-3,1,6,3,4,16,AIR)
    # Entry originates on the west cliff platform, never the gap.
    v.goal('west caravan gate',-31,1,17)
    v.goal('west caravan stalls',-33,1,-12)
    v.goal('west ledger approach',-31,1,12)
    v.goal('west sleeping hall',-27,1,-11)
    v.goal('bridge avenue',0,1,0)
    v.goal('east revenue hall',35,1,-10)
    v.goal('east stair foot',25,1,14)
    v.goal('customs stair exit',25,13,-1)
    v.goal('customs roof cache',31,13,-11)
    for pos in CHESTS:
        v.set(pos[0],pos[1]-1,pos[2],CUT);v.set(*pos,'chest')
    return v
