"""Cinderwake thermal baths: terraced public sanctuary with concealed spring archive.
Authored voxel geometry, not an installed feature. No custom gameplay claim.
"""
from architecture import *
ROOT="fantasy_cinderwake_thermal_baths"
CHESTS={
    (-17,2,1):("Cinderwake Attendant's Cabinet",[(4,"honey_bottle",2),(13,"paper",3),(22,"gold_ingot",1)]),
    (16,5,8):("Cinderwake Pilgrim's Offering",[(4,"amethyst_shard",3),(13,"bread",2),(22,"emerald",1)]),
    (0,-5,9):("Cinderwake Sealed Spring Archive",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def thermal_baths():
    v=Voxels(radius=38,low=-12,high=40)
    # stepped terrain plinth and wall-recessed lower archive
    v.box(-29,-3,-23,29,0,23,DARK)
    v.box(-28,0,-22,28,0,22,STONE)
    v.box(-10,-8,-8,10,-4,15,SLATE)
    v.box(-8,-5,-6,8,-2,13,AIR)
    v.box(-8,-6,-6,8,-6,13,CUT)
    for x in (-7,7):
        for z in (-4,2,8,12):
            pillar(v,x,z,-5,-2,COLUMN,COPPER)
            v.set(x,-2,z,LIGHT)
    for z in (4,7,10):
        v.box(-6,-5,z,-4,-4,z,BOOK)
        v.box(4,-5,z,6,-5,z,WOOD);v.set(5,-4,z,GOLD)
    mosaic(v,0,8,-6,5,CUT,PRISM)
    for z in range(-22,-14):v.box(-1,-8,z,1,round(-6*(z+22)/7),z,STONE)
    stair(v,0,-22,0,-15,0,-6,3,STONE)
    v.box(-2,-6,-15,2,-6,-6,STONE)
    v.box(-2,-5,-15,2,-3,-6,AIR)
    # east hill terrace and covered ramp
    v.box(7,1,-17,27,4,20,STONE)
    v.box(8,4,-16,26,4,19,CUT)
    stair(v,3,-18,11,-18,0,4,3,CUT)
    v.box(10,4,-18,15,4,-16,CUT)
    # central domed hot bath ring, deep masonry and filigree
    v.disk(0,0,1,10,11,CUT,9)
    v.disk(0,0,11,11,12,IVORY,9)
    for y,r in ((12,11),(13,10),(14,10),(15,9),(16,8),(17,7),(18,6),(19,5),(20,4),(21,3),(22,2)):
        v.disk(0,0,y,y,r,COPPER if y%3 else CUT,max(1,r-2))
    v.disk(0,0,23,23,3,GOLD)
    finial(v,0,0,24,COPPER)
    for i,(dx,dz) in enumerate(((0,-10),(10,0),(0,10),(-10,0),(7,-7),(7,7),(-7,7),(-7,-7))):
        pillar(v,dx,dz,1,11,COLUMN,DARK)
        for y in range(12,21):
            p=(round(dx*(22-y)/11),round(dz*(22-y)/11))
            v.set(p[0],y,p[1],IVORY)
    for z in (-10,10):
        arch(v,0,1,z,3,7,2,IVORY,COPPER)
    for x in (-9,9):
        v.box(x-1,4,-3,x+1,8,3,AMETHYST)
        for z in (-3,0,3):v.box(x-1,4,z,x+1,8,z,COLUMN)
        v.box(x-2,3,-4,x+2,3,4,IVORY)
        v.box(x-2,9,-4,x+2,9,4,COPPER)
    # recessed pool, stone base beneath each water cell
    v.disk(0,0,-1,-1,6,PRISM)
    v.disk(0,0,0,0,5,WATER)
    v.disk(0,0,0,0,7,IVORY,6)
    for x,z in ((-7,-3),(-7,3),(7,-3),(7,3)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD)
        v.set(x,2,z,LANTERN)
    # west reception hall: articulated roof, double bay, shelves, counter
    v.box(-26,1,-11,-13,1,10,CUT)
    v.box(-26,2,-11,-13,9,10,STONE)
    v.box(-24,2,-9,-15,8,8,AIR)
    v.box(-18,1,-12,-15,4,-9,AIR)
    for x in (-26,-20,-13):
        for z in (-11,10):pillar(v,x,z,1,10,COLUMN,COPPER)
    for z in range(-8,9,5):
        v.box(-26,4,z-1,-25,7,z+1,ICE)
        v.box(-27,3,z-2,-25,3,z+2,IVORY)
        v.box(-27,8,z-2,-25,8,z+2,COPPER)
    for dy in range(7):
        v.box(-27+dy,10+dy,-12,-12-dy,10+dy,11,COPPER if dy%2==0 else DARK)
    v.box(-21,17,-12,-18,17,11,GOLD)
    v.box(-22,2,5,-18,2,7,WOOD)
    v.box(-24,2,-7,-24,5,5,BOOK)
    for z in (-4,3):v.set(-23,2,z,LIGHT)
    # east open cooling pool in the hill terrace, raised pavilion
    v.box(12,4,-5,24,4,6,PRISM)
    v.box(13,5,-4,23,5,5,WATER)
    for x in (12,24):v.box(x,5,-5,x,5,6,IVORY)
    for z in (-5,6):v.box(12,5,z,24,5,z,IVORY)
    for x in (12,18,24):
        for z in (-7,8):pillar(v,x,z,5,13,COLUMN,COPPER)
    for x in range(11,26):
        crown=14+round(5*(1-((x-18)/7)**2))
        v.box(x,crown-1,-8,x,crown,9,CUT if x%3==0 else COPPER)
        v.box(x,crown,-8,x,crown,-7,GOLD)
        v.box(x,crown,8,x,crown,9,GOLD)
    for z in (-7,8):
        for x in (15,21):
            v.box(x,13,z,x,17,z,CUT);v.set(x,12,z,LIGHT)
    # paired small steam chimneys at west, differing heights
    for cx,cz,h in ((-26,15,22),(-19,15,16)):
        v.disk(cx,cz,1,3,3,SLATE)
        v.disk(cx,cz,4,h,2,BRICK,1)
        for y in range(5,h,4):v.disk(cx,cz,y,y,3,COPPER,1)
        v.disk(cx,cz,h+1,h+1,3,CUT,1)
        v.disk(cx,cz,h+2,h+2,2,DARK,1)
    # entry promenade and low garden arcades, distinct furnishing
    for x in (-25,-19,-13,13,19,25):
        if x>0:continue
        pillar(v,x,-18,1,7,COLUMN,COPPER)
    for x in (-22,-16):arch(v,x,1,-18,2,5,1,CUT,GOLD)
    for x in (-24,-18,-12):
        v.box(x-2,1,-15,x+2,1,-13,GARDEN)
        for q in (-1,1):v.set(x+q,2,-14,LEAF2)
    # Recessed plinth panels and projecting stepped cornice, with actual
    # sculptural spring emblems instead of a bare rectangular foundation.
    for z in (-23,23):
        v.box(-29,-2,z,29,-2,z,CUT)
        for cx in (-23,-14,14,23):
            v.box(cx-3,-3,z,cx+3,-1,z,SLATE)
            v.set(cx,-2,z,AMETHYST)
            for x in (cx-2,cx+2):v.set(x,-2,z,COPPER)
    # Distinct resting pavilions and low flowering planters off route.
    for cx in (-11,8):
        v.box(cx-2,0,17,cx+2,0,21,CUT)
        for x in (cx-2,cx+2):
            pillar(v,x,19,1,6,COLUMN,COPPER)
        v.box(cx-3,6,17,cx+3,6,21,COPPER)
        v.box(cx-2,7,18,cx+2,7,20,CUT)
        v.box(cx-1,8,19,cx+1,8,19,GOLD)
        v.box(cx-1,1,20,cx+1,1,20,WOOD)
        v.set(cx,2,20,LANTERN)
    for x,z in ((-24,20),(-15,20),(25,17),(25,-13),(-6,21),(3,21)):
        y=5 if x>8 and -17<=z<=20 else 1
        v.box(x-1,y,z-1,x+1,y,z+1,IVORY)
        v.set(x,y+1,z,GARDEN);v.set(x,y+2,z,LEAF2)
    for name,x,y,z in [('Spring steps',0,1,-22),('Central hot bath approach',0,1,-8),('West reception',-17,2,-8),('East cooling terrace',15,5,-10),('Pilgrim resting court',16,5,9),('Sealed spring archive',0,-5,6)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest')
        v.goal(name+' approach',x,y,z-1)
    return v
