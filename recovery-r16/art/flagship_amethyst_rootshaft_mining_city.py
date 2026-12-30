"""Amethyst Rootshaft Mining City: colossal crystal-bearing shaft, inhabited radial galleries and three depths."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_amethyst_rootshaft_mining_city"
CHESTS={
(-25,1,7):("Rootshaft western ore merchants",[(4,"iron_ingot",3),(13,"amethyst_shard",3),(22,"enchanted_book",1)]),
(25,1,7):("Rootshaft eastern crystal guild",[(4,"copper_ingot",3),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,20,-7):("Rootshaft high survey atlas",[(4,"paper",3),(13,"quartz",3),(22,"spyglass",1)]),
(-16,-7,-13):("Rootshaft upper miners archive",[(4,"echo_shard",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(0,-18,15):("Rootshaft middle assay vault",[(4,"diamond",2),(13,"amethyst_shard",3),(22,"enchanted_book",1)]),
(0,-29,-6):("Rootshaft deepest heart cache",[(4,"emerald",3),(13,"diamond",2),(22,"enchanted_book",1)])}
SPAWNERS={}
def amethyst_rootshaft_mining_city():
    v=Voxels(radius=65,low=-35,high=87)
    for x in range(-48,49):
        for z in range(-42,43):
            d=(x/48)**2+(z/43)**2
            if d<1+.08*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,SLATE if (x+z)%4 else STONE)
    # central jagged ring of crystalline rock spires, hollow settlement shafts
    for cx,cz,h,r in ((-15,-16,34,11),(0,-22,46,13),(15,-16,38,10),(-23,2,23,9),(23,2,27,10)):
        for y in range(1,h+1):
            t=1-(y-1)/(h+2);rr=max(1,round(r*t**.75))
            for x in range(cx-rr,cx+rr+1):
                for z in range(cz-rr,cz+rr+1):
                    d=((x-cx)/rr)**2+((z-cz)/rr)**2
                    if d<1+.12*math.sin(x*.61+z*.41):
                        v.set(x,y,z,BASALT if (x+y+z)%7 else AMETHYST if y>h//2 else SLATE)
        for side in (-1,1):
            p=(cx+side*r//2,h//2,cz)
            for i in range(1,12):
                q=(p[0]+side, p[1]+1,p[2]+(i%2))
                v.line(p,q,AMETHYST,2 if i<6 else 1);p=q
            v.set(*p,LIGHT)
    # broad central portal carved into crystal ring, observation spire and upper accessible gallery
    v.box(-11,0,-13,11,0,9,CUT);v.box(-11,1,-13,11,8,9,AIR)
    v.box(-4,1,9,4,7,17,AIR);v.box(-4,0,9,4,0,28,CUT)
    arch(v,0,1,9,5,11,2,CUT,AMETHYST)
    for x in (-10,10):
        for z in (-8,0,8):pillar(v,x,z,1,16,COLUMN,AMETHYST)
        for y in (8,13):v.box(x-1,y,-1,x+1,y+1,1,SLATE)
    # contrasting ore guild halls and attached crystal-roofed market spaces
    for side in (-1,1):
        cx=side*26
        v.box(cx-8,0,0,cx+8,11,18,SLATE);v.box(cx-7,1,1,cx+7,10,17,AIR)
        v.box(cx-4,1,18,cx+4,6,21,AIR)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,18,1,12,COLUMN,AMETHYST)
        v.box(cx-9,12,-1,cx+9,13,19,CUT)
        for y in range(14,24):
            r=max(1,8-(y-14)//2 if side<0 else 8-(y-14))
            v.box(cx-r,y,0,cx+r,y,18,SLATE if side<0 else AMETHYST)
            if r>2:v.box(cx-r+1,y,1,cx+r-1,y,17,AIR)
        for z in (4,13):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,3,z+2,BOOK)
        for z in (3,9,15):
            x=cx+side*8
            v.box(x,3,z-1,x,7,z+1,PURPLE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,10,COLUMN,AMETHYST)
            v.box(x+side,8,z-2,x+side,8,z+2,CUT)
        v.box(min(cx,0),0,21,max(cx,0),0,24,CUT);v.box(min(cx,0),1,21,max(cx,0),3,24,AIR)
    # high survey gallery carved into mountain face and separate ridged spire
    v.box(-10,19,-13,10,19,-2,CUT);v.box(-10,20,-13,10,24,-2,AIR)
    for x in (-9,9):
        v.box(x-1,20,-10,x+1,20,-7,WOOD);v.set(x,21,-8,LIGHT);v.box(x,20,-5,x,23,-3,BOOK)
    supported_stair(v,-6,19,-6,0,0,19,3,CUT)
    v.box(-7,19,-2,-5,19,0,CUT);v.box(-7,20,-2,-5,22,0,AIR)
    # three broad interconnected excavation strata, shaft visible through vertical atrium
    v.box(-25,-10,-20,25,-1,8,DARK);v.box(-23,-7,-18,23,-2,6,AIR);v.box(-23,-8,-18,23,-8,6,CUT)
    supported_stair(v,7,6,7,-10,0,-8,3,CUT)
    # upper living cells, carved arcades and miners' workbenches
    for x in (-21,-14,14,21):
        for z in (-15,-7,1):pillar(v,x,z,-7,-2,COLUMN,AMETHYST)
    for side in (-1,1):
        for z in (-14,-4,4):
            x=side*19
            v.box(x-2,-7,z-1,x+2,-7,z+1,WOOD);v.set(x,-6,z,LIGHT)
            v.box(x,-7,z-2,x,-4,z-1,BOOK)
        v.box(side*10,-7,-16,side*10,-3,-5,SLATE)
        v.box(side*10,-7,-11,side*10,-5,-9,AIR)
    # central shaft rim and crystalline support ribs lead to broad second assay level
    v.box(-22,-21,5,22,-11,30,SLATE);v.box(-20,-18,7,20,-12,28,AIR);v.box(-20,-19,7,20,-19,28,CUT)
    supported_stair(v,-9,0,-9,18,-8,-19,3,CUT)
    for x in (-18,-10,10,18):
        for z in (12,21):
            pillar(v,x,z,-18,-12,COLUMN,AMETHYST)
            v.box(x-2,-18,z-1,x+2,-17,z+1,CUT);v.set(x,-16,z,LIGHT)
    for side in (-1,1):
        for z in (10,24):
            x=side*14
            v.box(x-2,-18,z-2,x+2,-17,z+2,AMETHYST);v.set(x,-16,z,LIGHT)
    v.box(-4,-18,23,4,-17,26,PRISM);v.box(-3,-16,24,3,-16,25,IVORY)
    v.box(-8,-19,17,-6,-19,20,CUT);v.box(-8,-18,17,-6,-16,20,AIR)
    # third level radial heart chamber with stone crystal pillars and branching catacombs
    v.box(-23,-32,-12,23,-22,15,DARK);v.box(-21,-29,-10,21,-23,13,AIR);v.box(-21,-30,-10,21,-30,13,CUT)
    supported_stair(v,10,23,10,5,-19,-30,3,CUT)
    v.box(8,-30,3,10,-30,6,CUT);v.box(8,-29,3,10,-27,6,AIR)
    for x in (-19,-12,12,19):
        for z in (-7,1,8):
            pillar(v,x,z,-29,-23,COLUMN,AMETHYST)
            v.box(x-1,-29,z-1,x+1,-28,z+1,SLATE);v.set(x,-27,z,LIGHT)
    for side in (-1,1):
        x=side*7
        v.box(x,-29,-8,x,-24,0,SLATE);v.box(x,-29,-4,x,-27,-2,AIR)
        v.box(side*16,-29,6,side*18,-26,10,AMETHYST)
        for z in (-6,2,10):v.box(side*13,-29,z-1,side*15,-29,z+1,WOOD)
    v.box(-3,-29,-9,3,-28,-8,AMETHYST);v.box(-2,-27,-9,2,-27,-8,IVORY)
    # True open vertical observation shaft through three strata, guarded by railings on each landing.
    v.box(3,-30,9,6,0,12,SLATE)
    v.box(4,-29,10,5,1,11,AIR)
    for y in (0,-8,-19,-30):
        v.box(3,y,9,6,y,9,CUT);v.box(3,y,12,6,y,12,CUT)
        for x in (3,6):
            v.box(x,y+1,9,x,y+1,12,COLUMN)
        v.box(3,y+1,9,6,y+1,9,COPPER)
        v.box(3,y+1,12,6,y+1,12,COPPER)
    v.box(0,-8,6,3,-8,10,CUT);v.box(0,-7,6,3,-5,10,AIR)
    v.box(0,-19,10,3,-19,13,CUT);v.box(0,-18,10,3,-16,13,AIR)
    v.box(0,-30,10,3,-30,13,CUT);v.box(0,-29,10,3,-27,13,AIR)
    for y in range(-28,0,4):v.set(3,y,10,AMETHYST);v.set(6,y,11,LIGHT)
    v.goal('rootshaft market approach',0,1,26);v.goal('west ore guild',-26,1,13);v.goal('east crystal guild',26,1,13);v.goal('crystal portal',0,1,-2);v.goal('high survey atlas',0,20,-5);v.goal('upper mining archive',-16,-7,-11);v.goal('middle assay vault',0,-18,18);v.goal('deepest heart cache',0,-29,-3)
    v.goal('upper shaft overlook',2,-7,8)
    v.goal('middle shaft overlook',2,-18,12)
    v.goal('deep shaft overlook',2,-29,12)
    # Actual cut-rock industrial streets and residences added off the existing levels.
    # Western upper residential workshops; east assay hall extends at the middle depth.
    v.box(-37,-10,-18,-23,-1,0,SLATE)
    v.box(-35,-7,-16,-24,-2,-2,AIR)
    v.box(-35,-8,-16,-24,-8,-2,CUT)
    v.box(-25,-7,-10,-22,-4,-7,AIR);v.box(-25,-8,-10,-22,-8,-7,CUT)
    for z in (-15,-7,-3):
        v.box(-35,-7,z,-31,-7,z+1,WOOD);v.set(-33,-6,z,LIGHT)
        v.box(-28,-7,z,-27,-4,z+1,BOOK)
        pillar(v,-36,z,-7,-2,COLUMN,AMETHYST)
    v.box(-35,-7,-12,-30,-7,-10,PRISM)
    v.box(-35,-6,-12,-33,-6,-10,AMETHYST)
    v.goal('west miners residential lane',-30,-7,-5)
    v.box(20,-21,8,37,-11,28,DARK)
    v.box(21,-18,10,35,-12,26,AIR);v.box(21,-19,10,35,-19,26,CUT)
    v.box(19,-18,16,24,-15,20,AIR);v.box(19,-19,16,24,-19,20,CUT)
    for z in (12,20,25):
        pillar(v,34,z,-18,-12,COLUMN,AMETHYST)
        v.box(30,-18,z-1,33,-17,z+1,SLATE);v.set(32,-16,z,AMETHYST)
    v.box(26,-18,12,28,-18,15,WOOD);v.set(27,-17,13,LIGHT)
    v.goal('east subterranean assay exchange',29,-18,18)
    # A two-bay lower geode research chapel, with the original chest left untouched.
    v.box(-34,-32,-9,-21,-22,12,SLATE)
    v.box(-32,-29,-7,-22,-23,10,AIR)
    v.box(-32,-30,-7,-22,-30,10,CUT)
    v.box(-24,-29,0,-20,-25,3,AIR);v.box(-24,-30,0,-20,-30,3,CUT)
    for z in (-5,8):
        pillar(v,-31,z,-29,-23,COLUMN,AMETHYST)
        v.box(-30,-29,z-1,-27,-28,z+1,AMETHYST)
        v.set(-28,-27,z,LIGHT)
    v.box(-31,-29,1,-29,-29,4,WOOD);v.set(-30,-28,3,LIGHT)
    v.goal('lower geode research shrine',-27,-29,2)
    # External crystal-rib etching and projecting facades on both city halls.
    for side in (-1,1):
        cx=side*26
        for z in (3,9,15):
            x=cx+side*8
            for y in (3,8):
                v.box(x+side,y-1,z-2,x+side*2,y-1,z+2,CUT)
                for dz in (-2,2):pillar(v,x+side*2,z+dz,y,y+3,COLUMN,AMETHYST)
                v.box(x+side*2,y+4,z-2,x+side*2,y+4,z+2,SLATE)
                v.set(x+side*2,y+5,z,LIGHT)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
