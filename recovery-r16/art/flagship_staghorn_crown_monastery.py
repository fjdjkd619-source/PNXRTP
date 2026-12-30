"""Staghorn Crown Alpine Monastery: carved antlers, cliff-hewn cloister and mountain archive."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_staghorn_crown_monastery"
CHESTS={
(-22,1,8):("Staghorn herbal keeper",[(4,"bread",3),(13,"amethyst_shard",3),(22,"enchanted_book",1)]),
(22,1,8):("Staghorn pilgrims reliquary",[(4,"gold_ingot",2),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,20,-7):("Staghorn crown observatory",[(4,"copper_ingot",3),(13,"paper",3),(22,"spyglass",1)]),
(0,-7,-13):("Staghorn ancestral scriptorium",[(4,"echo_shard",2),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def staghorn_crown_monastery():
    v=Voxels(radius=65,low=-18,high=87)
    for x in range(-43,44):
        for z in range(-36,37):
            d=(x/43)**2+(z/37)**2
            if d<1+.10*math.sin(x*.71+z*.43):
                v.box(x,-5,z,x,0,z,STONE if (x+z)%4 else MOSS)
    v.box(-41,-5,-20,-34,0,-18,STONE);v.box(-37,-5,-21,-35,0,-19,SLATE)
    # central mountain ridge, cliff-cut chambers and stepped spurs
    for cx,cz,rx,rz,h in ((0,-15,22,18,31),(-21,-9,16,19,17),(21,-9,18,18,21)):
        for y in range(1,h+1):
            t=1-(y-1)/(h+2)
            for x in range(cx-rx,cx+rx+1):
                for z in range(cz-rz,cz+rz+1):
                    d=((x-cx)/rx)**2+((z-cz)/rz)**2
                    if d<t+.07*math.sin(x*.61+z*.41):v.set(x,y,z,SLATE if (x+y+z)%5 else SNOW if y>h-5 else STONE)
    # crown in the shape of an inhabitable stag head, with branched antlers
    for x in range(-12,13):
        for y in range(26,45):
            for z in range(-19,1):
                if (x/12)**2+((y-35)/10)**2+((z+8)/12)**2<=1.05:v.set(x,y,z,IVORY)
    for x in range(-7,8):
        for y in range(22,36):
            for z in range(0,12):
                if (x/7)**2+((y-29)/7)**2+((z-3)/10)**2<=1.05:v.set(x,y,z,WHITE)
    v.box(-3,25,10,3,28,12,DARK);v.box(-2,24,7,2,24,12,SLATE)
    for side in (-1,1):
        v.box(side*7,33,1,side*10,35,3,DARK);v.set(side*8,34,4,GOLD)
        for i in range(7):
            x=side*(8+i);y=38+i//2;z=-3-i
            v.box(x-1,y-1,z-1,x+1,y+1,z+1,IVORY)
        # open irregular antler silhouette, connected stepped branches, aged bone material
        p=(side*9,40,-9)
        for i in range(1,24):
            q=(side*(9+round(i*.65)),40+i,-9+round(i*.22));r=2 if i<9 else 1
            v.line(p,q,'bone_block',r)
            if i in (7,13,19):
                prev=q
                for j in range(1,12):
                    a=(q[0]+side*round(j*.7),q[1]+round(j*.5+j*j/24),q[2]-j//2)
                    v.line(prev,a,IVORY,1);prev=a
                v.set(*a,GOLD)
            p=q
        v.set(*p,GOLD)
    # stylized carved brows, deep cheek ornaments and individually branching antler crowns
    for side in (-1,1):
        for i in range(8):
            x=side*(8+i);y=33+round(i*.7)
            v.box(x-1,y,1,x+1,y+1,3,CUT)
            if i%2==0:v.set(x,y+2,3,GOLD)
        for k in range(8):
            x=side*(12+k);y=37+k//3;z=-7-k
            v.line((side*12,37,-7),(x,y,z),WHITE,1)
        v.box(side*14,40,-14,side*16,41,-12,IVORY)
    # main tree-lined temple porch and deep layered cliff-side arched openings
    v.box(-13,0,-12,13,15,8,STONE);v.box(-11,1,-11,11,14,7,AIR)
    v.box(-5,1,8,5,8,10,AIR);v.box(-4,0,9,4,0,16,CUT)
    arch(v,0,1,9,5,12,2,CUT,GOLD)
    for x in (-12,12):
        pillar(v,x,9,1,17,COLUMN,SLATE);finial(v,x,9,18,GOLD)
        for z in (-8,-1,6):pillar(v,x,z,1,14,COLUMN,STONE)
    for x in (-8,8):v.box(x-1,1,-8,x+1,1,-6,WOOD);v.set(x,2,-7,LIGHT)
    # two different cloister wings on the foothills, meadows and outer walk
    for side in (-1,1):
        cx=side*23
        v.box(cx-8,0,-3,cx+8,9,17,STONE);v.box(cx-7,1,-2,cx+7,8,16,AIR)
        v.box(cx-4,1,17,cx+4,6,20,AIR)
        for x in (cx-8,cx-3,cx+3,cx+8):pillar(v,x,17,1,10,COLUMN,GOLD)
        for y in range(10,22):
            r=max(0,8-(y-10)//2)
            v.box(cx-r,y,-4,cx+r,y,18,'spruce_planks' if y%3 else CUT)
            if r>2:v.box(cx-r+1,y,-3,cx+r-1,y,17,AIR)
        for z in (2,12):
            v.box(cx-6,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,3,z+2,BOOK)
        v.box(min(cx,0),0,20,max(cx,0),0,24,CUT);v.box(min(cx,0),1,20,max(cx,0),3,24,AIR)
        for z in (-2,18):
            v.box(cx-5,10,z,cx+5,13,z,ICE);v.box(cx-6,9,z,cx+6,9,z,CUT)
    # carved alpine façade and projecting chapel windows, crafted local stone steps.
    for side in (-1,1):
        cx=side*23
        for z in (0,7,14):
            x=cx+side*8
            v.box(x,3,z-1,x,6,z+1,ICE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,8,COLUMN,SLATE)
            v.box(x+side,7,z-2,x+side,7,z+2,CUT)
        for z in (-12,-6):
            pillar(v,side*15,z,1,19,COLUMN,SLATE)
            v.box(side*15-1,18,z-1,side*15+1,19,z+1,CUT)
    # high shrine inside the crown, actual stair ascending from forecourt
    v.box(-10,19,-15,10,19,-2,CUT);v.box(-10,20,-15,10,24,-2,AIR)
    for x in (-9,9):
        for z in (-12,-4):pillar(v,x,z,20,24,COLUMN,GOLD)
        v.box(x-1,20,-9,x+1,20,-6,WOOD);v.set(x,21,-8,LIGHT)
    supported_stair(v,-6,20,-6,1,0,19,3,CUT)
    v.box(-7,19,-2,-5,19,1,CUT);v.box(-7,20,-2,-5,22,1,AIR)
    v.box(-4,19,-1,4,19,4,CUT);v.box(-4,20,-1,4,22,4,AIR)
    # buried mountain scriptorium
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR);v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,6,3,6,-10,0,-8,3,CUT)
    for x in (-8,8):v.box(x,-7,-16,x,-4,-10,BOOK);v.set(x,-3,-13,LIGHT)
    for x,z in ((-32,21),(32,21),(-16,26),(16,26)):
        v.octagon(x,z,0,0,4,CUT);v.octagon(x,z,1,1,3,GARDEN)
        v.column(x,z,2,7,LOG);v.disk(x,z,6,8,3,'spruce_leaves');v.set(x,9,z,SNOW)
    v.goal('mountain road',0,1,22);v.goal('herbal cloister',-23,1,14);v.goal('pilgrim cloister',23,1,14);v.goal('mountain nave',0,1,4);v.goal('high crown shrine',0,20,-5);v.goal('ancestral scriptorium',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
