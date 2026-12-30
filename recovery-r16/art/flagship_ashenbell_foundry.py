"""Ashenbell foundry: monumental bronze bell tower above a working-themed casting hall.
Furnaces and bell are authored static architecture; no machine or live production claim.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_ashenbell_foundry"
COP="cut_copper"; BROWN="brown_terracotta"; BLACK="blackstone"; GRATE="iron_bars"
CHESTS={
    (-18,1,7):("Ashenbell Mouldmaker",[]),
    (18,1,9):("Ashenbell Foreman's Reserve",[]),
    (4,1,-17):("Ashenbell Casting Ledger",[]),
    (-3,25,5):("Ashenbell Ringer's Heirloom",[]),
}
SPAWNERS={}

def ashenbell_foundry():
    v=Voxels(radius=48,low=-10,high=69)
    # Irregular stone skirts instead of one square podium.
    for cx,cz,r in ((0,0,20),(-20,5,14),(20,6,14),(0,-18,11)):
        for y in range(-4,1):v.octagon(cx,cz,y,y,r-(y+4)//2,BLACK)
    # Asymmetric long casting wings around freestanding belfry.
    for cx,h in ((-19,13),(19,10)):
        v.box(cx-11,0,-6,cx+11,0,18,STONE)
        v.box(cx-11,1,-6,cx+11,h,18,BRICK)
        v.box(cx-9,1,-4,cx+9,h-1,16,AIR)
        v.box(cx-3,1,-7,cx+3,5,-4,AIR)
        for z in (-6,18):
            for x in range(cx-8,cx+9,4):
                if z==-6 and abs(x-cx)<4:continue
                arch(v,x,3,z,1,6,1,STONE,SAND)
                v.box(x-1,3,z,x+1,6,z,'yellow_stained_glass')
        for x in (cx-11,cx+11):
            for z in (-5,1,8,15,18):pillar(v,x,z,1,h+1,BLACK,STONE)
        for x in range(cx-13,cx+14):
            y=h+2+round(6*(1-abs(x-cx)/13))
            v.box(x,y,-8,x,y+1,20,BROWN)
            if x%4==0:v.box(x,y+2,-8,x,y+2,20,BRICK)
            v.box(x,h+1,-6,x,y-1,-6,BRICK);v.box(x,h+1,18,x,y-1,18,BRICK)
        # Workbench and rows of brick moulds or anvils.
        for z in (4,12):
            v.box(cx-7,1,z,cx-3,1,z+2,WOOD);v.set(cx-6,2,z+1,LANTERN)
            v.box(cx+3,1,z,cx+7,2,z+2,BLACK);v.set(cx+5,3,z+1,STONE)
    # Four slender buttressed tower piers and masonry arcade.
    for x in (-7,7):
        for z in (-7,7):
            v.box(x-2,0,z-2,x+2,24,z+2,BLACK)
            for dx,dz in ((-3,0),(3,0),(0,3),(0,-3)):
                pillar(v,x+dx,z+dz,1,24,STONE,CUT)
            for y in (5,12,19,24):v.box(x-3,y,z-3,x+3,y,z+3,SLATE)
    for z in (-7,7):arch(v,0,1,z,6,12,2,STONE,BRICK);arch(v,0,13,z,6,10,2,STONE,BRICK)
    for z in (-10,-4,4,10):v.box(-7,12,z,7,13,z,STONE)
    # Upper gallery access spiral, physical walkable gallery and open bell axis.
    v.octagon(0,0,24,24,12,STONE,6)
    supported_spiral(v,0,0,0,24,3)
    # Keep upper floor opening around exact spiral path.
    cells=[(x,-3) for x in range(-3,4)]+[(3,z) for z in range(-2,4)]+[(x,3) for x in range(2,-4,-1)]+[(-3,z) for z in range(2,-3,-1)]
    for i,y in enumerate(range(0,25)):
        x,z=cells[i%len(cells)];v.box(x,y+1,z,x,y+3,z,AIR)
    v.box(-8,24,-3,-3,24,-3,STONE);v.box(-8,25,-3,-3,27,-3,AIR)
    v.box(-8,24,-3,-7,24,7,STONE);v.box(-8,25,-3,-7,27,7,AIR)
    v.box(-8,24,6,-3,24,8,STONE);v.box(-8,25,6,-3,27,8,AIR)
    v.box(-4,24,3,-2,24,8,STONE);v.box(-4,25,3,-2,28,8,AIR)
    # Giant cast bell body, hollow shape, flared lip, sculpted clapper and suspension.
    for y in range(28,47):
        r=9 if y<=30 else max(3,round(8-5*((y-30)/16)**0.7))
        v.disk(0,0,y,y,r,COP,max(0,r-2))
        if y in (28,30,35,41):v.disk(0,0,y,y,r+1,GOLD,max(0,r-1))
    v.column(0,0,28,48,BLACK);v.disk(0,0,28,30,2,BLACK)
    v.box(-3,47,-2,3,49,2,COP);v.box(-13,50,-2,13,51,2,WOOD)
    for x in (-12,12):
        for z in (-4,4):
            pillar(v,x,z,24,51,BLACK,STONE)
            for y in (32,40,49):v.box(x-1,y,z-1,x+1,y,z+1,CUT)
    v.box(-13,50,-5,-11,52,5,STONE);v.box(11,50,-5,13,52,5,STONE)
    for x in range(-15,16):
        h=53+round(8*(1-abs(x)/15))
        v.box(x,h,-8,x,h+1,8,SLATE)
        if x%3==0:v.box(x,h+2,-8,x,h+2,8,COP)
    v.column(0,0,51,62,STONE)
    # Three tapered industrial chimney stacks, distinct heights.
    for cx,cz,h in ((-23,13,30),(23,13,24),(26,4,20)):
        v.octagon(cx,cz,0,h,3,BRICK,1)
        for y in range(4,h,5):v.octagon(cx,cz,y,y,4,BLACK,2)
        v.octagon(cx,cz,h,h+2,4,STONE,2)
    # Forecourt engraved bell casting moulds and entrance garden.
    v.box(-7,0,-24,7,0,-10,STONE)
    for z in (-20,-13):
        v.disk(0,z,0,0,4,MOSS);v.disk(0,z,0,0,2,COP)
    for label,x,y,z in [('Foundry road',0,1,-23),('Mould court',0,1,-18),('West workshop',-19,1,0),('East workshop',19,1,1),('West mould hall',-18,1,12),('East casting hall',18,1,14),('Belfry floor',0,1,-5),('Spiral entry',-3,1,-3),('Bell gallery',-3,25,7)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
