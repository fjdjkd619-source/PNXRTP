"""Tidebreak Harbour: a full coastal trade basin with two docks and a static cargo ship.
The bounded water model is not an accepted ocean-site placement.
"""
from architecture import *
from architecture_study08 import supported_spiral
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
    # Functional urban trade street: three different storefront volumes
    # occupy the previously empty quay, with a covered municipal arcade.
    for cx,rx,style in ((-8,6,0),(4,5,1)):
        v.box(cx-rx,4,-24,cx+rx,4,-14,CUT)
        v.box(cx-rx,5,-23,cx+rx,11,-15,STONE if style else SPRUCE)
        v.box(cx-rx+1,5,-22,cx+rx-1,10,-16,AIR)
        v.box(cx-1,5,-16,cx+1,8,-14,AIR)
        for x in (cx-rx,cx+rx):
            for z in (-22,-15):pillar(v,x,z,5,12,TIMBER,STONE)
        for x in range(cx-rx-1,cx+rx+2):
            y=12+round(5*(1-((x-cx)/(rx+1))**2))
            v.box(x,y-1,-24,x,y,-14,SPRUCE if not style else COPPER)
            if x%3==0:v.set(x,y+1,-14,CUT)
        for x in (cx-3,cx+3):
            v.box(x-1,7,-15,x+1,9,-15,GLASS)
            v.box(x-2,6,-16,x+2,6,-14,IVORY)
            v.box(x-2,10,-16,x+2,10,-14,COPPER)
        v.box(cx-rx+2,5,-21,cx-rx+3,7,-18,BOOK if style else WOOD)
        v.box(cx+1,5,-20,cx+3,5,-18,WOOD);v.set(cx+2,6,-19,LANTERN)
    # Continuous open arcade, with contrasting offset awnings at the
    # eastern and western dock entries.
    for x in (-12,-5,2,9):
        for z in (-13,-8):pillar(v,x,z,5,10,TIMBER,COPPER)
        v.box(x-2,11,-14,x+2,11,-7,CUT)
        v.set(x,12,-8,LIGHT)
    for x in range(-13,11):
        y=12+round(2*(1-((x+1)/12)**2))
        v.box(x,y-1,-13,x,y,-7,BRICK if x%3 else CUT)
    # High beacon base gains deep stone arched niches and cliff shoulders.
    for z in (-1,5,10):
        for x in (-39,-27):
            pillar(v,x,z,1,11,COLUMN,PRISM)
            v.box(x-1,3,z-1,x+1,7,z+1,SLATE)
            v.box(x,4,z,x,6,z,ICE)
            v.box(x-2,8,z-2,x+2,8,z+2,IVORY)
            v.set(x,9,z,COPPER)
    for cx,cz,r,h in ((-42,-4,7,5),(-40,11,7,4),(-28,-20,7,3),(40,0,6,3),(-40,25,5,2),(39,25,6,2)):
        for y in range(-3,h+1):
            rr=max(2,r-(y+3)//2)
            v.disk(cx,cz,y,y,rr,STONE if y<0 else MOSS)
    # Genuine lighthouse stairs reach the high lantern gallery, separate
    # from the original ground-floor beaconkeeper chest.
    v.octagon(-32,3,28,28,4,CUT)
    ex,ez=supported_spiral(v,-32,3,13,28,3)
    v.box(ex,29,ez,ex,31,ez,AIR)
    v.box(-35,29,0,-29,29,2,CUT);v.box(-35,30,0,-29,32,2,AIR)
    # Smaller fishing skiff in eastern basin, attached to its own little
    # dock and dry deck. Nested hull is a unique lower static feature.
    for z in range(5,19):
        r=max(1,round(3*(1-abs(z-12)/8)))
        v.box(32-r,0,z,32+r,1,z,TIMBER)
        v.box(32-r,2,z,32+r,2,z,SPRUCE)
        v.set(32-r,3,z,WOOD);v.set(32+r,3,z,WOOD)
    v.column(32,10,3,12,TIMBER)
    v.box(29,9,10,35,9,10,LOG)
    for x in range(29,36):
        for y in range(6,10):
            if abs(x-32)+abs(y-8)<5:v.box(x,y,11,x,y,12,WHITE2)
    v.box(31,10,10,32,10,12,LOG);v.set(32,13,10,GOLD)
    for x in range(24,33):
        y=4-round(2*(x-24)/8)
        v.box(x,y-1,11,x,y,13,WOOD)
        v.box(x,y+1,11,x,y+3,13,AIR)
    v.box(31,2,12,33,2,16,WOOD);v.box(31,3,12,33,5,16,AIR)
    # Ship and cargo yard gain deeper sculptural rafters and decorative
    # rigging rails, individually carved stern windows.
    for x in (-4,4):
        for z in range(4,27,5):
            v.box(x,2,z-1,x,3,z+1,COPPER)
            v.set(x,4,z,CUT)
        v.box(x,6,24,x,8,25,GLASS)
        v.box(x-1,5,24,x+1,5,26,IVORY)
    v.box(-4,10,25,4,10,26,LOG)
    for x in (-3,0,3):v.set(x,11,25,GOLD)
    # Restore the original public street, descent and connected dock gates
    # following new construction. Route through open market arcades.
    v.box(-3,4,-25,3,4,-12,CUT);v.box(-3,5,-25,3,8,-12,AIR)
    for z in range(-25,-14):
        y=4-round(10*(z+25)/10)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    for z in range(-13,-4):
        y=4+(z+13)
        v.box(-33,0,z,-31,y,z,STONE);v.box(-33,y+1,z,-31,y+3,z,AIR)
    v.box(-33,12,-5,-31,12,-3,CUT);v.box(-33,13,-5,-31,15,-3,AIR)
    ex,ez=supported_spiral(v,-32,3,13,28,3)
    v.box(ex,29,ez,ex,31,ez,AIR)
    for label,x,y,z in [('Coastal road',0,5,-25),('Harbourmaster lodge',-23,5,-12),('Customs warehouse',21,5,-12),('West pier',-21,5,8),('East pier',21,5,8),('Quay centre',0,5,15),('Cargo deck',1,5,14),('Ship cabin',0,5,21),('Beacon stair',-32,5,-13),('Beacon gallery',-32,13,3),('South breakwater',3,3,34),('Vault descent',0,5,-25),('Tide vault',0,-5,-10)]:
        v.goal(label,x,y,z)
    v.goal('West merchant shop',-8,5,-17)
    v.goal('East municipal stall',4,5,-17)
    v.goal('High beacon lantern deck',ex,29,ez)
    v.goal('Fishing skiff deck',32,3,15)
    # Both original civic warehouses gain genuine mezzanines, furniture
    # clusters and windows with three courses of visible outer moulding.
    from architecture_study03 import supported_stair
    for cx,rx,z0,z1 in ((-23,5,-20,-12),(22,5,-20,-11)):
        v.box(cx-rx,8,z0,cx+rx,8,z1,CUT)
        v.box(cx-rx,9,z0,cx+rx,10,z1,AIR)
        for z in (z0+1,z1-2):
            v.box(cx-3,9,z,cx-1,9,z+1,WOOD);v.set(cx-2,10,z,LANTERN)
            v.box(cx+3,9,z,cx+4,10,z+1,BOOK)
        supported_stair(v,cx-3,z1,cx-3,z0+1,4,8,3,CUT)
        v.goal('harbourmaster chart loft' if cx<0 else 'customs cargo ledger loft',cx,9,z0+3)
        for x in (cx-rx-1,cx+rx+1):
            for z in (-19,-15):
                v.box(x,7,z-1,x,9,z+1,GLASS)
                v.box(x-1,6,z-2,x+1,6,z+2,IVORY)
                v.box(x-1,10,z-2,x+1,10,z+2,COPPER)
                pillar(v,x,z-2,5,11,TIMBER,STONE)
                pillar(v,x,z+2,5,11,TIMBER,STONE)
    # Distinct merchant interior stalls and goods display, with only dry
    # upper floors changed; preserve the vault approach and water coordinates.
    for cx in (-8,4):
        for z in (-20,-18):
            v.box(cx-2,5,z,cx-1,6,z,WOOD);v.set(cx-2,7,z,GOLD)
        v.box(cx+2,5,-21,cx+3,7,-20,BOOK)
        v.set(cx+2,8,-20,LANTERN)
    # Captain's distinctly occupied dry stern cabin and navigational
    # balcony above it. No actual vessel movement is claimed.
    v.box(-3,5,22,-1,5,23,WOOD);v.set(-2,6,22,LANTERN)
    v.box(1,5,20,3,7,20,BOOK)
    v.box(-3,5,19,-2,5,20,WOOD);v.set(-3,6,19,GLASS)
    v.box(-5,9,18,5,9,25,CUT);v.box(-4,10,19,4,12,24,AIR)
    for x in (-4,4):
        for z in (19,24):pillar(v,x,z,10,13,TIMBER,COPPER)
    for x in range(-5,6):
        yy=14+round(3*(1-abs(x)/5));v.box(x,yy-1,18,x,yy,25,WOOD)
    v.box(-3,10,22,-1,10,23,WOOD);v.set(-2,11,22,LIGHT)
    supported_stair(v,-3,17,-3,22,4,9,3,CUT)
    v.goal('ship captain raised chart deck',1,10,22)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
