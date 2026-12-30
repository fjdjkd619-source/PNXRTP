"""Cypress Nine-Tier Pagoda: monumental East Asian timber temple, curved
cinnabar roof tiers, genuinely accessible stacked ritual galleries and crypt."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT='fantasy_cypress_nine_tier_pagoda'
CHESTS={
 (-15,1,-7):('The cypress shrine pilgrim gift',[(4,'bread',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (15,1,-7):('The temple carpenter reserve',[(4,'stick',5),(13,'iron_ingot',3),(22,'spyglass',1)]),
 (0,17,4):('The second prayer gallery',[(4,'paper',5),(13,'emerald',3),(22,'enchanted_book',1)]),
 (0,25,-4):('The high scripture gallery',[(4,'book',3),(13,'amethyst_shard',4),(22,'enchanted_book',1)]),
 (4,-7,-13):('The sealed ancestor sutra',[(4,'bone',4),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def cypress_nine_tier_pagoda():
    v=Voxels(radius=42,low=-10,high=87)
    # Broad stepped stone plinth with several localized garden beds and
    # torii-style entrance; real main hall and lower processional walk.
    v.octagon(0,0,-2,-1,22,MOSS);v.octagon(0,0,0,0,20,CUT)
    v.box(-6,0,18,6,0,31,CUT)
    for x in (-7,7):pillar(v,x,26,1,11,LOG,COPPER)
    v.box(-10,11,25,10,12,27,BRICK);v.box(-11,13,25,11,13,27,SLATE)
    v.box(-4,1,19,4,8,31,AIR)
    # Nine progressively smaller stacked square timber galleries,
    # curving upturned eaves instead of repeated monotonic slab roofs.
    for k in range(9):
        base=k*8;r=max(4,17-k)
        v.box(-r,base,-r,r,base,r,WOOD)
        v.box(-r,base+1,-r,r,base+6,r,BRICK);v.box(-r+2,base+1,-r+2,r-2,base+5,r-2,AIR)
        for x in (-r,r):
            for z in (-r,r):pillar(v,x,z,base+1,base+6,LOG,COPPER)
        for side in (-1,1):
            for j in range(-r+3,r-2,5):
                v.box(j-1,base+2,side*r,j+1,base+5,side*r,ICE)
                v.box(side*r,base+2,j-1,side*r,base+5,j+1,ICE)
                v.box(j-1,base+1,side*r,j+1,base+1,side*r,GOLD)
                v.box(side*r,base+1,j-1,side*r,base+1,j+1,GOLD)
        for dy in range(3):
            rr=r+3-dy
            v.box(-rr,base+6+dy,-rr,rr,base+6+dy,rr,SLATE)
            if dy<2:v.box(-rr+2,base+6+dy,-rr+2,rr-2,base+6+dy,rr-2,AIR)
        for x in (-r-3,r+3):
            for z in (-r-3,r+3):
                v.box(x-1,base+7,z-1,x+1,base+7,z+1,SLATE)
                v.set(x,base+8,z,GOLD)
                v.set(x,base+6,z,LANTERN)
        v.box(-r+2,base+8,-r+2,r-2,base+8,r-2,WOOD)
    v.column(0,0,70,78,COPPER);finial(v,0,0,79,GOLD)
    # Sculpted upturned eaves and gilt bracket ends on each tier; the lower
    # approach has a wide carved colonnade and colorful relief lintel.
    for k in range(9):
        base=k*8;r=max(4,17-k)
        for sx in (-1,1):
            for sz in (-1,1):
                x=sx*(r+3);z=sz*(r+3)
                v.line((x-sx*3,base+6,z-sz*3),(x,base+8,z),SLATE,1)
                v.set(x,base+9,z,GOLD)
        if k%2==0:
            for x in range(-r+3,r-2,4):v.set(x,base+5,r+1,COPPER)
            v.box(-r,base+5,r,-r+1,base+6,r+1,LOG)
    for x in (-10,10):
        pillar(v,x,19,1,7,LOG,COPPER);v.box(x-2,7,18,x+2,8,21,BRICK)
    v.box(-11,8,19,11,8,21,SLATE)
    arch(v,0,1,20,5,7,2,LOG,GOLD)
    v.box(-4,1,18,4,6,25,AIR)
    # Separate gallery access for the first four levels via a real spiral
    # on the interior perimeter; architectural upper tiers ornamental.
    supported_spiral(v,0,0,0,31,5)
    ring=[(x,-5) for x in range(-5,6)]+[(5,z) for z in range(-4,6)]+[(x,5) for x in range(4,-6,-1)]+[(-5,z) for z in range(4,-5,-1)]
    for i,y in enumerate(range(0,32)):
        x,z=ring[i%len(ring)];v.box(x,y+1,z,x,y+3,z,AIR)
    for y in (8,16,24,32):
        v.box(-8,y,-8,8,y,8,WOOD)
    # Re-cut spiral treads and headroom after the upper floor plates.
    supported_spiral(v,0,0,0,31,5)
    for i,y in enumerate(range(0,32)):
        x,z=ring[i%len(ring)];v.box(x,y+1,z,x,y+3,z,AIR)
    v.column(0,0,1,73,LOG)
    # Separate switchback stairways give access to four mapped levels.
    supported_stair(v,-8,8,-8,-2,0,8,3,CUT)
    supported_stair(v,-8,-2,-8,8,8,16,3,CUT)
    supported_stair(v,-8,8,-8,-2,16,24,3,CUT)
    supported_stair(v,-8,-2,-8,8,24,32,3,CUT)
    # Prayer chambers with unique furnishings, processional lower seats.
    for x in (-12,12):
        for z in (-10,-2,7):
            v.box(x-2,1,z-1,x+2,1,z+1,WOOD);v.set(x,2,z,BOOK if x<0 else AMETHYST)
    v.box(-5,1,-14,5,1,-11,IVORY);v.box(-3,2,-14,3,3,-13,GOLD)
    for y in (9,17,25):
        for x,z in ((-7,-3),(7,-3),(-7,3),(7,3)):
            v.box(x-1,y,z-1,x+1,y,z+1,WOOD);v.set(x,y+1,z,BOOK)
    # Hidden ancestor crypt and exterior bonsai-style gardens.
    v.box(-11,-9,-20,11,-1,-5,STONE);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    for x in (-16,16):
        for z in (18,25):
            v.disk(x,z,0,0,4,CUT);v.disk(x,z,1,1,3,GARDEN)
            v.column(x,z,2,5,LOG);v.disk(x,z,5,6,3,LEAF2);v.set(x,7,z,FLOWER)
    v.box(-4,1,15,4,8,31,AIR)
    v.goal('torii approach',0,1,30);v.goal('main prayer hall',0,1,10);v.goal('west pilgrim room',-15,1,-4);v.goal('east carpenter room',15,1,-4);v.goal('second gallery',1,17,4);v.goal('high gallery',1,25,-4);v.goal('ancestor crypt',0,-7,-11)
    # Extend real access to each remaining ornamental upper tier.
    # Eight-block stair rises are inside the progressively narrower core.
    for y in (40,48,56,64):
        v.box(-7,y,-6,7,y,6,WOOD)
        v.box(-7,y+1,-6,7,y+5,6,AIR)
        for x,z in ((-5,-3),(4,-3),(4,3)):
            v.box(x-1,y+1,z-1,x+1,y+1,z+1,WOOD)
            v.box(x+1,y+1,z-1,x+1,y+3,z+1,BOOK)
            v.set(x,y+2,z,LANTERN)
        v.box(-2,y+1,-5,2,y+1,-4,IVORY)
        v.set(0,y+2,-5,AMETHYST if y%16 else GOLD)
    for i,y in enumerate((32,40,48,56)):
        z0=4 if i%2==0 else -4;z1=-z0
        x=-6 if i%2==0 else -2
        supported_stair(v,x,z0,x,z1,y,y+8,3,CUT)
        v.box(-6,y+8,z1,-2,y+8,z1,CUT);v.box(-6,y+9,z1,-2,y+11,z1,AIR)
    v.box(-8,32,5,-5,32,8,CUT);v.box(-8,33,5,-5,35,8,AIR)
    v.box(-7,32,4,-5,32,6,CUT);v.box(-7,33,4,-5,35,6,AIR)
    for i,y in enumerate((32,40,48,56)):
        z0=4 if i%2==0 else -4;z1=-z0
        x=-6 if i%2==0 else -2
        supported_stair(v,x,z0,x,z1,y,y+8,3,CUT)
        v.box(-6,y+8,z1,-2,y+8,z1,CUT);v.box(-6,y+9,z1,-2,y+11,z1,AIR)
    for y,role in ((33,'fourth gallery bell records'),(41,'fifth gallery sacred poetry'),(49,'sixth gallery cypress paintings'),(57,'seventh gallery astronomers'),(65,'eighth uppermost ancestor sanctuary')):
        v.goal(role,2,y,1)
    # Small lantern niches and contrasting carved railing strips provide
    # layered silhouettes below the eaves; timber brackets physically attach.
    for k in range(9):
        base=k*8;r=max(4,17-k)
        for side in (-1,1):
            for j in range(-r+3,r-2,5):
                x=side*r
                v.box(x+side,base+1,j-2,x+side*2,base+1,j+2,COPPER)
                for dz in (-2,2):pillar(v,x+side,j+dz,base+2,base+5,LOG,COPPER)
                v.box(x+side,base+5,j-2,x+side*2,base+5,j+2,WOOD)
                v.box(x+side,base+6,j-1,x+side*2,base+6,j+1,SLATE)
                if (j+k)%3==0:v.set(x+side,base+4,j,GOLD)
                z=side*r
                v.box(j-2,base+1,z+side,j+2,base+1,z+side*2,COPPER)
                for dx in (-2,2):pillar(v,j+dx,z+side,base+2,base+5,LOG,COPPER)
                v.box(j-2,base+5,z+side,j+2,base+5,z+side*2,WOOD)
                v.box(j-1,base+6,z+side,j+1,base+6,z+side*2,SLATE)
    # Distinct shrine contents on formerly sparse lower galleries.
    for y in (9,17,25,33):
        for x in (-5,5):
            v.box(x-1,y,-6,x+1,y,-4,WOOD)
            v.set(x,y+1,-5,LANTERN)
        v.box(2,y,6,5,y+2,6,BOOK)
    # Preserve the exact historic staircase core and rerun switchbacks after furnishing.
    supported_spiral(v,0,0,0,31,5)
    for i,y in enumerate(range(0,32)):
        x,z=ring[i%len(ring)];v.box(x,y+1,z,x,y+3,z,AIR)
    v.column(0,0,1,73,LOG)
    supported_stair(v,-8,8,-8,-2,0,8,3,CUT)
    supported_stair(v,-8,-2,-8,8,8,16,3,CUT)
    supported_stair(v,-8,8,-8,-2,16,24,3,CUT)
    supported_stair(v,-8,-2,-8,8,24,32,3,CUT)
    v.box(-8,32,5,-5,32,8,CUT);v.box(-8,33,5,-5,35,8,AIR)
    for i,y in enumerate((32,40,48,56)):
        z0=4 if i%2==0 else -4;z1=-z0
        x=-6 if i%2==0 else -2
        supported_stair(v,x,z0,x,z1,y,y+8,3,CUT)
        v.box(-6,y+8,z1,-2,y+8,z1,CUT);v.box(-6,y+9,z1,-2,y+11,z1,AIR)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
