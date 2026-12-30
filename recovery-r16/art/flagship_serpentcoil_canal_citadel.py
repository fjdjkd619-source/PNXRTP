"""Serpentcoil Canal Citadel: a wide fortress with a coiling serpent
sculpture around a central canal garden, actual guard courtyards and secret rooms."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_serpentcoil_canal_citadel'
CHESTS={
 (-26,1,-7):('The coil guard payroll',[(4,'iron_ingot',4),(13,'bread',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The canal keeper reserve',[(4,'gold_ingot',4),(13,'emerald',3),(22,'spyglass',1)]),
 (0,15,-18):('The serpent crown seal',[(4,'amethyst_shard',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The secret coil archive',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def serpentcoil_canal_citadel():
    v=Voxels(radius=61,low=-12,high=69)
    # Large coiling fortification plan with distinct inner palace, two
    # outer defensive gatehouses, and true central reflecting canal.
    v.octagon(0,0,-2,0,39,CUT)
    v.box(-7,0,34,7,0,48,CUT)
    # Rounded carved defensive walls form a serpent's body; structural
    # segments intentionally wrap rather than identical rectangular curtain.
    for k in range(72):
        a=k*math.tau/72;x=round(36*math.cos(a));z=round(36*math.sin(a))
        if z>28 and abs(x)<9:continue
        v.disk(x,z,1,11,4,PRISM)
        if k%4==0:
            v.disk(x,z,12,12,5,IVORY,3);v.column(x,z,11,16,TEAL);v.set(x,17,z,GOLD)
            v.box(x-1,5,z-1,x+1,8,z+1,ICE)
    # Canal with two physically contained water reaches, bridged footpaths.
    for cx in (-12,12):
        v.box(cx-6,0,-3,cx+6,0,19,CUT)
        v.box(cx-5,1,-2,cx+5,1,18,IVORY)
        v.box(cx-4,1,-1,cx+4,1,17,WATER)
        v.box(cx-4,2,-1,cx+4,2,17,AIR)
        for z in (4,13):
            v.box(cx-7,2,z-1,cx+7,2,z+1,CUT)
            for x in (cx-6,cx+6):v.set(x,3,z,GOLD)
    # Two independent guard and customs buildings, colonnades and arch roofs.
    for side in (-1,1):
        cx=side*26
        v.box(cx-10,0,-16,cx+10,0,9,CUT)
        v.box(cx-10,1,-16,cx+10,13,9,DARK if side<0 else IVORY)
        v.box(cx-9,1,-15,cx+9,12,8,AIR)
        v.box(cx-4,1,8,cx+4,7,11,AIR)
        for z in (-12,-4,4):
            x=cx+side*10;pillar(v,x,z,1,13,COLUMN,TEAL)
            v.box(x-1,5,z-2,x+1,9,z+2,AMETHYST)
            v.box(x-2,4,z-3,x+2,4,z+3,GOLD)
        for y in range(14,26):
            r=max(1,11-(y-14));v.box(cx-r-1,y,-17,cx-r+1,y,10,SLATE if side<0 else PRISM)
            v.box(cx+r-1,y,-17,cx+r+1,y,10,SLATE if side<0 else PRISM)
        v.box(cx-3,26,-17,cx+3,26,10,GOLD)
        for z in (-12,-4,5):v.box(cx-6,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,BOOK if side<0 else GOLD)
    # Central palace with real raised throne gallery inside temple.
    v.box(-15,0,-30,15,0,-8,CUT)
    v.box(-15,1,-30,15,32,-8,IVORY);v.box(-13,1,-28,13,31,-10,AIR)
    v.box(-5,1,-10,5,8,-6,AIR)
    v.box(-13,14,-28,13,14,-10,CUT)
    supported_stair(v,-11,-11,-11,-28,0,14,3,IVORY)
    for x in (-10,10):
        for z in (-25,-18,-12):pillar(v,x,z,1,30,COLUMN,TEAL)
    v.box(-4,15,-25,4,15,-22,WOOD);v.set(0,16,-24,AMETHYST)
    for x in(-8,8):v.box(x-2,15,-20,x+2,15,-19,WOOD);v.set(x,16,-19,BOOK)
    # Huge serpent head and crest over the actual palace crown, with
    # raised sculpted jaw, crystalline eyes, and flowing stone crown.
    v.line((0,31,-18),(0,45,-15),PRISM,3)
    v.box(-8,41,-16,8,48,-7,TEAL);v.box(-6,40,-9,6,43,-2,PRISM)
    v.box(-5,44,-7,5,46,0,PRISM)
    for side in (-1,1):
        x=side*6;v.box(x-2,45,-6,x+2,47,-4,GOLD)
        v.set(x,46,-3,AMETHYST);v.set(x,47,-3,LIGHT)
        v.line((side*6,48,-12),(side*11,56,-17),PRISM,1)
        v.set(side*11,57,-17,GOLD)
    v.box(-4,40,-3,4,40,1,SLATE)
    for x in (-5,5):v.column(x,-2,39,42,IVORY)
    # Carved palace eaves and fanned scale roof.
    for y in range(33,43):
        r=max(1,round(16*(1-(y-33)/10)**.7))
        v.disk(0,-18,y,y,r,TEAL,max(0,r-3))
        if y%3==0:v.disk(0,-18,y,y,r+1,IVORY,r)
    # Bold frontal serpent face with deep amber eyes and drooping fangs
    # raised forward beyond the roof; detailed outer scales and arch bays.
    v.box(-8,43,-5,8,48,1,PRISM)
    for side in (-1,1):
        x=side*6;v.box(x-2,45,1,x+2,47,3,GOLD);v.set(x,46,4,AMETHYST)
        v.box(x-1,41,0,x+1,43,3,IVORY)
        for z in (-27,-19,-11):
            x=side*15;pillar(v,x,z,1,30,COLUMN,TEAL)
            v.box(x-1,9,z-2,x+1,15,z+2,ICE)
            v.box(x-2,16,z-3,x+2,17,z+3,GOLD)
    v.box(-5,42,1,5,43,5,SLATE);v.box(-4,44,2,4,45,5,TEAL)
    # Actual hidden archive under central court.
    v.box(-11,-9,-20,11,-1,-5,DARK);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,-4,7,-13,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.box(-5,0,19,5,0,48,CUT);v.box(-5,1,19,5,6,48,AIR)
    for x in (-7,7):pillar(v,x,37,1,12,COLUMN,TEAL)
    arch(v,0,1,37,5,10,2,IVORY,GOLD);v.box(-4,1,34,4,7,48,AIR)
    v.goal('coil outer gate',0,1,46);v.goal('west guardhall',-26,1,-4);v.goal('east canal office',26,1,-4);v.goal('central palace gallery',0,15,-19);v.goal('lower coil archive',0,-7,-11)
    # Accessible inner curtain-walk and an independently supported western lookout
    # overlooking the canal without disturbing a single contained water cell.
    v.box(-37,12,10,-24,12,22,CUT);v.box(-36,13,11,-25,16,21,AIR)
    for x in (-37,-24):
        for z in (10,16,22):pillar(v,x,z,1,16,COLUMN,TEAL)
    for z in (10,22):
        for x in range(-35,-24,4):
            pillar(v,x,z,13,18,COLUMN,GOLD)
            v.box(x-1,18,z-1,x+1,19,z+1,IVORY)
    for x in range(-38,-23):
        yy=20+round(4*(1-abs(x+30)/8))
        v.box(x,yy-2,9,x,yy,23,PRISM)
        if x%3==0:v.box(x,yy+1,9,x,yy+1,23,TEAL)
    v.box(-35,13,17,-32,13,20,WOOD);v.set(-34,14,18,LIGHT)
    v.box(-29,0,27,-4,0,29,CUT);v.box(-29,1,27,-4,4,29,AIR)
    supported_stair(v,-28,28,-28,16,0,12,3,CUT)
    v.box(-29,0,26,-24,0,30,CUT);v.box(-29,1,26,-24,3,30,AIR)
    v.box(-28,12,15,-26,12,19,CUT);v.box(-28,13,15,-26,15,19,AIR)
    supported_stair(v,-28,28,-28,16,0,12,3,CUT)
    v.box(-32,12,14,-28,12,15,CUT);v.box(-32,13,14,-28,15,15,AIR)
    v.goal('western canal wall watch loggia',-32,13,14)
    # East customs building's actual upper map room, projecting canal-side gallery.
    v.box(17,8,-15,35,8,7,CUT);v.box(17,9,-14,35,12,7,AIR)
    for z in (-12,-4,4):
        v.box(36,9,z-2,36,11,z+2,AMETHYST)
        for dz in (-3,3):pillar(v,37,z+dz,8,14,COLUMN,TEAL)
        v.box(36,8,z-3,38,8,z+3,GOLD)
        v.box(37,12,z-3,38,12,z+3,IVORY)
    v.box(19,9,-13,22,9,-10,WOOD);v.set(21,10,-12,LIGHT)
    v.box(31,9,3,33,12,5,BOOK)
    supported_stair(v,30,6,30,-3,0,8,3,CUT)
    v.goal('eastern canal charts office',25,9,1)
    # Articulated serpent scale relief on outer body above the ground and water level.
    for k in range(0,72,3):
        a=k*math.tau/72;x=round(40*math.cos(a));z=round(40*math.sin(a))
        if z>28 and abs(x)<10:continue
        for y in (5,9):
            v.box(x-1,y,z-1,x+1,y+1,z+1,TEAL)
            v.set(x,y+2,z,GOLD if k%2 else IVORY)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
