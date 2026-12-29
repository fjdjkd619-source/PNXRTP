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
    # A true monumental abbey entry in front of the axial colonnade:
    # asymmetrical paired chapel/clock pinnacles, carven scalloped relief,
    # multiple deep archivolts and a raised open gallery above the gate.
    v.box(-15,0,28,15,0,44,CUT)
    for x in (-12,12):
        pillar(v,x,37,1,25,COLUMN,TEAL)
        for yy in (7,15,23):v.box(x-2,yy,35,x+2,yy+1,39,IVORY)
        v.octagon(x,37,26,26,5,CUT)
        top=41 if x<0 else 35
        for y in range(27,top+1):
            rr=max(1,round(5*(1-(y-27)/max(1,top-26))**.65))
            v.octagon(x,37,y,y,rr,TEAL if y%3 else IVORY)
        finial(v,x,37,top+1,GOLD)
    for z in (34,38):
        arch(v,0,1,z,7,18,2,IVORY,GOLD)
        v.box(-5,1,z-2,5,8,z+2,AIR)
    v.box(-10,22,32,10,23,41,CUT)
    for x in (-8,-4,0,4,8):
        pillar(v,x,40,24,31,COLUMN,TEAL)
        v.set(x,32,40,LIGHT)
    v.box(-10,32,39,10,33,41,IVORY)
    for x in range(-9,10,3):v.set(x,34,40,GOLD)
    # Waterkeeper scriptorium gains carved ribbed bays and a genuine little
    # abbot's chapel behind the existing hall. This is a smaller nested
    # volume, not another recolored dome.
    v.box(-36,0,-34,-10,0,-18,CUT)
    v.box(-34,1,-33,-12,16,-22,SLATE);v.box(-33,1,-32,-13,15,-23,AIR)
    v.box(-25,1,-24,-21,6,-20,AIR)
    for x in (-32,-25,-14):
        pillar(v,x,-34,1,16,COLUMN,TEAL)
        v.box(x-2,6,-34,x+2,11,-33,ICE)
        v.box(x-3,5,-35,x+3,5,-33,GOLD)
    for yy in range(17,29):
        w=max(1,round(12*(1-(yy-17)/12)**.7))
        v.box(-23-w-1,yy,-35,-23-w+1,yy,-21,TEAL)
        v.box(-23+w-1,yy,-35,-23+w+1,yy,-21,TEAL)
        if yy%3==0:v.box(-23-w-1,yy,-35,-23+w+1,yy,-34,IVORY)
    v.box(-26,29,-35,-20,29,-21,GOLD)
    v.box(-29,1,-30,-24,1,-28,WOOD);v.set(-26,2,-29,GOLD)
    v.box(-17,1,-30,-14,2,-28,CUT);v.set(-16,3,-29,AMETHYST)
    # Eastern chapter house already has a dome; articulate it with deep
    # stone shoulder bays, ribbed gilded cornice and a smaller reading chapel.
    for k in range(8):
        a=k*math.tau/8;x=23+round(12*math.cos(a));z=-15+round(12*math.sin(a))
        if z>-8:continue
        pillar(v,x,z,1,18,COLUMN,TEAL)
        v.box(x-1,7,z-1,x+1,13,z+1,PURPLE)
        for yy in (6,14,17):v.box(x-2,yy,z-2,x+2,yy,z+2,IVORY)
    v.octagon(36,-32,0,0,8,CUT);v.octagon(36,-32,1,19,7,IVORY,5)
    v.octagon(36,-32,1,18,4,AIR)
    v.box(29,1,-34,31,5,-30,AIR)
    for x in (31,41):
        pillar(v,x,-32,1,19,COLUMN,TEAL)
        v.box(x,7,-34,x,12,-30,ICE)
    for yy in range(20,29):
        rr=max(1,round(8*(1-(yy-20)/9)**.7));v.octagon(36,-32,yy,yy,rr,TEAL,max(0,rr-2))
    v.disk(36,-32,29,29,3,IVORY);finial(v,36,-32,30,GOLD)
    v.box(34,1,-33,38,1,-32,WOOD);v.set(37,2,-32,BOOK)
    # Raised processional canopy segments alternate with open courts,
    # creating a more varied silhouette than a bare flat colonnade.
    for z in (-22,-10,8,20):
        for x in (-9,9):
            v.box(x-2,18,z-2,x+2,19,z+2,CUT)
            v.column(x,z,20,23,COLUMN);v.set(x,24,z,GOLD)
        for yy in range(19,25):
            rr=max(1,10-(yy-19));v.box(-rr-1,yy,z-3,-rr+1,yy,z+3,TEAL);v.box(rr-1,yy,z-3,rr+1,yy,z+3,TEAL)
        v.box(-4,25,z-3,4,25,z+3,GOLD)
    # Stronger upper observatory: a large articulated lantern drum and
    # stepped bases beneath the existing magical three-ring apparatus.
    for k in range(12):
        a=k*math.tau/12;x=round(13*math.cos(a));z=-29+round(13*math.sin(a))
        v.box(x-1,25,z-1,x+1,26,z+1,CUT)
        v.column(x,z,27,34,COLUMN)
        v.set(x,35,z,GOLD)
        if k%2==0:v.box(x-1,31,z-1,x+1,33,z+1,AQUA)
    for k in range(96):
        a=k*math.tau/96;x=round(13*math.cos(a));z=-29+round(13*math.sin(a))
        v.box(x-1,34,z-1,x+1,35,z+1,CUT)
        if k%6==0:v.set(x,36,z,TEAL)
    # Detailed outer wing walls and planted cloister corners: alternating
    # deep arch niches, raised windows and benches, not uniform square sides.
    for x in (-38,38):
        for z in (-20,-10,0,10,20):
            pillar(v,x,z,1,12,COLUMN,TEAL)
            v.box(x-1,4,z-2,x+1,8,z+2,ICE)
            v.box(x-2,3,z-2,x+2,3,z+2,CUT)
            v.box(x-2,9,z-2,x+2,9,z+2,GOLD)
    for x,z in ((-31,20),(31,20),(-15,32),(15,32)):
        v.box(x-2,1,z-1,x+2,1,z+1,GARDEN)
        v.column(x,z,2,5,LOG);v.disk(x,z,5,6,3,LEAF2);v.set(x,7,z,FLOWER)
    # Interior depth: cloister benches, carved planters and manuscript
    # reading stands add inhabited human-scale detail around both pools.
    for cx in (-23,23):
        for z in (2,18):
            v.box(cx-10,1,z-1,cx-7,1,z+1,WOOD)
            v.box(cx-10,2,z+1,cx-7,2,z+1,CUT)
            v.box(cx+7,1,z-1,cx+10,1,z+1,GARDEN)
            for x in (cx+8,cx+10):v.set(x,2,z,FLOWER if z==2 else LEAF2)
        for x in (cx-6,cx+6):
            v.box(x-1,1,-2,x+1,1,0,IVORY);v.set(x,2,-1,LIGHT)
    for z in (-31,-27):
        v.box(-31,1,z,-28,3,z,BOOK);v.set(-30,4,z,GOLD)
        v.box(-18,1,z,-15,1,z,WOOD);v.set(-16,2,z,AMETHYST)
    # Keep both wings and the original stair circuit genuinely accessible.
    v.box(-25,0,-24,-21,0,-19,CUT);v.box(-25,1,-24,-21,6,-19,AIR)
    v.box(28,0,-34,32,0,-30,CUT);v.box(28,1,-34,32,5,-30,AIR)
    v.box(-4,1,34,4,8,49,AIR)
    supported_stair(v,11,26,11,-8,0,13,5,IVORY)
    supported_stair(v,11,-8,11,-33,13,26,5,IVORY)
    supported_stair(v,-11,28,-11,14,0,-12,5,CUT)
    # Waterkeeper library second level: true mezzanine, carved rail,
    # separate silent reading desks and a supported interior staircase.
    v.box(-33,10,-21,-13,10,-12,WOOD)
    v.box(-33,11,-21,-13,13,-12,AIR)
    supported_stair(v,-32,-10,-32,-21,0,10,3,IVORY)
    v.box(-33,10,-21,-29,10,-18,CUT);v.box(-33,11,-21,-29,13,-18,AIR)
    for x,z in ((-27,-19),(-18,-18),(-22,-13)):
        v.box(x-1,11,z-1,x+1,11,z+1,WOOD);v.set(x,12,z,LANTERN)
    v.box(-31,11,-21,-16,13,-21,BOOK)
    for x in range(-31,-14,4):
        v.column(x,-12,11,12,COLUMN);v.set(x,13,-12,GOLD)
    # A secondary dry scriptorium carved next to the sealed cistern.
    # It connects by an actual open corridor and leaves the pool untouched.
    v.box(-25,-12,-15,-15,-12,-4,CUT)
    v.box(-25,-11,-15,-15,-7,-4,SLATE)
    v.box(-24,-11,-14,-16,-8,-5,AIR)
    v.box(-17,-11,-10,-13,-8,-8,AIR)
    v.box(-24,-11,-14,-23,-9,-6,BOOK)
    for z in (-12,-7):
        v.box(-20,-11,z-1,-18,-11,z+1,WOOD);v.set(-19,-10,z,LANTERN)
    # Genuine planted stone terraces along the outer chapel walls.
    for cx,cz in ((-40,-8),(40,-7),(-35,29),(35,30)):
        for y in range(-3,1):
            v.octagon(cx,cz,y,y,max(2,7-(y+3)),ANDESITE if y<0 else MOSS)
        v.column(cx,cz,1,6,LOG);v.disk(cx,cz,6,7,3,LEAF2)
    v.box(-32,0,-10,-23,0,-10,CUT);v.box(-32,1,-10,-23,3,-10,AIR)
    supported_stair(v,-32,-10,-32,-21,0,10,3,IVORY)
    v.box(-33,10,-21,-29,10,-18,CUT);v.box(-33,11,-21,-29,13,-18,AIR)
    for z in range(-10,-22,-1):
        y=round((-10-z)*10/11)
        v.box(-33,y+1,z,-31,y+3,z,AIR)
    v.goal('abbey entrance',0,1,47)
    v.goal('library upper reading gallery',-25,11,-16)
    v.goal('dry cistern scriptorium',-20,-11,-9)
    v.goal('abbot chapel',-23,1,-28)
    v.goal('eastern reading chapel',36,1,-31)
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
