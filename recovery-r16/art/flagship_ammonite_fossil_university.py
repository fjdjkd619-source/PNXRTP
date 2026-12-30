from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_ammonite_fossil_university'
CHESTS={(-17,1,6):('Fossil Restoration Chest',[]),(17,1,6):('Antiquarian Scholar Chest',[]),(0,17,-8):('High Shell Archive',[]),(0,-11,6):('Excavation Ledger Cache',[]),(0,-23,14):('Secret Petrified Pearl Treasury',[])}
SPAWNERS={}
def ammonite_fossil_university():
    v=Voxels(radius=56,low=-35,high=69)
    stone='polished_diorite';fossil='smooth_sandstone';band='orange_terracotta';shell='white_terracotta'
    # irregular rock foundation with excavation strata and staggered walls.
    for cx,cz,r in ((-15,0,20),(14,2,22),(0,-19,18),(0,18,23)):
        v.disk(cx,cz,-4,0,r,DARK);v.disk(cx,cz,0,0,r,STONE)
    # colossal standing ammonite shell, tapered continuous spiral relief, limestone ornament.
    # Solid outer shell follows a vertically coiled spiral. The thick cable is not a traversable tunnel.
    prev=None
    for i in range(291):
        t=i/290*math.tau*2.15;r=27*(1-i/330)+3
        x=round(r*math.cos(t));y=34+round(r*math.sin(t));z=-16+round(2*math.cos(t))
        q=(x,y,z);thick=max(1,5-i//85)
        if prev is not None:v.line(prev,q,fossil,thick)
        else:v.box(x-thick,y-thick,z-thick,x+thick,y+thick,z+thick,fossil)
        # Continuous raised umber coil on both faces, separated from broad pale stone.
        front=z+thick+1;back=z-thick-1
        v.box(x-1,y-1,front,x+1,y+1,front,band)
        v.box(x-1,y-1,back,x+1,y+1,back,band)
        if i%14==0:
            v.box(x-1,y-1,front+1,x+1,y+1,front+1,COPPER)
        if i%7==0:
            v.box(x-thick,y-thick,z-thick-1,x+thick,y+thick,z-thick-1,band)
            v.box(x-thick,y-thick,z+thick+1,x+thick,y+thick,z+thick+1,stone)
        prev=q
    # shell anchored to stepped sculpted rock piers, fans of carved rib supports
    for x in (-19,-10,0,10,19):
        for y in range(1,31):
            r=max(1,4-y//9);v.box(x-r,y,-18-r,x+r,y,-18+r,stone if y%5 else band)
        v.box(x-5,0,-23,x+5,0,-13,fossil)
    # architectural base with lateral lecture galleries and vaulted restoration rooms
    for side in (-1,1):
        cx=side*18
        v.box(cx-11,1,-7,cx+11,12,15,fossil);v.box(cx-10,1,-6,cx+10,11,14,AIR);v.box(cx-3,1,15,cx+3,6,15,AIR)
        for x in range(cx-8,cx+9,4):
            arch(v,x,1,15,2,9,1,stone,band)
            v.box(x-1,5,-7,x+1,9,-7,'yellow_stained_glass')
        for x in (cx-6,cx+6):
            pillar(v,x,-3,1,11,stone,band);pillar(v,x,10,1,11,stone,band)
            v.box(x-2,1,2,x+2,1,4,WOOD);v.set(x,2,3,LIGHT)
            v.box(x,1,8,x,5,9,BOOK)
        for k in range(5):v.box(cx-12+k,13+k,-8+k,cx+12-k,13+k,16-k,band if k%2 else stone)
    # Curved projecting scholar balconies, secondary buttresses, carved window crowns.
    for side in (-1,1):
        cx=side*18
        for x in (cx-8,cx,cx+8):
            v.box(x-1,1,16,x+1,2,17,stone)
            v.column(x,17,3,10,stone);v.box(x-1,11,16,x+1,12,17,band)
            v.box(x-2,12,15,x+2,12,17,stone)
        v.box(cx-6,9,16,cx+6,10,17,stone)
        for x in range(cx-5,cx+6,2):v.column(x,17,11,12,COLUMN)
        v.box(cx-6,13,16,cx+6,13,17,band)
        for x in (cx-8,cx+8):
            v.line((x,2,17),(x,0,20),stone,1)
    v.box(-8,1,-8,8,15,12,stone);v.box(-7,1,-7,7,14,11,AIR);v.box(-3,1,12,3,7,12,AIR)
    v.box(-8,1,3,-8,6,8,AIR);v.box(8,1,3,8,6,8,AIR)
    # upper library inside the architectural shell support, not inside solid spiral sculpture.
    v.box(-12,16,-14,12,16,2,WOOD);v.box(-12,17,-14,12,23,2,stone);v.box(-11,17,-13,11,22,1,AIR)
    v.box(-8,17,2,-4,20,2,AIR)
    for x in (-8,0,8):
        v.box(x-2,17,-11,x+2,17,-10,WOOD);v.set(x,18,-10,LIGHT)
        v.box(x-1,18,-14,x+1,21,-14,'orange_stained_glass')
    for k in range(4):v.box(-13+k,24+k,-15+k,13-k,24+k,3-k,fossil)
    supported_stair(v,-6,18,-6,2,0,16,3,STONE)
    v.box(-7,16,1,-5,16,2,STONE);v.box(-7,17,1,-5,20,2,AIR)
    # two fully linked excavation strata and protected fossil specimens.
    v.box(-27,-13,-10,27,-1,22,DARK);v.box(-25,-11,-8,25,-2,20,AIR);v.box(-25,-12,-8,25,-12,20,STONE)
    supported_stair(v,6,12,6,0,0,-12,3,STONE)
    for x in (-21,-13,13,21):
        for z in (-4,7,16):
            pillar(v,x,z,-11,-2,stone,band)
            v.box(x-2,-11,z-1,x+2,-10,z+1,fossil);v.set(x,-9,z,LIGHT)
    v.box(-7,-11,11,7,-10,13,band)
    v.box(-22,-25,-2,22,-13,24,SLATE);v.box(-20,-23,0,20,-14,22,AIR);v.box(-20,-24,0,20,-24,22,STONE)
    supported_stair(v,-8,0,-8,12,-12,-24,3,STONE)
    for x in (-16,-10,10,16):
        for z in (4,18):
            pillar(v,x,z,-23,-14,stone,band);v.box(x-2,-23,z-1,x+2,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.disk(0,20,-23,-20,3,WHITE);v.set(0,-19,20,GOLD)
    # Shell is a genuinely volumetric fossil: a continuous secondary
    # helical rib, transverse cambers and a carved outward rear profile.
    prev=None
    for i in range(291):
        t=i/290*math.tau*2.15;r=27*(1-i/330)+3
        x=round(r*math.cos(t));y=34+round(r*math.sin(t));z=-16+round(2*math.cos(t))
        thick=max(1,5-i//85);q=(x,y,z-thick-2)
        if prev is not None:v.line(prev,q,stone,1)
        if i%18==0:
            v.box(x-1,y-1,q[2]-1,x+1,y+1,z-thick,band)
            v.box(x-1,y-1,z+thick,x+1,y+1,z+thick+2,stone)
        prev=q
    # Lateral lecture buildings no longer share a flat roof profile:
    # west scholar gallery is a high serrated gable with an inhabited
    # projecting gallery. East restoration lab gets an uneven ribbed dome.
    for x in range(-31,-5):
        y=18+round(8*(1-abs(x+18)/13))
        v.box(x,y-2,-9,x,y,15,stone if x%3 else band)
        if x%4==0:v.box(x,y+1,-9,x,y+1,-8,band)
    v.box(-30,17,-8,-6,18,15,fossil)
    for x in (-27,-21,-15,-9):
        pillar(v,x,15,1,16,stone,band)
        v.box(x-1,4,16,x+1,8,16,'yellow_stained_glass')
        v.box(x-2,3,16,x+2,3,17,fossil);v.box(x-2,9,16,x+2,10,17,band)
    # A true external library balcony overlooking the excavation courtyard.
    v.box(-29,10,16,-12,10,20,stone)
    v.box(-29,11,16,-12,13,20,AIR)
    for x in (-28,-23,-17,-13):
        v.line((x,3,15),(x,9,20),stone,1)
        pillar(v,x,20,11,16,COLUMN,band)
        v.box(x-1,16,19,x+1,16,21,stone)
    for x in range(-29,-11):
        y=17+round(5*(1-abs(x+20.5)/9))
        v.box(x,y-1,16,x,y,21,band)
    v.box(-28,11,17,-25,11,18,WOOD);v.set(-27,12,17,BOOK)
    v.box(-17,11,17,-14,11,18,WOOD);v.set(-16,12,17,LIGHT)
    supported_stair(v,-24,30,-24,20,0,10,3,STONE)
    v.box(-25,10,19,-23,10,21,CUT);v.box(-25,11,19,-23,13,21,AIR)
    supported_stair(v,-24,30,-24,20,0,10,3,STONE)
    # East side: ribbed glazed rotunda above the original lecture hall.
    v.box(8,17,-7,28,17,13,fossil)
    for y in range(18,30):
        rr=max(1,10-round(9*(y-18)/12));v.octagon(18,3,y-1,y,rr,stone,max(0,rr-2))
        for dx,dz in ((rr,0),(-rr,0),(0,rr),(0,-rr)):
            v.set(18+dx,y,3+dz,band)
    v.box(17,29,2,19,30,4,fossil);v.set(18,31,3,GOLD)
    for z in (-4,3,10):
        pillar(v,29,z,1,16,stone,band)
        v.box(30,5,z-1,30,10,z+1,'orange_stained_glass')
        v.box(29,4,z-2,31,4,z+2,fossil);v.box(29,11,z-2,31,12,z+2,band)
    # Open fossil dig at the north-east shoulder: actual stair down to
    # a visible restoration trench, linked to the existing lower lecture
    # floor. Stepped irregular geological perimeter and embedded specimens.
    v.box(15,-13,-23,32,-1,-10,SLATE)
    v.box(17,-11,-21,30,0,-12,AIR);v.box(17,-12,-21,30,-12,-12,stone)
    for x in (17,30):
        for z in (-21,-16,-12):
            pillar(v,x,z,-11,-1,stone,band)
            v.box(x-1,-1,z-1,x+1,0,z+1,fossil)
    for x in range(20,29):
        y=-10+round(3*(1-abs(x-24)/4))
        v.box(x,y-1,-21,x,y,-20,fossil);v.set(x,y+1,-21,band)
    v.box(24,-11,-18,28,-11,-17,WOOD);v.set(26,-10,-18,BOOK)
    v.box(19,-12,-12,23,-12,-7,STONE);v.box(19,-11,-12,23,-9,-7,AIR)
    supported_stair(v,30,-9,30,-21,0,-12,3,STONE)
    v.box(27,-12,-21,30,-12,-18,CUT);v.box(27,-11,-21,30,-9,-18,AIR)
    supported_stair(v,30,-9,30,-21,0,-12,3,STONE)
    v.box(-24,0,27,-19,0,30,CUT);v.box(-24,1,29,-19,3,30,AIR)
    v.box(-19,0,19,-17,0,30,CUT);v.box(-19,1,19,-17,3,30,AIR)
    supported_stair(v,-24,30,-24,20,0,10,3,STONE)
    v.box(-22,10,19,-22,16,20,stone)
    v.box(29,0,-13,31,0,-13,AIR)
    v.goal('university entrance',0,1,19);v.goal('west restoration lecture',-17,1,10);v.goal('east antiquarian lecture',17,1,10);v.goal('upper shell archive',0,17,-4);v.goal('excavation ledger',0,-11,9);v.goal('petrified pearl treasury',0,-23,16)
    v.goal('West carved scholar balcony',-20,11,18)
    v.goal('Open fossil excavation bench',25,-11,-16)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,STONE);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
