"""Frostfall Terrace Abbey: a large alpine abbey with a tiered watery
landscape, separate cloisters, stepped walkable roads, upper choir and crypt."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_frostfall_terrace_abbey'
CHESTS={
 (-26,1,-7):('Frostfall lower pilgrim offering',[(4,'bread',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (26,1,-7):('The abbey gardener reserve',[(4,'apple',4),(13,'emerald',3),(22,'spyglass',1)]),
 (0,15,-18):('The choir of frostfall',[(4,'paper',5),(13,'amethyst_shard',4),(22,'enchanted_book',1)]),
 (5,-7,-13):('The frozen covenant',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def frostfall_terrace_abbey():
    v=Voxels(radius=65,low=-12,high=69)
    # Independent alpine slopes with gently rising platforms and actual
    # stone steps, rather than a single monolithic foundation.
    for cx,cz,r,top in ((-28,-5,18,0),(28,-5,18,0),(0,-26,20,14)):
        for y in range(-5,top+1):
            t=(y+5)/(top+5);rr=max(8,round(r*(1-.18*t)))
            xx=cx+round(2*math.sin(y*.19));zz=cz+round(2*math.cos(y*.25))
            v.octagon(xx,zz,y,y,rr,ANDESITE if y%4 else STONE)
        v.octagon(cx,cz,top,top,r-1,CUT)
    v.box(-7,0,9,7,0,32,CUT)
    v.box(-40,0,-13,40,0,18,CUT)
    supported_stair(v,0,17,0,-14,0,14,7,IVORY)
    # Two distinct water terraces. Contained shallow pools with visible
    # banks; no unsupported waterfall or real hydraulic claim.
    for cx in (-15,15):
        for cz,r in ((12,6),(-1,5)):
            v.disk(cx,cz,0,0,r+2,CUT);v.disk(cx,cz,1,1,r+2,IVORY)
            v.disk(cx,cz,1,1,r,WATER);v.disk(cx,cz,2,2,r,AIR)
            v.disk(cx,cz,2,2,r+2,TEAL,r+1)
            for x in (cx-r-1,cx+r+1):v.column(x,cz,2,5,COLUMN);v.set(x,6,cz,LIGHT)
    # West timber pilgrimage dormitory, eastern vaulted herb cloister
    # with blue ice-glass arches and separate interior furnishing.
    for side in (-1,1):
        cx=side*28;v.box(cx-12,0,-15,cx+12,0,9,CUT)
        v.box(cx-12,1,-15,cx+12,13,9,LOG if side<0 else IVORY)
        v.box(cx-11,1,-14,cx+11,12,8,AIR)
        v.box(cx-4,1,8,cx+4,7,11,AIR)
        for z in (-12,-5,2,7):
            x=cx+side*12;pillar(v,x,z,1,13,COLUMN,TEAL)
            v.box(x-1,5,z-2,x+1,10,z+2,ICE)
            v.box(x-2,4,z-3,x+2,4,z+3,GOLD)
        for y in range(14,26):
            r=max(1,round(13*(1-(y-14)/12)**.7))
            v.box(cx-r-1,y,-16,cx-r+1,y,10,SLATE if side<0 else BLUE)
            v.box(cx+r-1,y,-16,cx+r+1,y,10,SLATE if side<0 else BLUE)
        v.box(cx-3,26,-16,cx+3,26,10,GOLD)
        for z in (-11,-3,5):
            v.box(cx-6,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,BOOK if side<0 else LEAF2)
            v.box(cx+5,1,z-1,cx+8,1,z+1,WOOD);v.set(cx+6,2,z,AMETHYST)
    # Upper Gothic abbey, carved pointed lancets, tall nave and two
    # deliberately different spires with functional central choir hall.
    v.box(-18,14,-37,18,14,-14,CUT)
    v.box(-18,15,-37,18,41,-14,IVORY);v.box(-16,15,-35,16,40,-16,AIR)
    v.box(-5,15,-16,5,23,-12,AIR)
    for x in (-17,17):
        for z in (-34,-26,-18):
            pillar(v,x,z,15,41,COLUMN,TEAL)
            v.box(x-2,24,z-2,x+2,34,z+2,ICE)
            v.box(x-3,23,z-3,x+3,23,z+3,CUT)
            v.box(x-3,35,z-3,x+3,36,z+3,GOLD)
    for z in (-14,-16,-18):
        arch(v,0,15,z,7,19,2,CUT,GOLD);v.box(-4,15,z-2,4,23,z+2,AIR)
    for y in range(42,56):
        r=max(1,round(19*(1-(y-42)/14)**.7))
        v.box(-r-1,y,-38,-r+1,y,-13,BLUE);v.box(r-1,y,-38,r+1,y,-13,BLUE)
        if y%3==0:v.box(-r,y,-38,r,y,-37,IVORY)
    v.box(-3,56,-38,3,56,-13,GOLD)
    for cx,top,m in ((-16,62,BLUE),(16,57,TEAL)):
        v.octagon(cx,-15,14,14,7,CUT);v.octagon(cx,-15,15,top-10,6,IVORY,4)
        for y in range(top-9,top+1):
            r=max(1,round(7*(1-(y-top+9)/9)**.7));v.octagon(cx,-15,y,y,r,m,max(0,r-2))
        v.column(cx,-15,15,top,COLUMN);finial(v,cx,-15,top+1,GOLD)
    for x in (-11,11):
        for z in (-33,-25,-19):v.box(x-2,15,z-1,x+2,15,z+1,WOOD);v.set(x,16,z,BOOK)
    v.box(-5,15,-32,5,15,-29,IVORY);v.box(-2,16,-32,2,18,-30,GOLD)
    # Carved rose window and layered lancet niches above the central
    # staircase, with exterior projecting ribs and raised ornamental bands.
    for dx in range(-9,10):
        for dy in range(-8,9):
            d=math.hypot(dx,dy)
            if d<=8:
                m=IVORY if d>6 else AMETHYST if (dx+dy)%3 else ICE
                v.box(dx,32+dy,-13,dx,32+dy,-12,m)
                if d>6 and min(abs(dx),abs(dy),abs(dx-dy),abs(dx+dy))<=1:v.set(dx,32+dy,-11,GOLD)
    for x in (-10,10):
        pillar(v,x,-12,15,37,COLUMN,TEAL)
        v.box(x-2,23,-14,x+2,24,-10,CUT)
        v.box(x-2,34,-14,x+2,35,-10,GOLD)
    v.box(-12,39,-14,12,40,-11,CUT)
    for x in range(-11,12,3):v.set(x,41,-11,ICE)
    # Hidden lower covenant archive under the garden.
    v.box(-11,-9,-20,11,-1,-5,DARK);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    supported_stair(v,0,17,0,-14,0,14,7,IVORY)
    v.box(-33,0,20,33,0,24,CUT);v.box(-33,1,20,33,4,24,AIR)
    for side in (-1,1):v.box(side*28-3,0,8,side*28+3,0,24,CUT);v.box(side*28-3,1,8,side*28+3,6,24,AIR)
    v.box(6,0,3,7,0,19,CUT);v.box(6,1,3,7,4,19,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    supported_stair(v,0,17,0,-14,0,14,7,IVORY)
    v.goal('abbey road',0,1,30);v.goal('west dormitory',-26,1,-4);v.goal('east herb cloister',26,1,-4);v.goal('upper choir hall',0,15,-20);v.goal('lower covenant archive',0,-7,-11)
    # Ground wings become occupied two-level cloisters instead of broad empty halls.
    for side in (-1,1):
        cx=side*28
        v.box(cx-10,7,-14,cx+10,7,8,CUT)
        v.box(cx-10,8,-14,cx+10,12,8,AIR)
        for z in (-12,-5,2,7):
            x=cx+side*12
            v.box(x,8,z-1,x,11,z+1,ICE)
            v.box(x+side,7,z-2,x+side*2,7,z+2,TEAL)
            for dz in (-2,2):pillar(v,x+side,z+dz,7,13,COLUMN,GOLD)
            v.box(x+side,12,z-2,x+side*2,12,z+2,IVORY)
        for z in (-11,-3,5):
            v.box(cx-7,8,z-1,cx-5,8,z+1,WOOD);v.set(cx-6,9,z,LANTERN)
            v.box(cx+6,8,z-1,cx+8,10,z+1,BOOK if side<0 else WOOD)
        supported_stair(v,cx-5,6,cx-5,-5,0,7,3,CUT)
        v.goal('west pilgrim dormitory loft' if side<0 else 'east botanical study gallery',cx,8,-2)
    # Independent elevated choir-side gallery inside the main upper hall, actual stairs.
    v.box(-15,22,-34,-6,22,-17,IVORY)
    v.box(-14,23,-33,-7,28,-18,AIR)
    for z in (-31,-24,-19):
        pillar(v,-15,z,23,29,COLUMN,TEAL)
        v.box(-14,23,z-1,-12,23,z+1,WOOD);v.set(-13,24,z,LIGHT)
        v.box(-8,23,z-1,-7,26,z+1,BOOK)
    supported_stair(v,-12,-18,-12,-29,14,22,3,CUT)
    v.goal('upper choir manuscript balcony',-10,23,-23)
    # Deep side lancet arch surrounds and pinnacles provide three-dimensional relief.
    for side in (-1,1):
        x=side*18
        for z in (-34,-26,-18):
            for y in (18,29):
                v.box(x+side,y-1,z-3,x+side*3,y-1,z+3,CUT)
                for dz in (-3,3):pillar(v,x+side*2,z+dz,y,y+8,COLUMN,TEAL)
                v.box(x+side*2,y+8,z-2,x+side*3,y+8,z+2,GOLD)
                v.box(x+side*2,y+9,z-1,x+side*2,y+9,z+1,IVORY)
                v.set(x+side*2,y+10,z,LIGHT)
            v.column(x+side*2,z,39,46,IVORY);v.set(x+side*2,47,z,GOLD)
    # North rear choir wall: three deep pointed stained-glass lancets and radial archivolts.
    for cx in (-10,0,10):
        for y in range(19,37):
            rr=3 if y<32 else max(0,3-(y-32))
            v.box(cx-rr,y,-37,cx+rr,y,-37,ICE if cx else AMETHYST)
            for x in (cx-rr-1,cx+rr+1):v.box(x,y,-39,x,y,-37,COLUMN)
        v.box(cx-4,17,-39,cx+4,18,-37,CUT)
        v.box(cx-4,37,-39,cx+4,37,-37,TEAL)
        v.set(cx,38,-38,GOLD)
    for x in (-17,-6,6,17):
        pillar(v,x,-39,15,39,COLUMN,TEAL);v.box(x-1,39,-40,x+1,40,-38,CUT)
        v.column(x,-39,41,46,IVORY);v.set(x,47,-39,GOLD)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
