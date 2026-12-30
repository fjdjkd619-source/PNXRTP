"""Umbral Choir Labyrinth: three-level architectural catacomb and ruined choir.
Static authored traversal, hidden alcoves and varied loot; no automatic traps,
boss, mob-spawner or secret-door mechanism claim.
"""
from architecture import *
ROOT="fantasy_umbral_choir_labyrinth"
BLACK="blackstone"; TUFF="tuff"; AMBER="orange_stained_glass"; RED="red_stained_glass"
CHESTS={
    (-16,-3,3):("Umbral Choir Cantor's Cabinet",[(4,"book",2),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (18,-14,8):("Umbral Choir Echo Chamber",[(4,"echo_shard",2),(13,"iron_ingot",3),(22,"emerald",1)]),
    (-17,-25,-7):("Umbral Choir Reliquary",[(4,"gold_ingot",2),(13,"diamond",1),(22,"amethyst_shard",3)]),
    (4,-25,19):("Umbral Choir Silent Hymn",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def umbral_choir_labyrinth():
    v=Voxels(radius=65,low=-35,high=40)
    # Underground shells step inward with depth, separate vaulted
    # chambers atop natural rocky foundation. Above-ground ruin is modest
    # but the true architecture is below the rock.
    for cx,cz,r,h0,h1 in ((0,0,29,-7,0),(0,3,28,-18,-9),(0,6,25,-30,-20)):
        v.octagon(cx,cz,h0,h1,r,DARK)
        for y in range(h0+1,h1):
            v.octagon(cx,cz,y,y,r-2,TUFF if y%3 else BLACK)
    # Three distinct occupied galleries, each excavated inside a real shell.
    v.box(-23,-3,-12,23,-1,18,AIR);v.box(-23,-4,-12,23,-4,18,CUT)
    v.box(-22,-14,-13,22,-10,19,AIR);v.box(-22,-15,-13,22,-15,19,SLATE)
    v.box(-19,-25,-11,19,-21,23,AIR);v.box(-19,-26,-11,19,-26,23,CUT)
    # Entry ruins: a partially collapsed basilica over the actual first
    # stair, individual foundations and high arch ribs, ruined abutments.
    for cx,cz,r in ((-21,-11,9),(20,-12,8),(-22,13,9),(21,14,9),(0,-24,8)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),TUFF)
        v.disk(cx,cz,0,0,max(2,r-2),MOSS)
    v.box(-15,0,-18,15,0,11,STONE)
    for x in (-13,13):
        for z,h in ((-16,16),(-9,11),(-2,14),(6,9)):
            pillar(v,x,z,1,h,SLATE,IVORY)
            v.box(x-2,h+1,z-2,x+2,h+1,z+2,STONE)
            if h>11:v.set(x,h+2,z,RED)
    for z in (-16,-9,-2,6):
        half=11;peak=13 if z in (-16,-2) else 9
        for x in range(-13,14):
            if z in (-9,6) and abs(x)<4:continue
            y=peak+round(4*(1-abs(x)/13))
            v.box(x,y-2,z,x,y,z,SLATE)
            if x%4==0:v.set(x,y+1,z,IVORY)
    for x in (-13,13):
        v.box(x-1,10,-16,x+1,13,-2,STONE)
    # The first stair descends from the ruined north courtyard.
    for z in range(-21,-16):
        y=-1-(z+21)
        v.box(-2,-7,z,2,y,z,STONE)
        v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-4,-17,2,-4,-11,CUT);v.box(-2,-3,-17,2,-1,-11,AIR)
    # Level 1: choir galleries and real side chamber, broken altar wall.
    for x in (-20,-10,10,20):
        for z in (-9,-2,5,12,17):
            pillar(v,x,z,-3,-1,COLUMN,SLATE)
            v.box(x-1,-1,z-1,x+1,-1,z+1,IVORY)
    for z in (-8,-1,6,13):
        v.box(-20,-3,z,-12,-3,z,WOOD);v.set(-16,-2,z,LANTERN)
        v.box(12,-3,z,20,-3,z,WOOD);v.set(16,-2,z,AMETHYST)
    v.box(-21,-3,0,-19,-1,6,BOOK)
    v.box(8,-3,9,10,-1,18,SLATE)
    v.box(8,-3,13,10,-1,15,AIR)
    v.box(12,-3,13,20,-3,15,WOOD);v.set(16,-2,14,RED)
    # First to second level: real descending cut through the stone,
    # leaving a connected stair of eleven risers from the east transept.
    for x in range(13,2,-1):
        y=-4-(13-x)
        v.box(x,-18,16,x,y,18,STONE)
        v.box(x,y+1,16,x,y+3,18,AIR)
    v.box(0,-15,16,3,-15,18,CUT);v.box(0,-14,16,3,-12,18,AIR)
    # Level 2: branching echo gallery. Separate transverse walls with
    # alternating deep arches, recognisable chambers and optional shortcuts.
    for x in (-14,-2,10):
        v.box(x,-14,-12,x+1,-10,14,BLACK)
        for z in (-8,4,11):
            v.box(x,-14,z-1,x+1,-12,z+1,AIR)
            v.box(x-1,-11,z-2,x+2,-11,z+2,IVORY)
    for z in (-9,4,12):
        v.box(-20,-14,z,-16,-12,z,BOOK)
        v.box(13,-14,z,20,-14,z,WOOD)
        v.set(16,-13,z,LANTERN)
    # Main echo well actual water basin, hermetically lined within the
    # route; water depth shallow per contained author study.
    v.box(1,-16,-6,7,-16,0,PRISM)
    v.box(1,-15,-6,7,-15,0,CUT)
    v.box(2,-15,-5,6,-15,-1,WATER)
    for x in (1,7):
        for z in (-6,0):pillar(v,x,z,-14,-10,COLUMN,AMBER)
    v.box(1,-10,-6,7,-10,-6,IVORY)
    v.box(1,-10,0,7,-10,0,IVORY)
    # Echo gallery's actual paths circumvent the small well.
    v.box(0,-15,1,18,-15,3,CUT);v.box(0,-14,1,18,-12,3,AIR)
    v.box(11,-15,5,20,-15,8,CUT);v.box(11,-14,5,20,-12,8,AIR)
    # Level 2 to 3: west stair down from the echo chamber to deep choir,
    # alternate direction for distinct layered exploration.
    for z in range(0,11):
        y=-15-(10-z)
        v.box(-19,-30,z,-17,y,z,STONE)
        v.box(-19,y+1,z,-17,y+3,z,AIR)
    v.box(-19,-15,10,-17,-15,13,SLATE);v.box(-19,-14,10,-17,-12,13,AIR)
    v.box(-19,-26,-3,-17,-26,0,CUT);v.box(-19,-25,-3,-17,-23,0,AIR)
    # Deep choir: crypt chambers arranged around the central radial vault,
    # pillars, carved tombs, a decorative echo stone and secret side path.
    for x,z in ((-13,-8),(13,-8),(-13,8),(13,8),(-9,18),(9,18)):
        pillar(v,x,z,-25,-21,COLUMN,SLATE)
        v.box(x-2,-21,z-2,x+2,-21,z+2,IVORY)
    for x in (-15,15):
        for z in (-7,0,7,15):
            v.box(x-2,-25,z-1,x+2,-24,z+1,SLATE)
            v.set(x,-23,z,AMETHYST)
    for z in (-7,1,9,16):
        for x in range(-12,13):
            y=-22+round(3*(1-abs(x)/12))
            v.box(x,y-1,z,x,y,z,STONE)
    v.box(-4,-25,5,4,-25,9,SLATE)
    v.box(-2,-24,6,2,-23,8,AMETHYST)
    v.box(-1,-22,7,1,-21,7,LIGHT)
    # Actual concealed south-east hymn alcove behind two offset thin walls.
    v.box(-2,-25,14,12,-21,14,BLACK)
    v.box(8,-25,15,12,-21,22,BLACK)
    v.box(1,-25,16,7,-22,21,AIR)
    v.box(1,-26,16,7,-26,21,CUT)
    v.box(-2,-25,12,0,-22,18,AIR)
    v.box(-2,-26,12,2,-26,19,CUT)
    v.box(-2,-25,18,2,-23,20,AIR)
    v.box(2,-25,20,6,-24,20,BOOK)
    v.box(4,-25,18,4,-25,18,AIR)
    # Outer surface ruin receives old fractured bell tower core, folded
    # rock edges and scattered tall evergreen roots.
    v.box(15,0,-12,22,0,-5,STONE)
    v.box(15,1,-12,22,14,-5,BLACK)
    v.box(17,1,-10,20,13,-7,AIR)
    v.box(16,1,-5,20,5,-4,AIR)
    for x in (15,22):
        for z in (-12,-5):pillar(v,x,z,1,15,SLATE,IVORY)
    for y in (5,10,14):v.box(14,y,-13,23,y,-4,STONE)
    for x in range(15,23):
        y=15+round(4*(1-abs(x-18.5)/4))
        v.box(x,y-1,-12,x,y,-5,SLATE)
    for cx,cz,h in ((-24,-15,7),(23,-17,8),(-25,13,6),(23,19,7)):
        v.column(cx,cz,1,h,LOG);v.disk(cx,cz,h-1,h,2,LEAF);v.set(cx,h+1,cz,LEAF2)
    # Preserve the three-level axial paths after all stonework and
    # decorations. Side routes are actual separate branching chambers.
    v.box(-1,-4,-21,1,-4,-11,CUT);v.box(-1,-3,-21,1,-1,-11,AIR)
    for z in range(-21,-17):
        y=-1-(z+21)
        v.box(-2,-7,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-17,-4,2,-1,-4,4,CUT);v.box(-17,-3,2,-1,-1,4,AIR)
    v.box(0,-4,14,13,-4,16,CUT);v.box(0,-3,14,13,-1,16,AIR)
    for x in range(13,2,-1):
        y=-4-(13-x)
        v.box(x,-18,16,x,y,18,STONE);v.box(x,y+1,16,x,y+3,18,AIR)
    v.box(-19,-15,10,2,-15,13,CUT);v.box(-19,-14,10,2,-12,13,AIR)
    for z in range(0,11):
        y=-15-(10-z)
        v.box(-19,-30,z,-17,y,z,STONE);v.box(-19,y+1,z,-17,y+3,z,AIR)
    v.box(-19,-26,-8,-16,-26,0,CUT);v.box(-19,-25,-8,-16,-23,0,AIR)
    v.box(-18,-26,-1,-2,-26,1,CUT);v.box(-18,-25,-1,-2,-23,1,AIR)
    v.box(-2,-26,1,0,-26,18,CUT);v.box(-2,-25,1,0,-23,18,AIR)
    v.box(-2,-26,18,4,-26,19,CUT);v.box(-2,-25,18,4,-23,19,AIR)
    # Each underground floor gets independent decorative architecture:
    # dark-white inlaid floors, shallow recessed shelf bays, carved
    # arch trims and site-specific stone furniture rather than blank rooms.
    for cx,cz in ((-16,-7),(-16,9),(16,-7),(16,9)):
        mosaic(v,cx,cz,-4,4,CUT,SLATE)
        for x in (cx-3,cx+3):
            v.box(x,-3,cz-2,x,-2,cz+2,BOOK)
            v.box(x-1,-1,cz-2,x+1,-1,cz+2,IVORY)
        v.box(cx-1,-3,cz+1,cx+1,-3,cz+2,WOOD)
        v.set(cx,-2,cz+1,LANTERN)
    # Distinct upper archive room with patterned portal, roof-lanterns and
    # offset exit. Real floor and door openings are left intact.
    v.box(-23,-3,-12,-12,-1,-12,SLATE)
    v.box(-12,-3,-12,-12,-1,-3,SLATE)
    v.box(-12,-3,-8,-12,-1,-6,AIR)
    v.box(-13,-1,-9,-11,-1,-5,IVORY)
    v.box(-19,-3,-10,-16,-3,-9,WOOD)
    v.set(-18,-2,-10,AMETHYST)
    v.box(-18,-4,-7,-13,-4,-6,CUT);v.box(-18,-3,-7,-13,-1,-6,AIR)
    # Echo gallery: individualized angular side chapels with staggered
    # shelves, ornate doorway spandrels, benches and inlaid geometric floors.
    for cx,cz,m in ((-18,-7,AMETHYST),(-8,-7,RED),(4,9,COPPER),(17,-7,AMBER)):
        mosaic(v,cx,cz,-15,3,SLATE,CUT)
        for dx in (-3,3):
            x=cx+dx
            v.box(x,-14,cz-2,x,-11,cz+2,BLACK)
            v.box(x,-13,cz-1,x,-12,cz+1,m)
            v.box(x-1,-10,cz-2,x+1,-10,cz+2,IVORY)
        v.box(cx-2,-14,cz+1,cx+2,-14,cz+2,WOOD)
        v.set(cx,-13,cz+1,LIGHT)
    for x in (-19,-9,1,13,20):
        for z in (-10,6,13):
            v.box(x-1,-14,z-1,x+1,-14,z+1,SLATE)
            pillar(v,x,z,-13,-10,COLUMN,IVORY)
            v.box(x-1,-9,z-1,x+1,-9,z+1,BLACK)
    # Deep choir: different sculptural sarcophagi, relief on low walls,
    # offset secret route, a richly furnished archive and warm lanterns.
    for cx,cz in ((-11,-5),(11,-5),(-11,11),(11,11)):
        mosaic(v,cx,cz,-26,4,SLATE,AMETHYST)
        for dx in (-3,3):
            x=cx+dx
            v.box(x,-25,cz-2,x,-24,cz+2,SLATE)
            v.box(x-1,-23,cz-1,x+1,-23,cz+1,CUT)
            v.set(x,-22,cz,AMETHYST)
        v.box(cx-2,-25,cz+1,cx+2,-25,cz+2,WOOD)
        v.set(cx,-24,cz+2,LANTERN)
    v.box(10,-25,15,19,-21,15,BLACK)
    v.box(10,-25,15,10,-21,22,BLACK)
    v.box(13,-25,15,16,-23,15,AIR)
    arch(v,14,-25,15,2,3,1,IVORY,AMETHYST)
    v.box(11,-25,17,12,-23,21,BOOK)
    v.box(16,-25,18,18,-24,21,SLATE);v.set(17,-23,19,LIGHT)
    v.box(11,-26,13,15,-26,18,CUT);v.box(11,-25,13,15,-23,18,AIR)
    # Preserve all previously proven pathways through the new ornament.
    v.box(-17,-4,2,-1,-4,4,CUT);v.box(-17,-3,2,-1,-1,4,AIR)
    v.box(-18,-4,-7,-12,-4,-6,CUT);v.box(-18,-3,-7,-12,-1,-6,AIR)
    v.box(0,-15,1,18,-15,3,CUT);v.box(0,-14,1,18,-12,3,AIR)
    v.box(-19,-15,10,2,-15,13,CUT);v.box(-19,-14,10,2,-12,13,AIR)
    for z in range(0,11):
        y=-15-(10-z)
        v.box(-19,-30,z,-17,y,z,STONE);v.box(-19,y+1,z,-17,y+3,z,AIR)
    v.box(-18,-26,-1,-2,-26,1,CUT);v.box(-18,-25,-1,-2,-23,1,AIR)
    v.box(-2,-26,1,0,-26,18,CUT);v.box(-2,-25,1,0,-23,18,AIR)
    v.box(-2,-26,18,4,-26,19,CUT);v.box(-2,-25,18,4,-23,19,AIR)
    # Broken surface choir gains a real sculptural collapsed altar and
    # unequal cloister segments, scattered rubble/roots anchored to stone.
    v.box(-5,0,3,5,0,8,CUT)
    v.box(-4,1,5,4,2,8,SLATE)
    v.box(-3,3,7,3,3,8,IVORY)
    v.box(-2,4,7,2,7,8,AMETHYST)
    for x,z,h in ((-9,-14,5),(9,-14,4),(-10,1,4),(10,4,6),(-16,9,7),(15,12,5)):
        for y in range(1,h+1):
            rr=max(1,3-y//3)
            v.disk(x,z,y,y,rr,STONE if y%2 else TUFF)
        v.set(x,h+1,z,MOSS)
        for q in (-1,1):
            v.box(x+q,2,z-1,x+q,3,z+1,LEAF)
    for side in (-1,1):
        for z in (-13,0,12):
            x=side*16
            pillar(v,x,z,1,7,SLATE,IVORY)
            v.box(x-1,8,z-1,x+1,8,z+1,STONE)
            if z!=0:v.set(x,9,z,AMETHYST)
    # Three central floor motifs remain actually walkable. Mosaic is
    # patterned using real colored blocks underneath the route level.
    for cx,cz,y,r,a,b in ((0,-5,-4,6,SLATE,CUT),(0,7,-15,6,CUT,PRISM),(0,4,-26,7,SLATE,AMETHYST)):
        for x in range(cx-r,cx+r+1):
            for z in range(cz-r,cz+r+1):
                d=(x-cx)**2+(z-cz)**2
                if d<=r*r and (abs(x-cx)+abs(z-cz))%3==0:v.set(x,y,z,a if d>(r-2)**2 else b)
    v.box(18,14,-12,19,18,-5,STONE)
    v.box(-19,-25,0,-19,-25,0,CUT);v.box(-17,-25,0,-17,-25,0,CUT)
    v.box(-19,-24,0,-19,-22,0,AIR);v.box(-17,-24,0,-17,-22,0,AIR)
    # The choir's north transept opens into a single soaring ritual nave
    # across all three levels, rather than three identical sealed storeys.
    # The pool's x>=1 shell and the original stair/loot lanes are intact.
    v.box(-10,-25,-11,-1,0,-4,AIR)
    v.box(-11,-26,-12,0,-26,-3,CUT)
    for x in (-11,0):
        for z in (-12,-3):
            pillar(v,x,z,-25,9,SLATE,IVORY)
            for y in (-20,-15,-9,-4,1,6):
                v.box(x-1,y,z-1,x+1,y,z+1,STONE)
                v.set(x,y+1,z,AMETHYST)
        for floor in (-15,-4):
            v.box(x-1,floor,-12,x+1,floor,-3,CUT)
            for z in (-10,-8,-6):v.set(x,floor+1,z,SLATE)
    # Layered arches along the open well, raised gallery bridges and
    # staggered reliefs on the choir ribs.
    for z in (-12,-3):
        for x in range(-11,1):
            t=round(8*(1-abs(x+5.5)/5.5))
            v.box(x,3+t,z,x,5+t,z,SLATE)
            v.set(x,6+t,z,IVORY)
            for y in (-23,-12,-1):
                if x in (-11,0):v.box(x-1,y,z-1,x+1,y+1,z+1,AMETHYST)
    for floor,z in ((-4,-7),(-15,-9)):
        v.box(-12,floor,z-1,1,floor,z+1,CUT)
        for x in (-10,-7,-4,-1):
            v.set(x,floor+1,z-1,SLATE);v.set(x,floor+1,z+1,SLATE)
        v.box(-12,floor+1,z,1,floor+3,z,AIR)
    # Actual floor of the sunken ritual chamber: distinct ceremonial
    # lectern, tessellated mosaic, and an illuminated jagged wall recess.
    mosaic(v,-5,-7,-26,4,SLATE,AMETHYST)
    for x in (-9,-2):
        v.box(x,-25,-11,x,-22,-9,BOOK)
        v.box(x-1,-21,-12,x+1,-21,-8,IVORY)
        v.set(x,-20,-10,LIGHT)
    v.box(-7,-25,-11,-4,-25,-10,SLATE);v.set(-6,-24,-10,AMETHYST)
    v.box(-8,-26,-5,-1,-26,-3,CUT);v.box(-8,-25,-5,-1,-23,-3,AIR)
    v.box(-2,-26,-3,0,-26,1,CUT);v.box(-2,-25,-3,0,-23,1,AIR)
    # Connect the distinct navigable balcony levels to the old choir.
    for floor,z in ((-4,-7),(-15,-9)):
        v.box(-13,floor,z,3,floor,z,CUT)
        v.box(-13,floor+1,z,3,floor+3,z,AIR)
    v.box(-12,-4,-12,-12,-4,-3,CUT);v.box(-12,-3,-12,-12,-1,-3,AIR)
    v.box(1,-4,-12,1,-4,-3,CUT);v.box(1,-3,-12,1,-1,-3,AIR)
    v.box(-12,-15,-11,-12,-15,-3,CUT);v.box(-12,-14,-11,-12,-12,-3,AIR)
    v.box(0,-4,-12,1,-4,-3,CUT);v.box(0,-3,-12,1,-1,-3,AIR)
    for name,x,y,z in [('Ruined entry',0,0,-21),('Upper choir',0,-3,-10),('Cantor room',-16,-3,2),('East choir transept',12,-3,14),('Echo stair bottom',2,-14,17),('Echo pool viewpoint',0,-14,3),('East echo chamber',18,-14,7),('West echo gallery',-18,-14,12),('Deep stair bottom',-18,-25,0),('Deep reliquary',-17,-25,-8),('Radial choir',-1,-25,4),('Concealed hymn route',-1,-25,17),('Silent hymn alcove',4,-25,18)]:
        v.goal(name,x,y,z)
    v.goal('Upper choral skybridge',-5,-3,-7)
    v.goal('Middle echo balcony',-5,-14,-9)
    v.goal('Sunken ritual nave',-5,-25,-5)
    v.goal('Upper hidden library',-18,-3,-7)
    v.goal('Deep memorial archive',14,-25,17)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
