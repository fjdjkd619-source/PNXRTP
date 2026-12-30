"""Pass38: funerary nave, chart beacon and canal/market functions."""
from __future__ import annotations
from architecture import *
COP="cut_copper"
def mistfen(v):
    # Covered market receives one reed-woven stall with a separate weighing
    # counter and hanging lantern. The center crossing remains unobstructed.
    v.box(-7,5,-1,-5,5,2,WOOD)
    for x in (-7,-5):v.column(x,-1,6,9,LOG)
    v.box(-8,10,-2,-4,10,3,COP)
    v.box(-7,6,0,-6,8,1,GARDEN)
    v.set(-6,9,0,GOLD)
    v.box(-8,6,2,-5,7,2,BOOK)
    # A safe boardwalk-side rain bell and reed-stock rack identify the
    # boatwright's distinct repair trade without covering its approach.
    v.box(-33,4,4,-30,4,10,SLATE)
    v.column(-33,5,5,12,LOG);v.column(-30,9,5,12,COLUMN)
    v.box(-33,13,5,-30,13,9,COP)
    v.box(-32,5,5,-31,5,7,WOOD)
    v.column(-32,7,5,12,LOG);v.column(-31,7,5,12,LOG)
    for y in (6,8,10):v.box(-32,y,7,-31,y,7,CUT)
    v.set(-31,11,7,LANTERN)

def eclipse(v):
    # The north funerary nave receives two unequal side chapels: stepped
    # memorial biers, name slabs and a single star-window altar. Center aisle,
    # processional goals, and chest approaches stay clear.
    for side in (-1,1):
        x=side*12
        for z,accent in ((-67,PURPLE),(-60,AMETHYST),(-48,TEAL)):
            v.box(x-2,37,z-1,x+2,37,z+1,SLATE)
            v.box(x-2,38,z-1,x+2,39,z+1,IVORY if z!=-60 else CUT)
            v.box(x-1,40,z-1,x+1,42,z+1,accent)
            v.set(x,43,z,GOLD if z==-60 else LIGHT)
            v.box(x-side,38,z-2,x-side,41,z-2,BOOK)
    # A star-calendar relief is recessed into the rear wall, not freestanding
    # clutter; thin radial bands descend into an accessible reading console.
    for t in range(0,360,15):
        a=math.radians(t);x=round(8*math.cos(a));y=51+round(8*math.sin(a))
        v.set(x,y,-74,GOLD if t%45==0 else TEAL)
    v.box(-5,37,-70,5,37,-69,WOOD)
    v.box(-4,38,-70,4,39,-70,PURPLE)
    v.set(0,40,-70,LIGHT)

def diksam(v):
    # West chart wing gains a wall-mounted route cabinet and large drafting
    # table; east wing receives a travel ledger shelf and two map cases.
    v.box(-26,13,5,-24,18,5,BOOK)
    for y in (14,16,18):v.box(-23,y,5,-21,y,5,GOLD if y==16 else COP)
    v.box(-25,13,-4,-21,13,-1,WOOD)
    v.box(-24,14,-3,-22,14,-2,ICE)
    v.set(-23,15,-3,LIGHT)
    v.box(24,13,5,26,18,5,CUT)
    for y,mat in ((14,TEAL),(16,AMETHYST),(18,GOLD)):
        v.set(23,y,5,mat);v.set(22,y,5,BOOK if y!=18 else IVORY)
    v.box(21,13,-4,25,13,-1,WOOD)
    for x in (22,24):v.column(x,-2,14,16,COP)
    v.box(21,17,-4,25,17,-1,SLATE)
    # Upper observatory: a calibrated meridian ring and four permanently
    # mounted sight markers frame the existing central telescope line.
    for x,z in ((-4,4),(4,4),(-4,6),(4,6)):
        v.column(x,z,29,33,COP)
        v.set(x,34,z,GOLD if x*z>0 else AMETHYST)
    v.box(-3,29,3,3,29,3,WOOD)
    v.box(-2,30,3,2,31,3,ICE)
    v.set(0,32,3,LIGHT)

def mariners(v):
    # Two quay-side cargo cranes are deliberately asymmetric: western dyer
    # hoist uses a timber counterbeam, eastern shipwright rig carries a copper
    # block-and-tackle. Both stand outside the canal waterline and walk lanes.
    for side in (-1,1):
        x=side*40;z=4
        v.box(x-3,0,z-3,x+3,0,z+3,SLATE)
        v.column(x,z,1,12,LOG if side<0 else COP)
        for y in (4,8,12):v.box(x-1,y,z-1,x+1,y,z+1,COP if side<0 else GOLD)
        arm=side*6
        v.line((x,11,z),(x+arm,11,z),LOG if side<0 else COP,1)
        v.line((x+arm,10,z),(x+arm,4,z),COP,0)
        v.box(x+arm-2,3,z-2,x+arm+2,3,z+2,WOOD)
        v.box(x+arm-1,4,z-1,x+arm+1,5,z+1,BRICK if side<0 else DARK)
        v.set(x+arm,6,z,LIGHT)
    # Harbor manifests and packed bolts are arranged against the outer guild
    # walls, leaving each of the 24 named interior/traversal goals untouched.
    for side in (-1,1):
        x=side*35
        for z,mat in ((-9,COP),(9,TEAL)):
            v.box(x-side*3,1,z-1,x-side,1,z+1,WOOD)
            v.box(x-side*3,2,z,x-side,4,z,BOOK if side<0 else CUT)
            v.set(x-side*2,5,z,mat)

