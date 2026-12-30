from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_starvine_hanging_vineyard'
CHESTS={(-31,1,1):('West Orchard Keeper Chest',[]),(31,13,1):('East Vine Merchant Chest',[]),(0,9,-4):('Central Vintner Chest',[]),(0,25,-4):('High Wind Ledger Chest',[]),(-30,-7,4):('Hidden Root-Cave Cellar',[])}
SPAWNERS={}
def starvine_hanging_vineyard():
    v=Voxels(radius=65,low=-35,high=69)
    bark='dark_oak_log';vine='azalea_leaves';purple='purple_terracotta';glass='purple_stained_glass';timber='spruce_planks'
    # Three fractured floating sandstone/soil masses of unequal sizes and heights.
    for cx,cy,cz,r,dep in ((-31,0,0,13,24),(0,8,0,16,29),(31,12,0,12,21)):
        for y in range(cy-dep,cy+1):
            t=(y-(cy-dep))/dep
            rr=max(1,round(r*t**.68))
            xx=cx+round(2*math.sin((y-cy)/5))
            v.disk(xx,cz,y,y,rr,STONE if y%5 else ANDESITE)
        v.disk(cx,cz,cy,cy,r,GARDEN)
        # fractured side shelves and dangling flowering roots remain separate from adjacent islands.
        for dz,dx in ((-r+3,-2),(r-3,3)):
            for y in range(cy-6,cy):
                v.disk(cx+dx,cz+dz,y,y,max(2,5+(y-cy)//3),ANDESITE if y%2 else STONE)
            v.disk(cx+dx,cz+dz,cy,cy,4,GARDEN)
            for j in (-2,2):
                v.column(cx+dx+j,cz+dz,cy-7,cy,LOG);v.column(cx+dx+j,cz+dz,cy-10,cy-8,vine);v.set(cx+dx+j,cy-11,cz+dz,LEAF2)
        for t in (15,100,195,280):
            a=math.radians(t);x=cx+round((r-3)*math.cos(a));z=cz+round((r-3)*math.sin(a))
            for y in range(cy-8,cy+1):v.column(x,z,cy-8,cy,LOG)
            v.column(x,z,cy-10,cy-7,vine);v.set(x,cy-11,z,LEAF2)
    # Distinct vine rows and sheltered gardeners' lodging on each island, asymmetry by slope.
    for cx,cy,cz,style in ((-31,0,0,0),(31,12,0,1)):
        v.box(cx-7,cy,cz-8,cx+7,cy,cz+8,timber)
        v.box(cx-7,cy+1,cz-8,cx+7,cy+9,cz+8,bark);v.box(cx-6,cy+1,cz-7,cx+6,cy+8,cz+7,AIR)
        v.box(cx-2,cy+1,cz+8,cx+2,cy+5,cz+9,AIR)
        for x in (cx-5,cx,cx+5):
            pillar(v,x,cz-8,cy+1,cy+9,LOG,IVORY)
            v.box(x-1,cy+4,cz+8,x+1,cy+7,cz+8,glass)
            v.box(x-2,cy+3,cz+9,x+2,cy+3,cz+9,WOOD)
        if style==0:
            for z in range(cz-9,cz+10):
                yy=cy+10+round(7*(1-abs(z-cz)/9))
                v.box(cx-8,yy-1,z,cx+8,yy,z,timber);v.set(cx-8,yy+1,z,purple);v.set(cx+8,yy+1,z,purple)
        else:
            for k in range(6):v.box(cx-8+k,cy+10+k,cz-9+k,cx+8-k,cy+10+k,cz+9-k,purple if k%2 else WOOD)
        # Recessed bays, balcony brackets and contrasting trellis leaves.
        for side in (-1,1):
            x=cx+side*7
            for z in (-5,1,6):
                pillar(v,x+side,z,cy+1,cy+8,LOG,IVORY)
                v.box(x+side,cy+4,z-1,x+side,cy+6,z+1,glass)
                v.box(x+side*2,cy+3,z-2,x+side*2,cy+3,z+2,WOOD)
                v.box(x+side*2,cy+7,z-2,x+side*2,cy+7,z+2,WOOD)
        for x in (cx-4,cx+4):
            v.box(x-2,cy+1,cz-5,x+2,cy+1,cz-3,WOOD);v.set(x,cy+2,cz-4,LIGHT)
            v.box(x,cy+1,cz+4,x,cy+4,cz+6,BOOK)
        for z in (-12,11):
            for x in range(cx-8,cx+9,4):
                v.column(x,z,cy+1,cy+5,LOG)
                v.box(x-1,cy+5,z-1,x+1,cy+6,z+1,vine);v.set(x,cy+4,z,purple)
            v.box(cx-8,cy+5,z,cx+8,cy+5,z,WOOD)
    # Central island manor: vaulted artisan hall and tall glass lantern wind ledger.
    v.box(-10,8,-11,10,8,10,timber);v.box(-10,9,-11,10,20,10,bark);v.box(-9,9,-10,9,19,9,AIR)
    v.box(-3,9,10,3,14,11,AIR);v.box(-3,9,-12,3,14,-11,AIR)
    for side in (-1,1):
        for z in (-8,-2,4,8):
            x=side*10
            pillar(v,x+side,z,9,20,COLUMN,purple)
            v.box(x+side,12,z-1,x+side,17,z+1,glass)
            v.box(x+side*2,11,z-2,x+side*2,11,z+2,WOOD)
            v.box(x+side*2,18,z-2,x+side*2,18,z+2,WOOD)
    for x in (-7,0,7):
        arch(v,x,9,11,2,9,1,IVORY,purple)
        v.box(x-2,9,-7,x+2,9,-5,WOOD);v.set(x,10,-6,LIGHT)
    for k in range(7):
        v.box(-11+k,21+k,-12+k,11-k,21+k,11-k,purple if k%2 else timber)
    v.octagon(0,-2,24,24,7,WOOD);v.octagon(0,-2,25,37,7,IVORY,5);v.octagon(0,-2,25,36,5,AIR)
    v.box(-2,25,4,2,29,5,AIR)
    for t in range(0,360,45):
        a=math.radians(t);x=round(7*math.cos(a));z=-2+round(7*math.sin(a))
        pillar(v,x,z,25,37,COLUMN,purple)
        v.box(x-1,28,z-1,x+1,34,z+1,glass);v.box(x-2,35,z-2,x+2,35,z+2,IVORY)
    for k in range(9):v.octagon(0,-2,38+k,38+k,max(1,7-k//2),purple,max(1,5-k//2))
    v.column(0,-2,37,49,IVORY);v.set(0,50,-2,LIGHT)
    supported_stair(v,0,20,0,4,8,24,3,WOOD)
    v.box(-1,24,3,1,24,5,WOOD);v.box(-1,25,3,1,28,5,AIR)
    v.box(-4,25,-4,-2,25,-2,WOOD);v.set(-3,26,-3,LIGHT)
    # Real continuous supported stepped bridges between the 3 separate floating land masses.
    for x in range(-19,-8):
        y=round((x+19)*8/10)
        v.box(x,y-2,2,x,y,4,WOOD);v.box(x,y+1,2,x,y+3,4,AIR)
        v.set(x,y,1,LOG);v.set(x,y,5,LOG);v.set(x,y+1,1,LOG);v.set(x,y+1,5,LOG)
        if x%3==0:
            v.set(x,y+2,1,LANTERN);v.set(x,y+2,5,LANTERN)
    for x in range(8,20):
        y=8+round((x-8)*4/11)
        v.box(x,y-2,2,x,y,4,WOOD);v.box(x,y+1,2,x,y+3,4,AIR)
        v.set(x,y,1,LOG);v.set(x,y,5,LOG);v.set(x,y+1,1,LOG);v.set(x,y+1,5,LOG)
        if x%3==0:v.set(x,y+2,1,LANTERN);v.set(x,y+2,5,LANTERN)
    v.box(-30,0,2,-19,0,4,WOOD);v.box(-30,1,2,-19,4,4,AIR)
    v.box(19,12,2,31,12,4,WOOD);v.box(19,13,2,31,16,4,AIR)
    v.box(-9,8,2,9,8,4,WOOD);v.box(-9,9,2,9,12,4,AIR)
    # Central south garden path and the west underground root-cellar within the floating rock.
    v.box(-2,8,10,2,8,20,WOOD);v.box(-2,9,10,2,11,20,AIR)
    v.box(-38,-10,-2,-23,-1,10,STONE);v.box(-36,-7,0,-25,-2,8,AIR);v.box(-36,-8,0,-25,-8,8,WOOD)
    supported_stair(v,-25,0,-25,8,0,-8,3,WOOD)
    for x in (-34,-29):
        v.box(x-1,-7,6,x+1,-7,7,WOOD);v.set(x,-6,7,LIGHT)
    # Additional route around stair base connects gardens with upper climb.
    v.box(2,8,10,4,8,20,WOOD);v.box(2,9,10,4,11,20,AIR);v.box(0,8,20,4,8,21,WOOD);v.box(1,9,20,4,11,21,AIR)
    v.disk(0,-2,37,37,7,IVORY)
    v.box(2,18,12,2,19,13,WOOD)
    supported_stair(v,0,20,0,4,8,24,3,WOOD)
    v.box(-1,24,3,1,24,5,WOOD);v.box(-1,25,3,1,28,5,AIR)
    supported_stair(v,0,20,0,4,8,24,3,WOOD)
    # Dedicated viticulture terraces around distinct islands: real
    # walkable paths, trellis canopies and cultivated beds, not identical
    # hut silhouettes. Each outward garden has a grounded stone corbel.
    for cx,cy,cz,side in ((-31,0,-13,-1),(31,12,-13,1)):
        v.box(cx-8,cy-2,cz-5,cx+8,cy,cz+4,ANDESITE)
        v.box(cx-7,cy,cz-4,cx+7,cy,cz+4,WOOD)
        for x in (cx-6,cx+6):
            v.line((x,cy-5,cz+5),(x,cy-1,cz-4),STONE,2)
            v.box(x-1,cy+1,cz-3,x+1,cy+1,cz+2,GARDEN)
            for z in range(cz-3,cz+3,2):
                v.column(x,z,cy+2,cy+4,LOG)
                v.box(x-1,cy+4,z-1,x+1,cy+4,z+1,vine)
                v.set(x,cy+3,z,LEAF2)
            v.box(x-1,cy+4,cz-4,x+1,cy+4,cz+4,WOOD)
        v.box(cx-3,cy,cz-4,cx+3,cy,cz+6,WOOD)
        v.box(cx-3,cy+1,cz-4,cx+3,cy+3,cz+6,AIR)
        v.box(cx-3,cy+1,-8,cx+3,cy+4,-8,AIR)
    # Western elevated wine tasting loft with a steep asymmetric
    # timber roof and deep balcony, accessible from orchard lodge.
    v.box(-43,6,6,-34,6,15,WOOD)
    for x in (-42,-35):
        for z in (7,14):
            v.line((x,0,6),(x,5,z),LOG,1);pillar(v,x,z,7,13,LOG,IVORY)
    v.box(-43,7,6,-34,13,15,bark);v.box(-42,7,7,-35,12,14,AIR)
    v.box(-34,7,9,-33,10,12,AIR)
    for z in (8,13):
        v.box(-43,9,z-1,-43,11,z+1,glass);v.box(-44,8,z-1,-43,8,z+1,WOOD)
    for x in range(-44,-32):
        y=14+round(6*(1-abs(x+38.5)/6));v.box(x,y-2,5,x,y,16,purple if x%3 else timber)
    v.box(-41,7,13,-37,7,14,WOOD);v.set(-39,8,14,LANTERN)
    v.box(-36,7,7,-35,9,8,BOOK)
    supported_stair(v,-33,17,-33,11,0,6,1,WOOD)
    v.box(-35,6,10,-33,6,12,WOOD);v.box(-35,7,10,-33,9,12,AIR)
    v.box(-33,0,10,-31,0,17,WOOD);v.box(-33,1,15,-31,3,17,AIR)
    supported_stair(v,-33,17,-33,11,0,6,1,WOOD)
    # Eastern terrace press: open stone arches with visible press beam,
    # barrels and an irregular canopy, distinct from enclosed tasting loft.
    v.box(37,12,8,45,12,17,WOOD);v.box(37,10,8,45,11,17,STONE)
    for x in (38,44):
        for z in (9,16):pillar(v,x,z,13,20,LOG,IVORY)
    for z in (9,16):arch(v,41,13,z,3,7,2,IVORY,purple)
    v.box(37,21,8,45,21,17,timber)
    for x in range(36,47):
        yy=22+round(4*(1-abs(x-41)/5));v.box(x,yy-1,7,x,yy,18,purple)
    v.column(43,14,13,19,LOG);v.box(39,18,14,43,19,14,LOG)
    v.box(42,13,13,44,13,15,WOOD);v.set(43,14,13,COPPER)
    v.box(36,12,9,41,12,12,WOOD);v.box(36,13,9,41,15,12,AIR)
    v.goal('central island court',0,9,20);v.goal('west orchard lodging',-31,1,4);v.goal('east merchant lodge',31,13,4);v.goal('central vintner hall',0,9,1);v.goal('upper wind ledger',0,25,0);v.goal('west root cellar',-30,-7,5)
    v.goal('west vineyard lower trellis',-31,1,-14)
    v.goal('east vineyard lower trellis',31,13,-14)
    v.goal('west wine tasting loft',-39,7,11)
    v.goal('east open cider press',41,13,12)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,WOOD);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
