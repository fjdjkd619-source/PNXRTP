"""Pass26 focused high-impact architectural repairs requested by quality review."""
from __future__ import annotations
from architecture import *
from architecture_study03 import supported_stair
FROST="packed_ice"; BLUEICE="blue_ice"; SILVER="smooth_quartz"; GLASSICE="light_blue_stained_glass"; SPRUCE="spruce_planks"; COP="cut_copper"; AMBER="orange_stained_glass"; BRICK="bricks"
def hexcell(v,cx,cz,y0,y1,r,m,inner=0):
    for x in range(cx-r,cx+r+1):
        for z in range(cz-r,cz+r+1):
            a=abs(x-cx);b=abs(z-cz)
            if a<=r and b<=round(r*.866) and a+b*.577<=r and (not inner or a>inner or b>round(inner*.866) or a+b*.577>inner):v.box(x,y0,z,x,y1,z,m)

def winter(v):
    v.box(20,18,-32,34,18,-29,BLUEICE);v.box(20,19,-32,34,19,-29,SILVER);v.box(21,19,-31,33,19,-30,BLUEICE)
    v.box(25,18,-28,29,23,-28,AIR)
    for cx in (22,27,32):
        arch(v,cx,19,-32,2,6,1,SILVER,BLUEICE);v.box(cx-2,19,-30,cx+2,23,-29,AIR)
        for dx in (-3,3):
            v.box(cx+dx-1,17,-33,cx+dx+1,17,-28,BLUEICE);v.box(cx+dx-2,18,-32,cx+dx+2,23,-29,SILVER);v.box(cx+dx-1,24,-32,cx+dx+1,24,-29,CUT)
    for z,peak in ((-26,33),(-19,30),(-12,35)):
        v.box(37,15,z-2,38,21,z+2,BLUEICE);v.box(38,18,z-3,40,25,z+3,SILVER)
        for rise in range(5):v.box(40,26+rise,z-5+rise,40,26+rise,z+5-rise,BLUEICE if rise%2 else FROST)
        pillar(v,41,z,16,peak,COLUMN,SILVER);v.set(41,peak+1,z,GOLD if peak==35 else GLASSICE)
    v.box(22,20,-28,24,20,-26,SPRUCE);v.box(31,20,-28,33,20,-26,BOOK)
    for x in (23,32):v.set(x,21,-27,LIGHT)

def serpent(v):
    v.box(-11,14,-33,11,14,-30,CUT);v.box(-3,15,-30,3,20,-30,AIR)
    for x in (-9,0,9):
        arch(v,x,15,-32,4,11,1,IVORY,TEAL)
        for dx in (-5,5):
            v.box(x+dx-1,15,-33,x+dx+1,26,-29,PRISM);v.box(x+dx-2,16,-32,x+dx+2,16,-29,GOLD);v.box(x+dx-2,26,-32,x+dx+2,27,-29,TEAL)
        for y in (18,23):v.box(x-4,y,-33,x+4,y,-31,SLATE)
    supported_stair(v,5,15,8,15,1,2,3,CUT);v.box(8,2,13,23,2,17,IVORY);v.box(9,3,14,22,3,14,TEAL);v.box(9,3,16,22,3,16,TEAL)
    for x in (7,23):
        for z in (13,17):pillar(v,x,z,0,8,COLUMN,PRISM)
    for x in range(9,23,2):v.set(x,4,14,GOLD if x%4==1 else IVORY);v.set(x,4,16,GOLD if x%4==1 else IVORY)
    arch(v,15,4,15,6,7,1,PRISM,GOLD)
    for x in (7,23):v.octagon(x,15,9,9,3,TEAL,1);v.octagon(x,15,10,13,2,IVORY,1);v.set(x+2,14,15,LIGHT)
    v.goal("east canal observatory bridge",20,3,15)

