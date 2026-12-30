"""Mariner's Gable Canal Exchange: a residential and merchant canal district with two bridges."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_mariners_gable_canal_exchange"
CHESTS={
(-19,1,-17):("Gable spice factor",[(4,"emerald",2),(13,"gold_ingot",3),(22,"enchanted_book",1)]),
(19,1,-17):("Gable shipwright factor",[(4,"copper_ingot",3),(13,"iron_ingot",3),(22,"enchanted_book",1)]),
(-19,1,16):("Gable cloth factor",[(4,"string",4),(13,"gold_ingot",2),(22,"emerald",1)]),
(19,1,16):("Gable tavern factor",[(4,"bread",3),(13,"honey_bottle",2),(22,"enchanted_book",1)]),
(0,13,-24):("Gable council register",[(4,"paper",4),(13,"book",2),(22,"enchanted_book",1)]),
(0,-7,22):("Gable hidden trade charter",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def mariners_gable_canal_exchange():
    v=Voxels(radius=65,low=-18,high=87)
    for x in range(-43,44):
        for z in range(-44,45):
            d=(x/43)**2+(z/45)**2
            if d<1+.08*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,STONE if (x+z)%4 else MOSS)
    # central contained canal below the quay, carved masonry embankments
    v.box(-8,-3,-35,8,-2,35,PRISM)
    v.box(-8,-1,-35,8,-1,35,STONE)
    v.box(-7,-1,-34,7,-1,34,WATER)
    v.box(-7,0,-34,7,0,34,AIR)
    for x in (-8,8):
        v.box(x,-1,-35,x,0,35,CUT)
        for z in range(-32,33,5):v.box(x,1,z,x,2,z,CUT)
    for z in (-35,35):v.box(-8,-1,z,8,0,z,CUT)
    # two independent graded canal crossings with ornate balustrades, open underneath
    for cz in (-11,20):
        for x in range(-11,12):
            y=max(0,4-abs(x)//3)
            v.box(x,y,cz-2,x,y,cz+2,CUT)
            if abs(x)>=8:v.box(x,0,cz-2,x,y,cz+2,STONE)
            for z in (cz-3,cz+3):
                v.box(x,y+1,z,x,y+1,z,BRICK);v.box(x,y,z,x,y,z,CUT)
                if x%4==0:v.set(x,y+2,z,GOLD)
        for x in (-10,10):
            for z in (cz-3,cz+3):
                pillar(v,x,z,1,6,COLUMN,BRICK);v.set(x,7,z,LIGHT)
    # windswept red brick and timber rowhouses: deliberately varied footprints, gable heights, roofs
    houses=((-19,-20,8,8,16,BRICK),(-20,-2,7,8,20,'red_terracotta'),(-19,16,8,8,13,'orange_terracotta'),
            (19,-20,8,8,20,'brown_terracotta'),(21,-2,9,8,15,BRICK),(19,16,8,8,18,'red_terracotta'))
    for i,(cx,cz,rx,rz,h,mat) in enumerate(houses):
        inward=-1 if cx>0 else 1
        v.box(cx-rx,0,cz-rz,cx+rx,0,cz+rz,CUT)
        v.box(cx-rx,1,cz-rz,cx+rx,h,cz+rz,mat)
        v.box(cx-rx+1,1,cz-rz+1,cx+rx-1,h-1,cz+rz-1,AIR)
        v.box(cx+inward*(rx-1),1,cz-2,cx+inward*rx,6,cz+2,AIR)
        # actual separate upper loft, staged vertical access and furniture
        v.box(cx-rx+1,7,cz-rz+1,cx+rx-1,7,cz+rz-1,WOOD)
        supported_stair(v,cx-3,cz+5,cx-3,cz-3,0,7,3,CUT)
        for z in (cz-5,cz+4):
            v.box(cx+3,1,z,cx+5,1,z+2,WOOD);v.set(cx+4,2,z+1,LIGHT)
            v.box(cx-6,1,z,cx-5,4,z+2,BOOK)
            v.box(cx+3,8,z,cx+5,8,z+2,WOOD);v.set(cx+4,9,z+1,LIGHT)
            v.box(cx-6,8,z,cx-5,11,z+2,BOOK)
        # stepped gables oriented toward canal and raised decorative finials
        for y in range(h+1,h+rx+1):
            rr=max(0,rx-(y-h-1))
            v.box(cx-rr,y,cz-rz-1,cx+rr,y,cz+rz+1,SLATE if i%2 else 'spruce_planks')
            if rr>2:v.box(cx-rr+1,y,cz-rz,cx+rr-1,y,cz+rz,AIR)
            for z in (cz-rz-1,cz+rz+1):
                v.box(cx-rr,y,z,cx+rr,y,z,mat)
                v.set(cx-rr,y,z,CUT);v.set(cx+rr,y,z,CUT)
        v.box(cx-1,h+rx+1,cz-rz,cx+1,h+rx+1,cz+rz,DARK)
        for z in (cz-rz,cz+rz):finial(v,cx,z,h+rx+2,GOLD)
        for y in (4,10,h-2):
            for dz in (-5,0,5):
                x=cx+inward*rx
                if y==4 and dz==0:continue
                v.box(x,y,cz+dz-1,x,y+2,cz+dz+1,ICE)
                v.box(x+inward,y-1,cz+dz-2,x+inward,y-1,cz+dz+2,CUT)
                v.box(x+inward,y+3,cz+dz-1,x+inward,y+3,cz+dz+1,COPPER)
        # rear residential façade with timber braces, deep bays, pocket garden and dormer
        x=cx-inward*rx
        for dz in (-5,0,5):
            for y in (4,10,h-2):
                v.box(x,y,cz+dz-1,x,y+2,cz+dz+1,ICE)
                v.box(x-inward,y-1,cz+dz-2,x-inward,y-1,cz+dz+2,CUT)
                v.box(x-inward,y+3,cz+dz-1,x-inward,y+3,cz+dz+1,COPPER)
            pillar(v,x-inward,cz+dz+2,1,h,LOG,BRICK)
        for z in range(cz-rz,cz+rz+1):
            v.set(x-inward,7,z,LOG);v.set(x-inward,h,z,CUT)
        for dz in (-4,4):
            qx=x-inward*2
            v.box(qx-1,0,cz+dz-2,qx+1,0,cz+dz+2,CUT)
            v.box(qx,1,cz+dz-1,qx,1,cz+dz+1,GARDEN);v.set(qx,2,cz+dz,LEAF2)
        for z in (cz-rz,cz+rz):pillar(v,cx+inward*rx,z,1,h,COLUMN,BRICK)
        v.box(min(cx+inward*rx,inward*0+(-9 if cx<0 else 9)),0,cz-2,max(cx+inward*rx,(-9 if cx<0 else 9)),0,cz+2,CUT)
    # civic market hall spanning the canal north end on stone arcades
    v.box(-12,0,-34,12,0,-22,CUT);v.box(-12,1,-34,12,20,-22,BRICK)
    v.box(-11,1,-33,11,19,-23,AIR);v.box(-5,1,-22,5,8,-22,AIR)
    for x in (-11,-6,6,11):pillar(v,x,-22,1,21,COLUMN,GOLD)
    for z in (-34,-22):
        for x in (-8,0,8):arch(v,x,10,z,3,7,1,CUT,BRICK)
    v.box(-10,12,-33,10,12,-23,WOOD);v.box(-10,13,-33,10,17,-23,AIR)
    for x in (-8,8):
        v.box(x-1,13,-30,x+1,13,-26,WOOD);v.set(x,14,-28,LIGHT)
        v.box(x,13,-32,x,16,-31,BOOK)
    for y in range(21,35):
        rr=max(0,12-(y-21))
        v.box(-rr,y,-35,rr,y,-21,SLATE)
        if rr>2:v.box(-rr+1,y,-34,rr-1,y,-22,AIR)
        for z in (-35,-21):v.box(-rr,y,z,rr,y,z,BRICK);v.set(-rr,y,z,CUT);v.set(rr,y,z,CUT)
    finial(v,0,-28,35,GOLD)
    supported_stair(v,-9,-18,-9,-30,0,12,3,CUT)
    v.box(-10,12,-32,-8,12,-30,CUT);v.box(-10,13,-32,-8,15,-30,AIR)
    # continuous quays and mooring ladders, small dockside cranes are static
    for side in (-1,1):
        cx=side*10
        v.box(cx-1,0,-35,cx+1,0,34,CUT)
        v.box(cx-1,1,-21,cx+1,3,19,AIR)
        for z in (-28,8,29):
            pillar(v,cx,z,1,10,LOG,BRICK);v.box(cx-side*5,10,z,cx,10,z,WOOD);v.column(cx-side*5,z,6,10,LOG)
    # secret archive beneath south plaza, dry and separately connected from quay
    v.box(-10,-9,15,10,-3,31,DARK);v.box(-9,-7,16,9,-4,30,AIR);v.box(-9,-8,16,9,-8,30,CUT)
    supported_stair(v,10,32,10,20,0,-8,3,CUT)
    v.box(8,-8,19,10,-8,21,CUT);v.box(8,-7,19,10,-5,21,AIR)
    for x in (-8,8):v.box(x,-7,24,x,-5,29,BOOK);v.set(x,-4,26,LIGHT)
    # Rebuild graded crossing after quay/warehouse cuts, preserving every tread.
    for cz in (-11,20):
        for x in range(-11,12):
            y=max(0,4-abs(x)//3)
            v.box(x,y,cz-2,x,y,cz+2,CUT);v.box(x,y+1,cz-2,x,y+3,cz+2,AIR)
            if abs(x)>=8:v.box(x,0,cz-2,x,y,cz+2,STONE)
            else:v.set(x,y-1,cz,CUT)
        for x in (-11,11):
            v.column(x,cz+3,0,6,COLUMN)
    v.column(11,29,0,10,LOG)
    v.box(-11,14,-28,-8,14,-28,BOOK)
    v.box(-11,16,-32,-8,16,-31,BOOK)
    # solid canal cap south of visible water, no covert water removal
    v.box(-11,0,36,11,0,41,CUT)
    v.box(-11,1,36,11,3,41,AIR)
    v.goal('western quay',-10,1,31);v.goal('west spice factor',-19,1,-16);v.goal('east shipwright factor',19,1,-16);v.goal('west cloth factor',-19,1,15);v.goal('east tavern factor',19,1,15);v.goal('upper civic chamber',0,13,-27);v.goal('trade charter archive',0,-7,24);v.goal('crossing crown',0,5,-11)
    for i,(cx,cz,rx,rz,h,mat) in enumerate(houses):
        v.goal('merchant upper loft '+str(i),cx,8,cz)
    # Two distinct secondary merchant houses, rear street connections and working lofts.
    for side in (-1,1):
        cx=side*35;cz=0;h=13 if side<0 else 17
        v.box(cx-5,0,-8,cx+5,0,8,CUT)
        v.box(cx-5,1,-8,cx+5,h,8,BRICK if side<0 else WOOD)
        v.box(cx-4,1,-7,cx+4,h-1,7,AIR)
        v.box(cx-2,1,7,cx+2,5,8,AIR)
        v.box(cx-4,7,-7,cx+4,7,7,WOOD)
        for z in (-6,0,6):
            for x in (cx-6,cx+6):
                pillar(v,x,z,1,h-1,LOG,CUT)
                v.box(x,4,z-1,x,6,z+1,ICE)
                v.box(x,10,z-1,x,12,z+1,ICE)
            v.box(cx-6,7,z-2,cx+6,7,z-2,LOG)
        for x in range(cx-6,cx+7):
            yy=h+1+(6-abs(x-cx) if side<0 else round(4*math.sqrt(max(0,1-((x-cx)/6)**2))))
            v.box(x,yy-1,-9,x,yy,9,SLATE if side<0 else COPPER)
            if side>0 and abs(x-cx)>=4:v.box(x,h-1,-8,x,yy,8,WOOD)
            for z in (-9,9):v.box(x,yy-1,z,x,yy,z,CUT)
        v.box(cx-3,1,-6,cx-1,1,-4,WOOD);v.set(cx-2,2,-5,LIGHT)
        v.box(cx+2,8,1,cx+3,10,5,BOOK);v.set(cx+2,11,3,LIGHT)
        v.box(min(cx,side*27),0,8,max(cx,side*27),0,10,CUT)
        v.box(min(cx,side*27),1,8,max(cx,side*27),3,10,AIR)
        v.box(min(cx,side*10),0,10,max(cx,side*10),0,12,CUT)
        v.box(min(cx,side*10),1,10,max(cx,side*10),3,12,AIR)
        supported_stair(v,cx-3,5,cx-3,-3,0,7,3,CUT)
        v.goal('dyers rear workshop' if side<0 else 'shipwright assembly',cx,1,3)
        v.goal('dyers cloth loft' if side<0 else 'shipwright cargo office',cx,8,-4)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
