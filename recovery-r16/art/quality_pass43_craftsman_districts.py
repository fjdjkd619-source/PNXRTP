"""Distinct inhabited craftsman districts: bell casting, winter horology, communal kitchen and botanical pharmacy."""
from architecture import *

def foundry(v):
    # Bronze mould rack, casting channels and material sorting bays sit on
    # the existing workshop floors.  No simulated lava or active machinery.
    for x,z in ((-25,-2),(-22,-2),(-17,-2)):
        v.box(x-1,1,z-1,x+1,1,z+1,SLATE);v.octagon(x,z,2,3,1,COPPER);v.set(x,4,z,GOLD)
    v.box(-26,1,14,-23,1,16,WOOD)
    for x in (-26,-24):v.column(x,15,2,4,BOOK);v.set(x,5,15,LIGHT)
    v.box(23,1,-2,26,2,1,BASALT);v.box(24,3,-1,25,3,0,COPPER)
    v.box(27,1,3,27,5,12,BRICK)
    for z in (4,7,10):v.box(26,2,z,26,3,z,SLATE);v.set(26,4,z,LIGHT)
    # Deep wing roof ribs and brass lintels carried by existing masonry.
    for x,h in ((-30,13),(30,10)):
        for z in (-3,5,13):
            v.box(x-1,0,z-2,x+1,1,z+2,SLATE);pillar(v,x,z,1,h+1,COLUMN,COPPER)
            v.box(x-2,h,z-1,x+2,h,z+1,COPPER)
    # Founder's ledger station in the planted forecourt.
    v.box(3,0,-18,6,0,-14,CUT);v.box(5,1,-16,6,1,-14,WOOD);v.set(6,2,-14,BOOK)

def clockmarket(v):
    # Separate horologist calibration desk and winter textile shop.
    v.box(-29,1,-8,-25,1,-6,WOOD)
    for x,mat in ((-29,COPPER),(-27,GOLD),(-25,AMETHYST)):
        v.set(x,2,-8,mat);v.set(x,3,-8,LIGHT)
    v.box(25,1,-8,29,1,-6,WOOD)
    for x,mat in ((25,BLUE),(27,TEAL),(29,BRICK)):v.box(x,2,-8,x,3,-8,mat)
    v.box(-30,9,-8,-26,9,-6,WOOD);v.box(-29,10,-8,-27,11,-8,COPPER)
    v.box(26,9,-8,30,9,-6,WOOD);v.box(27,10,-8,29,12,-8,BOOK)
    # Tower corner copper brackets and steeply carved street awnings, with
    # supports at the outer edges of existing workshop walls.
    for cx in (-23,23):
        for dx in (-7,7):pillar(v,cx+dx,16,1,8,LOG,CUT)
        for dx in range(-8,9):
            h=8+round(3*(1-abs(dx)/8));v.box(cx+dx,h,15,cx+dx,h,17,SLATE if cx<0 else COPPER)
            v.box(cx+dx,h,15,cx+dx,h+1,15,IVORY)

def feast(v):
    # Warm bakehouse equipment and sections for provisioning, serving and
    # pantry storage.  No live furnace claims or unsupported block states.
    for x in (-28,-25):
        v.box(x-1,1,3,x+1,3,5,BRICK);v.set(x,2,5,SLATE);v.set(x,4,4,COPPER)
    v.box(-29,1,11,-26,1,14,WOOD)
    for x in (-28,-26):v.set(x,2,13,GOLD);v.set(x,3,13,LIGHT)
    v.box(26,1,3,29,1,5,WOOD);v.box(27,2,3,29,4,3,BOOK)
    for x in (24,27):v.box(x,1,11,x+1,1,14,WOOD);v.set(x,2,14,BRICK)
    # Feast-hall serving sideboards support cutaway readability.
    for side in (-1,1):
        x=side*14
        v.box(x,1,-18,x,1,-13,WOOD)
        for z in (-17,-15,-13):v.set(x,2,z,GOLD if side<0 else COPPER)
        v.box(x,1,-6,x,1,-3,WOOD);v.set(x,2,-4,BOOK)

def pharmacy(v):
    # Supplier drying racks and draught laboratory dispensary.  Contents are
    # static architectural representations; exact original loot untouched.
    v.box(-22,1,-15,-18,1,-13,WOOD)
    for x,mat in ((-22,LEAF),(-20,LEAF2),(-18,GARDEN)):
        v.box(x,2,-15,x,4,-15,mat);v.set(x,5,-15,LOG)
    v.box(20,1,-15,22,1,-10,CUT)
    for z,mat in ((-15,BLUE),(-13,AMETHYST),(-11,CYAN)):
        v.set(22,2,z,mat);v.set(22,3,z,LIGHT)
    v.box(19,1,-2,22,1,0,WOOD);v.box(20,2,-2,22,5,-2,BOOK)
    # Apothecary upper gallery is a distinct botanist's specimen room.
    v.box(-2,10,14,2,10,16,WOOD)
    for x,mat in ((-2,LEAF), (0,AMETHYST),(2,LEAF2)):v.set(x,11,16,mat);v.set(x,12,16,LIGHT)
