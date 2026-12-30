"""Pass25 architectural annexes with explicit connections and authored rooms."""
from __future__ import annotations
from architecture import *
from architecture_study03 import supported_stair
INK="blue_terracotta"; PURPLE="purple_terracotta"; CYAN="cyan_terracotta"; COBALT="blue_terracotta"


def skyport(v):
    # A true upper-island customs/meteorology house joins the north edge of
    # the existing elevated freight platform, leaving the airliner gangway
    # clear. Internal chart desks and an open beacon crown are distinct uses.
    v.box(15,28,15,27,28,27,CUT)
    v.box(16,29,16,26,38,26,STONE);v.box(17,29,17,25,36,25,AIR)
    v.box(18,29,15,24,34,18,AIR)
    for x in (17,25):
        for z in (17,25):pillar(v,x,z,29,39,COLUMN,COPPER)
    for x in (19,22,25):
        v.box(x,32,16,x,35,16,ICE);v.box(x-1,31,15,x+1,31,17,COPPER);v.box(x-1,36,15,x+1,36,17,IVORY)
    v.box(18,29,19,20,29,21,WOOD);v.set(19,30,20,GOLD)
    v.box(22,29,21,24,29,24,BOOK);v.set(23,30,22,LIGHT)
    v.box(18,29,23,20,29,24,SLATE);v.set(19,30,23,AMETHYST)
    v.box(14,29,17,18,34,20,AIR)
    v.box(15,40,15,27,40,27,COPPER);v.box(16,41,16,26,41,26,TEAL)
    for rise in range(5):v.box(17+rise,42+rise,17+rise,25-rise,42+rise,25-rise,SLATE if rise%2 else TEAL)
    for x,z in ((18,18),(24,18),(18,24),(24,24)):
        pillar(v,x,z,39,44,COLUMN,IVORY);v.set(x,45,z,LIGHT)
    v.goal("north island customs observatory",21,29,21)


def inkspire(v):
    # North-facing observatory is physically joined to the quill approach.
    # It contains a chart room, two instrument alcoves, and a tiered dome.
    v.box(-10,0,-47,10,0,-35,CUT)
    v.box(-9,1,-47,9,10,-36,STONE);v.box(-8,1,-46,8,9,-37,AIR)
    v.box(-3,1,-37,3,5,-34,AIR)
    for x in (-8,-3,3,8):
        v.box(x,2,-47,x,7,-47,GLASS)
        v.box(x-1,1,-48,x+1,1,-46,COPPER);v.box(x-1,8,-48,x+1,8,-46,IVORY)
    # Instrument tables point to a central star map and two working alcoves.
    v.box(-6,1,-43,-3,1,-40,WOOD);v.set(-5,2,-42,GOLD)
    v.box(3,1,-43,6,1,-40,SLATE);v.set(5,2,-42,AMETHYST)
    v.octagon(0,-42,1,1,4,INK,2);v.octagon(0,-42,2,2,2,PURPLE);v.column(0,-42,1,3,SLATE);v.set(0,3,-42,LIGHT)
    for x in (-8,8):
        for z in (-45,-39):pillar(v,x,z,1,12,COLUMN,COPPER)
    for y,r in ((11,10),(12,9),(13,8),(14,7),(15,6),(16,5),(17,4),(18,3)):
        v.octagon(0,-42,y,y,r,INK,max(1,r-2))
        if y%2==0:v.octagon(0,-42,y,y,r+1,COPPER,r)
    v.goal("quill observatory star table",0,1,-36)


def cobalt(v):
    # The eastern wing grows into a tide-survey hall at the archive's deck.
    # A two-block doorway remains open and the chamber is inhabited by desks,
    # map shelves and a raised central tide instrument.
    v.box(27,0,-8,40,0,9,CUT)
    v.box(28,1,-8,40,10,9,PRISM);v.box(29,1,-7,39,9,8,AIR)
    v.box(26,1,-2,31,5,3,AIR)
    for x in (29,38):
        for z in (-7,8):pillar(v,x,z,1,11,COLUMN,PRISM)
    for z in (-5,-1,3,7):
        v.box(39,3,z-1,39,7,z+1,'blue_stained_glass')
        v.box(38,2,z-2,40,2,z+2,CYAN if (z%2) else COBALT)
        v.box(38,8,z-2,40,8,z+2,IVORY)
    # Paired cartographer stations; the brass ring and compass are structural.
    for x,z in ((31,-5),(31,5),(36,-5),(36,5)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,BOOK if z<0 else LIGHT)
    v.octagon(34,0,1,1,4,PRISM,2);v.octagon(34,0,2,2,2,CYAN);v.column(34,0,1,3,PRISM);v.box(34,1,1,34,1,3,PRISM);v.set(34,3,0,GOLD)
    for y,m in ((11,PRISM),(12,CYAN),(13,PRISM)):
        v.box(28,y,-8,40,y,9,m)
    for x in (30,38):
        v.octagon(x,0,14,22,4,CYAN,2);v.set(x+4,23,0,LIGHT)
    v.goal("eastern tide survey hall",29,1,0)


def black_opal(v):
    # A rear chapter-house apse deepens the cathedral's lived-in function:
    # vestry desks, a reliquary niche and a two-storey ribbed vault.
    v.box(-10,0,40,10,0,53,SLATE)
    v.box(-9,1,40,9,17,52,STONE);v.box(-8,1,41,8,15,51,AIR)
    v.box(-3,1,39,3,6,43,AIR)
    for x in (-8,-4,4,8):
        pillar(v,x,42,1,16,COLUMN,GOLD)
        for z in (47,51):pillar(v,x,z,1,16,COLUMN,PRISM)
    # Side chapels, elevated clerks' balcony and stained-glass apse.
    v.box(-7,1,44,-4,1,46,WOOD);v.box(4,1,44,7,1,46,BOOK)
    for x in (-6,0,6):
        v.box(x,7,51,x,13,51,'purple_stained_glass')
        v.box(x-1,6,50,x+1,6,52,GOLD);v.box(x-1,14,50,x+1,14,52,IVORY)
    v.box(-8,8,47,8,8,50,CUT);v.box(-7,9,48,7,12,49,AIR)
    supported_stair(v,0,43,0,50,1,7,2,CUT)
    for x in (-5,0,5):
        v.box(x-1,1,49,x+1,1,50,SLATE);v.set(x,2,49,LIGHT)
    for y,r in ((18,9),(19,8),(20,7),(21,6),(22,5),(23,4)):
        v.octagon(0,46,y,y,r,SLATE,max(1,r-2))
        if y%2==0:v.octagon(0,46,y,y,r+1,PRISM,r)
    v.column(0,46,23,24,PRISM);v.box(0,23,47,0,23,50,PRISM);v.set(0,24,46,GOLD)
    v.goal("rear chapter-house apse",0,1,46)
