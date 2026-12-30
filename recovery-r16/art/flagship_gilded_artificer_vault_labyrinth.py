"""Gilded Artificer Vault Labyrinth: colossal static mechanism gate and three connected buried halls."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_gilded_artificer_vault_labyrinth"
CHESTS={
(-24,1,7):("Artificer western forge credits",[(4,"iron_ingot",3),(13,"copper_ingot",3),(22,"enchanted_book",1)]),
(24,1,7):("Artificer eastern enamel archive",[(4,"gold_ingot",2),(13,"lapis_lazuli",3),(22,"enchanted_book",1)]),
(0,20,-7):("Artificer clockwork inspection",[(4,"paper",3),(13,"copper_ingot",3),(22,"spyglass",1)]),
(0,-7,-13):("Artificer first seal treasury",[(4,"echo_shard",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(0,-18,15):("Artificer second seal treasury",[(4,"diamond",2),(13,"echo_shard",3),(22,"enchanted_book",1)]),
(0,-29,-6):("Artificer hidden master key",[(4,"emerald",3),(13,"diamond",2),(22,"enchanted_book",1)])}
SPAWNERS={}
def gilded_artificer_vault_labyrinth():
    v=Voxels(radius=65,low=-35,high=87)
    for x in range(-43,44):
        for z in range(-39,40):
            d=(x/43)**2+(z/40)**2
            if d<1+.09*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,SLATE if (x+z)%4 else STONE)
    # central giant circular wall: carved concentric rings & static radial mechanical relief
    for y in range(1,54):
        for x in range(-26,27):
            d=x*x+(y-27)**2
            if d<=676:
                v.box(x,y,-4,x,y,4,DARK)
                if d>=500 or 260<=d<=320:v.box(x,y,-6,x,y,-4,COPPER if (x+y)%5 else GOLD)
                if 150<=d<=190:v.box(x,y,4,x,y,6,CUT)
    for angle in range(0,360,18):
        a=math.radians(angle)
        for i in range(7,25):
            x=round(i*math.cos(a));y=27+round(i*math.sin(a))
            v.box(x,y,-7,x,y+1,-6,COLUMN)
        x=round(24*math.cos(a));y=27+round(24*math.sin(a))
        v.box(x-2,y-2,-7,x+2,y+2,-5,COPPER);v.set(x,y,-8,LIGHT)
    # open gate below sculptural mechanism and real side arched halls
    v.box(-5,1,-9,5,11,10,AIR);v.box(-4,0,-13,4,0,29,CUT)
    arch(v,0,1,-7,5,10,2,CUT,GOLD);v.box(-4,1,-9,4,8,-4,AIR)
    for side in (-1,1):
        cx=side*20
        v.box(cx-6,0,-15,cx+6,25,-6,DARK);v.box(cx-5,1,-14,cx+5,24,-7,AIR)
        v.box(cx-2,1,-6,cx+2,6,-5,AIR)
        for dx in (-6,6):
            pillar(v,cx+dx,-6,1,26,COLUMN,COPPER)
            for y in (8,16,24):v.box(cx+dx-1,y,-7,cx+dx+1,y+1,-5,CUT)
        for y in range(27,40):
            r=max(0,6-(y-27)//2)
            v.octagon(cx,-10,y,y,r,SLATE if y%3 else COPPER)
        finial(v,cx,-10,40,GOLD)
        # actual separate small geared balcony, inaccessible decorative top only
        v.box(cx-4,9,-14,cx+4,9,-7,CUT)
        for z in (-12,-8):v.box(cx-3,10,z,cx-1,10,z+1,WOOD);v.set(cx-2,11,z+1,LIGHT)
    # Rear relief is a different radial mechanism, with recessed apertures, metal ribs and layered axle.
    for t in range(0,360,3):
        a=math.radians(t);x=round(22*math.cos(a));y=27+round(22*math.sin(a))
        v.box(x-1,y-1,5,x+1,y+1,7,COPPER)
        if t%15==0:v.box(x-2,y-2,7,x+2,y+2,8,CUT)
    for t in range(0,360,45):
        a=math.radians(t)
        for i in range(8,21):
            x=round(i*math.cos(a));y=27+round(i*math.sin(a))
            v.box(x,y,5,x,y+1,7,COLUMN if i%4 else GOLD)
    v.box(-5,22,6,5,32,8,SLATE);v.box(-3,24,9,3,30,10,COPPER)
    v.box(-2,25,11,2,29,12,AMETHYST);v.set(0,27,13,LIGHT)
    for side in (-1,1):
        for z in (4,8):
            x=side*20
            pillar(v,x,z,1,18,COLUMN,COPPER)
            for y in (5,10,15):v.box(x-1,y,z-1,x+1,y+1,z+1,CUT)
            v.line((x,18,z),(side*13,28,z),STONE,1)
    # two distinct forge and enamel wings, elevated command deck with proper stairs
    for side in (-1,1):
        cx=side*24
        v.box(cx-8,0,0,cx+8,11,17,SLATE);v.box(cx-7,1,1,cx+7,10,16,AIR)
        v.box(cx-4,1,17,cx+4,6,20,AIR)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,17,1,12,COLUMN,COPPER)
        v.box(cx-9,12,-1,cx+9,13,18,CUT)
        for y in range(14,23):
            r=max(1,8-(y-14)//2 if side<0 else 8-(y-14))
            v.box(cx-r,y,0,cx+r,y,17,SLATE if side<0 else COPPER)
            if r>2:v.box(cx-r+1,y,1,cx+r-1,y,16,AIR)
        for z in (4,13):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,4,z+2,BOOK)
        for z in (3,9,15):
            x=cx+side*8
            v.box(x,3,z-1,x,7,z+1,ICE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,10,COLUMN,COPPER)
            v.box(x+side,8,z-2,x+side,8,z+2,CUT)
        v.box(min(cx,0),0,20,max(cx,0),0,23,CUT);v.box(min(cx,0),1,20,max(cx,0),3,23,AIR)
    # mechanics central inspection gallery genuinely reachable behind giant face
    v.box(-10,19,-13,10,19,-2,CUT);v.box(-10,20,-13,10,24,-2,AIR)
    for x in (-9,9):
        v.box(x-1,20,-10,x+1,20,-7,WOOD);v.set(x,21,-8,LIGHT)
        v.box(x,20,-5,x,23,-3,BOOK)
    supported_stair(v,-6,19,-6,0,0,19,3,CUT)
    v.box(-7,19,-2,-5,19,0,CUT);v.box(-7,20,-2,-5,22,0,AIR)
    # three subterranean chambers, each has an independent graded stair and distinct layout
    v.box(-14,-10,-20,14,-1,7,DARK);v.box(-12,-7,-18,12,-2,5,AIR);v.box(-12,-8,-18,12,-8,5,CUT)
    supported_stair(v,7,6,7,-10,0,-8,3,CUT)
    for x in (-10,10):
        for z in (-15,-7,1):pillar(v,x,z,-7,-2,COLUMN,COPPER)
        v.box(x-1,-7,-14,x+1,-6,-12,SLATE);v.set(x,-5,-13,AMETHYST)
    for x in (-5,5):v.box(x,-7,-12,x,-4,-1,COPPER);v.box(x+(-1 if x<0 else 1),-7,-3,x+(-1 if x<0 else 1),-4,0,BOOK)
    # second seal chamber has a genuine narrow axial maze and an observation corridor
    v.box(-16,-21,5,16,-11,28,SLATE);v.box(-14,-18,7,14,-12,26,AIR);v.box(-14,-19,7,14,-19,26,CUT)
    supported_stair(v,-9,0,-9,18,-8,-19,3,CUT)
    for x in (-10,10):
        for z in (12,21):
            pillar(v,x,z,-18,-12,COLUMN,COPPER);v.box(x-2,-18,z-1,x+2,-17,z+1,CUT);v.set(x,-16,z,AMETHYST)
    for x,z0,z1 in ((-5,9,15),(5,17,25)):
        v.box(x,-18,z0,x,-14,z1,SLATE)
        for z in range(z0+1,z1,3):v.set(x,-16,z,GOLD)
    v.box(-4,-18,21,4,-17,24,GOLD);v.box(-3,-16,22,3,-16,23,IVORY);v.set(0,-15,23,LIGHT)
    v.box(-8,-19,17,-6,-19,20,CUT);v.box(-8,-18,17,-6,-16,20,AIR)
    # third seal vault hidden beneath the first, new independent east descent
    v.box(-14,-32,-12,14,-22,13,DARK);v.box(-12,-29,-10,12,-23,11,AIR);v.box(-12,-30,-10,12,-30,11,CUT)
    supported_stair(v,10,23,10,5,-19,-30,3,CUT)
    v.box(8,-30,3,10,-30,6,CUT);v.box(8,-29,3,10,-27,6,AIR)
    for x in (-10,10):
        for z in (-7,1,8):pillar(v,x,z,-29,-23,COLUMN,GOLD)
        v.box(x-1,-29,-6,x+1,-28,-4,SLATE);v.set(x,-27,-5,AMETHYST)
    v.box(-3,-29,-9,3,-28,-8,GOLD);v.box(-2,-27,-9,2,-27,-8,IVORY)
    v.box(-6,-29,7,-4,-29,9,WOOD);v.box(4,-29,7,6,-29,9,BOOK)
    v.box(-20,0,-8,20,0,-6,CUT);v.box(-20,1,-8,20,4,-6,AIR)
    v.box(-3,0,-8,3,0,-4,CUT);v.box(-3,1,-8,3,4,-4,AIR)
    v.goal('mechanism avenue',0,1,27);v.goal('west forge wing',-24,1,13);v.goal('east enamel archive',24,1,13);v.goal('gateway',0,1,-2);v.goal('upper inspection gallery',0,20,-5);v.goal('first seal room',0,-7,-11);v.goal('second seal room',0,-18,18);v.goal('third hidden master vault',0,-29,-3)
    for side in (-1,1):v.goal('gear tower ground archive '+str(side),side*20,1,-9)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
