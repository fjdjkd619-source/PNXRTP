from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_snowy_badlands_icebound_rampart'
CHESTS={(-14,3,-4):('Icebound Ranger Chest',[]),(14,3,-4):('Rampart Quartermaster Chest',[]),(0,17,-4):('Northern Watch Ledger',[]),(0,3,13):('Hidden Winter Supply Chest',[])}
SPAWNERS={}
def snowy_badlands_icebound_rampart():
    v=Voxels(radius=42,low=-3,high=69)
    stone='polished_deepslate';snow='snow_block';red='red_terracotta';timber='spruce_planks';ice='packed_ice'
    # Sparse isolated bearing clusters, concentrated beneath gate and timber barracks.
    for x,z in ((-21,-9),(-10,-9),(10,-9),(21,-9),(-21,9),(-10,9),(10,9),(21,9),(0,-10),(0,10),(0,15)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE);v.box(x-2,2,z-2,x+2,2,z+2,stone)
    v.box(-23,2,-11,23,2,11,STONE)
    # Opposite asymmetrical barracks with carved ice-bearing stone frames and deep timber eaves.
    for side in (-1,1):
        cx=side*16
        v.box(cx-7,3,-9,cx+7,12,9,stone);v.box(cx-6,3,-8,cx+6,11,8,AIR)
        v.box(cx-2,3,9,cx+2,7,9,AIR);v.box(cx-2,3,-9,cx+2,7,-9,AIR)
        for z in (-6,0,6):
            x=cx+side*7
            pillar(v,x+side,z,3,12,COLUMN,SLATE)
            v.box(x+side,5,z-1,x+side,9,z+1,'light_blue_stained_glass')
            v.box(x+side*2,4,z-2,x+side*2,4,z+2,snow)
            v.box(x+side*2,10,z-2,x+side*2,10,z+2,SLATE)
        for z in (-10,10):
            arch(v,cx,3,z,3,8,2,STONE,red)
            for x in (cx-6,cx+6):
                pillar(v,x,z,3,13,COLUMN,SLATE);v.set(x,14,z,LIGHT)
        if side<0:
            for z in range(-11,12):
                yy=13+round(10*(1-abs(z)/11))
                v.box(cx-8,yy-1,z,cx+8,yy,z,timber);v.box(cx-9,yy,z,cx-8,yy+1,z,snow)
                v.box(cx+8,yy,z,cx+9,yy+1,z,snow)
        else:
            for x in range(cx-8,cx+9):
                yy=13+round(9*(1-abs(x-cx)/8))
                v.box(x,yy-1,-11,x,yy,11,SLATE);v.set(x,yy+1,-11,snow);v.set(x,yy+1,11,snow)
        for x in (cx-4,cx+4):
            v.box(x-2,3,-5,x+2,3,-3,timber);v.set(x,4,-4,LANTERN)
            v.box(x,3,4,x,6,6,BOOK)
    # Distinct high octagonal watch tower, deep layered stone and ice lancet faces.
    v.octagon(0,-5,3,37,8,stone,6);v.octagon(0,-5,3,36,6,AIR)
    v.box(-3,3,2,3,9,5,AIR)
    for i in range(8):
        a=i*math.pi/4;x=round(8*math.cos(a));z=-5+round(8*math.sin(a))
        pillar(v,x,z,3,37,COLUMN,red)
        for y in (8,18,28):
            v.box(x-1,y-1,z-1,x+1,y,z+1,SLATE)
            v.box(x-1,y+1,z-1,x+1,y+6,z+1,'light_blue_stained_glass')
            v.box(x-2,y+7,z-2,x+2,y+7,z+2,snow)
            v.set(x,y+8,z,LIGHT)
    for y in (14,25,37):
        v.octagon(0,-5,y,y,9,SLATE,7);v.octagon(0,-5,y+1,y+1,9,snow,8)
    v.octagon(0,-5,38,38,8,SLATE)
    # Three-level stepped tall crown, forked open turret pinnacles and frost strips.
    for k in range(11):
        r=max(1,8-k//2)
        v.octagon(0,-5,39+k,39+k,r,SLATE,max(1,r-2))
        if k%3==0:v.octagon(0,-5,39+k,39+k,r+1,snow,r)
    v.column(0,-5,37,52,stone);v.set(0,53,-5,LIGHT)
    for dx,dz in ((5,5),(-5,5),(5,-5),(-5,-5)):
        v.column(dx,-5+dz,34,43,stone);v.box(dx-1,42,-5+dz-1,dx+1,43,-5+dz+1,ice);v.set(dx,44,-5+dz,LIGHT)
    # Vertical external stone ribs and asymmetrical roof finials avoid a featureless striped tower.
    for side in (-1,1):
        for z in (-8,-2):
            x=side*8
            v.column(x+side,z,3,33,SLATE)
            for y in (9,19,29):
                v.box(x+side,y,z-1,x+side*2,y+2,z+1,STONE)
                v.box(x+side,y+3,z-2,x+side*2,y+3,z+2,snow)
                v.set(x+side*2,y+4,z,LIGHT)
            v.box(x+side,34,z-1,x+side*2,35,z+1,red)
            v.column(x+side,z,36,39,SLATE);v.set(x+side,40,z,ice)
    # Accessible second floor and projecting gallery atop open gate beneath tower.
    v.box(-8,16,-7,8,16,6,STONE);v.box(-8,17,-7,8,24,6,stone);v.box(-7,17,-6,7,23,5,AIR)
    v.box(-2,17,6,2,21,6,AIR)
    for x in (-5,0,5):
        v.box(x-1,19,-7,x+1,22,-7,'blue_stained_glass')
        v.box(x-2,17,-4,x+2,17,-3,timber);v.set(x,18,-3,LIGHT)
    v.box(-9,24,5,9,24,7,SLATE)
    for x in range(-8,9,4):v.column(x,7,25,28,COLUMN);v.set(x,29,7,ice)
    # Actual gate arch frame around central raised bridge, deeply layered jambs.
    for z in (5,8,11):arch(v,0,3,z,5,10,2,STONE,red)
    for x in (-6,6):
        pillar(v,x,12,3,15,COLUMN,SLATE);v.box(x-1,15,11,x+1,16,13,snow);v.set(x,17,12,LIGHT)
    supported_stair(v,0,20,0,6,2,16,3,STONE)
    v.box(-1,16,4,1,16,6,STONE);v.box(-1,17,4,1,20,6,AIR)
    for side in (-1,1):
        v.box(side*7,3,-2,side*10,6,2,AIR)
        v.box(side*16-2,3,8,side*16+2,6,10,AIR)
    # Concealed winter store beneath approach stair with fortified lintel.
    v.box(-6,2,11,6,2,15,STONE);v.box(-6,3,11,6,7,15,stone);v.box(-5,3,11,5,6,14,AIR);v.box(-2,3,10,2,6,11,AIR);v.box(-6,8,11,6,8,15,snow)
    v.box(2,2,6,4,2,20,STONE);v.box(2,3,6,4,5,20,AIR);v.box(0,2,19,4,2,20,STONE);v.box(1,3,19,4,5,20,AIR)
    supported_stair(v,0,20,0,6,2,16,3,STONE)
    v.box(-1,16,4,1,16,6,STONE);v.box(-1,17,4,1,20,6,AIR)
    v.set(0,15,11,AIR)
    v.goal('rampart approach',0,3,20);v.goal('west ranger hall',-14,3,0);v.goal('east quartermaster hall',14,3,0);v.goal('upper watch ledger',0,17,-1);v.goal('winter supply store',0,3,12)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,STONE);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
