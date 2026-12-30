"""Seven Sluices hydraulic citadel: monumental canyon waterworks and accessible gatehouse."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_seven_sluices_hydraulic_citadel"
CHESTS={
(-47,1,6):("Seven Sluices west lockmaster",[(4,"iron_ingot",3),(13,"copper_ingot",3),(22,"enchanted_book",1)]),
(47,1,6):("Seven Sluices east surveyor",[(4,"paper",4),(13,"gold_ingot",2),(22,"emerald",1)]),
(0,25,-3):("Seven Sluices crown controls",[(4,"copper_ingot",4),(13,"redstone",3),(22,"enchanted_book",1)]),
(0,-7,-13):("Seven Sluices lost blueprints",[(4,"echo_shard",2),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def seven_sluices_hydraulic_citadel():
    v=Voxels(radius=76,low=-20,high=87)
    # irregular canyon shoulders and quarry striations
    for side in (-1,1):
        cx=side*49
        for x in range(cx-18,cx+19):
            for z in range(-25,29):
                d=((x-cx)/18)**2+(z/28)**2
                if d<1+.1*math.sin(x*.77+z*.51):
                    h=max(1,round(16*(1-d)))+round(2*math.sin(z*.3))
                    v.box(x,-7,z,x,h,z,BASALT if (x+z)%4 else SLATE)
                    v.set(x,h,z,MOSS if (x-z)%7==0 else STONE)
    # massive masonry arc across valley, seven open gate cells with distinct flow chambers
    v.box(-44,-6,-12,44,0,13,SLATE)
    v.box(-43,1,-7,43,24,7,DARK)
    for i,cx in enumerate(range(-36,37,12)):
        h=12+2*(3-abs(i-3))
        for dx in range(-5,6):
            yy=round(h*math.sqrt(max(0,1-(dx/6)**2)))
            v.box(cx+dx,1,-8,cx+dx,yy,8,AIR)
            v.box(cx+dx,yy+1,-8,cx+dx,yy+2,-7,CUT)
            v.box(cx+dx,yy+1,7,cx+dx,yy+2,8,CUT)
        # independent contained water basins, no flowing-water claim
        v.box(cx-4,-2,-6,cx+4,-1,6,PRISM)
        v.box(cx-4,0,-6,cx+4,0,6,STONE)
        v.box(cx-3,0,-5,cx+3,0,5,WATER)
        for z in (-6,6):
            v.box(cx-4,0,z,cx+4,0,z,CUT)
        for x in (cx-4,cx+4):v.box(x,0,-6,x,0,6,CUT)
        for z in (-8,8):
            for x in (cx-6,cx+6):
                v.box(x-1,0,z-1,x+1,h+4,z+1,SLATE)
                for y in range(3,h+4,4):v.box(x-2,y,z-2,x+2,y,z+2,CUT)
            v.box(cx-4,h+4,z,cx+4,h+4,z,CUT)
            for x in (cx-3,cx,cx+3):v.set(x,h+5,z,GOLD)
        # openable appearance of lattice gates, non-operational static decorative beams
        for x in range(cx-3,cx+4,2):
            v.column(x,-7,h-4,h,LOG);v.set(x,h+1,-7,GOLD)
    # Seven visible downstream catch pools, each separately lined and contained.
    for cx in range(-36,37,12):
        v.box(cx-4,-2,9,cx+4,-1,14,PRISM)
        v.box(cx-4,0,9,cx+4,0,14,CUT)
        v.box(cx-3,0,10,cx+3,0,13,WATER)
        for x in (cx-4,cx+4):
            pillar(v,x,13,1,6,COLUMN,COPPER)
            v.box(x-1,6,12,x+1,6,14,CUT)
            v.set(x,7,13,LIGHT)
        v.box(cx-3,1,9,cx+3,1,9,SLATE)
        for x in (cx-5,cx+5):
            v.box(x-1,-1,8,x+1,0,15,SLATE)
    v.column(9,13,0,6,COLUMN)
    v.box(9,0,10,9,0,12,CUT)
    # continuous elevated crown promenade with crenellated parapets and branching stairs
    v.box(-44,24,-8,44,24,8,CUT)
    for z in (-8,8):
        v.box(-44,25,z,44,26,z,SLATE)
        for x in range(-42,45,5):v.box(x-1,27,z,x+1,28,z,CUT)
    for cx,h in ((-42,48),(42,52),(-18,37),(18,39)):
        v.box(cx-5,24,-6,cx+5,h-10,6,STONE)
        v.box(cx-4,25,-5,cx+4,h-11,5,AIR)
        v.box(cx-2,25,6,cx+2,29,6,AIR)
        for x in (cx-5,cx+5):
            for z in (-6,6):pillar(v,x,z,24,h-10,COLUMN,SLATE)
        for y in range(h-9,h+1):
            r=max(0,5-(y-(h-9))//2)
            v.octagon(cx,0,y,y,r,TEAL if y%3 else CUT)
        finial(v,cx,0,h+1,GOLD)
        for z in (-6,6):
            for y in range(30,h-10,5):
                v.box(cx-2,y,z,cx+2,y+2,z,ICE)
                v.box(cx-3,y-1,z,cx+3,y-1,z,CUT)
                v.set(cx,y+3,z,GOLD)
        for x in (cx-3,cx+3):
            v.box(x,25,-3,x,28,-1,BOOK);v.set(x,29,-2,LIGHT)
    # functional lockmaster/surveyor buildings set into shoulders with deep roofs and workshops
    for side in (-1,1):
        cx=side*48
        v.box(cx-7,0,-4,cx+7,10,14,STONE);v.box(cx-6,1,-3,cx+6,9,13,AIR)
        v.box(cx-4,1,14,cx+4,6,19,AIR);v.box(cx-4,0,14,cx+4,0,19,CUT);v.box(cx-8,11,-5,cx+8,11,15,CUT)
        for dx in (-7,-3,3,7):pillar(v,cx+dx,14,1,11,COLUMN,GOLD)
        for y in range(12,21):
            r=max(1,8-(y-12))
            v.box(cx-r,y,-4,cx+r,y,14,SLATE if y%3 else CUT)
        for z in (0,10):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,4,z+2,BOOK)
        v.box(min(cx,0),0,16,max(cx,0),0,19,CUT)
        v.box(min(cx,0),1,16,max(cx,0),3,19,AIR)
    # authentic graded upper access carved inside the downstream stone face
    supported_stair(v,-30,10,-6,10,0,24,3,CUT)
    v.box(-7,24,8,-5,24,10,CUT);v.box(-7,25,8,-5,27,10,AIR)
    v.box(-31,0,11,-30,0,18,CUT);v.box(-31,1,11,-30,3,18,AIR)
    # central machinery pavilion and buried blueprint gallery
    v.box(-8,24,-7,8,24,7,COPPER)
    for x in (-7,7):
        for z in (-6,6):pillar(v,x,z,25,34,COLUMN,COPPER)
    for x in range(-9,10):
        y=35+round(5*(1-abs(x)/9))
        v.box(x,y,-8,x,y,8,COPPER);v.box(x,y-1,-8,x,y-1,8,CUT)
    for x in (-5,5):
        v.box(x-1,25,-4,x+1,25,-1,WOOD);v.set(x,26,-3,GOLD)
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR);v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,7,16,7,2,0,-8,3,CUT)
    v.box(6,-8,-10,8,-8,2,CUT);v.box(6,-7,-10,8,-5,2,AIR)
    for x in (-8,8):v.box(x,-7,-16,x,-4,-11,BOOK);v.set(x,-3,-13,LIGHT)
    v.goal('downstream terrace',0,1,18);v.goal('west lockmaster',-48,1,10);v.goal('east surveyor',48,1,10);v.goal('crown promenade',0,25,3);v.goal('blueprint archive',0,-7,-11)
    # Inspection loggia above the gate arch crowns, reachable from the main promenade.
    v.box(-29,19,-5,29,19,5,CUT);v.box(-28,20,-4,28,23,4,AIR)
    for x in (-27,-21,-15,-9,9,15,21,27):
        for z in (-6,6):
            v.box(x-1,20,z,x+1,22,z,ICE)
            v.box(x-2,19,z-1,x+2,19,z+1,COPPER)
            pillar(v,x-2,z,19,23,COLUMN,SLATE);pillar(v,x+2,z,19,23,COLUMN,SLATE)
        v.box(x,20,-3,x,20,-2,WOOD);v.set(x,21,-2,LIGHT)
    supported_stair(v,-10,2,-4,2,24,19,3,CUT)
    v.goal('west hydraulic inspection gallery',-25,20,0)
    v.goal('east hydraulic inspection gallery',25,20,0)
    # Distinct shoulder lofts, recessed windows, terraced arch framing.
    for side in (-1,1):
        cx=side*48
        v.box(cx-6,7,-3,cx+6,7,13,CUT)
        v.box(cx-6,8,-3,cx+6,10,13,AIR)
        for z in (0,6,12):
            x=cx+side*7
            v.box(x,8,z-1,x,10,z+1,ICE)
            v.box(x+side,7,z-2,x+side*2,7,z+2,COPPER)
            for dz in (-2,2):pillar(v,x+side,z+dz,2,12,COLUMN,SLATE)
        v.box(cx-3,8,-2,cx-1,8,1,WOOD);v.set(cx-2,9,0,LIGHT)
        v.box(cx+4,8,8,cx+5,10,11,BOOK)
        supported_stair(v,cx-5,12,cx-5,3,0,7,3,CUT)
        v.goal('lockmaster records loft' if side<0 else 'surveyors instrument loft',cx,8,2)
    for cx in range(-36,37,12):
        for z in (-9,9):
            zz=1 if z>0 else -1
            for y in range(15,19):
                v.box(cx-5,y,z,cx-4,y,z+zz,CUT)
                v.box(cx+4,y,z,cx+5,y,z+zz,CUT)
            v.box(cx-4,18,z,cx+4,18,z+zz,SLATE)
            for x in (cx-3,cx,cx+3):v.set(x,19,z,COPPER)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
