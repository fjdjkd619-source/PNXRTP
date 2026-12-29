"""Wyrmjaw ossuary: multi-level dungeon shaped around an ancient fossil jaw.
Spawner fixtures are authored holders only; no native boss or custom combat claim.
"""
from architecture import *
ROOT="fantasy_wyrmjaw_ossuary"
CHESTS={
    (-12,-3,8):("Wyrmjaw First Bone Cache",[(4,"bone",4),(13,"coal",3),(22,"iron_ingot",1)]),
    (13,-11,11):("Wyrmjaw Sentinel's Reserve",[(4,"iron_sword",1),(13,"gold_ingot",2),(22,"emerald",1)]),
    (0,-21,20):("Wyrmjaw Heart of the Fossil",[(4,"diamond_sword",1),(13,"echo_shard",3),(22,"diamond",1)]),
}
SPAWNERS={(-10,-3,14):"minecraft:skeleton",(10,-11,17):"minecraft:stray"}

def wyrmjaw_ossuary():
    v=Voxels(radius=42,low=-27,high=40)
    v.octagon(0,0,-3,0,27,SLATE)
    # Layered fossil arch, not an actual creature. Two curved ivory
    # cheekbones and angled deep ribs frame the dark mouth.
    for side in (-1,1):
        for i in range(13):
            x=side*(15-i//2);z=-8+i;y=1+i
            v.box(x-2,1,z-1,x+2,y,z+1,BASALT)
            v.box(x-3,y,z-2,x+3,y+1,z+2,IVORY)
            v.box(x-2,y+2,z-1,x+2,y+2,z+1,WHITE)
        for k,z in enumerate((-4,3,10)):
            x=side*(11-k)
            for y in range(8,19-k):
                xx=x-side*round((y-8)/3)
                v.box(xx-1,y,z-1,xx+1,y,z+1,IVORY)
            v.box(x-2,1,z-2,x+2,8,z+2,SLATE)
            v.box(x-2,8,z-2,x+2,8,z+2,CUT)
    for z,half,height in ((-10,11,15),(-7,9,13),(-4,7,11)):
        arch(v,0,1,z,half,height,2,WHITE,AMETHYST)
    v.box(-12,0,-19,12,0,-9,CUT)
    # Teeth form a decorative rib crown outside the traversable mouth.
    for x in (-8,-5,5,8):
        v.box(x-1,12,-11,x+1,14,-10,WHITE)
        v.set(x,11,-11,IVORY)
    for x in (-19,19):
        pillar(v,x,-9,1,16,COLUMN,SLATE);finial(v,x,-9,17,AMETHYST)
    # Main ossuary: broad first hall with ribbed columns and side caches.
    v.box(-22,-7,-5,22,-1,22,DARK)
    v.box(-20,-3,-3,20,0,20,AIR)
    v.box(-20,-4,-3,20,-4,20,CUT)
    for x in (-16,-7,7,16):
        for z in (2,9,17):
            pillar(v,x,z,-3,0,COLUMN,DARK)
    for x,z in ((-14,4),(14,4),(-14,12),(14,12)):
        v.box(x-2,-3,z-1,x+2,-2,z+1,SLATE)
        v.set(x,-2,z,WHITE)
    # Real entrance stair (first floor -4) with support below and open headroom.
    for z in range(-13,-3):
        y=round(-4*(z+13)/9)
        v.box(-2,-7,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    # Second floor maze of distinct alcoves and crossing galleries.
    v.box(-20,-15,2,20,-8,26,SLATE)
    v.box(-18,-11,4,18,-8,24,AIR)
    v.box(-18,-12,4,18,-12,24,CUT)
    # Narrow walls produce three distinct approach lanes and genuine turns.
    for x,z0,z1 in ((-10,5,14),(-3,12,23),(5,5,14),(12,15,23)):
        v.box(x,-11,z0,x,-8,z1,DARK)
        for z in range(z0+1,z1,4):v.set(x,-10,z,WHITE)
    for x,z in ((-15,9),(-5,17),(8,20),(15,8)):
        v.box(x-2,-11,z-1,x+2,-10,z+1,SLATE)
        v.set(x,-10,z,AMETHYST)
    # First to second level down the east stair; route connects east wing
    # to central maze without teleportation or an invented ladder.
    for z in range(2,15):
        y=-4-round(8*(z-2)/12)
        v.box(17,-15,z,19,y,z,CUT)
        v.box(17,y+1,z,19,y+3,z,AIR)
    v.box(14,-12,14,18,-12,16,STONE)
    v.box(14,-11,14,18,-9,16,AIR)
    # Third level heart chamber: broad radial shrine and two sealed pools.
    v.box(-15,-25,11,15,-18,32,DARK)
    v.box(-13,-21,13,13,-17,30,AIR)
    v.box(-13,-22,13,13,-22,30,CUT)
    for z in range(10,21):
        y=-12-round(10*(z-10)/10)
        v.box(-16,-25,z,-14,y,z,STONE)
        v.box(-16,y+1,z,-14,y+3,z,AIR)
    v.box(-15,-22,19,-9,-22,21,STONE)
    v.box(-15,-21,19,-9,-19,21,AIR)
    for cx in (-9,9):
        v.box(cx-2,-22,24,cx+2,-22,28,PRISM)
        v.box(cx-1,-21,25,cx+1,-21,27,WATER)
        for xx in (cx-2,cx+2):v.box(xx,-21,24,xx,-21,28,CUT)
        for zz in (24,28):v.box(cx-2,-21,zz,cx+2,-21,zz,CUT)
        for z in (15,23,29):pillar(v,cx,z,-21,-17,COLUMN,AMETHYST)
    mosaic(v,0,22,-22,8,CUT,AMETHYST)
    for x in (-4,4):
        pillar(v,x,27,-21,-17,COLUMN,DARK)
    v.box(-3,-21,27,3,-20,29,SLATE)
    v.box(-2,-19,28,2,-18,28,AMETHYST)
    # Surface shattered memorial needles and rocky exposed bone reliefs.
    for cx,cz,h in ((-22,7,16),(21,11,19),(-19,18,12),(17,19,14)):
        v.column(cx,cz,-4,h,BASALT)
        for y in range(3,h,3):v.box(cx-1,y,cz-1,cx+1,y,cz+1,SLATE)
        v.box(cx-1,h,cz-1,cx+1,h,cz+1,CUT);v.set(cx,h+1,cz,AMETHYST)
    # Sculpted stylised fossil forehead and paired horns, bonded to the
    # cheekbone mass. A series of jagged teeth gives the entrance its own
    # silhouette without obstructing the walkable jaw.
    for side in (-1,1):
        for i in range(10):
            x=side*(11+i//2);z=-4+i//2;y=15+i
            v.box(x-1,y-1,z-1,x+1,y,z+1,WHITE)
            v.box(x-1,y-1,z-2,x+1,y-1,z,IVORY)
        cx=side*9
        v.box(cx-3,13,-8,cx+3,17,-5,WHITE)
        v.box(cx-2,14,-9,cx+2,16,-8,SLATE)
        v.box(cx-1,15,-9,cx+1,15,-9,AMETHYST)
        for z in (-5,0,5):
            x=side*12
            v.box(x-1,9,z-1,x+1,12,z+1,WHITE)
            v.set(x,8,z,CUT)
    for x in range(-7,8):
        y=18+round(4*(1-(x/7)**2))
        v.box(x,y-1,-5,x,y,-2,WHITE)
        v.box(x,y-2,-4,x,y-2,-2,CUT)
    # First chamber carved sarcophagus caps and distinct floor inlays.
    for x,z in ((-13,5),(13,5),(-13,15),(13,15)):
        v.box(x-2,-3,z-1,x+2,-3,z+1,SLATE)
        v.box(x-1,-2,z-1,x+1,-2,z+1,WHITE)
        v.set(x,-1,z,AMETHYST)
    for x in (-5,5):
        for z in (5,8,11,14,17):
            v.set(x,-4,z,CUT)
    for label,x,y,z in [('Ossuary road',0,1,-19),('Mouth descent',0,1,-13),('First chamber',0,-3,8),('East stair entrance',18,-3,2),('Maze east gallery',16,-11,15),('Maze central crossing',0,-11,9),('Lower west stair',-15,-11,10),('Heart chamber',-9,-21,20),('Heart altar approach',0,-21,23)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    for (x,y,z),mob in SPAWNERS.items():
        v.set(x,y-1,z,SLATE);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'mob_spawner');v.goal('Spawner approach '+mob,x,y,z-1)
    return v
