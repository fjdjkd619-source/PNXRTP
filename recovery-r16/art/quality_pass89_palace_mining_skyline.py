"""P89: three-dimensional royal entrance and monumental mine headgear."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def asteria(v):
    p=protected_routes(v)
    # Full depth ceremonial front: three nested pointed masonry arches,
    # richly contrasted ribs, enclosed upper embassy loggias, and
    # an actual elevated procession balcony overlooking the fountain courts.
    for z,rx,h,mat in ((-28,14,24,IVORY),(-26,12,23,COLUMN),(-24,10,22,TEAL)):
        arch(v,0,1,z,rx,h,2,mat,GOLD)
        for side in (-1,1):
            x=side*rx
            v.box(x-2,0,z-1,x+2,2,z+1,SLATE)
            v.box(x-1,3,z-1,x+1,h-7,z+1,mat)
            v.box(x-2,6,z-2,x+2,6,z+2,GOLD)
            v.box(x-2,15,z-2,x+2,15,z+2,TEAL)
    for cx,cz,h,deck,r in ((-13,-25,38,24,5),(13,-25,35,24,5)):
        v.octagon(cx,cz,0,h-8,r,CUT,r-2)
        v.octagon(cx,cz,1,h-9,r-2,AIR)
        v.octagon(cx,cz,0,0,r,SLATE)
        for y in (8,16,24):v.octagon(cx,cz,y,y,r+1,IVORY,r-1)
        for dx,dz in ((-r,0),(r,0),(0,-r),(0,r)):
            pillar(v,cx+dx,cz+dz,1,h-8,COLUMN,TEAL)
            for y in (7,15,24):v.box(cx+dx-1,y,cz+dz-1,cx+dx+1,y+4,cz+dz+1,ICE)
        for y in range(h-7,h+1):
            rr=max(1,round(r*((h+1-y)/8)**(.5 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else COPPER,max(1,rr-2))
        v.column(cx,cz,h-8,h+1,COLUMN)
        v.octagon(cx,cz,deck,deck,r-1,CUT);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        v.box(cx-1,1,cz-r-1,cx+1,5,cz-r+1,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.set(cx,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-2,LIGHT)
        v.goal('West coronation musicians gallery' if cx<0 else 'East royal herald loggia',cx,deck+1,cz)
    # Balcony's diagonal shoulders support the wide open ceremonial
    # overview, with carved parapet and structural depth, not a closed wall.
    v.box(-13,24,-28,13,24,-24,CUT);v.box(-13,25,-28,13,27,-24,AIR)
    for x in range(-13,14):
        v.set(x,25,-29,GOLD if x%4==0 else IVORY)
        if abs(x)>3 and x%3==0:v.line((x,19,-28),(x,24,-28),COLUMN,1)
    for cx in (-13,13):
        ex,ez=supported_spiral(v,cx,-25,0,24,2);v.box(ex,25,ez,ex,27,ez,AIR)
    v.goal('Coronation high procession balcony',0,25,-26)
    # Palace access remains available from the original regent stair.
    v.box(6,24,-26,8,24,-12,CUT);v.box(6,25,-26,8,27,-12,AIR)
    restore(v,p)
    for cx in (-13,13):
        v.line((cx,30,-25),(cx,30,-20),COLUMN,1)

def mining(v):
    p=protected_routes(v)
    # Massive mine lifting headgear across the central portal, designed
    # as a living industrial landmark with hoist machinery and surveying
    # floor, rather than burying the existing dramatic crystal spires.
    for cx,cz,h,deck in ((-14,12,39,26),(14,12,35,26)):
        for dx in (-4,4):
            for dz in (-4,4):
                x=cx+dx;z=cz+dz
                v.box(x-1,0,z-1,x+1,4,z+1,SLATE)
                v.line((x,4,z),(cx+dx//2,h-6,cz+dz//2),COLUMN,1)
                v.line((x,6,z),(cx-dx//2,h-8,cz-dz//2),COPPER,1)
        v.box(cx-5,deck,cz-5,cx+5,deck,cz+5,SLATE)
        v.box(cx-4,deck+1,cz-4,cx+4,deck+5,cz+4,AIR)
        for x in (cx-5,cx+5):
            for z in (cz-5,cz,cz+5):pillar(v,x,z,deck+1,deck+6,COLUMN,AMETHYST)
        for z in (cz-5,cz+5):
            for x in (cx-4,cx+4):pillar(v,x,z,deck+1,deck+6,COPPER,AMETHYST)
        v.box(cx-6,deck+7,cz-6,cx+6,deck+7,cz+6,SLATE)
        for y in range(deck+8,h+1):
            rr=max(1,6-(y-deck-8));v.octagon(cx,cz,y,y,rr,AMETHYST if cx<0 else COPPER,max(1,rr-2))
        v.column(cx,cz,deck+7,h+1,COLUMN)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,LIGHT)
        v.goal('West ore-hoist dispatch gallery' if cx<0 else 'East lifting gear inspection gallery',cx,deck+1,cz)
    # Traversable overhead hoist bridge and two giant lifting wheels. A
    # lower arch leaves the street open, and each lift wheel has its own
    # central bearing and visible spokes aligned with the mine approach.
    v.box(-14,26,9,14,26,15,CUT);v.box(-14,27,9,14,30,15,AIR)
    for x in range(-14,15):
        for z in (8,16):
            v.set(x,27,z,COPPER)
            if x%4==0:v.line((x,26,z),(x,33,z),COLUMN,1)
        v.box(x,33,8,x,33,16,SLATE)
    for z in (8,16):
        for i in range(72):
            a=i*math.tau/72;x=round(11*math.cos(a));y=34+round(9*math.sin(a))
            v.box(x-1,y,z-1,x+1,y,z+1,COPPER if i%6 else AMETHYST)
            if i%9==0:v.line((0,34,z),(x,y,z),COLUMN,1)
        v.box(-1,33,z-1,1,35,z+1,AMETHYST)
        v.line((0,34,z),(0,33,z),COLUMN)
    v.goal('Transverse mine hoist supervisory bridge',0,27,12)
    for cx in (-14,14):
        ex,ez=supported_spiral(v,cx,12,0,26,3);v.box(ex,27,ez,ex,29,ez,AIR)
    restore(v,p)
