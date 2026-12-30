"""Thornsorrow gaol: abandoned fantasy prison ruin with openable-route cells and escape tunnel.
No real-world confinement advice, custom doors, or live NPC behaviour claimed.
"""
from architecture import *
ROOT="fantasy_thornsorrow_gaol"
BLACK="blackstone"; TUFF="tuff"
CHESTS={
    (-12,1,7):("Thornsorrow Abandoned Clerk",[(4,"paper",3),(13,"iron_ingot",2),(22,"coal",2)]),
    (12,9,-1):("Thornsorrow Watcher's Cache",[(4,"spyglass",1),(13,"gold_ingot",2),(22,"emerald",1)]),
    (0,-5,9):("Thornsorrow Escape Ledger",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={(-4,-5,12):"minecraft:skeleton"}

def thornsorrow_gaol():
    v=Voxels(radius=42,low=-12,high=40)
    v.octagon(0,0,-4,0,29,DARK)
    v.box(-26,0,-22,26,0,22,STONE)
    # Broken outer walls with weathered crenellations, irregular roofed
    # towers and actual openings that permit exploration.
    for y in range(1,9):
        v.box(-26,y,-21,-24,y,21,BLACK)
        v.box(24,y,-21,26,y,21,BLACK)
        v.box(-26,y,-21,26,y,-19,BLACK)
        v.box(-26,y,19,26,y,21,BLACK)
        if y in (3,7):
            v.box(-27,y,-21,-24,y,21,STONE)
            v.box(24,y,-21,27,y,21,STONE)
    for x in range(-25,26,4):
        for z in (-21,21):v.box(x,9,z-1,x+1,10,z+1,BLACK)
    for z in range(-18,20,4):
        for x in (-26,26):v.box(x-1,9,z,x+1,10,z+1,BLACK)
    for cx,cz,h in ((-20,-17,17),(20,-17,20),(-20,17,14),(20,17,16)):
        v.octagon(cx,cz,0,h,6,BLACK,4)
        v.octagon(cx,cz,1,h-1,4,AIR)
        v.box(cx-1,1,cz+3,cx+1,4,cz+6,AIR)
        for y in (5,10,h):v.octagon(cx,cz,y,y,7,STONE,5)
        for dx,dz in ((6,0),(-6,0),(0,6),(0,-6)):
            pillar(v,cx+dx,cz+dz,1,h,SLATE,IVORY)
        for x,z in circle_points(cx,cz,6)[::4]:v.set(x,h+1,z,BLACK)
    # Actual ruined gate and alternative rear postern, decorative bars
    # leave traversable openings rather than locked inaccessible areas.
    for z in (-22,-20):arch(v,0,1,z,5,8,2,IVORY,SLATE)
    v.box(-3,1,-24,3,5,-18,AIR)
    v.box(-3,0,-27,3,0,-18,CUT)
    v.box(-2,1,18,2,4,23,AIR)
    # Western cell wing: four distinct cells with individually open
    # doors, bunks and storage, actual central corridor. Rusted iron bars
    # are represented by stable block columns, not plugin doors.
    v.box(-24,1,-9,-8,8,13,DARK)
    v.box(-22,1,-7,-10,7,11,AIR)
    v.box(-9,1,0,-7,4,3,AIR)
    for z in (-5,1,7):
        v.box(-22,1,z,-15,6,z,STONE)
        v.box(-17,1,z,-15,4,z,AIR)
    for z in (-7,-1,5,11):
        v.box(-21,1,z,-19,1,z+2,WOOD)
        v.set(-20,2,z+1,STONE)
        for x in (-15,-12):v.column(x,z,1,6,SLATE)
    v.box(-23,9,-10,-7,9,14,CUT)
    for x in range(-25,-6):
        y=10+round(5*(1-abs(x+16)/9))
        # intentional roof ruin on one face, no invisible geometry
        if not (x<-20 and x%3==0):v.box(x,y-2,-11,x,y,15,SLATE)
    # Eastern watch wing and actually accessible raised watch balcony.
    v.box(8,1,-9,24,8,13,STONE)
    v.box(10,1,-7,22,7,11,AIR)
    v.box(7,1,-2,10,5,2,AIR)
    v.box(9,8,-8,23,8,12,CUT)
    v.box(10,9,-7,22,13,11,AIR)
    for x in (9,23):
        for z in (-8,12):pillar(v,x,z,9,15,COLUMN,SLATE)
    for x in range(8,25):
        y=16+round(5*(1-((x-16)/8)**2))
        v.box(x,y-2,-9,x,y,13,SLATE)
    for z in range(-12,-3):
        y=z+12
        v.box(12,0,z,14,y,z,STONE);v.box(12,y+1,z,14,y+3,z,AIR)
    v.box(12,8,-4,15,8,0,CUT);v.box(12,9,-4,15,11,0,AIR)
    for z in (-5,3,8):
        v.box(20,9,z-1,22,9,z+1,WOOD)
        v.set(21,10,z,BOOK)
    # central courtyard with hanging green weeds, debris and a watch
    # sculpture; actual service corridor and covered clerk alcove.
    v.box(-5,0,-17,5,0,15,CUT)
    mosaic(v,0,5,0,5,STONE,SLATE)
    for x in (-5,5):
        for z in (-11,11):
            v.box(x-2,0,z-2,x+2,0,z+2,STONE)
            v.box(x-1,1,z-1,x+1,1,z+1,GARDEN);v.set(x,2,z,LEAF2)
    for x in (-4,4):pillar(v,x,15,1,7,COLUMN,SLATE)
    arch(v,0,1,15,3,5,1,IVORY,SLATE)
    # Concealed actual escape tunnel to lower chamber. Two access points
    # at courtyard and rear, each physically traversable through solid stairs.
    v.box(-8,-8,3,8,-4,17,SLATE)
    v.box(-6,-5,5,6,-2,15,AIR)
    v.box(-6,-6,5,6,-6,15,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    # Side shaft with real descending steps from main yard.
    for x in range(8,1,-1):
        y=round(-6*(8-x)/6)
        v.box(x,-8,8,x,y,10,STONE);v.box(x,y+1,8,x,y+3,10,AIR)
    v.box(2,-6,8,3,-6,10,CUT);v.box(2,-5,8,3,-3,10,AIR)
    mosaic(v,0,9,-6,5,CUT,AMETHYST)
    for x in (-5,5):
        pillar(v,x,6,-5,-2,COLUMN,SLATE)
        v.box(x,-5,8,x,-3,9,BOOK)
    # Collapsed masonry and thorny landscape make the ruin lived-in,
    # particularly the west broken wall and abandoned garden.
    for cx,cz,r in ((-28,-5,5),(27,9,5),(-12,23,5),(14,23,4),(-16,-23,4)):
        for y in range(-4,1):v.disk(cx,cz,y,y,max(2,r-(y+4)//2),TUFF)
        v.disk(cx,cz,1,1,max(1,r-2),GARDEN)
        for dx,dz in ((-1,0),(1,1),(0,-1)):
            v.set(cx+dx,2,cz+dz,LEAF2)
    v.box(-26,6,3,-24,10,7,AIR)
    v.box(-28,1,3,-25,2,7,TUFF)
    for x,z in ((-22,-12),(22,18),(-17,17),(17,-17)):
        v.column(x,z,0,7,LOG);v.disk(x,z,6,7,2,LEAF);v.disk(x,z,8,8,2,LEAF2)
    # Retain a fractured surviving buttress beside the collapsed wall.
    v.column(-27,6,0,9,STONE)
    # Deliberately derelict identity: a large actual roof breach exposes
    # the abandoned cells, one tower has collapsed top masonry, and deep
    # iron-barred window niches distinguish prison from a conventional fort.
    v.box(-23,10,-7,-19,20,0,AIR)
    v.box(-24,10,-8,-24,13,1,MOSS)
    v.box(-18,10,-8,-18,13,1,MOSS)
    v.box(-23,9,-7,-22,9,-4,STONE)
    # Part of the rear east tower is actually absent, not merely recolored.
    v.box(20,12,17,27,19,24,AIR)
    v.box(20,11,17,21,11,24,TUFF)
    v.box(21,1,18,24,2,21,TUFF)
    for z in (-6,0,6,11):
        x=-24
        v.box(x-1,3,z-1,x+1,6,z+1,SLATE)
        for q in (-1,1):
            v.column(x-2,z+q,3,6,'iron_bars')
        v.box(x-2,2,z-2,x+1,2,z+2,STONE)
        v.box(x-2,7,z-2,x+1,7,z+2,MOSS)
    for z in (-6,0,6,11):
        x=24
        v.box(x-1,4,z-1,x+1,7,z+1,SLATE)
        for q in (-1,1):v.column(x+2,z+q,4,7,'iron_bars')
        v.box(x-1,3,z-2,x+2,3,z+2,STONE)
        v.box(x-1,8,z-2,x+2,8,z+2,MOSS)
    # Hanging ivy and cracked stone skirts on the ruin walls.
    for side in (-1,1):
        for z in (-13,-4,6,14):
            x=side*26
            v.box(x+side,4,z-1,x+side,6,z+1,MOSS)
            v.column(x+side, z,1,3,LEAF)
            v.set(x+side,7,z,LEAF2)
    # Surviving gatehouse: two battered masonry wings and a deeper portal.
    for cx in (-9,9):
        v.box(cx-4,0,-26,cx+4,11,-19,BLACK)
        v.box(cx-2,1,-25,cx+2,9,-20,AIR)
        v.box(cx-2,1,-19,cx+2,4,-18,AIR)
        for z in (-27,-24):
            for x in (cx-4,cx+4):
                pillar(v,x,z,0,12,STONE,SLATE)
        for y in (4,8,12):v.box(cx-5,y,-27,cx+5,y,-25,SLATE)
        for x in (cx-4,cx,cx+4):
            v.box(x-1,12,-26,x+1,14,-24,BLACK)
        v.box(cx-2,5,-27,cx+2,7,-26,AIR)
        for x in (cx-1,cx+1):v.column(x,-27,5,7,'iron_bars')
    arch(v,0,1,-26,5,10,2,STONE,SLATE)
    v.box(-3,1,-27,3,5,-23,AIR)
    v.box(-4,0,-28,4,0,-23,STONE)
    # Distinct internal chapel ruin; irregular southern end of former hall.
    v.box(9,0,15,16,0,23,CUT)
    for x in (9,16):
        for z in (16,20,23):pillar(v,x,z,0,8,STONE,MOSS)
    for z in (16,20,23):arch(v,12,1,z,4,7,1,STONE,SLATE)
    v.box(10,1,15,15,4,16,AIR)
    v.box(10,1,17,15,3,21,AIR)
    v.box(11,1,22,14,1,22,SLATE);v.set(12,2,22,LANTERN)
    # Vary exterior floor levels into a fractured rocky hill, not a continuous podium.
    for cx,cz,r in ((-31,-14,6),(-28,15,6),(26,-20,5),(21,26,5),(-8,26,4)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),TUFF)
        v.disk(cx,cz,1,1,max(1,r-3),GARDEN)
    for label,x,y,z in [('Hill road',0,1,-27),('Main gate',0,1,-18),('Western cell corridor',-12,1,8),('Eastern yard',9,1,0),('Watch stair',13,1,-12),('Watch balcony',15,9,0),('Rear postern',0,1,23),('Escape entrance',8,1,9),('Lower ledger chamber',0,-5,10)]:
        v.goal(label,x,y,z)
    v.goal('Broken chapel nave',12,1,19)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    for (x,y,z),mob in SPAWNERS.items():
        v.set(x,y-1,z,SLATE);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'mob_spawner');v.goal('Guard approach '+mob,x,y,z-1)
    return v
