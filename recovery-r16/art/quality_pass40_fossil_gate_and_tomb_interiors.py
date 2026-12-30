"""Pass40: individualized fossil, gate-watch and royal-crypt interiors."""
from __future__ import annotations
from architecture import *
COP='cut_copper'

def ammonite(v):
    stone='polished_diorite';fossil='smooth_sandstone';band='orange_terracotta'
    # West restoration lecture gets a real paleontologist's bench suite:
    # separate measuring table, specimen drawers and backlit mineral crosscuts.
    v.box(-26,1,1,-22,1,5,WOOD)
    v.box(-25,2,1,-23,2,5,COP)
    for z,mat in ((1,'orange_terracotta'),(3,BLUE),(5,AMETHYST)):
        v.box(-28,2,z,-28,5,z,mat);v.set(-28,6,z,LIGHT)
    for x in (-27,-23):
        v.column(x,0,1,7,COLUMN);v.box(x-1,8,0,x+1,8,1,band)
    # Three ribs read as shell cross-sections, each attached to the gallery's
    # western wall rather than floating specimen props.
    for z,mat in ((-3,stone),(2,band),(7,fossil)):
        v.box(-28,7,z-1,-27,10,z+1,mat)
        v.box(-29,8,z-1,-29,9,z+1,COPPER)
    v.box(-28,10,-4,-27,10,8,band)
    # A narrow curator's loft above the lecture room is a tiered archive nook.
    v.box(-27,11,-5,-22,11,7,WOOD)
    for z in (-4,-1,2,5):
        v.box(-27,12,z,-25,14,z+1,BOOK);v.set(-24,12,z,LIGHT)
    v.goal('restoration instrument bench',-16,1,10)

def blackglass(v):
    # The crown chamber is now a used war-room, not an empty roof box. Keep
    # the central route clear while adding an independent west map station,
    # east armory rack and high signal-glass panels.
    v.box(-13,22,-1,-9,22,3,WOOD);v.box(-12,23,-1,-10,23,3,SLATE)
    for x,z,mat in ((-12,0,BLUE),(-11,0,AMETHYST),(-10,0,GOLD),(-12,2,CYAN),(-10,2,TEAL)):
        v.set(x,24,z,mat)
    v.box(-14,22,4,-9,22,5,COPPER)
    for x in (-14,-9):v.column(x,5,23,27,COLUMN)
    # East wall weapon/route racks are mirrored in geometry but not use:
    # angled arms show spare shields and two high signal-lantern cradles.
    for z,mat in ((-3,COPPER),(0,AMETHYST),(3,SLATE)):
        v.box(9,22,z,13,22,z,WOOD);v.box(10,23,z,12,25,z,mat)
        v.column(14,z,22,26,COPPER)
    v.box(9,22,4,14,22,5,DARK)
    for x in (10,13):v.column(x,5,23,26,COLUMN)
    for x,mat in ((-5,BLUE),(5,CYAN)):
        v.box(x-1,27,6,x+1,29,6,mat);v.box(x-2,30,6,x+2,30,6,COPPER)
        v.set(x,31,6,LIGHT)

def scarab(v):
    # The deep burial hall gains two occupied side chapels with distinct
    # purposes: west inscription chamber, east offering alcove. The central
    # walk remains open to the existing royal-tomb and chest routes.
    for side,accent in ((-1,AMETHYST),(1,BLUE)):
        cx=side*9
        v.box(cx-3,-19,18,cx+3,-19,23,SLATE)
        v.box(cx-2,-18,18,cx+2,-18,22,WOOD)
        v.box(cx-2,-17,19,cx+2,-17,21,accent)
        v.set(cx,-16,20,GOLD if side<0 else LIGHT)
        for z in (16,24):
            pillar(v,cx+side*3,z,-18,-12,COLUMN,GOLD)
            v.box(cx+side*3-1,-12,z-1,cx+side*3+1,-12,z+1,COPPER)
        # Wall niches, ribbed lintels and colored funerary inscriptions.
        v.box(cx-side*5,-17,18,cx-side*5,-14,23,SLATE)
        for z in (19,21):v.set(cx-side*5,-16,z,accent)
        v.box(cx-side*5,-13,17,cx-side*5,-13,24,GOLD)
    v.box(-13,-12,25,13,-12,26,CUT)
    for x in (-10,-6,6,10):
        v.column(x,25,-18,-13,COLUMN)
        v.set(x,-16,25,GOLD if x<0 else TEAL)
