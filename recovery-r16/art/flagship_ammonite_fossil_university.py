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
    v.goal('university entrance',0,1,19);v.goal('west restoration lecture',-17,1,10);v.goal('east antiquarian lecture',17,1,10);v.goal('upper shell archive',0,17,-4);v.goal('excavation ledger',0,-11,9);v.goal('petrified pearl treasury',0,-23,16)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,STONE);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
