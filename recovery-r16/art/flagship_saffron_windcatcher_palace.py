"""Saffron windcatcher garden palace: Persian-inspired passive air tower courtyard."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_saffron_windcatcher_palace"
CHESTS={
(-25,1,-15):("Windcatcher scent merchants",[(4,"emerald",2),(13,"copper_ingot",3),(22,"glass_bottle",2)]),
(25,1,-15):("Windcatcher court scholars",[(4,"paper",4),(13,"book",2),(22,"enchanted_book",1)]),
(0,1,22):("Windcatcher royal audience",[(4,"gold_ingot",3),(13,"lapis_lazuli",4),(22,"emerald",1)]),
(0,-7,14):("Windcatcher sealed records",[(4,"echo_shard",2),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def saffron_windcatcher_palace():
    v=Voxels(radius=65,low=-18,high=73)
    for x in range(-44,45):
        for z in range(-37,37):
            if (x/44)**2+(z/39)**2<1+.09*math.sin(x*.5+z*.4):
                v.box(x,-4,z,x,0,z,SAND if (x+z)%4 else 'sandstone')
    # cross-shaped open ornamental courtyard
    v.box(-31,0,-29,31,0,28,SAND)
    for x in range(-22,23):
        for z in range(-24,25):
            if abs(x)<=3 or abs(z)<=3:v.set(x,0,z,CUT if (x+z)%4 else TEAL)
    for cx in (-13,13):
        for cz in (-14,14):
            v.box(cx-7,0,cz-7,cx+7,0,cz+7,BRICK)
            v.box(cx-6,1,cz-6,cx+6,1,cz+6,GARDEN)
            for x,z in ((cx-4,cz-4),(cx+4,cz+4)):
                v.column(x,z,2,6,LOG);v.disk(x,z,5,7,3,LEAF);v.set(x,8,z,LEAF2)
            v.box(cx-2,1,cz-2,cx+2,1,cz+2,TEAL);v.box(cx-1,1,cz-1,cx+1,1,cz+1,WATER)
    # side merchant and scholar galleries, deep shadowed arcades
    for side in (-1,1):
        cx=side*29
        v.box(cx-7,0,-28,cx+7,10,17,SAND);v.box(cx-6,1,-27,cx+6,9,16,AIR)
        for z in (-22,-10,2,14):
            for dz in range(-4,5):
                h=5+round(3*(1-(dz/4)**2))
                v.box(cx-side*7,1,z+dz,cx-side*6,h,z+dz,AIR)
                v.set(cx-side*8,h+1,z+dz,TEAL)
            pillar(v,cx-side*8,z-5,1,10,COLUMN,BRICK)
            v.box(cx+side*5,1,z-2,cx+side*6,2,z+2,BOOK if side>0 else WOOD)
            v.set(cx+side*6,3,z,LIGHT)
        v.box(cx-8,10,-29,cx+8,11,18,BRICK)
        for y in range(12,19):
            r=8-(y-12)
            v.box(cx-r,y,-28,cx+r,y,17,TEAL if y%3 else CUT)
        v.box(cx-2,19,-29,cx+2,19,18,GOLD)
        v.box(cx-4,1,-28,cx+4,4,-28,AIR)
        # windcatcher towers: elongated open vertical vents, staggered height.
        for cz,h in ((-25,37),(18,43)):
            v.box(cx-5,0,cz-5,cx+5,h,cz+5,BRICK)
            v.box(cx-4,1,cz-4,cx+4,h-1,cz+4,AIR)
            for y in range(h-13,h-2):
                for dx in (-3,0,3):
                    v.box(cx+dx,y,cz-5,cx+dx,y,cz-4,AIR);v.box(cx+dx,y,cz+4,cx+dx,y,cz+5,AIR)
                for dz in (-3,0,3):
                    v.box(cx-5,y,cz+dz,cx-4,y,cz+dz,AIR);v.box(cx+4,y,cz+dz,cx+5,y,cz+dz,AIR)
            for dx in (-5,5):
                for dz in (-5,5):pillar(v,cx+dx,cz+dz,h-14,h+1,COLUMN,GOLD)
            for y,r in ((h+1,6),(h+2,5),(h+3,4),(h+4,3)):
                v.box(cx-r,y,cz-r,cx+r,y,cz+r,CUT if y%2 else TEAL)
            finial(v,cx,cz,h+5,GOLD)
    # external carved blind niches and ornamental bands, no flat outer wall
    for side in (-1,1):
        cx=side*36
        for z in range(-21,15,8):
            for dz in range(-2,3):
                h=5+round(2*(1-(dz/2)**2))
                v.box(cx,3,z+dz,cx,h,z+dz,BRICK)
                v.box(cx+side,2,z+dz,cx+side,2,z+dz,CUT)
                v.set(cx+side,h+1,z+dz,TEAL)
            for dz in (-3,3):pillar(v,cx+side,z+dz,1,10,COLUMN,BRICK)
        for z in range(-23,17):
            v.set(cx+side,10,z,CUT)
            if z%3==0:v.set(cx+side,11,z,GOLD)
        for cz,h in ((-25,37),(18,43)):
            for y in (11,18,24):
                v.box(side*29-6,y,cz-6,side*29+6,y,cz+6,CUT)
                for dx in (-5,5):
                    v.box(side*29+dx,y+1,cz-6,side*29+dx,y+2,cz-6,TEAL)
            for z in (cz-5,cz+5):
                for y in range(4,h-16,5):
                    v.box(side*29-2,y,z,side*29+2,y+2,z,GLASS)
                    v.box(side*29-3,y-1,z,side*29+3,y-1,z,CUT)
    # south reception iwan, carved blue tiled recessed arch and tiered dome
    v.box(-17,0,18,17,18,34,SAND);v.box(-15,1,19,15,17,32,AIR)
    for x in range(-12,13):
        h=10+round(7*(1-(x/12)**2))
        v.box(x,1,18,x,h,20,AIR);v.set(x,h+1,17,TEAL);v.set(x,h+2,17,GOLD)
    for x in (-17,17):
        pillar(v,x,17,1,22,COLUMN,TEAL);finial(v,x,17,23,GOLD)
    for y in range(19,38):
        r=max(1,round(16*math.cos((y-19)*math.pi/39)))
        v.disk(0,26,y,y,r,TEAL if y%4 else CUT,max(0,r-2))
    finial(v,0,26,38,GOLD)
    for x in (-11,11):
        v.box(x-2,1,27,x+2,1,30,WOOD);v.set(x,2,30,BRICK)
    # buttressed south facade and shallow mosaic niches
    for x in (-14,-7,7,14):
        pillar(v,x,34,1,18,COLUMN,BRICK)
        v.box(x-1,7,34,x+1,11,34,TEAL);v.set(x,12,34,GOLD)
    for x in range(-17,18):
        v.set(x,18,34,CUT)
        if x%3==0:v.set(x,19,34,GOLD)
    # hidden archive accessed by graded stair through royal hall
    v.box(-10,-10,7,10,-1,22,BRICK);v.box(-9,-7,8,9,-2,21,AIR)
    v.box(-9,-8,8,9,-8,21,CUT)
    supported_stair(v,7,-4,7,9,0,-8,3,CUT)
    for x in (-8,8):v.box(x,-7,10,x,-4,19,BOOK);v.set(x,-3,14,LIGHT)
    for x in (-4,4):v.box(x-1,-7,17,x+1,-7,19,WOOD);v.set(x,-6,18,LANTERN)
    v.box(-4,0,-35,4,0,-24,CUT)
    v.box(-9,6,15,-9,6,18,LOG);v.column(-9,18,0,6,LOG)
    v.box(-22,6,18,-20,6,18,TEAL);v.column(-22,18,0,6,COLUMN)
    v.goal('palace arrival',0,1,-32);v.goal('garden cross',0,1,0);v.goal('western scent court',-29,1,-10);v.goal('eastern study gallery',29,1,-10);v.goal('royal iwan',0,1,27);v.goal('secret records',0,-7,12)
    # Two distinct second-floor occupations with banquet furnishings and
    # carved archives engraved into the existing long merchant galleries.
    for side in (-1,1):
        cx=side*29
        v.box(cx-6,6,-21,cx+6,6,10,CUT)
        v.box(cx-6,7,-21,cx+6,9,10,AIR)
        for z in (-18,-11,-4,3):
            x=cx+side*7
            v.box(x,7,z-1,x,9,z+1,ICE)
            v.box(x+side,6,z-2,x+side*2,6,z+2,BRICK)
            for dz in (-2,2):pillar(v,x+side,z+dz,6,10,COLUMN,TEAL)
            v.box(x+side,10,z-2,x+side*2,10,z+2,CUT)
            v.box(cx-4,7,z-1,cx-2,7,z+1,WOOD);v.set(cx-3,8,z,LANTERN)
            v.box(cx+3,7,z-1,cx+4,9,z+1,BOOK if side>0 else WOOD)
        # Discrete partitions create two different adjoining rooms without blocking the aisle.
        for z in (-14,-1):
            v.box(cx-6,7,z,cx-2,9,z,WOOD);v.box(cx+2,7,z,cx+6,9,z,SAND)
        supported_stair(v,cx-4,9,cx-4,0,0,6,3,CUT)
        v.goal('scent workshop upper salon' if side<0 else 'court scholars upper library',cx,7,-7)
    # Royal mezzanine audience gallery at rear of iwan; a real stair rises
    # along one edge without affecting the existing hidden archive or pools.
    v.box(-15,8,21,15,8,31,CUT);v.box(-14,9,22,14,15,30,AIR)
    supported_stair(v,-12,31,-12,22,0,8,3,CUT)
    v.box(-13,8,22,-11,8,24,CUT);v.box(-13,9,22,-11,11,24,AIR)
    for x in (-12,-6,6,12):
        v.box(x-1,9,27,x+1,9,29,WOOD);v.set(x,10,28,LANTERN)
        v.box(x-1,9,30,x+1,12,30,BOOK)
    mosaic(v,0,26,8,5,CUT,TEAL)
    v.box(-3,9,28,3,9,30,IVORY);v.set(0,10,29,GOLD)
    v.box(-14,0,21,-12,0,31,CUT);v.box(-14,1,21,-12,3,31,AIR)
    supported_stair(v,-12,31,-12,22,0,8,3,CUT)
    v.box(-13,8,21,-10,8,22,CUT);v.box(-13,9,21,-10,11,22,AIR)
    v.set(-32,8,3,AIR);v.set(26,8,3,AIR)
    v.goal('royal mosaic audience mezzanine',0,9,26)
    # Thick polychrome muqarnas-inspired tiers on the iwan jambs and lexically
    # distinct rear tower ventilation frames; preserve each original basin.
    for x in (-17,17):
        for y in (5,11,17):
            v.box(x-2,y,16,x+2,y,19,BRICK)
            v.box(x-1,y+1,15,x+1,y+1,18,TEAL)
            v.set(x,y+2,15,GOLD)
        for z in (22,30):pillar(v,x,z,1,18,COLUMN,BRICK)
    for side in (-1,1):
        for cz,h in ((-25,37),(18,43)):
            cx=side*29;z=cz-6
            for dx in (-5,5):
                pillar(v,cx+dx,z,6,h-15,COLUMN,TEAL)
                for y in (10,16,22):v.box(cx+dx-1,y,z-1,cx+dx+1,y,z+1,CUT)
            for dx in (-3,0,3):
                v.box(cx+dx-1,h-16,z-1,cx+dx+1,h-15,z,CUT)
                v.set(cx+dx,h-14,z-1,GOLD)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