def amber(v):
    # West wax registry, east apothecary, north survey, south herbarium.
    v.box(-11,27,-3,-7,27,3,CUT);v.box(-11,28,-3,-11,31,3,BRICK);v.box(-10,28,-3,-8,31,-3,BRICK);v.box(-10,28,3,-8,31,3,BRICK)
    v.box(-10,28,-2,-8,30,2,AIR);v.box(-8,28,-1,-7,30,1,AIR);v.box(-10,31,-3,-7,31,3,CUT);v.box(-11,32,-3,-7,32,3,GOLD)
    v.box(-10,28,0,-9,28,1,WOOD);v.set(-9,29,0,LIGHT);v.box(-11,28,-2,-10,28,-1,BOOK)
    v.box(7,27,-3,11,27,3,CUT);v.box(11,28,-3,11,31,3,BRICK);v.box(8,28,-3,10,31,-3,BRICK);v.box(8,28,3,10,31,3,BRICK)
    v.box(8,28,-2,10,30,2,AIR);v.box(7,28,-1,8,30,1,AIR)
    for rise in range(4):v.box(7+rise,32+rise,-3+rise,11-rise,32+rise,3-rise,COP)
    v.box(8,28,-2,9,28,-1,GARDEN);v.set(9,29,-1,FLOWER);v.box(10,28,1,11,29,2,BOOK)
    hexcell(v,0,-9,27,27,4,CUT,2);hexcell(v,0,-9,28,31,4,BRICK,2);hexcell(v,0,-9,28,30,2,AIR)
    v.box(-1,28,-9,1,28,-9,WOOD);v.set(0,29,-9,GOLD)
    for y,r in ((32,4),(33,3),(34,2),(35,1)):hexcell(v,0,-9,y,y,r,COP if y%2 else GOLD,0)
    v.box(-3,27,7,3,27,11,CUT);v.box(-3,28,7,-3,31,11,BRICK);v.box(3,28,7,3,31,11,BRICK);v.box(-2,28,8,2,30,10,AIR)
    for x in (-2,2):pillar(v,x,8,28,32,COLUMN,COP);v.box(x-1,28,10,x+1,28,11,GARDEN);v.set(x,29,10,FLOWER)
    v.box(-2,32,7,2,32,11,GOLD);v.box(-1,33,8,1,33,10,AMBER)

def obsidian(v):
    for y,r,inner,m in ((-4,36,34,CUT),(-3,36,34,SLATE),(-2,36,30,DARK),(-1,36,30,SLATE)):v.octagon(0,0,y,y,r,m,inner)
    for a in range(8):
        angle=a*math.pi/4;x=round(31*math.cos(angle));z=round(31*math.sin(angle));v.box(x-2,-1,z-2,x+2,5,z+2,IVORY if a%2 else COP);v.box(x-3,5,z-3,x+3,6,z+3,CUT)
    for x,z in ((-8,-7),(-8,7),(8,-7),(8,7)):v.box(x-2,15,z-1,x+2,15,z+1,WOOD);v.set(x,16,z,LIGHT);v.set(x-1,16,z,BOOK)
    for x,z in ((-10,-5),(10,-5),(-10,5),(10,5)):v.box(x-1,29,z-2,x+1,32,z+2,BOOK);v.box(x-2,28,z-3,x+2,28,z+3,COP)
    for x,z,m in ((-4,0,AMETHYST),(4,0,GOLD),( -4,-4,TEAL),(0,4,IVORY)):v.box(x,29,z,x,30,z,m)
    # The orrery is set flush into the third deck so it enriches the room
    # without blocking the axial stairs or the existing reading route.
    v.octagon(0,0,42,42,8,COP,7);v.octagon(0,0,42,42,6,PURPLE,5)
    for x,z in ((-10,-9),(10,-9),(-10,9),(10,9)):
        pillar(v,x,z,43,49,COLUMN,AMETHYST);v.set(x,50,z,GOLD)
