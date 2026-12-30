"""Frostclock Guild Market: winter timber civic district with a monumental static clock tower.
Dry natural candidate: all foundations begin at y=0, no excavation or terrain construction."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_frostclock_guild_market"
CHESTS={
(-23,1,6):("Frostclock western horologists",[(4,"copper_ingot",3),(13,"iron_ingot",2),(22,"enchanted_book",1)]),
(23,1,6):("Frostclock eastern winter market",[(4,"bread",3),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,20,-7):("Frostclock civic chronicle",[(4,"paper",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(-23,9,-3):("Frostclock guild loft secrets",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def frostclock_guild_market():
    v=Voxels(radius=65,low=-3,high=87)
    # narrow continuous authored road and foundations only; no large invented landscape slab
    v.box(-4,0,-29,4,0,29,CUT);v.box(-32,0,-2,32,0,2,STONE)
    # monumental central civic clock tower, accessible inner floors and static gear relief
    v.box(-10,0,-12,10,0,12,STONE);v.box(-10,1,-12,10,46,12,STONE)
    v.box(-8,1,-10,8,45,10,AIR)
    for x in (-10,10):
        for z in (-12,12):pillar(v,x,z,1,47,COLUMN,DARK)
    for y in (8,17,27,40,47):
        v.box(-11,y,-13,11,y,-12,CUT);v.box(-11,y,12,11,y,13,CUT)
        v.box(-11,y,-12,-10,y,12,CUT);v.box(10,y,-12,11,y,12,CUT)
    arch(v,0,1,12,5,11,2,IVORY,GOLD);v.box(-4,1,10,4,8,15,AIR)
    for z in (-13,13):
        for y in range(28,47):
            for x in range(-9,10):
                d=x*x+(y-37)*(y-37)
                if d<=81:v.set(x,y,z,CUT if d<56 else COPPER)
                if 58<=d<=81 and (x==0 or y==37 or abs(x)==abs(y-37)):v.set(x,y,z,GOLD)
        v.line((0,37,z),(0,43,z),DARK,1);v.line((0,37,z),(5,34,z),DARK,1)
        v.set(0,37,z,GOLD)
    for x in (-10,10):
        for z in (-7,0,7):
            v.box(x,10,z-1,x,14,z+1,ICE)
            v.box(x+(-1 if x<0 else 1),9,z-2,x+(-1 if x<0 else 1),9,z+2,CUT)
            v.box(x+(-1 if x<0 else 1),15,z-2,x+(-1 if x<0 else 1),15,z+2,COPPER)
    for y in range(48,66):
        r=max(0,11-(y-48)//2)
        v.octagon(0,0,y,y,r,SLATE if y%3 else CUT,max(0,r-2))
    v.octagon(0,0,64,66,4,COPPER);finial(v,0,0,67,GOLD)
    # Multi-depth carved side arcades, inset brass chronographs and braced eaves.
    for side in (-1,1):
        x=side*10
        for z in (-8,0,8):
            for y in (20,30,39):
                h=5 if y<39 else 4
                v.box(x,y,z-2,x,y+h,z+2,ICE)
                for dz in (-3,3):v.box(x+side,y-1,z+dz,x+side,y+h+1,z+dz,COLUMN)
                v.box(x+side,y-1,z-3,x+side,y-1,z+3,CUT)
                v.box(x+side,y+h+1,z-3,x+side,y+h+1,z+3,CUT)
                v.set(x+side,y+h+2,z,GOLD)
        for z in (-12,12):
            pillar(v,x+side*2,z,1,39,COLUMN,DARK)
            for y in (6,16,26,38):
                v.box(x+side,y,z-1,x+side*3,y,z+1,CUT)
            v.column(x+side*2,z,40,44,COLUMN);finial(v,x+side*2,z,45,GOLD)
    for z in (-13,13):
        for x in (-7,7):
            pillar(v,x,z-1 if z<0 else z+1,1,25,COLUMN, COPPER)
            for y in (8,18):v.box(x-1,y,z-1,x+1,y,z+1,CUT)
    # guild workshops with contrasting roof profiles and accessible upper living quarters
    for side in (-1,1):
        cx=side*23
        v.box(cx-8,0,-10,cx+8,0,15,STONE)
        v.box(cx-8,1,-10,cx+8,14,15,'spruce_planks')
        v.box(cx-7,1,-9,cx+7,13,14,AIR);v.box(cx-4,1,15,cx+4,6,16,AIR)
        v.box(cx-7,8,-9,cx+7,8,14,WOOD)
        supported_stair(v,cx-3,12,cx-3,3,0,8,3,CUT)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,15,1,15,LOG,IVORY)
        for z in (-10,15):
            for dx in (-5,0,5):
                v.box(cx+dx-1,10,z,cx+dx+1,13,z,ICE)
                v.box(cx+dx-2,9,z-1,cx+dx+2,9,z+1,CUT)
        for x in (cx-8,cx+8):
            for z in (-7,0,8):
                v.box(x,4,z-1,x,6,z+1,ICE);v.box(x,10,z-1,x,12,z+1,ICE)
                v.box(x-1,3,z-2,x+1,3,z+2,CUT);v.box(x-1,13,z-2,x+1,13,z+2,CUT)
                pillar(v,x,z+2,1,14,LOG,IVORY)
        for y in range(15,26):
            r=max(0,8-(y-15)//2 if side<0 else 8-(y-15))
            v.box(cx-r,y,-11,cx+r,y,16,SLATE if side<0 else COPPER)
            if r>2:v.box(cx-r+1,y,-10,cx+r-1,y,15,AIR)
            for x in (cx-r,cx+r):v.set(x,y+1,-11,SNOW);v.set(x,y+1,16,SNOW)
        v.box(cx-2,26,-11,cx+2,26,16,DARK)
        for z in (-5,3):
            v.box(cx+3,1,z,cx+5,1,z+2,WOOD);v.set(cx+4,2,z+1,LIGHT)
            v.box(cx-6,1,z,cx-5,4,z+2,BOOK)
            v.box(cx+3,9,z,cx+5,9,z+2,WOOD);v.set(cx+4,10,z+1,LIGHT)
            v.box(cx-6,9,z,cx-5,12,z+2,BOOK)
        v.box(min(cx,0),0,17,max(cx,0),0,20,CUT)
        v.box(cx-3,0,15,cx+3,0,20,CUT);v.box(cx-3,1,15,cx+3,4,20,AIR)
    # public winter market stalls on separate pads and distinctive ornamental awnings
    for cx,cz,h,mat in ((-12,23,6,TEAL),(12,23,7,BRICK),(-12,-19,7,COPPER),(12,-19,6,BLUE)):
        v.box(cx-4,0,cz-3,cx+4,0,cz+3,CUT)
        v.box(min(cx,0),0,cz-1,max(cx,0),0,cz+1,STONE)
        for x in (cx-3,cx+3):
            for z in (cz-2,cz+2):pillar(v,x,z,1,h,LOG,IVORY)
        for dx in range(-4,5):
            y=h+round(2*(1-abs(dx)/4))
            v.box(cx+dx,y-1,cz-3,cx+dx,y,cz+3,mat if dx%2 else IVORY)
        v.box(cx-2,1,cz+1,cx+2,1,cz+1,WOOD);v.set(cx,2,cz+1,LIGHT)
    # actual high clockwork records gallery with safe graded stair inside the tower
    v.box(-7,19,-9,7,19,6,CUT);v.box(-7,20,-9,7,25,6,AIR)
    for x in (-6,6):
        v.box(x-1,20,-7,x+1,20,-4,WOOD);v.set(x,21,-5,LIGHT)
        v.box(x,20,1,x,23,4,BOOK)
    supported_stair(v,-6,19,-6,0,0,19,3,CUT)
    v.box(-7,19,-1,-5,19,0,CUT);v.box(-7,20,-1,-5,22,0,AIR)
    v.box(-7,0,16,-5,0,20,CUT);v.box(-7,1,20,-5,3,20,AIR)
    # small snow-laden planted trees resting on authored pads
    for x,z in ((-34,20),(34,20),(-20,-19),(20,-19)):
        v.octagon(x,z,0,0,3,CUT);v.octagon(x,z,1,1,2,GARDEN)
        v.column(x,z,2,7,LOG);v.disk(x,z,6,7,3,'spruce_leaves');v.set(x,8,z,SNOW)
        v.box(min(x,0),0,z,max(x,0),0,z,STONE)
    v.goal('winter market road',0,1,28);v.goal('horologist workshop',-23,1,12);v.goal('winter merchants',23,1,12);v.goal('clock hall',0,1,-5);v.goal('high clock register',0,20,-3);v.goal('western secret loft',-23,9,1);v.goal('eastern residential loft',23,9,1)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    # Supported-stair helper adds one backing tread below origin; natural dry candidate owns no subgrade cells.
    v.a[:0-v.low,:,:]=0
    return v
