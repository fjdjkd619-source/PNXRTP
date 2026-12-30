"""Steppe Falcon Caravan Belfry: elevated clustered timber caravan halls on sparse direct supports.
Dry natural candidate; pad feet and entrance treads only, no terrain foundations."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_steppe_falcon_caravan_belfry"
CHESTS={
(-19,9,3):("Falcon Caravan western saddle hall",[(4,"leather",4),(13,"iron_ingot",3),(22,"enchanted_book",1)]),
(19,9,3):("Falcon Caravan eastern route hall",[(4,"paper",3),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,21,-4):("Falcon Caravan high signal ledger",[(4,"gold_ingot",3),(13,"copper_ingot",3),(22,"spyglass",1)]),
(0,9,-12):("Falcon Caravan concealed safe room",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def steppe_falcon_caravan_belfry():
    v=Voxels(radius=65,low=-3,high=87)
    # central four clustered timber supports, elevated deck spans without continuous terrain slab
    for x,z in ((-5,-5),(5,-5),(-5,5),(5,5)):
        v.box(x-1,0,z-1,x+1,1,z+1,STONE);pillar(v,x,z,2,20,LOG,IVORY)
        for y in (5,8,14,20):v.box(x-1,y,z-1,x+1,y,z+1,COPPER)
    v.box(-7,8,-14,7,8,12,WOOD);v.box(-6,9,-13,6,9,11,AIR)
    v.box(-7,9,-14,7,17,12,WOOD);v.box(-6,9,-13,6,16,11,AIR)
    v.box(-4,9,12,4,14,13,AIR)
    for x in (-7,7):
        for z in (-12,-4,4,12):pillar(v,x,z,9,18,LOG,IVORY)
    for y in range(18,30):
        r=max(0,7-(y-18)//2)
        v.box(-r,y,-15,r,y,13,'spruce_planks')
        if r>2:v.box(-r+1,y,-14,r-1,y,12,AIR)
    v.box(-2,30,-15,2,30,13,COPPER)
    # raised flank caravan halls with two narrow ground pier pairs and trussed balconies
    for side in (-1,1):
        cx=side*20
        for z in (-4,6):
            x=side*19
            v.box(x-1,0,z-1,x+1,1,z+1,STONE);pillar(v,x,z,2,8,LOG,IVORY)
            v.line((x,4,z),(side*27,8,z),LOG,1);v.line((x,4,z),(side*11,8,z),LOG,1)
        v.box(cx-8,8,-7,cx+8,8,11,WOOD);v.box(cx-8,9,-7,cx+8,16,11,'spruce_planks')
        v.box(cx-7,9,-6,cx+7,15,10,AIR)
        v.box(min(cx,0),8,-2,max(cx,0),8,2,WOOD);v.box(min(cx,0),9,-2,max(cx,0),13,2,AIR)
        for z in (-7,11):
            for x in (cx-7,cx-3,cx+3,cx+7):pillar(v,x,z,9,17,LOG,IVORY)
            for x in (cx-5,cx+5):
                v.box(x-1,12,z,x+1,14,z,ICE);v.box(x-2,11,z-1,x+2,11,z+1,CUT)
        for x in (cx-8,cx+8):
            for z in (-4,3,8):
                v.box(x,11,z-1,x,14,z+1,ICE)
                v.box(x-1,10,z-2,x+1,10,z+2,CUT)
                v.box(x-1,15,z-2,x+1,15,z+2,IVORY)
        # Oriel glazing, sculpted timber eaves and small suspended verandas.
        x=cx+side*8
        for z in (-5,0,5):
            v.box(x+side,9,z-2,x+side*2,9,z+2,WOOD)
            for dz in (-2,2):pillar(v,x+side,z+dz,9,16,LOG,IVORY)
            v.box(x+side,13,z-1,x+side,15,z+1,ICE)
            v.box(x+side,16,z-2,x+side*2,16,z+2,CUT)
            v.set(x+side,17,z,GOLD)
        for z in range(-6,11,3):v.box(x,17,z,x+side,17,z,IVORY)
        for y in range(17,29):
            r=max(0,8-(y-17)//2 if side<0 else round(8*math.sqrt(max(.035,1-((y-17)/12)**2))))
            v.box(cx-r,y,-8,cx+r,y,12,'spruce_planks' if side<0 else COPPER)
            if r>2:v.box(cx-r+1,y,-7,cx+r-1,y,11,AIR)
            for x in (cx-r,cx+r):v.set(x,y+1,-8,SNOW);v.set(x,y+1,12,SNOW)
        v.box(cx-2,29,-8,cx+2,29,12,WOOD)
        for z in (-4,6):
            v.box(cx-5,9,z,cx-3,9,z+2,WOOD);v.set(cx-4,10,z+1,LIGHT)
            v.box(cx+5,9,z,cx+6,12,z+2,BOOK)
        for x in range(min(cx,0),max(cx,0)+1,4):
            for z in (-3,3):v.box(x,8,z,x,9,z,CUT);v.set(x,10,z,GOLD)
    # tall central signal belfry and carved giant falcon silhouette, no repeated box tower
    for y in range(20,41):
        v.octagon(0,-5,y,y,5,WOOD,3)
        if y%5==0:v.octagon(0,-5,y,y,6,CUT,5)
    v.octagon(0,-5,40,41,6,CUT)
    for y in range(42,57):
        r=max(1,6-(y-42)//2);v.octagon(0,-5,y,y,r,SLATE if y%3 else CUT,max(0,r-2))
    finial(v,0,-5,57,GOLD)
    # wooden falcon crest spreads from the belfry with individually stepped feather tips
    for side in (-1,1):
        for i in range(15):
            x=side*(4+i);y=38+round(i*.65);z=-5
            v.box(x-1,y-2,z-2,x+1,y+1,z+2,IVORY)
            if i%2==0:
                v.box(x,y-6-i//4,z-1,x+1,y-2,z+1,CUT)
                v.set(x,y-7-i//4,z,GOLD)
        # Longer separated trailing flight feathers give the crest an unmistakable wing silhouette.
        for k in range(5):
            x=side*(8+k*2);y=41+round(k*.9)
            p=(x,y,-5)
            for i in range(1,8-k):
                q=(x+side*round(i*.3),y-i,-5-i//3)
                v.line(p,q,CUT,1 if i<3 else 0);p=q
            v.set(*p,GOLD)
        v.box(side*4-1,35,-7,side*4+1,38,-3,IVORY)
    v.box(-3,37,-9,3,42,-5,WHITE);v.box(-2,38,-12,2,40,-9,GOLD)
    for x in (-2,2):v.set(x,41,-10,DARK)
    # graded lower access and upper belfry platform, no subgrade works
    v.box(-3,0,18,3,0,22,CUT);supported_stair(v,-2,18,-2,10,0,8,3,CUT)
    v.box(-3,8,9,-1,8,10,CUT);v.box(-3,9,9,-1,11,10,AIR)
    v.box(-5,20,-11,5,20,5,CUT);v.box(-5,21,-11,5,24,5,AIR)
    supported_stair(v,3,11,3,-1,8,20,3,CUT)
    v.box(2,20,-2,4,20,-1,CUT);v.box(2,21,-2,4,23,-1,AIR)
    for x in (-4,4):
        v.box(x-1,21,-8,x+1,21,-6,WOOD);v.set(x,22,-7,LIGHT)
    v.box(-5,9,-13,-4,12,-10,BOOK);v.box(4,9,-13,5,9,-10,WOOD);v.set(5,10,-11,LIGHT)
    v.goal('caravan ground step',0,1,20);v.goal('raised welcome gallery',0,9,8);v.goal('western saddle hall',-20,9,5);v.goal('eastern route hall',20,9,5);v.goal('upper belfry register',0,21,-6);v.goal('hidden caravan safe room',0,9,-10)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
