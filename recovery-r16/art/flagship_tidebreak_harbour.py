"""Tidebreak Harbour: a full coastal trade basin with two docks and a static cargo ship.
The bounded water model is not an accepted ocean-site placement.
"""
from architecture import *
ROOT="fantasy_tidebreak_harbour"
TIMBER="dark_oak_log"; SPRUCE="spruce_planks"; WHITE2="white_terracotta"
CHESTS={
    (-23,5,-11):("Tidebreak Harbourmaster",[(4,"paper",3),(13,"compass",1),(22,"gold_ingot",2)]),
    (20,5,-11):("Tidebreak Customs Crate",[(4,"iron_ingot",3),(13,"emerald",2),(22,"gold_ingot",1)]),
    (0,5,14):("Tidebreak Cargo Hold",[(4,"bread",3),(13,"prismarine_shard",3),(22,"gold_ingot",1)]),
    (-31,13,3):("Tidebreak Beaconkeeper",[(4,"spyglass",1),(13,"amethyst_shard",3),(22,"emerald",1)]),
    (0,-5,-9):("Tidebreak Sealed Tide Vault",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def tidebreak_harbour():
    v=Voxels(radius=65,low=-12,high=69)
    # Complete bounded basin: irregular coastline and actual solid water
    # floor, thick breakwater with open harbour mouth represented as a
    # bounded author model, not an unrestricted ocean.
    v.box(-42,-3,-30,42,-1,35,STONE)
    v.box(-40,0,-13,40,0,33,WATER)
    for x in (-41,41):v.box(x,0,-14,x,1,34,PRISM)
    for z in (-14,34):v.box(-41,0,z,41,1,z,PRISM)
    # Northern coast is a raised irregular shelf with multiple carved
    # erosion ledges and an actual trade street.
    for y in range(0,5):
        for x in range(-39,40):
            for z in range(-29,-6):
                edge=-11+round(3*math.sin(x/6))
                if z<=edge-y//2:v.set(x,y,z,STONE if y%2 else MOSS)
    v.box(-37,4,-25,37,4,-12,CUT)
    v.box(-37,5,-25,37,8,-12,AIR)
    # Two distinct cargo piers and a central loading quay: supported deck
    # with real columns in the basin and traversable connection to road.
    for x,z0,z1 in ((-21,-18,24),(21,-18,26)):
        v.box(x-3,4,z0,x+3,4,z1,WOOD)
        for z in range(z0,z1+1,5):
            for xx in (x-2,x+2):
                v.box(xx-1,0,z-1,xx+1,3,z+1,TIMBER)
                v.set(xx,5,z,LANTERN)
    v.box(-24,4,13,24,4,17,CUT)
    for x in range(-24,25,6):
        for z in (13,17):v.box(x-1,0,z-1,x+1,3,z+1,STONE)
    # West harbourmaster lodge: harbour charts and warm timber roof.
    v.box(-32,4,-24,-14,4,-8,WOOD)
    v.box(-30,5,-22,-16,11,-10,SPRUCE)
    v.box(-28,5,-20,-18,10,-12,AIR)
    v.box(-25,5,-11,-21,8,-9,AIR)
    for x in (-30,-16):
        for z in (-22,-10):pillar(v,x,z,5,12,TIMBER,STONE)
    for x in range(-31,-14):
        y=12+round(7*(1-abs(x+23)/8))
        v.box(x,y-2,-23,x,y,-9,WOOD)
        if x%4==0:v.set(x,y+1,-23,CUT)
    for z in (-19,-15):
        v.box(-28,5,z,-26,7,z+1,BOOK)
        v.box(-20,5,z,-18,5,z+1,WOOD);v.set(-19,6,z,AMETHYST)
    # East customs building, angular warm brick barrel-vault and
    # warehouses with open loading apron, visually distinct.
    v.box(12,4,-24,31,4,-7,CUT)
    v.box(14,5,-22,29,12,-9,BRICK)
    v.box(16,5,-20,27,11,-11,AIR)
    v.box(18,5,-10,23,9,-8,AIR)
    for x in (14,29):
        for z in (-22,-15,-9):pillar(v,x,z,5,13,COLUMN,COPPER)
    for z in range(-23,-7):
        y=13+round(6*(1-((z+15)/8)**2))
        v.box(13,y-2,z,30,y,z,COPPER if z%3 else CUT)
    for x in (18,23):
        v.box(x-1,5,-18,x+1,7,-16,WOOD);v.set(x,8,-17,GOLD)
    for z in (-18,-13):
        v.box(25,5,z-1,27,6,z+1,STONE)
    # Cargo ship, actual hollow hull with flared bow, deck, hold and
    # static ivory sail. No moving entity or simulated boat behaviour.
    for z in range(-1,30):
        r=max(1,round(6*(1-abs(z-14)/16)**0.7))
        v.box(-r,0,z,r,1,z,TIMBER)
        v.box(-r,2,z,-r,3,z,WOOD);v.box(r,2,z,r,3,z,WOOD)
        v.box(-r,4,z,r,4,z,SPRUCE)
    for z in (0,29):v.box(-2,2,z,2,4,z,WOOD)
    for z in (5,22):
        for x in (-4,4):
            pillar(v,x,z,5,9,TIMBER,STONE)
    v.box(-4,5,18,4,9,24,SPRUCE)
    v.box(-3,5,19,3,8,23,AIR)
    v.box(-2,5,17,2,8,19,AIR)
    for x in range(-5,6):
        y=10+round(4*(1-abs(x)/5))
        v.box(x,y-2,17,x,y,25,WOOD)
    v.column(0,9,5,29,TIMBER)
    v.box(-7,23,9,7,23,9,LOG)
    for x in range(-7,8):
        for y in range(15,24):
            if abs(x)+abs(y-19)<11:
                z=10+round(2*(1-(x/7)**2))
                v.box(x,y,z,x,y,z+1,WHITE2)
                if x%3==0:v.set(x,y,z,IVORY)
    v.box(0,24,9,0,24,12,LOG)
    v.set(0,30,9,GOLD)
    # Ship gangway physically joins quay at y4, cargo deck remains walkable.
    v.box(-12,4,13,-4,4,15,WOOD)
    v.box(4,4,13,12,4,15,WOOD)
    for x in (-10,-7,7,10):v.set(x,5,13,LANTERN)
    # Beacon tower perched above west cliff shelf, actual supporting
    # staircase to a round lantern lookout instead of an invented lift.
    v.box(-39,0,-4,-27,12,11,STONE)
    v.octagon(-32,3,12,12,8,CUT)
    v.octagon(-32,3,13,28,6,IVORY,4)
    v.octagon(-32,3,13,27,4,AIR)
    v.box(-34,13,-4,-30,17,-1,AIR)
    for y in (18,25,28):v.octagon(-32,3,y,y,7,STONE,5)
    for dx,dz in ((6,0),(-6,0),(0,6),(0,-6)):pillar(v,-32+dx,3+dz,13,28,COLUMN,COPPER)
    v.disk(-32,3,29,29,7,CUT)
    for x,z in ((-37,0),(-37,6),(-27,0),(-27,6)):pillar(v,x,z,30,37,COLUMN,COPPER)
    v.box(-34,30,1,-30,35,5,ICE)
    v.box(-33,32,2,-31,34,4,LIGHT)
    for y,r in ((38,7),(39,6),(40,5),(41,4),(42,3),(43,2)):
        v.disk(-32,3,y,y,r,SLATE,max(1,r-2))
    v.column(-32,3,37,44,CUT);finial(v,-32,3,44,GOLD)
    for z in range(-13,-4):
        y=4+(z+13)
        v.box(-33,0,z,-31,y,z,STONE)
        v.box(-33,y+1,z,-31,y+3,z,AIR)
    v.box(-33,12,-5,-31,12,-3,CUT);v.box(-33,13,-5,-31,15,-3,AIR)
    # Southern breakwater terraces and return path. Dense carved stone
    # parapets with lanterns mark the real harbour boundary.
    v.box(-39,2,32,39,2,35,CUT)
    for x in range(-36,37,6):
        pillar(v,x,34,3,9,COLUMN,PRISM);v.set(x,10,34,LIGHT)
    for x in (-21,21):
        for z in range(26,35):
            y=4-round(2*(z-26)/8)
            v.box(x-2,0,z,x+2,y,z,WOOD)
            v.box(x-2,y+1,z,x+2,y+3,z,AIR)
    # Tide vault hidden beneath raised coastal street, dry corridor.
    v.box(-8,-8,-16,8,-4,-2,SLATE)
    v.box(-6,-5,-14,6,-2,-4,AIR)
    v.box(-6,-6,-14,6,-6,-4,CUT)
    for z in range(-25,-14):
        y=4-round(10*(z+25)/10)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,-15,1,-6,-12,CUT);v.box(-1,-5,-15,1,-3,-12,AIR)
    mosaic(v,0,-9,-6,5,CUT,PRISM)
    for x in (-5,5):
        for z in (-12,-5):pillar(v,x,z,-5,-2,COLUMN,PRISM)
        v.box(x,-5,-9,x,-3,-7,BOOK)
    # Coast rock shelves, beach vegetation and cargo stacks.
    for cx,cz,r in ((-37,-24,5),(36,-23,5),(-40,14,4),(40,17,4),(-34,33,4),(34,33,4)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,max(2,r-(y+3)//2),STONE)
        v.set(cx,1,cz,GARDEN);v.set(cx,2,cz,LEAF2)
    for x,z in ((-16,-16),(16,-16),(-18,10),(18,10)):
        v.box(x-1,5,z-1,x+1,6,z+1,WOOD)
        v.set(x,7,z,GOLD)
    # Second maritime pass: irregular rock shoals, stepped cliff edge
    # and additional sheltered loading stalls. No authored water loses its
    # enclosing ground or lateral walls.
    for cx,cz,r in ((-42,-8,6),(41,-8,7),(-38,30,6),(36,30,5),(-34,-29,6),(31,-29,6)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,max(2,r-(y+3)//2),STONE if y%2 else MOSS)
        for dx,dz in ((0,0),(-2,1),(2,-1)):
            v.set(cx+dx,1,cz+dz,GARDEN);v.set(cx+dx,2,cz+dz,LEAF)
    # Bigger cargo ship silhouette: second smaller rig, angled sail
    # edges, ornamental bowsprit and attached cabin rear windows.
    v.column(0,22,10,23,TIMBER)
    v.box(-5,19,22,5,19,22,LOG)
    for x in range(-5,6):
        for y in range(13,20):
            if abs(x)+abs(y-16)<8:
                z=23+round(1*(1-(x/5)**2))
                v.box(x,y,z,x,y,z+1,WHITE2)
                if x%3==0:v.set(x,y,z,IVORY)
    v.box(0,20,22,0,20,24,LOG);v.set(0,24,22,GOLD)
    for i in range(7):
        z=-1-i;y=4+round(i/3)
        v.box(-1,y-1,z,1,y,z+1,TIMBER)
    for x in (-4,4):
        for z in range(3,27,4):
            v.box(x,3,z-1,x,3,z+1,COPPER)
    for x in (-2,2):
        v.box(x,6,24,x,8,24,GLASS)
        v.box(x-1,5,24,x+1,5,25,CUT)
    # Open loading sheds and a static timber cargo hoist beside the
    # eastern dock, not a moving mechanism.
    for cx in (-31,31):
        v.box(cx-4,4,-12,cx+4,4,-5,WOOD)
        for x in (cx-3,cx+3):
            for z in (-11,-6):pillar(v,x,z,5,10,TIMBER,STONE)
        for x in range(cx-4,cx+5):
            y=11+round(3*(1-((x-cx)/4)**2))
            v.box(x,y-2,-13,x,y,-4,SPRUCE if x%3 else CUT)
        v.box(cx-2,5,-9,cx,6,-7,WOOD)
        v.set(cx-1,7,-8,GOLD)
    for x in (26,31):
        v.box(x-1,0,2,x+1,4,4,STONE);v.column(x,3,5,16,TIMBER)
    v.box(23,16,2,33,17,4,LOG)
    v.column(24,3,10,16,DARK);v.box(23,9,2,25,9,4,WOOD)
    # Retain actual clear dock passages and the ship's fore/aft deck.
    # Beacon ramp remains traversable through loading-shed clearance.
    for z in range(-13,-4):
        y=4+(z+13)
        v.box(-33,0,z,-31,y,z,STONE)
        v.box(-33,y+1,z,-31,y+3,z,AIR)
    v.box(-33,12,-5,-31,12,-3,CUT);v.box(-33,13,-5,-31,15,-3,AIR)
    for label,x,y,z in [('Coastal road',0,5,-25),('Harbourmaster lodge',-23,5,-12),('Customs warehouse',21,5,-12),('West pier',-21,5,8),('East pier',21,5,8),('Quay centre',0,5,15),('Cargo deck',1,5,14),('Ship cabin',0,5,21),('Beacon stair',-32,5,-13),('Beacon gallery',-32,13,3),('South breakwater',3,3,34),('Vault descent',0,5,-25),('Tide vault',0,-5,-10)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
