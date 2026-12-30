"""Pass34: distinct botanical, caravan, and desert-market room interiors."""
from __future__ import annotations
from architecture import *

def cloudseed(v):
    # High seed library: paired herbarium desks, seed drawers and a suspended
    # germination model placed in the side aisles around the central route.
    for side in (-1,1):
        x=side*9
        v.box(x-1,35,-6,x+1,35,1,WOOD)
        for z in (-5,-2,1):
            v.box(x,36,z,x,38,z,BOOK if side<0 else COPPER)
            v.set(x,39,z,LIGHT if z==-2 else GOLD)
        v.box(x-side,35,-7,x-side,38,-7,IVORY)
        for y in (36,38):v.set(x-side,y,-6,LEAF2 if side<0 else AMETHYST)
    v.box(-4,35,-9,4,35,-8,CUT)
    v.box(-3,36,-9,3,38,-9,WOOD)
    for x in (-2,0,2):
        v.column(x,-8,36,39,LOG if x else AMETHYST)
        v.set(x,40,-8,GOLD if x==0 else LIGHT)
    # A ribbed crown frames the actual seed-library ceiling; only wall-tied
    # braces are added and the public stair landings remain clear.
    for z in (-9,8):
        for x in (-8,-4,4,8):
            v.column(x,z,35,39,COLUMN)
            v.box(x-1,40,z-1,x+1,40,z+1,COPPER if x else GOLD)

def turtle(v):
    # Shell sanctuary gains an inlaid carapace compass and paired alcoves.
    # The compass is level with the original upper floor (y=14).
    for x in range(-10,11):
        for z in range(-4,13):
            d=(x/10)**2+((z-4)/9)**2
            if .56<=d<=.82 and v.at(x,14,z)>1:v.set(x,14,z,TEAL if (x+z)%3 else IVORY)
            elif abs(x)<=1 and z in (-4,-3,11,12) and v.at(x,14,z)>1:v.set(x,14,z,GOLD)
    for side in (-1,1):
        x=side*12
        for z in (-8,-1,7):
            v.box(x,15,z-1,x,18,z+1,BOOK if side<0 else COPPER)
            v.box(x-side,15,z-2,x-side,15,z+2,CUT)
            v.set(x-side,16,z,LIGHT)
    # Caravan-rest bays tucked under the shell rib: raised bed frames and
    # individual travel chests stay off the merchant-court walking line.
    for side in (-1,1):
        x=side*20
        for z in (-10,-1,9):
            v.box(x-2,1,z-1,x+2,1,z+2,WOOD)
            v.box(x-2,2,z-1,x+2,3,z-1,IVORY if side<0 else TEAL)
            v.box(x-1,2,z+2,x+1,4,z+2,BOOK)
            v.set(x,5,z+2,GOLD)

def saltglass(v):
    # Eastern upper guest wing: two private sleeping alcoves, a low baggage
    # chest shelf and a shaded lattice over the back wall. Leave the named
    # mezzanine goal and its stair center clear.
    for x,z,accent in ((18,-10,TEAL),(24,-10,COPPER),(18,-7,AMETHYST)):
        v.box(x,8,z,x+2,8,z+2,WOOD)
        v.box(x,9,z,x+2,10,z,accent)
        v.set(x+1,11,z,GOLD)
        v.box(x+3,8,z,x+3,10,z+2,BOOK)
    for x in (18,24):
        v.column(x,-11,9,12,COLUMN)
        v.box(x-1,13,-11,x+1,13,-9,IVORY)
    # West loft has separate dyer's rack and color ledger wall instead of
    # duplicating the eastern lodging furniture.
    v.box(-18,8,-12,-17,8,-6,WOOD)
    for z,mat in ((-11,BLUE),(-9,AMETHYST),(-7,ICE)):
        v.box(-17,9,z,-17,12,z,mat)
        v.set(-17,13,z,GOLD if z==-9 else IVORY)
    v.box(-20,8,-12,-18,8,-10,CUT)
    v.box(-20,9,-12,-18,11,-12,BOOK)

def ruby(v):
    # West spice hall gets tiered shelves, weighing table and a high arched
    # display niche. The approach and named chest sites on the south side
    # remain clear.
    for x,z,mat in ((-21,6,clay_material()),(-18,8,GOLD),(-23,10,AMETHYST)):
        v.box(x,3,z,x+2,3,z+2,cream_material())
        v.box(x,4,z,x+2,6,z,mat)
        v.set(x+1,7,z,IVORY)
    v.box(-20,3,10,-16,3,11,WOOD)
    v.box(-19,4,10,-17,5,11,GOLD)
    # East textile hall receives a distinct bolt rack and raised cutting
    # table, all against the rear wall rather than in the clear market aisle.
    for x,mat in ((15,BLUE),(18,PURPLE),(21,TEAL)):
        v.box(x,3,7,x+2,3,9,WOOD)
        v.box(x,4,8,x+2,8,8,mat)
        v.set(x+1,9,8,GOLD)
    v.box(16,3,11,22,3,12,CUT)
    v.box(17,4,11,21,5,12,IVORY)
    for x in (16,22):v.column(x,12,4,9,COLUMN)
    v.box(16,10,11,22,10,12,clay_material())

def clay_material():return "red_terracotta"
def cream_material():return "smooth_sandstone"
