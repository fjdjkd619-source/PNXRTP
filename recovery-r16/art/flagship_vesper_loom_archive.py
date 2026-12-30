"""Vesper Loom Archive: an inhabited library shaped like an enormous loom.

Original unregistered author study: woven architectural bands, reading
galleries, manuscript workshops, archive vault and accessible roof terrace.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_vesper_loom_archive'
CHESTS={
 (-19,1,7):('The vellum merchant',[(4,'book',3),(13,'emerald',3),(22,'paper',8)]),
 (18,11,-7):('Loom of the night catalogue',[(4,'enchanted_book',1),(13,'amethyst_shard',4),(22,'lapis_lazuli',5)]),
 (0,-9,-16):('The erased index',[(4,'spyglass',1),(13,'echo_shard',2),(22,'gold_ingot',4)])
}
def vesper_loom_archive():
    v=Voxels(radius=55,low=-13,high=69)
    v.box(-30,-11,-24,30,-10,24,SLATE)
    v.box(-30,-9,-24,30,-2,24,STONE)
    v.box(-28,-9,-22,28,-3,22,AIR)
    v.box(-31,-1,-25,31,0,25,CUT)
    v.box(-7,0,24,7,0,35,IVORY)
    # Loom's carved outer frame: twin upright piers support raised
    # crossing bands and a deeply recessed luminous window shell.
    for x in (-27,27):
        for z in (-21,20):
            pillar(v,x,z,1,30,COLUMN,TEAL)
            for y in (10,20,29):v.box(x-2,y,z-2,x+2,y+1,z+2,GOLD)
        v.box(x-2,1,-21,x+2,29,20,CUT)
        for z in range(-18,20,6):
            v.box(x-2,6,z-1,x+2,15,z+1,ICE)
            v.box(x-3,5,z-2,x+3,5,z+2,DARK)
    for y in (9,20,29):
        for z in (-22,22):v.box(-28,y,z-1,28,y+1,z+1,CUT)
    # The roof reads as interlaced ribbons rather than a rectangle.
    # Each vaulted band touches the stone frame and its neighboring band.
    for z in range(-20,22,6):
        for x in range(-27,28):
            h=29+round(8*(1-abs(x)/27)**.7)
            v.box(x,h-1,z-2,x,h+1,z+2,TEAL if (z//6)%2 else IVORY)
            if x%4==0:v.set(x,h+2,z,GOLD)
    for x in (-24,-12,0,12,24):
        h=29+round(8*(1-abs(x)/27)**.7)
        v.box(x-1,h,-22,x+1,h+1,22,COPPER)
    # Grand front entry framed by an actual arch; rear facing a distinct
    # stained-glass manuscript rose. Keep full walk-through at the front.
    for z in (-23,23):
        v.box(-27,1,z,27,28,z,SLATE)
        for x in (-18,0,18):
            arch(v,x,1,z,6,16,2,CUT,GOLD)
        for dx in range(-6,7):
            for dy in range(-5,6):
                if dx*dx+dy*dy<=36:v.set(dx,21+dy,z,PURPLE if (dx+dy)%3 else ICE)
    v.box(-4,1,22,4,6,35,AIR)
    # Three thematic rooms with individually furnished shelves and desks:
    # west vellum workshop (low counters), east reading/copying hall,
    # central open circulation.
    for z in (-18,-11,-4,8,15):
        v.box(-24,1,z-1,-21,5,z+1,BOOK)
        v.box(-19,1,z-1,-16,1,z+1,WOOD)
        v.set(-18,2,z,GOLD if z<0 else LIGHT)
    for z in (-16,-9,4,11,18):
        v.box(20,1,z-1,23,6,z+1,BOOK)
        v.box(15,1,z-1,18,1,z+1,CUT)
        v.set(16,2,z,LIGHT)
    for z in (-14,-2,10):arch(v,0,1,z,9,13,1,IVORY,TEAL)
    # Upper library galleries, with an open central room and a complete
    # broad walkway to the elevated catalogue chest.
    for x0,x1 in ((-25,-12),(12,25)):
        v.box(x0,10,-20,x1,10,20,IVORY)
        for z in range(-19,20,4):
            edge=x1 if x1<0 else x0
            v.set(edge,11,z,TEAL)
            v.column(edge,z,12,13,COLUMN);v.set(edge,14,z,LIGHT)
    v.box(-25,10,15,25,10,20,CUT)
    v.box(-25,10,-20,25,10,-15,CUT)
    for z in (-16,-8,0,8,16):
        for x in (-23,23):
            v.box(x-1,11,z-1,x+1,14,z+1,BOOK)
    for x in (-8,8):
        v.box(x-2,10,16,x+2,10,18,GOLD)
        v.box(x-1,11,17,x+1,11,18,WOOD)
    supported_stair(v,-24,16,-24,0,0,10,3,CUT)
    # Undercroft contains a sealed reference vault reached by a dogleg
    # behind a book-screen, not by an imaginary secret door.
    v.box(-23,-10,-20,23,-10,18,IVORY)
    v.box(-23,-9,-20,23,-4,18,SLATE)
    v.box(-21,-9,-18,21,-5,16,AIR)
    for x in (-12,12):
        v.box(x,-9,-17,x,-5,15,BOOK)
        v.box(x,-9,-2,x,-6,2,AIR)
    v.box(-4,-9,-19,4,-5,-12,DARK)
    v.box(-3,-9,-18,3,-6,-13,AIR)
    v.box(2,-9,-13,4,-6,-11,AIR)
    v.box(-1,-10,-17,1,-10,-15,GOLD)
    for x in (-2,2):v.column(x,-18,-9,-6,COLUMN)
    supported_stair(v,7,23,7,8,0,-10,3,CUT)
    v.box(6,-10,7,8,-10,9,CUT);v.box(6,-9,7,8,-5,9,AIR)
    # Final deliberate headroom, stairs and portal.
    supported_stair(v,-24,16,-24,0,0,10,3,CUT)
    supported_stair(v,7,23,7,8,0,-10,3,CUT)
    # A true urban library rather than a rectangular reading box. Two
    # asymmetric external annexes join the nave through arched doorways.
    # The west vellum wing is a deep stepped gabled reading hall; the east
    # manuscript rotunda is cylindrical with an expressive domed roof.
    v.box(-46,-2,-18,-27,0,10,CUT)
    v.box(-45,1,-17,-28,13,9,SLATE);v.box(-44,1,-16,-29,12,8,AIR)
    v.box(-29,1,-6,-25,6,0,AIR)
    for z in (-15,-7,1,7):
        pillar(v,-45,z,1,13,COLUMN,TEAL)
        v.box(-46,5,z-2,-44,10,z+2,IVORY)
        v.box(-46,6,z-1,-45,9,z+1,PURPLE)
        v.box(-47,4,z-2,-44,4,z+2,GOLD)
        v.box(-46,11,z-2,-44,11,z+2,CUT)
    for x in (-43,-37,-31):
        arch(v,x,1,10,2,8,2,IVORY,GOLD)
        v.box(x-1,1,8,x+1,5,11,AIR)
    for y in range(14,26):
        rr=max(1,round(10*(1-(y-14)/12)**.65))
        v.box(-36-rr-1,y,-19,-36-rr+1,y,11,TEAL)
        v.box(-36+rr-1,y,-19,-36+rr+1,y,11,TEAL)
        if y%3==0:
            v.box(-36-rr-1,y,-19,-36+rr+1,y,-18,IVORY)
            v.box(-36-rr-1,y,10,-36+rr+1,y,11,IVORY)
    v.box(-39,26,-19,-33,26,11,GOLD)
    for z in (-14,-2,6):
        v.box(-43,1,z-1,-40,1,z+1,WOOD);v.set(-42,2,z,LIGHT)
        v.box(-43,1,z+2,-42,5,z+3,BOOK)
    v.box(-40,1,-15,-34,1,-13,CUT);v.set(-37,2,-14,GOLD)
    # East rotunda — physically round plan, deep octagonal dome and
    # layered radial buttresses, rather than a scaled copy of west wing.
    v.octagon(38,-6,-2,0,13,CUT)
    v.octagon(38,-6,1,23,12,IVORY,10);v.octagon(38,-6,1,22,9,AIR)
    v.box(25,1,-8,30,7,-4,AIR)
    for k in range(12):
        a=k*math.tau/12;x=38+round(12*math.cos(a));z=-6+round(12*math.sin(a))
        pillar(v,x,z,1,23,COLUMN,TEAL)
        if x>29:
            v.box(x-1,8,z-1,x+1,17,z+1,PURPLE)
            v.box(x-2,7,z-2,x+2,7,z+2,CUT)
    for y in range(24,38):
        rr=max(1,round(13*math.sqrt(max(.01,1-((y-24)/14)**2))))
        v.disk(38,-6,y,y,rr,TEAL,max(0,rr-3))
        if y%3==0:v.disk(38,-6,y,y,rr+1,GOLD,rr)
    v.disk(38,-6,38,38,6,IVORY);finial(v,38,-6,39,GOLD)
    mosaic(v,38,-6,0,8,IVORY,PURPLE)
    for x,z in ((34,-11),(42,-11),(42,0),(34,0)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,AMETHYST)
    # Elaborate facade — deep, layered carved bays instead of a uniform
    # planar wall. Thin gold inlay winds through alternating recessed glass.
    for z,side in ((23,1),(-23,-1)):
        for x in (-23,-15,15,23):
            v.box(x-3,1,z+side,x+3,25,z+side*2,DARK)
            v.box(x-2,2,z+side*2,x+2,24,z+side*3,IVORY)
            for yy in (6,14,22):
                v.box(x-3,yy-1,z+side*3,x+3,yy,z+side*4,CUT)
                v.box(x-1,yy+1,z+side*3,x+1,yy+5,z+side*3,PURPLE if x<0 else ICE)
                for dx in (-2,2):v.column(x+dx,z+side*3,yy+1,yy+5,COLUMN)
                v.set(x,yy+6,z+side*3,GOLD)
            for yy in range(3,27,3):
                v.set(x-3,yy,z+side*2,TEAL);v.set(x+3,yy,z+side*2,TEAL)
        v.box(-28,28,z+side,-10,29,z+side*3,CUT)
        v.box(10,28,z+side,28,29,z+side*3,CUT)
        for x in range(-27,-9,3):v.box(x,30,z+side,x+1,31,z+side*2,TEAL)
        for x in range(10,28,3):v.box(x,30,z+side,x+1,31,z+side*2,TEAL)
    # Central reading nave gets an unmistakable clockwork loom spire, a
    # lifted gabled clerestory with three tiers of stained windows and the
    # suspended weaving wheel as the architectural focal point.
    v.box(-10,30,-12,10,31,12,CUT)
    for x in (-10,10):
        for z in (-11,0,11):pillar(v,x,z,32,49,COLUMN,TEAL)
    for z in (-12,12):
        v.box(-10,32,z,10,49,z,SLATE)
        for x in (-6,0,6):
            v.box(x-2,38,z,x+2,45,z,ICE)
            arch(v,x,35,z,2,10,1,IVORY,GOLD)
        v.box(-11,49,z-1,11,50,z+1,CUT)
    for y in range(50,62):
        rr=max(1,round(11*(1-(y-50)/12)**.72))
        for dx in (-1,1):v.box(dx*rr-1,y,-13,dx*rr+1,y,13,TEAL if y%3 else CUT)
        if y%4==0:v.box(-rr,y,-13,rr,y,-12,IVORY)
    v.box(-3,62,-13,3,62,13,GOLD)
    for z in (-10,0,10):finial(v,0,z,62,AMETHYST)
    # Carved wheel face joins the gable rather than being a disconnected
    # statue: radial gilt spokes and inset lapis facets form a loom emblem.
    for dx in range(-8,9):
        for dy in range(-8,9):
            d=math.hypot(dx,dy)
            if 6.5<=d<=8 or d<6.5 and min(abs(dx),abs(dy),abs(dx-dy),abs(dx+dy))<=1:
                v.box(dx,44+dy,13,dx,44+dy,14,GOLD if d>4 else IVORY)
    v.box(-2,42,14,2,46,15,AMETHYST);v.set(0,44,16,LIGHT)
    # Heavy flying buttress ribs and spired corner piers articulate the
    # silhouette off the main plane. Rooted stepped bases transfer the
    # outward loads visually into the outer apron.
    for side in (-1,1):
        x=side*20
        v.box(x-3,0,26,x+3,0,34,CUT)
        v.box(x-2,1,29,x+2,5,33,SLATE)
        pillar(v,x,31,6,19,COLUMN,TEAL)
        for k in range(10):
            yy=19+k;zz=31-round(k*.65)
            v.box(x-1,yy,zz-1,x+1,yy,zz+1,IVORY)
            v.set(x,yy+1,zz+1,GOLD)
        v.box(x-2,28,24,x+2,29,25,CUT)
        v.octagon(x,31,20,20,3,CUT)
        for yy in range(21,27):
            rr=max(1,3-(yy-21)//2);v.octagon(x,31,yy,yy,rr,TEAL)
        finial(v,x,31,27,AMETHYST)
    # Layered rosette surround and sculpted lower archivolt outside the
    # existing facade; the center of the actual stained window is preserved.
    for dx in range(-10,11):
        for dy in range(-10,11):
            d=math.hypot(dx,dy)
            if 8<d<=10:v.box(dx,21+dy,24,dx,21+dy,25,IVORY if d>9 else GOLD)
            if 9<d<=10 and min(abs(dx),abs(dy),abs(dx-dy),abs(dx+dy))<=1:v.set(dx,21+dy,26,AMETHYST)
    for x in (-7,7):
        pillar(v,x,27,1,12,COLUMN,GOLD)
        v.box(x-2,13,25,x+2,14,28,CUT)
    # Restore the entrance and attach the annexes to the reading circuit.
    v.box(-4,1,22,4,6,35,AIR)
    v.box(-30,1,-6,-24,6,0,AIR);v.box(24,1,-8,30,6,-4,AIR)
    # Accessible second floor in the annex and a secluded bookbinding
    # room behind a low shelf screen. Both have authored stair support.
    v.box(-43,7,-15,-30,7,5,WOOD)
    supported_stair(v,-42,6,-42,-4,0,7,3,IVORY)
    for z in (-13,-7,0):
        v.box(-40,8,z,-39,11,z+1,BOOK);v.box(-34,8,z,-32,8,z+1,WOOD)
        v.set(-33,9,z,LANTERN)
    v.box(14,-10,-15,21,-10,-5,CUT);v.box(14,-9,-15,21,-4,-5,DARK)
    v.box(15,-9,-14,20,-5,-6,AIR);v.box(14,-9,-10,15,-5,-8,AIR)
    v.box(16,-9,-13,19,-9,-12,WOOD);v.set(18,-8,-13,GOLD)
    v.box(20,-9,-8,20,-6,-6,BOOK)
    v.goal('annex bookbinders loft',-36,8,-2)
    v.goal('hidden reference reading cell',17,-9,-8)
    v.goal('archive entrance',0,1,33)
    v.goal('vellum annex interior',-36,1,-3)
    v.goal('manuscript rotunda',38,1,-6)
    v.goal('main reading nave',0,1,6)
    v.goal('west vellum merchant',-19,1,6)
    v.goal('east copying room',16,1,8)
    v.goal('upper stair exit',-24,11,0)
    v.goal('upper catalogue cache',18,11,-6)
    v.goal('upper cross gallery',0,11,16)
    v.goal('undercroft stair',7,-9,8)
    v.goal('erased index vault',0,-9,-15)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
