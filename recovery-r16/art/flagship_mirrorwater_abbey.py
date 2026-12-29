"""Mirrorwater Abbey — monumental hydro-astronomical monastery.

A terraced canyon abbey built around a deep cistern, twin cloisters, a
scriptorium and ceremonial observatory. Unregistered authoring concept.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_mirrorwater_abbey'
AQUA='light_blue_stained_glass'
CHESTS={
    (-23,1,-17):('The waterkeeper ledger',[(4,'book',1),(13,'lapis_lazuli',5),(22,'emerald',3)]),
    (21,1,-18):('The astronomer tithe',[(4,'spyglass',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
    (5,-11,-13):('The sealed cistern offering',[(4,'diamond_pickaxe',1),(13,'echo_shard',2),(22,'gold_ingot',5)]),
}
def contained_pool(v,cx,cz,y,r):
    # Direct real water with solid floor and an intentionally thick rim.
    v.disk(cx,cz,y-1,y-1,r,CUT)
    v.disk(cx,cz,y,y,r,IVORY)
    v.disk(cx,cz,y,y,r-2,WATER)
    v.disk(cx,cz,y+1,y+1,r-2,AIR)
    v.disk(cx,cz,y+1,y+1,r,TEAL,r-1)
def mirrorwater_abbey():
    v=Voxels(radius=65,low=-18,high=69)
    # Deep stone undercroft, broad raised terrace, a vaulted central cistern
    # rather than a solid flat mesa. Twin rocky wings sit above the chamber.
    v.octagon(0,0,-15,-14,31,SLATE)
    v.octagon(0,0,-13,-2,31,STONE,28)
    v.octagon(0,0,-13,-2,28,AIR)
    v.octagon(0,0,-1,0,45,CUT)
    v.box(-8,-1,36,8,0,49,CUT)
    v.box(-4,0,36,4,0,49,IVORY)
    # Twin cloisters by the north/south courtyards, with arched galleries
    # and contrasting deep-colored window reveals.
    for cx in (-23,23):
        v.box(cx-17,0,-25,cx+17,0,25,IVORY)
        for z in (-24,24):
            for x in range(cx-15,cx+16,6):
                pillar(v,x,z,1,11,COLUMN,TEAL)
                v.box(x-2,12,z-2,x+2,13,z+2,CUT)
            for x in range(cx-12,cx+13,6):
                arch(v,x,1,z,3,9,1,IVORY,GOLD)
        for x in (cx-15,cx+15):
            v.box(x,11,-24,x,13,24,CUT)
            for z in range(-18,20,6):
                pillar(v,x,z,1,10,COLUMN,TEAL)
                v.box(x,5,z-1,x,8,z+1,AQUA)
        # Walkable parapet on each abbot's wing (not a false terrace).
        v.box(cx-17,13,-25,cx+17,13,-21,IVORY)
        v.box(cx-17,13,21,cx+17,13,25,IVORY)
        v.box(cx-17,13,-25,cx-13,13,25,CUT)
        v.box(cx+13,13,-25,cx+17,13,25,CUT)
    # Western waterkeeper library and eastern astronomical chapter house:
    # separately designed interior and roof, no copied/rotated hall.
    cx=-23
    v.box(cx-11,1,-22,cx+11,15,-9,STONE)
    v.box(cx-10,1,-21,cx+10,14,-10,AIR)
    v.box(cx-3,1,-10,cx+3,6,-8,AIR)
    for x in (cx-9,cx+9):
        for z in (-20,-16,-12):
            v.box(x-1,1,z-1,x+1,5,z+1,BOOK)
    for z in (-21,-14):
        v.box(cx-3,1,z-1,cx+3,1,z+1,WOOD)
        v.set(cx,2,z,GOLD)
    for y in range(16,24):
        span=11-(y-16)
        v.box(cx-span,y,-23,cx+span,y,-23,TEAL)
        v.box(cx-span,y,-8,cx+span,y,-8,TEAL)
        v.box(cx-span,y,-23,cx-span+1,y,-8,CUT)
        v.box(cx+span-1,y,-23,cx+span,y,-8,CUT)
    v.box(cx-4,24,-23,cx+4,24,-8,TEAL)
    v.box(cx,25,-23,cx,25,-8,GOLD)
    for x in (cx-8,cx+8):
        pillar(v,x,-9,1,15,COLUMN,GOLD)
        v.box(x-1,8,-9,x+1,11,-9,ICE)
    cx=23
    v.octagon(cx,-15,0,0,13,CUT)
    v.octagon(cx,-15,1,17,12,IVORY,10)
    v.box(cx-3,1,-5,cx+3,7,-2,AIR)
    for k in range(8):
        a=k*math.tau/8;x=cx+round(11*math.cos(a));z=-15+round(11*math.sin(a))
        pillar(v,x,z,1,17,COLUMN,TEAL)
        if z>-8:continue
        v.box(x-1,7,z-1,x+1,13,z+1,AQUA)
    for y in range(18,30):
        r=max(1,round(13*math.sqrt(max(.01,1-((y-18)/13)**2))))
        v.disk(cx,-15,y,y,r,TEAL,max(0,r-2))
        if y%3==0:v.disk(cx,-15,y,y,r+1,CUT,r)
    finial(v,cx,-15,30,GOLD)
    # Eight spokes of a carved star map around a physical polished dial.
    mosaic(v,cx,-15,0,9,CUT,TEAL)
    v.disk(cx,-15,1,1,3,SLATE)
    v.column(cx,-15,2,6,GOLD);v.set(cx,7,-15,AMETHYST)
    for x,z in ((cx-7,-18),(cx+7,-18)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,ICE)
    # Two distinct water gardens: long reflecting pools west and paired
    # ritual basins east, real bounded fluid with paths around them.
    contained_pool(v,-23,14,1,8)
    for z in (8,21):contained_pool(v,23,z,1,5)
    for cx in (-23,23):
        for z in (3,24):
            for x in (cx-10,cx+10):
                v.box(x-1,1,z-1,x+1,1,z+1,GARDEN)
                v.column(x,z,2,5,LOG)
                v.disk(x,z,5,6,3,LEAF2);v.disk(x,z,7,7,2,LEAF)
    # Processional central nave, deep triple archivolts around a clear route.
    v.box(-6,0,-33,6,0,48,IVORY)
    v.box(-4,1,-33,4,5,48,AIR)
    for z in (31,20,9,-2,-13,-24):
        arch(v,0,1,z,6,15,2,IVORY,TEAL)
        for x in (-8,8):
            pillar(v,x,z,1,15,COLUMN,GOLD)
            v.box(x-1,16,z-1,x+1,18,z+1,IVORY)
    for x in (-8,8):
        v.box(x-2,16,-24,x+2,18,31,CUT)
        for z in range(-22,30,7):
            v.set(x,19,z,LIGHT)
    # Upper observatory: a real wide accessible octagonal platform with
    # unequal stone supports and three inclined brass instrument rings.
    v.octagon(0,-29,0,0,13,CUT)
    for x,z in ((-10,-35),(10,-35),(-10,-23),(10,-23)):
        pillar(v,x,z,1,26,COLUMN,TEAL)
        for y in (8,17,24):v.box(x-2,y,z-2,x+2,y,z+2,CUT)
    v.octagon(0,-29,26,26,14,IVORY)
    mosaic(v,0,-29,26,10,CUT,GOLD)
    for k in range(12):
        t=k*math.tau/12;x=round(13*math.cos(t));z=-29+round(13*math.sin(t))
        v.column(x,z,27,29,COLUMN);v.set(x,30,z,LIGHT)
    v.column(0,-29,27,41,AMETHYST)
    for ring in range(3):
        prev=None
        for k in range(97):
            t=k*math.tau/96
            x=round((8+ring)*math.cos(t));z=-29+round((5+ring)*math.sin(t))
            y=39+round(6*math.sin(t+ring*.8))
            p=(x,y,z)
            if prev:v.line(prev,p,GOLD if ring!=1 else TEAL,1)
            prev=p
    v.line((0,35,-29),(9,39,-29),GOLD,1)
    v.line((0,41,-29),(-10,43,-29),GOLD,1)
    # Broad graded stair up from the eastern terrace to the observatory.
    supported_stair(v,11,26,11,-8,0,13,5,IVORY)
    v.box(8,13,-11,14,13,-8,CUT);v.box(8,14,-11,14,17,-8,AIR)
    supported_stair(v,11,-8,11,-33,13,26,5,IVORY)
    v.box(8,26,-34,14,26,-30,CUT);v.box(8,27,-34,14,29,-30,AIR)
    # Underground cistern: real water below the floor with dry side walks and
    # an intentionally hidden shrine entered through a dogleg.
    v.box(-15,-12,-17,15,-12,17,IVORY)
    v.box(-15,-11,-17,15,-7,17,SLATE)
    v.box(-14,-11,-16,14,-8,16,AIR)
    v.box(-6,-11,-7,6,-10,7,CUT)
    v.box(-5,-10,-6,5,-10,6,WATER)
    v.box(-5,-9,-6,5,-9,6,AIR)
    v.box(-15,-7,-17,15,-7,17,CUT)
    for x in (-12,12):
        for z in (-12,0,12):pillar(v,x,z,-11,-8,COLUMN,TEAL)
    v.box(2,-11,-16,8,-8,-10,DARK)
    v.box(3,-11,-15,7,-9,-11,AIR)
    v.box(2,-11,-11,4,-9,-10,AIR)
    v.box(4,-12,-14,6,-12,-12,GOLD)
    supported_stair(v,-11,28,-11,14,0,-12,5,CUT)
    v.box(-13,-12,13,-9,-12,15,CUT);v.box(-13,-11,13,-9,-8,15,AIR)
    v.box(-13,-11,14,-10,-8,17,AIR)
    # Restore staircase/headroom after platform joins and anchor three ornaments.
    v.column(23,-15,28,30,GOLD);v.column(13,-29,26,30,COLUMN)
    v.column(22,22,1,5,LOG)
    supported_stair(v,11,26,11,-8,0,13,5,IVORY)
    supported_stair(v,11,-8,11,-33,13,26,5,IVORY)
    supported_stair(v,-11,28,-11,14,0,-12,5,CUT)
    # Attach the dome finial by a true roof ridge, and the corner rail by
    # an outside post after headroom carving, without blocking the center stair.
    v.box(23,29,-15,29,29,-15,TEAL)
    v.column(14,-29,26,28,COLUMN);v.set(13,28,-29,COLUMN)
    # Keep main entrance and lower stair lane explicit.
    v.box(-3,1,34,3,4,49,AIR)
    v.goal('abbey entrance',0,1,47)
    v.goal('processional nave',0,1,7)
    v.goal('waterkeeper library',-23,1,-11)
    v.goal('west pool promenade',-23,1,4)
    v.goal('astronomical chapter',23,1,-6)
    v.goal('east pool court',23,1,15)
    v.goal('observatory stair head',11,27,-33)
    v.goal('observatory dial',0,27,-22)
    v.goal('cistern stair foot',-11,-11,14)
    v.goal('cistern walk',-10,-11,9)
    v.goal('hidden cistern shrine',5,-11,-12)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
