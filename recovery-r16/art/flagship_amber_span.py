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
    v=Voxels(radius=64,low=-25,high=60)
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
    # Turn flat opposing terraces into truly inhabited caravanserai wings.
    # West upper hostel is a large gabled, timbered sleeping hall with a
    # raised verandah and real staircase from the sheltered lower stalls.
    v.box(-43,12,-16,-20,12,16,IVORY)
    v.box(-42,13,-13,-22,27,9,WOOD);v.box(-41,13,-12,-23,26,8,AIR)
    v.box(-36,13,8,-30,18,11,AIR)
    for z in (-12,8):
        for x in (-40,-32,-24):pillar(v,x,z,13,26,LOG,IVORY)
        for x in (-37,-27):
            v.box(x-2,18,z,x+2,23,z,ICE)
            v.box(x-3,17,z-1,x+3,17,z+1,CUT)
            v.box(x-3,24,z-1,x+3,24,z+1,GOLD)
    for x in (-42,-22):
        for z in (-10,-2,6):
            pillar(v,x,z,13,27,LOG,TEAL)
            v.box(x,18,z-1,x,22,z+1,AMBER)
    for y in range(28,40):
        rr=max(1,round(11*(1-(y-28)/12)**.72))
        v.box(-32-rr-1,y,-15,-32-rr+1,y,11,TEAL)
        v.box(-32+rr-1,y,-15,-32+rr+1,y,11,TEAL)
        if y%3==0:v.box(-32-rr-1,y,10,-32+rr+1,y,11,CUT)
    v.box(-35,40,-15,-29,40,11,GOLD)
    for x in (-39,-26):
        for z in (-10,-4):
            v.box(x-1,13,z-2,x+1,13,z+2,WOOD)
            v.box(x-1,14,z-2,x+1,14,z-1,IVORY)
    v.box(-34,13,5,-30,13,7,WOOD);v.set(-32,14,6,GOLD)
    v.box(-43,12,9,-20,12,16,WOOD)
    for x in range(-42,-20,3):v.set(x,13,16,TEAL)
    supported_stair(v,-39,16,-39,-1,0,12,3,IVORY)
    v.box(-40,12,-3,-38,12,-1,CUT);v.box(-40,13,-3,-38,16,-1,AIR)
    # East tower wing gains an offset enclosed second-floor trade office
    # and a distinct round tea room beside the customs lookout.
    v.box(20,12,4,43,12,18,CUT)
    v.box(21,13,5,42,23,17,SLATE);v.box(22,13,6,41,22,16,AIR)
    for x in (23,30,39):
        pillar(v,x,17,13,23,COLUMN,TEAL)
        v.box(x-1,17,17,x+1,20,17,ICE)
        v.box(x-2,16,17,x+2,16,18,GOLD)
    v.box(26,13,4,30,17,6,AIR)
    for y in range(24,32):
        rr=max(1,7-(y-24));v.box(20,y,11-rr,43,y,11-rr+1,COPPER);v.box(20,y,11+rr-1,43,y,11+rr,COPPER)
    v.box(20,32,9,43,32,13,GOLD)
    v.box(32,13,7,36,13,9,WOOD);v.set(34,14,8,AMETHYST)
    v.octagon(44,-5,12,12,8,IVORY);v.octagon(44,-5,13,25,7,IVORY,5)
    v.octagon(44,-5,13,24,4,AIR);v.box(36,13,-7,40,18,-3,AIR)
    for k in range(8):
        a=k*math.tau/8;x=44+round(7*math.cos(a));z=-5+round(7*math.sin(a))
        if x<39:continue
        pillar(v,x,z,13,25,COLUMN,TEAL);v.box(x-1,17,z-1,x+1,21,z+1,AMBER)
    for y in range(26,35):
        rr=max(1,round(8*(1-(y-26)/9)**.7));v.octagon(44,-5,y,y,rr,TEAL,max(0,rr-2))
    v.disk(44,-5,35,35,3,IVORY);finial(v,44,-5,36,GOLD)
    v.box(42,13,-8,45,13,-7,WOOD);v.set(43,14,-8,LIGHT)
    v.box(36,12,-7,40,12,-3,CUT)
    # A true upper promenade and stairs between the existing customs stair
    # and new office / tea room, preserving older lower route.
    v.box(24,12,-8,39,12,-2,IVORY);v.box(24,13,-8,39,16,-2,AIR)
    v.box(27,12,-2,30,12,6,CUT);v.box(27,13,-2,30,16,6,AIR)
    # Exposed bridge's ornamental roof is supported by a grand rising
    # viaduct arch on both sides, carved shoulder pylons, distinct ribs.
    for side in (-1,1):
        z=side*7
        for x in range(-20,21):
            y=-13+round(11*math.sqrt(max(0,1-(x/21)**2)))
            v.box(x,y-1,z-1,x,y+1,z+1,SANDSTONE)
            v.box(x,y+2,z-1,x,0,z+1,CUT)
            if x%4==0:v.box(x-1,1,z-1,x+1,2,z+1,GOLD)
        for x in (-19,19):
            v.box(x-2,-14,z-2,x+2,0,z+2,SANDSTONE)
            pillar(v,x,z,1,14,COLUMN,TEAL)
            v.box(x-2,15,z-2,x+2,16,z+2,IVORY)
            finial(v,x,z,17,GOLD)
    # Ornamental street detail at the actual west/east gate forecourts.
    for x,z in ((-40,15),(-24,17),(39,15),(22,18)):
        v.box(x-1,1,z-1,x+1,1,z+1,GARDEN)
        v.column(x,z,2,5,LOG);v.disk(x,z,5,6,2,LEAF2);v.set(x,7,z,FLOWER)
    supported_stair(v,-39,16,-39,-1,0,12,3,IVORY)
    supported_stair(v,25,14,25,-1,0,12,3,IVORY)
    # Anchor former lower column head where the new stair cut crosses it.
    v.box(-42,0,14,-42,6,16,COLUMN)
    # Finish the hostel's large exposed gable and end walls in expressive
    # half-timbered relief. Window boxes, braces, eaves and lower balcony
    # are actual protruding block geometry, not a flat brown wall.
    for z,side in ((10,1),(-14,-1)):
        for yy in (16,22):
            v.box(-42,yy,z,-22,yy,z+side,IVORY)
            for x in (-39,-32,-25):
                v.box(x-1,yy+1,z,x+1,yy+4,z+side,ICE)
                v.box(x-2,yy-1,z+side,x+2,yy-1,z+side*2,CUT)
                v.box(x-1,yy-1,z+side*2,x+1,yy-1,z+side*3,GARDEN)
                v.set(x,yy,z+side*3,FLOWER)
        for x in (-41,-35,-29,-23):
            pillar(v,x,z+side,13,27,LOG,GOLD)
            v.line((x,14,z+side),(max(-42,min(-22,x+side*3)),20,z+side),IVORY,0)
        v.box(-43,27,z,-21,28,z+side*2,CUT)
    for x,side in ((-42,-1),(-22,1)):
        for z in (-10,-3,4):
            pillar(v,x+side,z,13,27,LOG,IVORY)
            v.box(x,z*0+18,z-1,x+side,22,z+1,ICE)
            v.box(x+side,17,z-2,x+side*2,17,z+2,GOLD)
    # Distinct dark office face gains carved sandstone pier strips,
    # recessed amber windows and a shallow projecting stone balcony.
    for x in (23,30,39):
        pillar(v,x,18,13,23,COLUMN,TEAL)
        v.box(x-2,17,17,x+2,20,18,ICE)
        v.box(x-2,16,18,x+2,16,19,CUT)
    v.box(20,15,18,43,15,20,IVORY)
    for x in range(21,43,3):v.set(x,16,20,TEAL)
    for x in (23,30,39):v.box(x-1,13,18,x+1,14,19,COLUMN)
    # The projecting bridge-side view balcony is now a genuine small
    # accessible public overlook with carved supports and safe rail.
    for x in (-3,3):
        v.line((x,-6,5),(x,0,15),SANDSTONE,1)
        v.column(x,15,1,3,COLUMN);v.set(x,4,15,LIGHT)
    v.box(-4,1,15,4,1,16,TEAL);v.box(-4,1,7,-4,1,16,TEAL);v.box(4,1,7,4,1,16,TEAL)
    # A true upper lodging annex with a quieter side entry, carved
    # stone brackets and sheltered room with furniture. Real grounded
    # bearing shoulder extends the west cliff, not a suspended box.
    for y in range(-4,13):
        v.box(-56+max(0,(12-y)//4),y,-13,-42,y,0,SANDSTONE)
    v.box(-55,13,-12,-43,24,-1,WOOD)
    v.box(-54,13,-11,-44,23,-2,AIR)
    v.box(-44,13,-9,-41,16,-6,AIR)
    for x in (-55,-49,-43):
        for z in (-12,-1):pillar(v,x,z,13,24,LOG,CUT)
        for z in (-12,-1):v.box(x-1,17,z,x+1,20,z,AMBER)
    v.box(-56,24,-13,-42,24,0,CUT)
    for x in range(-56,-41):
        y=25+round(5*(1-abs(x+49)/7))
        v.box(x,y,-14,x,y,1,COPPER)
        v.box(x,25,-12,x,y-1,-12,WOOD);v.box(x,25,-1,x,y-1,-1,WOOD)
    for z in (-9,-3):
        v.box(-53,13,z-1,-50,13,z+1,WOOD);v.set(-52,14,z,LANTERN)
    # East upper office now has a second level, furniture and an
    # accessible gallery reached by a supported staircase.
    v.box(23,18,7,40,18,15,CUT);v.box(23,19,7,40,22,15,AIR)
    supported_stair(v,24,15,24,7,12,18,3,IVORY)
    v.box(23,18,6,26,18,7,CUT);v.box(23,19,6,26,21,7,AIR)
    for x,z in ((31,12),(37,10)):
        v.box(x-2,19,z-1,x+2,19,z+1,WOOD);v.set(x,20,z,LANTERN)
    v.box(27,19,14,39,19,15,BOOK)
    # Entry originates on the west cliff platform, never the gap.
    v.goal('west caravan gate',-31,1,17)
    v.goal('western hostel staircase',-39,13,-1)
    v.goal('western hostel room',-32,13,4)
    v.goal('western quiet annex',-48,13,-6)
    v.goal('second-floor trade gallery',28,19,10)
    v.goal('east office annex',31,13,8)
    v.goal('east tea chamber',44,13,-5)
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
