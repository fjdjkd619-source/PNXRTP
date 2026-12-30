"""Emerald Peacock Court: a courtly fantasy mansion with a gigantic spread
peacock-tail screen, fan-shaped terraces, garden courts and concealed treasury."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_emerald_peacock_court'
CHESTS={
 (-20,1,-7):('The plume ambassador gifts',[(4,'emerald',4),(13,'paper',5),(22,'enchanted_book',1)]),
 (20,1,-7):('The peacock court musicians',[(4,'gold_ingot',4),(13,'bread',3),(22,'spyglass',1)]),
 (0,15,4):('The high plume throne gift',[(4,'amethyst_shard',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The hidden court treasury',[(4,'emerald',5),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def emerald_peacock_court():
    v=Voxels(radius=61,low=-10,high=69)
    # Large lobed plan, natural stepped terraces and fan-shaped central
    # audience house. Separate wings have their own distinct functions.
    v.octagon(0,0,-1,0,22,IVORY);v.box(-8,0,18,8,0,35,CUT)
    for side in (-1,1):
        cx=side*20
        v.octagon(cx,-4,-1,0,15,CUT)
        v.octagon(cx,-4,1,16,14,IVORY,12);v.octagon(cx,-4,1,15,11,AIR)
        v.box(min(side*9,cx),0,-9,max(side*9,cx),0,-3,CUT)
        v.box(min(side*9,cx),1,-9,max(side*9,cx),6,-3,AIR)
        for k in range(10):
            a=k*math.tau/10;x=cx+round(13*math.cos(a));z=-4+round(13*math.sin(a))
            pillar(v,x,z,1,16,COLUMN,TEAL)
            if abs(x)>14:
                v.box(x-1,5,z-1,x+1,11,z+1,GLASS)
                v.box(x-2,4,z-2,x+2,4,z+2,GOLD)
        for y in range(17,29):
            r=max(1,round(15*(1-(y-17)/12)**.7))
            v.disk(cx,-4,y,y,r,TEAL if side<0 else PRISM,max(0,r-3))
            if y%3==0:v.disk(cx,-4,y,y,r+1,GOLD,r)
        v.column(cx,-4,28,30,COLUMN);finial(v,cx,-4,31,GOLD)
    # Central audience hall, tall arches and actual balcony.
    for z in (-12,0,12):arch(v,0,1,z,12,17,2,IVORY,GOLD)
    v.box(-14,1,-13,-13,22,13,IVORY);v.box(13,1,-13,14,22,13,IVORY)
    v.box(-12,14,-12,12,14,11,IVORY)
    supported_stair(v,-11,13,-11,-4,0,14,3,CUT)
    for x in (-7,7):
        v.box(x-2,15,-9,x+2,15,-7,WOOD);v.set(x,16,-8,BOOK)
    for x in (-10,10):
        for z in (-9,0,8):pillar(v,x,z,1,13,COLUMN,TEAL)
    v.box(-6,15,-4,6,15,-1,IVORY);v.box(-3,16,-4,3,18,-2,GOLD)
    # Richly carved entrance facade and garden-facing layered portico.
    for side in (-1,1):
        for x in (side*7,side*12):
            pillar(v,x,15,1,16,COLUMN,TEAL)
            v.box(x-2,14,14,x+2,15,17,GOLD)
            v.box(x-1,6,16,x+1,11,16,AMETHYST)
        v.box(side*12-1,17,13,side*12+1,19,17,CUT)
    arch(v,0,1,16,6,14,2,IVORY,GOLD)
    v.box(-4,1,14,4,8,19,AIR)
    v.box(-14,19,13,14,19,15,CUT)
    for x in range(-12,13,3):v.set(x,20,15,TEAL)
    # Sculptural peacock body and long neck emerging through the roof.
    for y in range(20,33):
        r=max(2,round(8*math.sqrt(max(.08,1-((y-26)/7)**2))))
        v.disk(0,11,y,y,r,TEAL)
    v.line((0,31,11),(0,45,13),PRISM,2);v.line((0,45,13),(0,48,17),TEAL,2)
    v.disk(0,17,48,49,3,TEAL);v.box(-2,48,19,2,49,21,GOLD)
    for x in (-3,3):v.set(x,49,17,LIGHT)
    for x in (-2,0,2):v.column(x,17,50,53,GOLD);v.set(x,54,17,AMETHYST)
    # Fan of nine structural tail feathers: sculpted tapered outlines,
    # each on a continuous diagonal raised rib with multi-material eye.
    for k in range(9):
        a=(-1+2*k/8)*1.12
        endx=round(37*math.sin(a));endy=28+round(33*math.cos(a))
        v.line((0,22,-11),(endx,endy,-17),TEAL,1)
        for j in range(1,12):
            t=j/12;cx=round(endx*t);cy=22+round((endy-22)*t);z=-11-round(6*t);r=1+round(3*t)
            v.box(cx-r,cy,z-1,cx+r,cy,z+1,PRISM if j%2 else TEAL)
        for dx in range(-4,5):
            for dy in range(-5,6):
                d=(dx/4)**2+(dy/5)**2
                if d<=1:
                    mat=GOLD if d>.65 else AMETHYST if d<.24 else BLUE
                    v.box(endx+dx,endy+dy,-18,endx+dx,endy+dy,-16,mat)
        v.set(endx,endy,-19,LIGHT)
    # Ground floor wings have different furnishings and garden entries.
    for side in (-1,1):
        for z in (-10,-2,5):
            x=side*23
            v.box(x-2,1,z-1,x+2,1,z+1,WOOD);v.set(x,2,z,BOOK if side<0 else AMETHYST)
        for z in (15,23):
            cx=side*15;v.octagon(cx,z,0,0,6,CUT);v.disk(cx,z,1,1,4,GARDEN)
            for x in (cx-2,cx,cx+2):v.set(x,2,z,LEAF2)
            v.box(cx-6,0,z-2,cx+6,0,z-2,IVORY)
    v.box(-2,20,-13,2,23,-11,SLATE)
    for side in (-1,1):v.box(min(side*7,side*20),0,-9,max(side*7,side*20),0,-3,CUT);v.box(min(side*7,side*20),1,-9,max(side*7,side*20),5,-3,AIR)
    # Lower archive and treasury.
    v.box(-11,-9,-21,11,-1,-5,DARK);v.box(-10,-7,-20,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-19,x+1,-4,-17,BOOK);v.box(x-1,-7,-11,x+1,-7,-10,WOOD)
    supported_stair(v,-11,13,-11,-4,0,14,3,CUT)
    v.box(-12,13,2,-9,13,4,CUT);v.box(-12,11,2,-9,11,4,CUT)
    v.box(-10,14,-4,12,14,9,IVORY);v.box(-10,15,-4,12,18,9,AIR)
    supported_stair(v,-11,13,-11,-4,0,14,3,CUT)
    v.box(-10,14,-5,-7,14,-3,CUT);v.box(-10,15,-5,-7,18,-3,AIR)
    v.box(-6,15,-4,6,15,-1,IVORY);v.box(-3,16,-4,3,18,-2,GOLD)
    v.goal('court arrival',0,1,33);v.goal('audience hall',0,1,5);v.goal('ambassador house',-20,1,-4);v.goal('musicians house',20,1,-4);v.goal('throne gallery',0,15,7);v.goal('treasury corridor',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
