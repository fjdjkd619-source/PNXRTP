"""Silver Birch Seven-Cupola Monastery: carved timber towers with actual courtyards and upper liturgy."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_silver_birch_seven_cupola_monastery"
CHESTS={
(-24,1,7):("Silver Birch pilgrims refectory",[(4,"bread",3),(13,"honey_bottle",2),(22,"enchanted_book",1)]),
(24,1,7):("Silver Birch icon workshop",[(4,"gold_ingot",2),(13,"lapis_lazuli",3),(22,"enchanted_book",1)]),
(0,21,-4):("Silver Birch high choir register",[(4,"paper",3),(13,"book",2),(22,"enchanted_book",1)]),
(0,-7,-13):("Silver Birch hidden elder archive",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def onion(v,cx,cz,start,r,h,accent):
    last=1
    for i in range(h+1):
        t=i/h
        rr=max(1,round(r*((math.sin(math.pi*t)**.66)*(.65+.35*(1-t))+.12*(1-t))))
        v.octagon(cx,cz,start+i,start+i,rr,accent if i%4 else CUT,max(0,rr-2))
        if abs(rr-last)>1:v.octagon(cx,cz,start+i,start+i,max(rr,last),accent,min(rr,last))
        for dx,dz in ((rr,0),(-rr,0),(0,rr),(0,-rr)):v.set(cx+dx,start+i,cz+dz,COPPER if i%3 else CUT)
        last=rr
    v.column(cx,cz,start+h-1,start+h+3,COPPER);finial(v,cx,cz,start+h+4,GOLD)
def silver_birch_seven_cupola_monastery():
    v=Voxels(radius=65,low=-18,high=87)
    for x in range(-43,44):
        for z in range(-38,39):
            d=(x/43)**2+(z/39)**2
            if d<1+.1*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,STONE if (x+z)%4 else MOSS)
    # central layered octagonal log church, broad carved lower assembly
    v.octagon(0,-5,0,0,18,CUT);v.octagon(0,-5,1,20,17,'spruce_planks',15)
    v.octagon(0,-5,1,19,15,AIR)
    v.box(-5,1,8,5,8,15,AIR);v.box(-4,0,8,4,0,23,CUT)
    arch(v,0,1,12,5,11,2,COLUMN,GOLD)
    for x in (-12,12):
        for z in (-17,-10,-3,4):
            pillar(v,x,z,1,20,LOG,IVORY)
            v.box(x-1,12,z-1,x+1,13,z+1,COPPER)
    for y,r in ((20,18),(21,17),(22,15),(23,13),(24,11)):
        v.octagon(0,-5,y,y,r,'spruce_planks',max(0,r-2))
        v.octagon(0,-5,y,y,r+1,CUT,r)
    v.box(-11,24,-5,11,26,-5,CUT);v.box(0,39,-5,0,45,-5,LOG)
    v.octagon(0,-5,24,39,9,'spruce_planks',7);v.octagon(0,-5,25,38,7,AIR)
    v.octagon(0,-5,39,39,10,CUT);v.octagon(0,-5,40,44,5,LOG)
    onion(v,0,-5,45,11,19,TEAL)
    v.column(0,-5,44,55,LOG);v.box(-10,52,-5,10,52,-5,LOG)
    # six subordinate onion-topped chapels staggered in plan and skyline
    towers=((-19,-17,6,28,12,BLUE),(19,-17,7,31,14,TEAL),(-22,8,7,23,12,'red_terracotta'),(22,8,6,26,13,BLUE),(-8,-27,5,34,11,TEAL),(8,-27,5,30,12,'red_terracotta'))
    for i,(cx,cz,r,h,dh,accent) in enumerate(towers):
        v.octagon(cx,cz,0,0,r+1,CUT)
        v.octagon(cx,cz,1,h,r,'spruce_planks',r-2)
        v.octagon(cx,cz,1,h-1,r-2,AIR)
        v.box(cx-2,1,cz-r,cx+2,5,cz+r,AIR);v.box(cx-r,1,cz-2,cx+r,5,cz+2,AIR)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            pillar(v,cx+dx,cz+dz,1,h,LOG,IVORY)
            for y in range(7,h,7):v.box(cx+dx-1,y,cz+dz-1,cx+dx+1,y+1,cz+dz+1,CUT)
        for y in range(10,h,7):
            v.octagon(cx,cz,y,y,r+1,CUT,r)
        v.octagon(cx,cz,h,h,r+1,CUT);v.octagon(cx,cz,h+1,h+3,max(2,r-2),LOG)
        onion(v,cx,cz,h+4,r+1,dh,accent)
        v.column(cx,cz,h,h+dh+5,LOG)
        v.box(cx-r-1,h+6,cz,cx+r+1,h+6,cz,LOG)
        v.box(cx-r//2,h+4,cz,cx+r//2,h+5,cz,LOG)
        for x in (cx-2,cx+2):
            v.box(x,1,cz-3,x,3,cz-2,BOOK);v.set(x,4,cz-2,LIGHT)
    # chapel corridors, richly carved independent refectory and icon workshop
    for side in (-1,1):
        cx=side*24
        v.box(cx-8,0,3,cx+8,9,19,'spruce_planks');v.box(cx-7,1,4,cx+7,8,18,AIR)
        v.box(cx-4,1,19,cx+4,5,22,AIR)
        for x in (cx-8,cx-3,cx+3,cx+8):pillar(v,x,19,1,10,LOG,IVORY)
        for y in range(10,21):
            r=max(0,8-(y-10)//2)
            v.box(cx-r,y,2,cx+r,y,20,'spruce_planks' if y%3 else CUT)
            if r>2:v.box(cx-r+1,y,3,cx+r-1,y,19,AIR)
        for z in (5,14):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,3,z+2,BOOK)
        for z in (3,19):
            v.box(cx-5,10,z,cx+5,13,z,ICE);v.box(cx-6,9,z,cx+6,9,z,CUT)
        v.box(min(cx,0),0,22,max(cx,0),0,25,CUT);v.box(min(cx,0),1,22,max(cx,0),3,25,AIR)
    # carved side facades and brass window casings
    for side in (-1,1):
        x=side*17
        for z in (-13,-6,1):
            v.box(x,5,z-2,x,12,z+2,ICE)
            for dz in (-3,3):pillar(v,x+side,z+dz,1,16,LOG,IVORY)
            v.box(x+side,13,z-2,x+side,13,z+2,CUT)
            v.box(x+side,4,z-2,x+side,4,z+2,COPPER)
        for z in (-24,-18):
            v.box(side*10,0,z-2,side*10+side*2,0,z+2,CUT)
            pillar(v,side*10,z,1,17,LOG,IVORY)
    # Recessed timber tracery and elaborately roofed projecting porches at chapel fronts.
    for cx,cz,r,h,dh,accent in towers:
        z=cz+round(r*.75)
        for dx in (-2,2):
            v.box(cx+dx-1,6,z,cx+dx+1,12,z,ICE)
            pillar(v,cx+dx-1,z+1,1,13,LOG,IVORY)
            v.box(cx+dx-1,13,z,cx+dx+1,13,z+1,COPPER)
        for dx in (-3,3):pillar(v,cx+dx,z+2,1,7,LOG,IVORY)
        for dx in range(-4,5):
            y=8+round(4*(1-abs(dx)/4))
            v.box(cx+dx,y-1,z+1,cx+dx,y,z+3,'spruce_planks' if dx%2 else CUT)
        v.box(cx-3,0,z+1,cx+3,0,z+3,CUT)
        v.box(cx-2,1,z,cx+2,4,z+3,AIR)
    # functional elevated choir spanning interior, with supported staircase
    v.box(-10,20,-14,10,20,4,CUT);v.box(-10,21,-14,10,25,4,AIR)
    for x in (-9,9):
        v.box(x-1,21,-10,x+1,21,-7,WOOD);v.set(x,22,-8,LIGHT);v.box(x,21,-2,x,24,1,BOOK)
    supported_stair(v,-6,24,-6,4,0,20,3,CUT)
    v.box(-7,20,3,-5,20,4,CUT);v.box(-7,21,3,-5,23,4,AIR)
    # hidden elder archive beneath central assembly
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR);v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,7,5,7,-10,0,-8,3,CUT)
    for x in (-8,8):v.box(x,-7,-16,x,-4,-10,BOOK);v.set(x,-3,-13,LIGHT)
    for x,z in ((-32,23),(32,23),(-31,-22),(31,-22)):
        v.octagon(x,z,0,0,4,CUT);v.octagon(x,z,1,1,3,GARDEN)
        v.column(x,z,2,7,'birch_log');v.disk(x,z,6,8,3,'birch_leaves');v.set(x,9,z,SNOW)
    v.goal('monastery avenue',0,1,23);v.goal('pilgrim refectory',-24,1,15);v.goal('icon workshop',24,1,15);v.goal('wooden nave',0,1,-1);v.goal('high choir',0,21,1);v.goal('elder archive',0,-7,-11)
    v.box(-19,0,-18,19,0,-16,CUT);v.box(-19,1,-18,19,4,-16,AIR)
    v.box(-3,0,-18,3,0,-10,CUT);v.box(-3,1,-18,3,4,-10,AIR)
    for x in (-18,18):
        v.column(x,-13,0,4,LOG);v.box(x,4,-15,x,4,-13,LOG)
    for i,(cx,cz,r,h,dh,accent) in enumerate(towers):
        v.goal('chapel '+str(i),cx,1,cz)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
