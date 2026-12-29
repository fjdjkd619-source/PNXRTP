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
    v=Voxels(radius=42,low=-13,high=40)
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
    v.goal('archive entrance',0,1,33)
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
