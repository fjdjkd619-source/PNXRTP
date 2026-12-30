"""Major monumental entrances and carved civic spaces of two subterranean sites."""
from architecture import *
from architecture_study03 import supported_stair

def gloamvault(v):
    # The buried city has a recognisable monumental civic frontage cut
    # directly into the mountain, not a row of freestanding gate kiosks.
    for side in (-1,1):
        cx=side*30
        v.box(cx-9,0,-23,cx+9,0,-12,CUT)
        v.box(cx-9,1,-23,cx+9,14,-12,SLATE)
        v.box(cx-7,1,-21,cx+7,13,-13,AIR)
        v.box(cx-3,1,-23,cx+3,7,-21,AIR)
        arch(v,cx,1,-24,5,9,2,IVORY,COPPER)
        for x in (cx-8,cx+8):
            v.box(x-1,1,-25,x+1,12,-23,COLUMN)
            v.box(x-2,0,-26,x+2,1,-22,IVORY)
            v.box(x-2,13,-26,x+2,14,-22,COPPER)
        for x in (cx-5,cx+5):
            v.box(x-1,5,-23,x+1,10,-23,AMETHYST)
            v.box(x-2,4,-24,x+2,4,-22,IVORY)
            v.box(x-2,11,-24,x+2,11,-22,COPPER)
        v.box(cx-10,15,-24,cx+10,15,-11,CUT)
        # Bronze observatory dome versus a pointed civic archive crown.
        for y in range(16,23):
            r=max(2,round(8*(1-(y-16)/8)**(.5 if side<0 else 1.4)))
            v.octagon(cx,-17,y,y,r,TEAL if side<0 else SLATE,max(1,r-2))
            if y%2==0:v.octagon(cx,-17,y,y,r+1,COPPER,r)
        v.column(cx,-17,20,22,COPPER);v.box(cx-2,21,-19,cx+2,21,-15,COPPER)
        finial(v,cx,-17,22,AMETHYST)
        v.box(cx-6,7,-20,cx+6,7,-14,CUT)
        v.box(cx-6,8,-20,cx+6,12,-14,AIR)
        v.box(cx-6,1,-18,cx-3,3,-14,BOOK)
        v.box(cx+3,1,-18,cx+5,1,-15,WOOD);v.set(cx+4,2,-17,GOLD)
        v.box(cx-5,8,-19,cx-2,8,-16,WOOD);v.set(cx-3,9,-18,AMETHYST)
        supported_stair(v,cx+6,-14,cx+6,-21,0,7,1,CUT)
        v.box(cx+5,7,-21,cx+7,7,-19,CUT);v.box(cx+5,8,-21,cx+7,10,-19,AIR)
    # A true lower archive gallery is excavated into the south wall,
    # away from the shrine pools and guard chambers. Architectural ribs
    # and bookshelves leave an open three-wide central reading aisle.
    v.box(-8,-16,-5,8,-16,2,CUT)
    v.box(-8,-15,-5,8,-10,2,AIR)
    for x in (-7,7):
        for z in (-4,0):pillar(v,x,z,-15,-9,COLUMN,COPPER)
        v.box(x,-15,-3,x,-12,-1,BOOK)
    for z in (-5,2):arch(v,0,-15,z,5,5,1,IVORY,COPPER)
    v.box(-5,-15,-4,-3,-15,-2,WOOD);v.set(-4,-14,-3,BOOK)
    v.box(3,-15,-4,5,-15,-2,WOOD);v.set(4,-14,-3,AMETHYST)
    v.goal('Lower municipal carved reading chamber',0,-15,-2)

def umbral(v):
    # Broken basilica has a deeply layered axial entrance, flanking
    # buttresses and two unequal masonry chapels built into old foundations.
    for side in (-1,1):
        cx=side*9
        v.box(cx-4,0,-17,cx+4,0,-10,CUT)
        v.box(cx-4,1,-17,cx+4,12,-10,SLATE)
        v.box(cx-2,1,-15,cx+2,11,-12,AIR)
        v.box(cx-2,1,-17,cx+2,5,-15,AIR)
        arch(v,cx,1,-18,3,7,1,IVORY,AMETHYST)
        for x in (cx-4,cx+4):
            pillar(v,x,-18,1,13,COLUMN,IVORY)
            v.line((x,2,-22),(x,11,-18),SLATE,1)
        v.box(cx-2,7,-17,cx+2,10,-17,PURPLE)
        v.box(cx-3,6,-18,cx+3,6,-17,IVORY)
        v.box(cx-3,11,-18,cx+3,11,-17,IVORY)
        for y in range(13,18 if side<0 else 16):
            r=max(1,4-(y-13)//2)
            v.octagon(cx,-14,y,y,r,SLATE,max(0,r-1))
        v.box(cx-2,1,-13,cx+2,1,-12,WOOD);v.set(cx,2,-13,BOOK)
    for z in (-16,-14,-12):
        arch(v,0,1,z,4,11,1,IVORY,SLATE)
    # The three-storey ritual nave gets a genuine projecting clerestory:
    # paired stone ribs rising from the deep crypt and visible above it.
    for x in (-11,0):
        for z in (-12,-3):
            v.box(x-1,0,z-1,x+1,13,z+1,SLATE)
            pillar(v,x,z,1,14,COLUMN,IVORY)
            v.box(x-2,14,z-2,x+2,14,z+2,SLATE)
            v.set(x,15,z,AMETHYST)
    # A deep off-axis reliquary, in existing rock, with recessed tomb
    # bays and a separate central passage, not a flat wall decoration.
    v.box(-10,-26,-11,-1,-26,-4,CUT)
    for x in (-9,-2):
        v.box(x,-25,-10,x,-24,-8,SLATE)
        v.box(x-1,-23,-10,x+1,-23,-8,IVORY)
        v.set(x,-22,-9,AMETHYST)
    v.box(-7,-25,-10,-4,-25,-9,WOOD);v.set(-6,-24,-10,BOOK)
    v.goal('Sunken choir reliquary central aisle',-5,-25,-8)
    # Anchor the surviving keystones to the clerestory stonework.
    for x,z,h in ((-7,-12,16),(7,-12,15),(11,-12,15),(8,-11,15),(9,-11,15),(10,-11,15)):
        v.column(x,z,12,h,SLATE)
