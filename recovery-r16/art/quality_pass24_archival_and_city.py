"""Pass24 architecture overlays."""
from __future__ import annotations
from architecture import *
from architecture_study03 import supported_stair
FROST="packed_ice"; BLUEICE="blue_ice"; PALE="calcite"
SILVER="smooth_quartz"; GLASSICE="light_blue_stained_glass"; SPRUCE="spruce_planks"
COP="oxidized_copper"; AMBER="orange_stained_glass"

def hexcell(v,cx,cz,y0,y1,r,m,inner=0):
    for x in range(cx-r,cx+r+1):
        for z in range(cz-r,cz+r+1):
            a=abs(x-cx);b=abs(z-cz)
            if a<=r and b<=round(r*.866) and a+b*.577<=r:
                if not inner or a>inner or b>round(inner*.866) or a+b*.577>inner:
                    v.box(x,y0,z,x,y1,z,m)


def winter(v):
    # A true side wing extends the palace into the eastern glacier shoulder.
    v.box(18,14,-28,36,14,-9,SILVER)
    v.box(19,15,-28,36,27,-9,PALE)
    v.box(20,15,-27,35,25,-10,AIR)
    # Door cuts a deliberate connection from the upper throne gallery.
    v.box(16,15,-22,20,19,-19,AIR)
    # Distinct observatory bays, dark reveals and projecting ice-pillar frames.
    for x in (22,28,34):
        v.box(x-1,18,-28,x+1,23,-28,GLASSICE)
        v.box(x-2,17,-29,x+2,17,-27,BLUEICE)
        v.box(x-2,24,-29,x+2,24,-27,SILVER)
        for dx in (-2,2):pillar(v,x+dx,-28,15,27,COLUMN,BLUEICE)
    for z in (-25,-19,-13):
        pillar(v,36,z,15,27,COLUMN,BLUEICE)
        v.box(36,18,z-1,36,23,z+1,GLASSICE)
        v.box(35,17,z-2,37,17,z+2,SILVER)
        v.box(35,24,z-2,37,24,z+2,CUT)
    # Chart room, herb cabinet and a readable north compass.
    v.box(22,15,-24,24,15,-22,SPRUCE);v.set(23,16,-23,GOLD)
    for x in (29,31,33):
        v.box(x,15,-24,x,20,-23,BOOK);v.box(x-1,21,-24,x+1,21,-23,AMETHYST)
    v.box(26,15,-16,32,15,-13,BLUEICE)
    for x,z in ((27,-15),(31,-15),(27,-14),(31,-14)):
        v.set(x,16,z,LEAF2 if (x+z)%2 else FLOWER)
    v.octagon(27,-20,15,15,3,SILVER);v.octagon(27,-20,16,16,2,BLUEICE);v.set(27,17,-20,LIGHT)
    # Three-course eaves, ribbed side corbels and unequal crown roof.
    for y,material in ((26,SILVER),(27,BLUEICE),(28,PALE)):v.box(18,y,-29,36,y,-8,material)
    for rise in range(7):
        half=9-rise
        v.box(19,29+rise,-19-half,35,29+rise,-19+half,FROST if rise<2 else BLUEICE if rise<5 else SILVER)
    for x in (20,34):v.column(x,-19,15,29,COLUMN);v.set(x,36,-19,GOLD)


def serpent(v):
    # Watchhouse set into the east curtain, with chamber and signal gallery.
    v.box(29,1,18,41,1,30,CUT);v.box(30,2,18,40,22,30,PRISM)
    v.box(32,2,20,38,20,28,AIR);v.box(29,2,22,33,7,26,AIR)
    for x,z in ((30,18),(40,18),(30,30),(40,30)):pillar(v,x,z,2,24,COLUMN,TEAL)
    for z in (21,24,27):
        v.box(40,9,z-1,40,15,z+1,ICE)
        v.box(39,8,z-2,41,8,z+2,GOLD);v.box(39,16,z-2,41,16,z+2,IVORY)
    v.box(31,11,20,39,11,28,CUT);v.box(32,12,21,38,12,27,WOOD)
    v.box(34,13,22,36,13,26,BOOK)
    for y,mat in ((22,IVORY),(24,TEAL)):v.box(29,y,18,41,y,30,mat)
    v.octagon(35,24,25,30,5,CUT,3)
    for y in range(31,38):
        r=max(1,5-(y-31));v.octagon(35,24,y,y,r,TEAL if y%2 else IVORY,max(0,r-2))
    finial(v,35,24,38,GOLD)
    # Inlaid relief on east canal quay; all water cells/crossings untouched.
    for z in (2,7,12,17):
        v.box(17,3,z-1,19,3,z+1,CUT);v.box(18,4,z,18,6,z,AMETHYST if z%2 else GOLD)
        v.box(17,2,z-2,19,2,z+2,IVORY)


def amber_hive(v):
    # Queen's registry ring inside open central citadel; keep the well open.
    hexcell(v,0,0,25,25,11,CUT,7);hexcell(v,0,0,26,26,10,SPRUCE,7)
    supported_stair(v,10,-8,10,-2,19,25,3,CUT)
    v.box(9,19,-8,11,19,-2,CUT);v.box(9,20,-8,11,23,-2,AIR)
    # Four unique upper professions: wax records, glass lamps, herbarium,
    # royal seal counter. Stations are placed on separate ring quadrants.
    v.box(-10,27,-3,-8,27,3,WOOD)
    for z in (-2,0,2):v.set(-9,28,z,BOOK if z else GOLD)
    v.box(-3,27,-10,3,27,-8,COP)
    for x in (-2,0,2):v.set(x,28,-9,AMBER if x else LIGHT)
    v.box(-3,27,8,3,27,10,GARDEN)
    for x in (-2,0,2):v.set(x,28,9,FLOWER if x else LEAF2)
    v.box(8,27,-3,10,27,3,SPRUCE)
    for z in (-2,0,2):v.set(9,28,z,GOLD if z else AMETHYST)
    for x,z in ((-10,-9),(10,-9),(-10,9),(10,9)):
        pillar(v,x,z,26,31,COLUMN);v.set(x,32,z,LIGHT)


def obsidian(v):
    # Four reading chambers articulate existing decks without blocking the
    # axial stair inside radius five.
    v.box(-12,14,-3,-7,14,3,CUT);v.box(-12,15,-3,-12,19,3,BOOK)
    for z in (-2,0,2):
        v.box(-10,15,z,-9,15,z,WOOD);v.set(-10,16,z,LIGHT if z==0 else GOLD)
    v.box(-3,28,-12,3,28,-7,CUT);mosaic(v,0,-10,29,2,CUT,AMETHYST)
    for x in (-2,0,2):
        v.box(x,29,-12,x,33,-12,BOOK if x!=0 else PURPLE);v.set(x,34,-12,GOLD)
    v.box(7,42,-3,12,42,3,CUT)
    for x in (8,10,12):v.box(x,43,-3,x,47,3,BOOK)
    v.box(7,43,-1,7,46,1,AMETHYST);v.set(7,47,0,LIGHT)
    v.box(-3,56,7,3,56,12,CUT)
    for x in (-3,3):pillar(v,x,9,57,63,COLUMN,COP);v.set(x,64,9,GOLD)
    v.box(-2,57,11,2,57,11,WOOD)
    for x in (-2,0,2):v.set(x,58,11,BOOK if x else AMETHYST)
    v.box(-2,57,7,2,57,7,CUT)
    v.box(-2,58,7,2,61,7,BOOK);v.box(-4,64,7,4,64,12,IVORY)
    v.goal("translation loft reading table",0,57,9)
