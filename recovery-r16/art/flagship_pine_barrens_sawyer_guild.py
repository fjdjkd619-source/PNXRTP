from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_pine_barrens_sawyer_guild'
CHESTS={(-14,3,-3):('Sawyer Timber Chest',[]),(14,3,-3):("Joiner's Hardware Chest",[]),(0,14,-4):('Upper Timber Survey Chest',[]),(0,3,11):("Hidden Master's Pattern Locker",[])}
SPAWNERS={}
def pine_barrens_sawyer_guild():
    v=Voxels(radius=43,low=-3,high=42)
    pine='spruce_planks';bark='spruce_log';roof='dark_oak_planks';trim='stripped_birch_log'
    # Sawn-beam guild rests on clustered posts, each aligned under the timber frame.
    for x,z in ((-19,-7),(-8,-7),(8,-7),(19,-7),(-19,7),(-8,7),(8,7),(19,7),(0,10),(0,-10)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE);v.box(x-2,2,z-2,x+2,2,z+2,bark)
    v.box(-21,2,-9,21,2,9,pine)
    # Long timber hall with alternating exposed truss patterns and carved lintels.
    v.box(-21,3,-9,21,13,9,pine);v.box(-20,3,-8,20,12,8,AIR)
    for x in range(-18,19,6):
        for z in (-9,9):
            pillar(v,x,z,3,13,bark,trim)
            v.box(x-2,6,z,x+2,10,z,'yellow_stained_glass')
            v.line((x-2,5,z),(x+2,11,z),bark);v.line((x-2,11,z),(x+2,5,z),bark)
            v.box(x-3,11,z,x+3,12,z,trim)
    for x in (-21,21):
        v.box(x,3,-3,x,7,3,AIR)
        for z in (-6,6):pillar(v,x,z,3,14,bark,trim)
    for z in range(-11,12):
        y=14+round(10*(1-abs(z)/11))
        v.box(-22,y-1,z,22,y,z,roof)
        if z%3==0:v.box(-23,y,z,23,y+1,z,pine)
        for x in (-22,22):v.box(x,y-2,z,x,y,z,trim)
    for x in (-18,-6,6,18):
        for z in (-8,8):
            v.box(x-1,15,z-1,x+1,15,z+1,trim)
    # Three projecting dormer volumes interrupt the long roofline, distinct sizes and carved gables.
    for cx,z,w in ((-13,-8,3),(7,-8,4),(16,8,2)):
        side=1 if z>0 else -1
        v.box(cx-w,13,z-2,cx+w,20,z+2,bark)
        v.box(cx-w+1,15,z-1,cx+w-1,19,z+1,AIR)
        v.box(cx-1,16,z+side*2,cx+1,18,z+side*2,'yellow_stained_glass')
        for x in (cx-w,cx+w):
            pillar(v,x,z+side*2,13,20,trim,bark)
            v.box(x-1,20,z+side*3,x+1,20,z+side*3,trim)
        for dx in range(-w-1,w+2):
            yy=20+round(4*(1-abs(dx)/(w+1)))
            v.box(cx+dx,yy-1,z-3,cx+dx,yy,z+3,roof)
            v.set(cx+dx,yy,z+side*3,trim)
        v.set(cx,25,z,trim);v.box(cx,20,z,cx,24,z,bark)
        for dx in range(-w,w+1):
            yy=20+round(4*(1-abs(dx)/(w+1)))
            v.box(cx+dx,20,z-1,cx+dx,yy,z+1,bark)
    # End gables have carved diagonal trusses, small shield motif and triple-layer framing.
    for side in (-1,1):
        x=side*22
        for z in (-7,7):
            v.column(x,z,3,14,bark);v.column(x+side,z,4,13,trim)
        for z in range(-9,10):
            y=14+round(8*(1-abs(z)/10))
            v.box(x,y-2,z,x+side,y,z,bark)
            v.set(x+side,y,z,trim)
        v.box(x,16,-3,x+side,20,3,bark)
        v.box(x+side,17,-2,x+side,19,2,'yellow_stained_glass')
        v.set(x+side,18,0,trim)
        v.box(x+side*2,16,-3,x+side*2,16,3,trim)
    # Monumental circular saw blade as static guild emblem above central bay, not a moving trap.
    for x in range(-9,10):
        for y in range(24,43):
            d=x*x+(y-33)**2
            if 49<=d<=81:
                v.box(x,y,-1,x,y,1,COPPER if d<66 else STONE)
            elif d<49:v.set(x,y,0,'light_gray_stained_glass')
    for t in range(0,360,30):
        a=math.radians(t);x=round(8*math.cos(a));y=33+round(8*math.sin(a))
        xx=round(9*math.cos(a+.13));yy=33+round(9*math.sin(a+.13));v.line((x,y,0),(xx,yy,0),STONE,1)
    v.column(0,0,23,33,bark);v.box(-1,32,-2,1,34,2,GOLD)
    # Side projecting workshops and storage racks, each with a separate north doorway.
    for side in (-1,1):
        cx=side*14
        v.box(cx-6,2,8,cx+6,2,14,pine)
        for x in (cx-6,cx+6):
            for z in (8,14):pillar(v,x,z,3,10,bark,trim)
        for k in range(5):v.box(cx-7+k,11+k,7+k//2,cx+7-k,11+k,15-k//2,roof)
        v.box(cx-2,3,9,cx+2,6,9,AIR)
        for x in (cx-4,cx+4):
            v.box(x-1,3,11,x+1,3,13,pine);v.set(x,4,12,LANTERN)
    # Working rooms: lumber stack display, benches, joinery, ledger cabinet.
    for x in (-16,-10,10,16):
        v.box(x-2,3,-7,x+2,3,-5,bark);v.box(x-1,4,-7,x+1,4,-6,bark)
        v.box(x-2,3,4,x+2,3,5,pine);v.set(x,4,4,LANTERN)
    v.box(-6,13,-6,6,13,5,pine);v.box(-6,14,-6,6,19,5,bark);v.box(-5,14,-5,5,18,4,AIR)
    for x in (-4,0,4):v.box(x-1,16,-6,x+1,18,-6,'light_blue_stained_glass');v.box(x-1,14,-3,x+1,14,-2,BOOK)
    supported_stair(v,-6,8,-6,-4,2,13,1,pine)
    v.box(-6,13,-1,-5,13,2,pine);v.box(-6,14,-1,-5,16,2,AIR)
    v.box(-6,3,9,6,7,13,bark);v.box(-5,3,9,5,6,12,AIR);v.box(-2,3,8,2,6,9,AIR)
    v.box(-6,2,9,6,2,13,pine);v.box(-6,8,9,6,8,13,roof)
    supported_stair(v,0,15,0,13,0,2,3,STONE)
    supported_stair(v,-6,8,-6,-4,2,13,1,pine)
    v.box(-6,14,-4,-5,16,-1,AIR)
    v.goal('guild entrance',0,3,6);v.goal('west sawyer',-14,3,0);v.goal('east joiner',14,3,0);v.goal('upper timber atlas',0,14,1);v.goal('master pattern locker',0,3,10)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,pine);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
