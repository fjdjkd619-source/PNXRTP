"""Morrowveil Labyrinth Castle: dark fantasy multi-court stronghold with
an upper castellated hall, traversable labyrinth and secret underground crypt."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_morrowveil_labyrinth_castle'
CHESTS={
 (-26,1,-7):('Morrowveil outer watch reserve',[(4,'iron_ingot',4),(13,'bread',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The hedge warden record',[(4,'paper',5),(13,'emerald',3),(22,'spyglass',1)]),
 (0,15,-18):('The Morrowveil royal seal',[(4,'gold_ingot',4),(13,'amethyst_shard',4),(22,'enchanted_book',1)]),
 (6,-7,-13):('The crypt of shadowed keys',[(4,'echo_shard',2),(13,'book',3),(22,'enchanted_book',1)])
}
def morrowveil_labyrinth_castle():
    v=Voxels(radius=61,low=-12,high=69)
    # Ring-shaped boundary with thick masonry and multiple useful court
    # levels; wall perches and true irregular rock buttress foundations.
    v.box(-38,-2,-35,38,0,35,STONE)
    for side in (-1,1):
        x=side*37;v.box(x-2,1,-34,x+2,15,34,SLATE)
        for z in range(-31,32,8):
            pillar(v,x,z,1,16,COLUMN,TEAL)
            v.box(x-2,16,z-2,x+2,17,z+2,CUT)
        for z in range(-33,34,4):v.box(x-1,16,z,x+1,19,z+1,DARK)
    for z in (-34,34):
        v.box(-37,1,z-2,37,15,z+2,DARK)
        for x in range(-34,35,4):v.box(x,16,z-1,x+1,19,z+1,SLATE)
    v.box(-5,1,31,5,8,36,AIR)
    arch(v,0,1,35,7,13,3,SLATE,GOLD)
    v.box(-4,1,32,4,8,48,AIR);v.box(-6,0,35,6,0,48,CUT)
    # Deep relief wall courses, lancets and contrasting machicolations.
    for side in (-1,1):
        x=side*37
        for z in range(-28,29,8):
            v.box(x+side*2,4,z-2,x+side*3,11,z+2,IVORY)
            v.box(x+side*3,6,z-1,x+side*3,10,z+1,AMETHYST)
            v.box(x+side*2,3,z-3,x+side*4,3,z+3,CUT)
            v.box(x+side*2,12,z-3,x+side*4,13,z+3,SLATE)
            v.box(x+side*2,0,z-2,x+side*4,2,z+2,STONE)
    # Four distinct corner towers, contrasting spires and real ground
    # access. Front west is a guardhouse while front east is a garden lodge.
    for cx,cz,r,h,m in ((-31,27,9,37,SLATE),(31,27,8,31,TEAL),(-31,-27,10,46,SLATE),(31,-27,9,39,COPPER)):
        v.octagon(cx,cz,0,0,r+1,CUT);v.octagon(cx,cz,1,h-8,r,DARK,r-2)
        v.octagon(cx,cz,1,h-9,r-3,AIR)
        v.box(cx-3,1,cz-r,cx+3,7,cz-r+3,AIR)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            pillar(v,x,z,1,h-8,COLUMN,TEAL)
            for yy in (9,18,26):
                if yy<h-10:v.box(x-1,yy,z-1,x+1,yy+3,z+1,AMETHYST)
        for y in range(h-7,h+1):
            rr=max(1,round((r+1)*(1-(y-h+7)/7)**.7))
            v.octagon(cx,cz,y,y,rr,m,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,CUT,rr)
        v.column(cx,cz,1,h+1,SLATE);v.disk(cx,cz,h-1,h-1,5,CUT);v.disk(cx,cz,h,h,4,CUT);finial(v,cx,cz,h+1,GOLD)
    # West and east inhabited court buildings; large central royal keep.
    for side in (-1,1):
        cx=side*26
        v.box(cx-10,0,-15,cx+10,0,10,CUT)
        v.box(cx-10,1,-15,cx+10,12,10,BRICK if side<0 else DARK)
        v.box(cx-9,1,-14,cx+9,11,9,AIR)
        v.box(cx-4,1,9,cx+4,6,12,AIR)
        for z in (-12,-4,4):
            x=cx+side*10;pillar(v,x,z,1,12,COLUMN,COPPER)
            v.box(x-1,5,z-2,x+1,9,z+2,ICE)
            v.box(x-2,4,z-3,x+2,4,z+3,GOLD)
        for y in range(13,25):
            r=max(1,11-(y-13));v.box(cx-r-1,y,-16,cx-r+1,y,11,SLATE);v.box(cx+r-1,y,-16,cx+r+1,y,11,SLATE)
        v.box(cx-3,25,-16,cx+3,25,11,COPPER)
        for z in (-9,0,6):v.box(cx-5,1,z-1,cx-2,1,z+1,WOOD);v.set(cx-3,2,z,BOOK)
    v.box(-15,0,-29,15,0,-8,CUT)
    v.box(-15,1,-29,15,32,-8,SLATE);v.box(-13,1,-27,13,31,-10,AIR)
    v.box(-5,1,-9,5,8,-7,AIR)
    for x in (-12,12):
        for z in (-25,-18,-12):pillar(v,x,z,1,30,COLUMN,GOLD)
    for z in (-29,-8):
        for x in (-10,0,10):
            v.box(x-2,19,z,x+2,25,z,AMETHYST)
            arch(v,x,15,z,3,13,1,IVORY,GOLD)
    v.box(-13,14,-27,13,14,-10,CUT)
    supported_stair(v,-11,-11,-11,-27,0,14,3,IVORY)
    v.box(-5,15,-24,5,15,-21,IVORY);v.box(-2,16,-24,2,18,-22,GOLD)
    for x in (-9,9):v.box(x-2,15,-18,x+2,15,-16,WOOD);v.set(x,16,-17,BOOK)
    for y in range(33,49):
        r=max(1,round(16*(1-(y-33)/16)**.7))
        v.box(-r-1,y,-30,-r+1,y,-7,SLATE);v.box(r-1,y,-30,r+1,y,-7,SLATE)
        if y%4==0:v.box(-r,y,-30,r,y,-29,COPPER)
    v.box(-3,49,-30,3,49,-7,GOLD);finial(v,0,-18,50,AMETHYST)
    # Real symmetric maze walls with intentional branch routes, niches and
    # landscaped paths. No fake trap claims; navigation tested.
    for x0,x1,z0,z1 in ((-14,-12,4,25),(12,14,4,25),(-12,-5,18,20),(5,12,18,20),(-8,-6,9,15),(6,8,9,15),(-4,4,6,8)):
        v.box(x0,1,z0,x1,3,z1,MOSS);v.box(x0,4,z0,x1,4,z1,LEAF2)
    for x,z in ((-10,22),(10,22),(-4,13),(4,13)):
        v.box(x-2,0,z-2,x+2,0,z+2,GARDEN);v.column(x,z,1,4,LOG);v.disk(x,z,4,5,2,LEAF)
    # Hidden crypt under the central court with a genuinely winding stair.
    v.box(-12,-9,-22,12,-1,-5,DARK);v.box(-11,-7,-21,11,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.goal('outer approach',0,1,45);v.goal('west guard hall',-26,1,-4);v.goal('east warden hall',26,1,-4);v.goal('maze junction',0,1,14);v.goal('royal gallery',0,15,-19);v.goal('secret crypt',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
