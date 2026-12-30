"""Oathglass Tribunal: a civic justice hall around curved amphitheatre benches.
Static court architecture; no court gameplay or custom NPC behaviour claimed.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_oathglass_tribunal"
CHESTS={
    (-14,1,7):("Oathglass Clerk's Records",[(4,"paper",3),(13,"book",2),(22,"gold_ingot",1)]),
    (15,7,-4):("Oathglass High Advocate",[(4,"lapis_lazuli",3),(13,"paper",2),(22,"emerald",1)]),
    (0,-5,9):("Oathglass Sealed Verdict",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def oathglass_tribunal():
    v=Voxels(radius=42,low=-12,high=40)
    # Individually founded civic buildings and a terraced hill, rather than a rectangular platform.
    for cx,cz,r in ((0,1,23),(-18,1,14),(18,-1,15),(0,-15,14),(0,17,10)):
        for y in range(-4,1):
            v.octagon(cx,cz,y,y,r+(1 if y<-1 else 0),STONE if y<0 else CUT)
    v.box(-2,-3,-24,2,0,23,STONE)
    # Rough retaining slopes and staggered gardens outside the chambers.
    for cx,cz,r in ((-28,-12,7),(-24,17,8),(23,-19,7),(28,15,8),(-11,24,5),(12,-23,6)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),STONE if y<-2 else MOSS)
        v.disk(cx,cz,1,1,max(2,r-3),GARDEN)
    v.box(-28,-3,-6,-10,0,9,STONE)
    v.box(11,-3,-10,26,0,10,STONE)
    # Semicircular open council hall with a three-tier bench profile.
    v.disk(0,0,0,0,15,IVORY)
    mosaic(v,0,-2,0,11,IVORY,TEAL)
    for y,r in ((1,12),(2,14),(3,16)):
        for t in range(0,181,2):
            angle=t*math.pi/180;x=round(r*math.cos(angle));z=round(r*math.sin(angle))
            v.box(x-1,y-1,z-1,x+1,y,z+1,SLATE)
            if t%12==0:v.set(x,y+1,z,WOOD)
    # Three broad stepped aisles genuinely cross the benches.
    for sign in (-1,1):
        for i in range(6):
            x=sign*(10+i);y=min(3,i//2)
            v.box(x,0,0,x,y,2,CUT);v.box(x,y+1,0,x,y+3,2,AIR)
    for z in range(10,17):
        y=min(3,(z-10)//2);v.box(-1,0,z,1,y,z,CUT);v.box(-1,y+1,z,1,y+3,z,AIR)
    # Curved high outer colonnade, actual two-layer crown and stained
    # clerestory panels. The central open amphitheatre is not a roofless box.
    for t in range(0,181,15):
        angle=t*math.pi/180;x=round(18*math.cos(angle));z=round(18*math.sin(angle))
        pillar(v,x,z,1,14,COLUMN,TEAL)
        v.box(x-2,15,z-2,x+2,15,z+2,IVORY)
        v.set(x,16,z,GOLD)
    for t in range(0,181,2):
        angle=t*math.pi/180;x=round(18*math.cos(angle));z=round(18*math.sin(angle))
        v.box(x-1,15,z-1,x+1,15,z+1,CUT)
        v.box(x,16,z,x,16,z,TEAL if t%10 else GOLD)
        if t%5==0:v.box(x,10,z,x,13,z,PURPLE)
    # Monumental open gate at south; roofed judge stage behind a triple
    # arched portico, with an oversized carved crown and real benches.
    for x in (-11,0,11):
        for z in (-17,-10):pillar(v,x,z,1,12,COLUMN,GOLD)
    for cx in (-6,6):arch(v,cx,1,-17,4,9,2,IVORY,TEAL)
    for x in range(-13,14):
        y=13+round(6*(1-(x/13)**2))
        v.box(x,y-2,-19,x,y,-9,TEAL if x%4 else CUT)
        v.box(x,y,-19,x,y,-18,GOLD)
    v.box(-7,1,-14,7,2,-11,CUT)
    v.box(-5,3,-13,5,3,-12,WOOD)
    for x in (-4,0,4):v.box(x-1,4,-13,x+1,5,-12,PRISM)
    v.box(-2,6,-13,2,6,-12,AMETHYST)
    # West clerical wing: three real document storage bays and reading room.
    v.box(-26,1,-6,-10,7,9,STONE)
    v.box(-24,1,-4,-12,6,7,AIR)
    v.box(-13,1,6,-10,4,8,AIR)
    for x in (-25,-11):
        for z in (-6,9):pillar(v,x,z,1,8,COLUMN,TEAL)
    for z in (-4,0,4,8):
        v.box(-26,3,z-1,-25,5,z+1,ICE)
        v.box(-27,2,z-2,-25,2,z+2,CUT)
    for x in range(-27,-9):
        y=8+round(6*(1-((x+18)/9)**2))
        v.box(x,y-2,-7,x,y,10,COPPER if x%3 else CUT)
    v.box(-21,1,-3,-19,3,6,BOOK)
    v.box(-17,1,0,-15,1,3,WOOD);v.set(-16,2,1,LIGHT)
    # Eastern advocate chamber on elevated terrace with side staircase.
    v.box(11,1,-10,26,6,10,STONE)
    v.box(12,6,-9,25,6,9,CUT)
    for x in range(6,13):v.box(x,0,-8,x,x-6,-6,STONE)
    stair(v,6,-7,12,-7,0,6,3,CUT)
    for x in (13,24):
        for z in (-8,8):pillar(v,x,z,7,15,COLUMN,GOLD)
    for z in (-8,8):arch(v,18,7,z,5,7,1,IVORY,AMETHYST)
    for y,r in ((16,7),(17,6),(18,5),(19,4),(20,3),(21,2)):
        v.disk(18,0,y,y,r,PRISM,max(1,r-2))
    v.column(18,0,15,22,COLUMN)
    v.disk(18,0,22,22,2,CUT);finial(v,18,0,23,GOLD)
    v.box(21,7,-4,23,7,-2,WOOD);v.set(22,8,-3,BOOK)
    # Lower sealed verdict chamber and an actual descending service stair.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    mosaic(v,0,9,-6,5,CUT,AMETHYST)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,COLUMN,TEAL)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Heraldic scales relief, balanced ornament above the south entrance.
    v.box(0,19,-18,0,24,-18,CUT)
    v.box(-5,23,-18,5,23,-18,GOLD)
    for x in (-5,5):
        v.box(x,20,-18,x,23,-18,COLUMN)
        v.box(x-2,19,-19,x+2,19,-17,GOLD)
    v.box(-1,25,-19,1,25,-17,AMETHYST)
    # Forecourt garden and lampposts frame the public gate.
    for x,z in ((-21,-18),(21,-18),(-21,17),(21,17)):
        v.box(x-2,1,z-2,x+2,1,z+2,CUT)
        v.box(x-1,2,z-1,x+1,2,z+1,GARDEN);v.set(x,3,z,LEAF2)
        pillar(v,x-2,z,2,7,COLUMN,GOLD)
    # Accessible dais and advocate terrace thresholds.
    v.box(-4,1,-10,-2,1,-9,CUT);v.box(-4,2,-10,-2,4,-9,AIR)
    v.box(-4,2,-11,-2,2,-11,CUT);v.box(-4,3,-11,-2,5,-11,AIR)
    v.box(12,6,-7,15,6,-6,CUT);v.box(12,7,-7,15,9,-6,AIR)
    stair(v,6,-7,12,-7,0,6,3,CUT)
    # Curved projecting archivolts between the council columns. The
    # individual ribs create actual shaded open bays, not flat striping.
    for t0 in range(0,180,15):
        for j in range(16):
            t=t0+j;ang=t*math.pi/180
            x=round(19*math.cos(ang));z=round(19*math.sin(ang))
            y=10+round(4*(1-((j-7.5)/7.5)**2))
            v.box(x-1,y-1,z-1,x+1,y,z+1,IVORY)
            v.set(x,y+1,z,GOLD if j in (7,8) else TEAL)
        t=(t0+7.5)*math.pi/180
        x=round(19*math.cos(t));z=round(19*math.sin(t))
        v.box(x-1,15,z-1,x+1,16,z+1,COPPER)
        v.set(x,17,z,GOLD)
    # Civic heraldry on the judge roof scaled for the public plaza.
    for x in (-7,7):
        v.box(x-1,20,-18,x+1,21,-17,CUT)
        v.set(x,22,-18,GOLD)
        v.box(x,21,-18,x,23,-18,COLUMN)
        v.box(min(x,0),23,-18,max(x,0),23,-18,GOLD)
    # Tall asymmetric municipal record tower above the western hall.
    # The upper archive is connected by a supported staircase inside its own wing.
    v.box(-33,-2,-5,-25,0,5,STONE)
    v.octagon(-30,0,1,15,5,SLATE,3)
    v.octagon(-30,0,1,14,3,AIR)
    v.box(-27,1,-1,-24,4,1,AIR)
    for z in (-3,3):
        pillar(v,-34,z,1,16,COLUMN,COPPER)
        for y in (5,10):
            v.box(-35,y,z-1,-33,y+2,z+1,CUT)
            v.box(-36,y+1,z,-35,y+2,z,GLASS)
    for y in range(16,25):
        r=max(1,6-(y-16)//2)
        v.octagon(-30,0,y,y,r,SLATE,max(1,r-2))
        if y%3==0:v.octagon(-30,0,y,y,r+1,COPPER,r)
    v.column(-30,0,15,25,COLUMN);finial(v,-30,0,25,GOLD)
    v.box(-33,1,-3,-32,2,3,BOOK)
    v.box(-31,1,2,-28,1,3,WOOD);v.set(-30,2,2,LIGHT)
    # Deep side-facing courtroom niches and varied, carved spectator seats.
    for t in range(15,166,30):
        a=t*math.pi/180;x=round(21*math.cos(a));z=round(21*math.sin(a))
        v.box(x-2,-2,z-2,x+2,0,z+2,STONE)
        v.box(x-2,1,z-2,x+2,2,z+2,CUT)
        pillar(v,x,z,3,8,COLUMN,GOLD)
        v.box(x-2,9,z-2,x+2,10,z+2,IVORY)
        v.box(x-1,11,z-1,x+1,12,z+1,SLATE)
        v.set(x,13,z,LIGHT)
        # ornamental stone flower within the arch's outside spandrel
        v.set(x,12,z,AMETHYST)
    # Open eastern colonnaded garden and intimate witness room on separate terrace.
    v.box(24,0,11,33,0,20,CUT)
    for x in (25,32):
        for z in (12,19):pillar(v,x,z,1,8,COLUMN,TEAL)
    for x in (26,31):
        for z in (12,19):v.box(x,8,z-1,x,9,z+1,IVORY)
    for x in range(24,34):
        y=9+round(4*(1-((x-28.5)/5.5)**2))
        v.box(x,y-1,11,x,y,20,COPPER if x%3 else CUT)
    v.box(26,1,17,30,1,18,WOOD);v.set(28,2,17,BOOK)
    v.box(25,1,12,25,1,16,GARDEN);v.set(25,2,13,LEAF2)
    v.box(24,0,7,28,0,12,CUT)
    # Richer clerical interior: shelving, reading alcoves and brass lamps.
    for z in (-3,1,5):
        v.box(-24,1,z,-23,3,z,BOOK)
        v.box(-24,4,z-1,-22,4,z+1,CUT);v.set(-23,3,z,LIGHT)
    for z in (-4,0,4):v.box(-19,1,z,-18,1,z,WOOD);v.set(-19,2,z,SAND)
    # Paths and local banks ornament, never a full uniform perimeter wall.
    for cx,cz in ((-29,-12),(-24,17),(23,-19),(30,14),(-11,24),(12,-23)):
        v.column(cx,cz,2,5,LOG)
        v.disk(cx,cz,4,5,2,LEAF);v.set(cx,6,cz,LEAF2)
    for label,x,y,z in [('Court road',0,1,-22),('Central public forum',0,1,0),('Judge dais',-3,3,-11),('West clerk hall',-16,1,6),('Eastern advocate stair',6,1,-7),('Eastern advocate chamber',18,7,2),('North spectators',0,4,16),('Verdict descent',0,1,21),('Sealed verdict chamber',0,-5,10)]:
        v.goal(label,x,y,z)
    # Solid access to the record tower from the clerk hall; bridge the recess.
    v.box(-30,0,-1,-19,0,1,CUT)
    v.box(-32,1,-1,-17,3,1,AIR)
    v.box(23,0,7,30,0,16,CUT)
    v.box(27,1,10,29,3,16,AIR)
    v.box(-24,-4,-20,-19,0,-16,STONE)
    v.box(-33,12,-3,-27,12,3,CUT)
    ex,ez=supported_spiral(v,-30,0,1,12,2)
    v.box(ex,13,ez,ex,15,ez,AIR)
    v.box(-31,13,1,-29,14,1,BOOK);v.set(-30,13,-1,LIGHT)
    v.goal('Municipal record tower',-30,1,0)
    v.goal('Upper civic archive',ex,13,ez)
    v.goal('Witness garden',28,1,14)
    # Accessible witness archive alcove and additional public records bench.
    v.box(28,1,18,30,1,19,WOOD);v.set(29,2,19,LIGHT)
    v.box(31,1,16,31,3,18,BOOK)
    v.box(27,0,13,30,0,16,CUT);v.box(27,1,13,30,3,16,AIR)
    v.column(31,14,0,5,LOG)
    v.goal('witness archive reading alcove',30,1,15)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
