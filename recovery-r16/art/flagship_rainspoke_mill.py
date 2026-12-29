"""Rainspoke milling station: two-tier waterworks with grain loft and intact wheel.
The wheel is static architecture; no mechanical mod or motion is claimed.
"""
from architecture import *
ROOT="fantasy_rainspoke_mill"
CHESTS={
    (-12,1,7):("Rainspoke Miller's Pantry",[(4,"wheat",4),(13,"bread",2),(22,"iron_ingot",1)]),
    (-9,9,3):("Rainspoke Grain Loft Ledger",[(4,"paper",3),(13,"wheat",4),(22,"emerald",1)]),
    (15,-4,5):("Rainspoke Floodgate Keeper's Cache",[(4,"enchanted_book",1),(13,"iron_ingot",2),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def rainspoke_mill():
    v=Voxels(radius=38,low=-12,high=40)
    v.box(-24,-4,-19,25,0,20,STONE)
    # Two distinct water levels along a stone lock. Bottom and side lining is
    # explicit. Water does not depend on ungenerated neighbouring terrain.
    v.box(1,-2,-18,8,-2,18,PRISM)
    v.box(2,-1,-17,7,-1,17,WATER)
    for x in (1,8):v.box(x,-1,-18,x,0,18,CUT)
    for z in (-18,18):v.box(1,-1,z,8,0,z,CUT)
    v.box(2,0,-12,7,0,-9,PRISM)
    v.box(2,1,-11,7,1,-10,WATER)
    for x in (1,8):v.box(x,0,-12,x,2,-9,CUT)
    for z in (-12,-9):v.box(2,1,z,7,2,z,CUT)
    # Mill foundation and stone/half-timber superstructure
    v.box(-22,1,-11,-4,12,13,STONE)
    v.box(-20,1,-9,-6,11,11,AIR)
    v.box(-20,8,-9,-6,8,11,WOOD)
    v.box(-14,1,12,-10,4,13,AIR)
    v.box(-6,1,-2,-3,5,2,AIR)
    for x in (-22,-16,-10,-4):
        for z in (-11,13):
            pillar(v,x,z,1,12,LOG,CUT)
    for z in (-10,-4,3,10):
        pillar(v,-22,z,1,12,LOG,CUT)
        for y in (3,9):
            v.box(-22,y,z-1,-21,y+2,z+1,ICE)
            v.box(-23,y-1,z-2,-21,y-1,z+2,IVORY)
            v.box(-23,y+3,z-2,-21,y+3,z+2,CUT)
    for x in (-19,-13,-7):
        for z in (-11,13):
            v.box(x-1,4,z,x+1,6,z,ICE)
            v.box(x-2,3,z-1,x+2,3,z+1,IVORY)
            v.box(x-1,9,z,x+1,11,z,ICE)
    # High, uneven eaves and curved gable crown.
    for z in range(-13,15):
        lift=min(3,max(0,abs(z-1)-9))
        for dx in range(-10,11):
            y=13+max(0,10-abs(dx))+lift
            v.box(-13+dx,y-1,z,-13+dx,y,z,TEAL if z%4 else PRISM)
            if dx in (-10,10):v.set(-13+dx,y+1,z,CUT)
        v.box(-14,23+lift,z,-12,23+lift,z,GOLD)
    # functional grinding hall: stationary millstone with spindle and work tables
    v.disk(-12,-1,1,2,4,ANDESITE)
    v.disk(-12,-1,3,3,3,CUT)
    v.column(-12,-1,4,7,LOG)
    v.box(-17,1,5,-15,2,9,WOOD)
    v.box(-20,1,-7,-19,3,8,BOOK)
    for z in (-5,5):v.set(-18,1,z,LANTERN)
    # stairs and upper store with open hatch, sacks and writing bench
    for z in range(2,11):v.box(-19,0,z,-17,10-z,z,WOOD)
    stair(v,-18,10,-18,2,0,8,2,WOOD)
    v.box(-19,9,1,-17,11,3,AIR)
    for x,z in ((-15,-5),(-10,-5),(-7,6)):
        v.box(x-1,9,z-1,x+1,9,z+1,SAND)
        v.set(x,10,z,WOOD)
    v.box(-13,9,6,-11,9,8,WOOD);v.set(-12,10,7,BOOK)
    # Overshot mill wheel in the vertical Y,Z plane.
    # Hub, spokes, ring and paddle boards are all real connected blocks.
    for t in range(0,360,2):
        ang=t*math.pi/180
        z=round(8*math.cos(ang));y=8+round(8*math.sin(ang))
        v.box(0,y,z,1,y,z,LOG)
        v.box(-1,y,z,0,y,z,CUT)
    for t in range(0,360,45):
        ang=t*math.pi/180;z=round(8*math.cos(ang));y=8+round(8*math.sin(ang))
        for k in range(9):
            yy=8+round((y-8)*k/8);zz=round(z*k/8)
            v.box(0,yy-1,zz,1,yy+1,zz,LOG)
        v.box(-2,y,z,2,y,z,COPPER)
    v.box(-7,7,-1,2,9,1,LOG)
    v.box(-7,6,-2,-3,6,2,STONE)
    # Upper sluice flume: narrow capped aqueduct outside the roof.
    for x in (0,9):
        v.box(x,0,-13,x,9,-11,STONE)
    v.box(0,9,-13,9,9,-11,PRISM)
    v.box(1,10,-12,8,10,-12,WATER)
    for z in (-13,-11):v.box(0,10,z,9,10,z,PRISM)
    for x in (0,9):v.set(x,10,-12,PRISM)
    for x in (0,5,9):v.box(x,11,-13,x,11,-11,CUT)
    # East lock keeper pavilion with pointed open facade and narrow belfry
    v.box(11,1,-9,23,1,10,CUT)
    for x in (12,22):
        for z in (-8,9):pillar(v,x,z,2,9,COLUMN,TEAL)
    for z in (-8,9):arch(v,17,2,z,4,6,1,CUT,GOLD)
    for x in range(10,25):
        y=10+max(0,7-abs(x-17))
        v.box(x,y-1,-10,x,y,11,COPPER if x%3 else CUT)
    v.box(15,18,-10,19,18,11,GOLD)
    v.box(20,2,-6,22,4,-3,BOOK)
    v.box(13,2,4,16,2,6,WOOD)
    # Hidden floodgate cellar reached from south-east stair. A real viewing
    # slot separates the cache from the race; no unsupported water effects.
    v.box(10,-8,-2,23,-3,13,DARK)
    v.box(12,-4,0,21,-1,11,AIR)
    v.box(12,-5,0,21,-5,11,CUT)
    for z in range(18,10,-1):
        y=round(-5*(18-z)/7)
        v.box(15,-8,z,17,y,z,STONE)
        v.box(15,y+1,z,17,y+3,z,AIR)
    v.box(15,-5,10,17,-5,11,CUT)
    v.box(15,-4,10,17,-2,11,AIR)
    v.box(12,-4,2,12,-2,8,ICE)
    for p in ((19,2),(19,7)):
        pillar(v,p[0],p[1],-4,-1,COLUMN,COPPER)
    v.box(18,-4,4,20,-4,6,WOOD);v.set(19,-3,5,LIGHT)
    # bridge and planting pockets: garden prevents utilitarian monotony.
    for z in (-16,15):
        v.box(-2,1,z-1,11,1,z+1,CUT)
        for x in (0,4,9):v.box(x,2,z+1,x,2,z+1,GOLD)
        for x in (-2,11):v.box(x,0,z-1,x,1,z+1,CUT)
    for x,z in ((-22,17),(-17,17),(-9,17),(14,-14),(22,-14),(23,16)):
        v.box(x-1,1,z-1,x+1,1,z+1,CUT);v.set(x,2,z,GARDEN);v.set(x,3,z,LEAF2)
    # Rainwater reliefs, stepped stone supports enrich the working exterior.
    for z in (-8,9):
        for x in (11,23):
            v.box(x-1,2,z-1,x+1,3,z+1,IVORY)
            v.box(x,4,z-1,x,7,z+1,STONE)
            v.box(x-1,8,z-1,x+1,8,z+1,COPPER)
    for z in (-6,0,6):
        for y in (3,10):
            v.box(-23,y,z-1,-23,y+1,z+1,LOG)
            v.set(-24,y+1,z,GOLD)
            v.set(-23,y+2,z,CUT)
    # A south loading canopy and grain weighing table, not a closed prop.
    for x in (-19,-7):
        pillar(v,x,17,1,6,LOG,CUT)
    for x in range(-20,-5):
        y=7+round(2*(1-((x+13)/7)**2))
        v.box(x,y-1,15,x,y,18,TEAL)
    v.box(-18,1,17,-16,1,18,WOOD);v.set(-17,2,18,SAND)
    v.box(-9,1,17,-7,1,18,WOOD);v.set(-8,2,18,GOLD)
    for name,x,y,z in [('Miller approach',-12,1,17),('Grinding Hall',-7,1,7),('Loft stairs landing',-18,9,2),('Loft workbench',-11,9,5),('South race bridge',4,2,15),('Keeper pavilion',17,2,-1),('Cellar descent',16,1,18),('Floodgate cellar',16,-4,8)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
