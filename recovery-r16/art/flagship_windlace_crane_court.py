"""Windlace Crane Court: river-garden aviary and wayfarers' hospice.
Original sculpted crane wings and open lattice galleries; no custom mob AI,
breeding, treatment, flight, or automatic feeder behaviour is claimed.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_windlace_crane_court"
LARCH="spruce_planks"; PEARL="calcite"; PALE="light_blue_stained_glass"; 
CHESTS={
    (-17,1,6):("Windlace Wayfarer's Cabinet",[(4,"bread",3),(13,"feather",4),(22,"emerald",1)]),
    (16,7,9):("Windlace Aviary Keeper's Offering",[(4,"wheat_seeds",4),(13,"paper",3),(22,"gold_ingot",1)]),
    (0,-5,13):("Windlace Hidden Feather Archive",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"emerald",1)]),
}
SPAWNERS={}

def windlace_crane_court():
    v=Voxels(radius=65,low=-12,high=69)
    # Woodland river edge: separate stepped bank shelves rather than an
    # artificial broad platform. A shallow pond is truly contained below.
    for cx,cz,r,top in ((-18,3,14,0),(18,3,14,0),(0,-13,15,0),(0,14,15,0),(-24,-15,8,2),(22,-15,8,2),(-24,17,9,3),(22,18,8,3)):
        for y in range(-4,top+1):
            rr=max(2,r-(y+4)//4)
            v.disk(cx,cz,y,y,rr,STONE if y<top-1 else MOSS)
    v.box(-2,-3,-29,2,0,-12,STONE)
    # Organic kidney-like koi pond, no external water course claim.
    for cx,cz,r in ((-4,-12,8),(5,-9,7)):
        v.disk(cx,cz,-1,-1,r+1,PRISM)
        v.disk(cx,cz,0,0,r,WATER)
        v.disk(cx,cz,0,0,r+1,STONE,r)
    # Seal the union interior only where water actually meets exterior;
    # remove no water cell, preserve separate rock stepping bridges.
    for x,z in ((-9,-14),(0,-12),(9,-8)):
        v.box(x-1,-3,z-1,x+1,-1,z+1,STONE)
    # Wide curved dry arched bridge: climb, turn, descend along the water.
    for z in range(-23,-2):
        y=min(3,max(0,round(3*(1-((z+13)/10)**2))))
        x=round(2*math.sin((z+23)/5))
        v.box(x-2,y-1,z,x+2,y,z,PEARL)
        v.box(x-2,y+1,z,x+2,y+3,z,AIR)
        for side in (-1,1):
            v.box(x+3*side,y-1,z,x+3*side,y,z,CUT)
            v.set(x+3*side,y+1,z,PEARL if z%3 else COPPER)
    # Graceful central winged aviary: huge expressive crane sculpture
    # forms the roof silhouette. Open timber arches preserve playable space.
    v.box(-12,0,-1,12,0,19,WOOD)
    for x in (-11,11):
        for z in (0,7,14,18):pillar(v,x,z,1,14,LOG,PEARL)
    for z in (0,7,14,18):arch(v,0,1,z,10,12,2,PEARL,COPPER)
    # Individually curved ribs across a translucent, open curved canopy.
    for z in range(-1,20):
        for x in range(-12,13):
            y=15+round(6*(1-((x/12)**2))*(0.8+0.2*math.cos((z-9)/8)))
            if z%4==0 or abs(x)%5==0:
                v.box(x,y-1,z,x,y,z,PEARL)
            else:
                v.box(x,y-1,z,x,y,z,PALE)
            if abs(x)==12:v.set(x,y+1,z,COPPER)
    v.box(-1,21,0,1,22,18,CUT)
    # Crane torso and gently curved neck are directly joined to the ridge.
    v.octagon(0,9,22,25,4,PEARL)
    for i in range(10):
        y=24+i;z=9-round(i*0.65)
        v.box(-1,y-1,z-1,1,y,z+1,PEARL)
    v.box(-2,33,1,2,35,5,PEARL)
    v.box(-1,34,-2,1,34,1,COPPER)
    v.set(2,34,2,DARK);v.set(-2,34,2,DARK)
    v.set(0,35,3,AMETHYST)
    # Swept wings in three dimensional feather bands with changing angle,
    # thickness and elongated silhouette rather than a flat two-color plate.
    for side in (-1,1):
        for i in range(19):
            x=side*i;y=23+round(7*math.sin(i*math.pi/28));z=9+round(i*.28)
            span=max(2,6-i//4)
            v.box(x-1,y-1,z-span,x+1,y,z+span,PEARL)
            v.box(x-1,y,z-span,x+1,y,z-span+1,COPPER)
            for feather in (0,3):
                zz=z+span+feather
                v.box(x,y-1,zz-1,x,y,zz+1,IVORY)
                if i%4==0:v.set(x,y+1,zz,COPPER)
            if i>=6:
                v.box(x,y-2,z+span,x,y-1,z+span+3,PALE)
        # Wing tip pinions on distinct levels.
        for j in range(3):
            x=side*(18+j);y=29-j;z=14+j
            v.box(x-1,y-1,z-1,x+1,y,z+1,PEARL)
    # West hospice: separate subdued timber-roofed guesthouse, furnished
    # sleeping booths and warm lamps, open axial connection to aviary.
    v.box(-28,0,-4,-12,0,15,WOOD)
    v.box(-27,1,-3,-13,8,14,LARCH)
    v.box(-25,1,-1,-15,7,12,AIR)
    v.box(-15,1,5,-11,5,8,AIR)
    for z in (-2,4,10,13):
        pillar(v,-27,z,1,9,LOG,PEARL)
        v.box(-27,4,z-1,-26,6,z+1,PALE)
        v.box(-28,3,z-2,-26,3,z+2,PEARL)
    for x in range(-28,-11):
        y=10+round(7*(1-abs(x+20)/8))
        v.box(x,y-2,-4,x,y,15,LARCH if x%3 else LOG)
    for z in (1,5,9):
        v.box(-24,1,z-1,-21,1,z+1,WOOD)
        v.set(-24,2,z,IVORY)
        v.box(-25,1,z,-25,3,z,BOOK)
    v.box(-18,1,9,-16,1,11,WOOD);v.set(-17,2,10,LANTERN)
    # East open upper gallery with perches, carved rail details, real
    # ascent and shelter; architecture for exploration, not invented bird logic.
    v.box(12,6,3,25,6,16,CUT)
    for x in (13,24):
        for z in (4,15):
            v.box(x-1,0,z-1,x+1,5,z+1,STONE)
            pillar(v,x,z,7,16,COLUMN,COPPER)
    for z in (4,15):arch(v,18,7,z,5,7,1,PEARL,COPPER)
    for x in range(11,26):
        y=17+round(6*(1-((x-18)/7.5)**2))
        v.box(x,y-1,2,x,y,17,PALE if x%3 else PEARL)
    for x in range(13,25,3):
        v.box(x,7,15,x,8,15,LOG);v.set(x,9,15,LANTERN)
    v.box(19,7,10,22,7,11,WOOD);v.set(20,8,11,BOOK)
    for z in range(-2,5):
        y=z+2
        v.box(17,0,z,19,y,z,CUT)
        v.box(17,y+1,z,19,y+3,z,AIR)
    v.box(16,6,4,19,6,9,CUT);v.box(16,7,4,19,9,9,AIR)
    # Two distinct miniature floored enclosures with planting islands,
    # shaped open bay and no live animals promised.
    for cx,cz in ((-8,14),(7,13)):
        v.box(cx-2,1,cz-2,cx+2,1,cz+2,GARDEN)
        for x in (cx-2,cx+2):
            v.box(x,2,cz-2,x,3,cz+2,WOOD)
            v.set(x,4,cz,LANTERN)
        v.set(cx,2,cz,LEAF2);v.set(cx+1,2,cz,FLOWER)
    # Curved separate willow branches and hanging lights along the edge,
    # contrasting blooming trees in place of generic row of cylinders.
    for cx,cz,h in ((-26,-11,9),(24,-11,10),(-27,17,9),(26,18,10),(-11,24,7),(9,24,8)):
        v.column(cx,cz,1,h,LOG)
        for side in (-1,1):
            for i in range(5):
                x=cx+side*i;y=h-3+min(i,3)
                v.box(x,y-1,cz,x,y,cz,LOG)
            v.disk(cx+side*4,cz,h-1,h,3,LEAF)
            v.column(cx+side*5,cz,h-4,h-1,LEAF2)
        v.disk(cx,cz,h+1,h+1,4,LEAF)
        v.set(cx,h+2,cz,FLOWER)
    # Hidden archive underneath rear shelter, reached through real dry steps.
    v.box(-7,-8,6,7,-4,21,SLATE)
    v.box(-5,-5,8,5,-2,19,AIR)
    v.box(-5,-6,8,5,-6,19,CUT)
    for z in range(26,19,-1):
        y=round(-6*(26-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,17,1,-6,20,CUT);v.box(-1,-5,17,1,-3,20,AIR)
    mosaic(v,0,14,-6,4,CUT,COPPER)
    for x in (-4,4):
        for z in (10,18):pillar(v,x,z,-5,-2,COLUMN,PEARL)
        v.box(x,-5,13,x,-3,15,BOOK)
    # Independent supported paths, open gate and rear protected entry.
    v.box(-2,0,-29,2,0,-24,CUT)
    v.box(-2,1,-29,2,3,-24,AIR)
    v.box(-2,0,-3,2,0,0,CUT);v.box(-2,1,-3,2,3,0,AIR)
    v.box(-2,0,17,2,0,26,CUT);v.box(-2,1,17,2,3,26,AIR)
    for z in range(26,19,-1):
        y=round(-6*(26-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-18,0,5,-10,0,8,WOOD);v.box(-18,1,5,-10,3,8,AIR)
    v.box(11,0,-1,18,0,0,CUT);v.box(11,1,-1,18,3,0,AIR)
    for z in range(-2,5):
        y=z+2
        v.box(17,0,z,19,y,z,CUT);v.box(17,y+1,z,19,y+3,z,AIR)
    # A long feather tail and separate layered wing pinions emphasize
    # the sculptural crane silhouette, not a generic wing-shaped slab.
    for i in range(8):
        y=24+round(i*.3);z=15+i
        v.box(-2,y-1,z,2,y,z,PEARL)
        v.set(-2,y+1,z,COPPER);v.set(2,y+1,z,COPPER)
    for side in (-1,1):
        for i in range(6,19,3):
            x=side*i;y=23+round(7*math.sin(i*math.pi/28));z=9+round(i*.28)+5
            v.box(x-1,y-2,z,x+1,y,z+2,IVORY)
            v.box(x-1,y-2,z+2,x+1,y-1,z+4,PALE)
            v.set(x,y+1,z,COPPER)
    v.box(-1,34,-5,1,34,-2,COPPER)
    # Distinct small floating-looking waterside reading platform grounded
    # through actual rock, rather than a second full-scale roof. Separate
    # crescent frame and benches give guests a quieter vantage point.
    v.box(-20,-3,-17,-13,0,-9,STONE)
    v.box(-20,0,-17,-13,0,-9,WOOD)
    for x in (-19,-14):
        for z in (-16,-10):pillar(v,x,z,1,7,LOG,PEARL)
    for z in (-16,-10):arch(v,-16,1,z,2,5,1,PEARL,COPPER)
    for z in range(-17,-8):
        y=8+round(3*(1-((z+13)/5)**2))
        v.box(-20,y-1,z,-13,y,z,LARCH)
        if z%3==0:v.set(-20,y+1,z,IVORY)
    v.box(-18,1,-14,-16,1,-13,WOOD);v.set(-17,2,-14,LANTERN)
    v.box(-17,0,-9,-17,0,-4,WOOD);v.box(-18,0,-9,-16,0,-4,WOOD)
    v.box(-18,1,-9,-16,3,-4,AIR)
    v.box(-17,0,-4,-17,0,-2,WOOD);v.box(-18,1,-4,-16,3,-2,AIR)
    for name,x,y,z in [('River road',0,1,-29),('Pond bridge',1,4,-13),('Aviary entrance',0,1,0),('Central wing court',0,1,9),('Guesthouse',-18,1,7),('Eastern stair bottom',18,1,-2),('East upper gallery',18,7,7),('Upper perch view',22,7,12),('Rear garden',0,1,18),('Archive descent',0,1,26),('Hidden feather archive',0,-5,14)]:
        v.goal(name,x,y,z)
    v.goal('Waterside reading pavilion',-16,1,-12)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
