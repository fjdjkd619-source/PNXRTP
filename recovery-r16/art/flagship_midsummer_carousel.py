"""Midsummer carousel: an elaborate static festival pavilion with sculpted mounts,
guild stalls, musicians' balcony and concealed repair workshop. Author-only."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_midsummer_carousel'
CHESTS={
 (-26,1,-17):('The puppet maker ledger',[(4,'leather',4),(13,'string',3),(22,'enchanted_book',1)]),
 (26,1,-17):('The festival musicians purse',[(4,'emerald',3),(13,'bread',3),(22,'spyglass',1)]),
 (0,11,-2):('The master of revels',[(4,'gold_ingot',3),(13,'paper',5),(22,'enchanted_book',1)]),
 (5,-7,7):('The hidden repair kit',[(4,'iron_ingot',4),(13,'redstone',6),(22,'enchanted_book',1)])
}
def ring(cx,cz,r,n):
    return [(cx+round(r*math.cos(k*math.tau/n)),cz+round(r*math.sin(k*math.tau/n))) for k in range(n)]
def midsummer_carousel():
    v=Voxels(radius=42,low=-9,high=40)
    v.octagon(0,0,-1,0,25,WOOD)
    v.octagon(0,0,0,0,24,GOLD,22)
    v.octagon(0,0,-8,-2,12,STONE);v.octagon(0,0,-7,-2,10,AIR)
    v.box(-2,-8,6,2,-8,25,CUT)
    supported_stair(v,0,19,0,7,0,-8,3,WOOD)
    for x,z in ring(0,0,21,12):
        pillar(v,x,z,1,16,LOG,GOLD)
        v.box(x-1,4,z-1,x+1,4,z+1,COPPER)
        v.box(x-1,13,z-1,x+1,13,z+1,BRICK)
    # Striped, scalloped, high tension canopy: sloping ribs, deep eaves,
    # twelve alternating swags, small lanterns, pointed fabric crown.
    for y in range(16,30):
        r=round(24*((30-y)/14)**0.78)
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                d=math.hypot(x,z)
                if r-3.1<=d<=r:
                    angle=math.atan2(z,x)
                    m=BRICK if int((angle+math.pi)*12/math.tau)%2 else IVORY
                    v.set(x,y,z,GOLD if abs(math.sin(angle*6))<.16 else m)
    v.column(0,0,1,31,LOG);v.box(-1,30,-1,1,32,1,GOLD);finial(v,0,0,33,LIGHT)
    for x,z in ring(0,0,23,12):
        v.line((x,16,z),(round(x*.5),23,round(z*.5)),GOLD,1)
        v.column(x,z,13,16,BRICK);v.set(x,12,z,LANTERN)
    # Eight different sculptural mounts on the ring, stylized deer,
    # songbirds and horses. Connected poles; open lane outside.
    for k in range(8):
        a=k*math.tau/8;cx=round(14*math.cos(a));cz=round(14*math.sin(a))
        m=[IVORY,BRICK,LOG,COPPER][k%4]
        v.column(cx,cz,1,15,GOLD)
        v.box(cx-2,3,cz-1,cx+2,5,cz+1,m)
        for dx in (-2,2):v.column(cx+dx,cz-1,1,3,m);v.column(cx+dx,cz+1,1,3,m)
        v.box(cx+2,5,cz-1,cx+3,7,cz+1,m);v.set(cx+4,6,cz,GOLD)
        if k%2==0:
            v.line((cx-1,5,cz),(cx-4,9,cz-3),m,1);v.line((cx-1,5,cz),(cx-4,9,cz+3),m,1)
        else:
            v.column(cx+3,cz-1,7,9,LOG);v.column(cx+3,cz+1,7,9,LOG)
        v.box(cx-1,6,cz-1,cx+1,6,cz+1,BRICK)
    # Central upper bandstand with an actual stair, rail and seats.
    v.disk(0,0,10,10,10,CUT)
    supported_stair(v,-8,11,-8,-1,0,10,3,WOOD)
    for x,z in ring(0,0,9,16):v.set(x,11,z,GOLD)
    for x in (-5,5):v.box(x-1,11,2,x+1,11,5,WOOD);v.set(x,12,4,BOOK)
    # Distinct artisan and music stalls, tented gables and signs.
    for side in (-1,1):
        cx=side*26
        v.box(cx-7,0,-24,cx+7,0,-10,WOOD)
        v.box(cx-7,1,-24,cx+7,9,-10,LOG);v.box(cx-6,1,-23,cx+6,8,-11,AIR)
        v.box(cx-3,1,-11,cx+3,5,-10,AIR)
        for x in (cx-6,cx+6):
            pillar(v,x,-10,1,8,LOG,GOLD)
            v.box(x-1,4,-10,x+1,6,-10,GLASS)
        for y in range(10,17):
            rr=17-y;v.box(cx-rr-1,y,-25,cx-rr+1,y,-9,BRICK);v.box(cx+rr-1,y,-25,cx+rr+1,y,-9,IVORY)
        v.box(cx-5,1,-22,cx+5,1,-20,WOOD)
        for x in (cx-4,cx,cx+4):v.set(x,2,-21,BOOK if side<0 else GOLD)
        v.box(min(cx,0),0,-13,max(cx,0),0,-10,CUT)
    # Ornate stall fronts and a decorative festival entrance, with distinct signwork.
    for side in (-1,1):
        cx=side*26
        for x in (cx-6,cx+6):
            v.box(x-1,1,-9,x+1,2,-9,CUT);v.column(x,-9,3,7,LOG)
            v.box(x-1,8,-9,x+1,8,-9,GOLD)
        for x in range(cx-6,cx+7):
            v.set(x,9,-9,GOLD if x%2==0 else IVORY)
        v.box(cx-3,6,-9,cx+3,7,-9,COPPER if side<0 else BRICK)
        v.box(cx-1,7,-8,cx+1,8,-8,GOLD)
    for k in range(12):
        a=(k+.5)*math.tau/12;x=round(23*math.cos(a));z=round(23*math.sin(a))
        v.column(x,z,14,16,GOLD);v.set(x,13,z,LANTERN)
    # Underground service cellar, tools and work benches.
    for x in (-7,7):
        v.box(x-1,-7,-7,x+1,-7,0,WOOD);v.set(x,-6,-3,COPPER)
    v.box(-9,-7,-8,-7,-3,-5,BOOK)
    v.box(-10,9,-1,-8,9,3,LOG)
    v.box(-9,10,0,-8,10,3,CUT)
    v.goal('festival approach',0,1,23);v.goal('carousel ring',2,1,-20);v.goal('central lane',-8,1,6);v.goal('bandstand',2,11,3)
    v.goal('puppet stall',-26,1,-15);v.goal('music stall',26,1,-15);v.goal('repair cellar',3,-7,6)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
