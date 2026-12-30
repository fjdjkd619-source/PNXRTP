"""Pass35: useful rooms and instruments in four untouched landmark roots."""
from __future__ import annotations
from architecture import *
BRONZE="cut_copper"
BLACK="polished_blackstone_bricks"

def stormglass(v):
    # Meridian deck's west wing becomes a practical observatory control room:
    # a raised star-chart table, six folio bays, and an armillary model.
    # Keep the central north/south route and named telescope/cache approaches.
    v.box(-19,45,-8,-11,45,2,SLATE)
    v.box(-18,46,-7,-12,46,1,WOOD)
    for x,z,mat in ((-17,-6,AMETHYST),(-13,-6,CYAN),(-17,0,GOLD),(-13,0,TEAL)):
        v.box(x,46,z,x,49,z,BOOK if mat in (AMETHYST,GOLD) else CUT)
        v.set(x,50,z,LIGHT if mat==CYAN else mat)
    v.box(-10,45,-5,-9,45,-1,COPPER)
    for y in (46,48,50):
        v.octagon(-9,-3,y,y,2,BRONZE if y!=48 else GOLD,1)
    v.column(-9,-3,46,50,COLUMN)
    for y in (48,50):v.set(-9,y,-2,COPPER)
    # A separate east instrument bench has a brass sighting rail and two
    # prism calibrators rather than copied bookcases.
    v.box(11,45,-8,19,45,-5,BLACK)
    v.box(12,46,-7,18,46,-6,COPPER)
    for x,mat in ((13,CYAN),(16,AMETHYST),(18,GOLD)):
        v.column(x,-6,47,50,mat)
        v.set(x,51,-6,LIGHT)
    for z in (-10,4):
        v.box(-18,46,z,-14,46,z,IVORY)
        v.box(-17,47,z,-15,49,z,BLUE)
        v.box(-18,50,z,-14,50,z,CUT)
    # The two reading niches sit on grounded plinths, not floating props.
    v.column(-16,4,44,46,COLUMN)
    v.column(-9,-3,44,46,COLUMN)

def heliodor(v):
    # West upper atelier gets distinct glass-blowing work stations: annealing
    # trough, colored-pane racks and a raised tool counter, all off its entry.
    v.box(-32,15,-5,-29,15,5,BLACK)
    v.box(-31,16,-4,-30,16,4,COPPER)
    for z,mat in ((-3,'orange_stained_glass'),(-1,CYAN),(1,AMETHYST),(3,ICE)):
        v.box(-35,15,z,-33,15,z,WOOD)
        v.box(-34,16,z,-34,19,z,mat)
        v.set(-34,20,z,GOLD if z==1 else LIGHT)
    v.box(-24,15,-6,-21,15,4,WOOD)
    for x in (-23,-21):v.column(x,-5,16,18,COLUMN)
    v.box(-25,19,-6,-20,19,4,COPPER)
    # East navigators' room is not a mirrored workshop: table, wall map grid,
    # chart drawers and a telescope plinth make its purpose legible.
    v.box(21,15,-5,31,15,-2,WOOD)
    v.box(22,16,-4,30,16,-3,BLUE)
    for x in (23,26,29):
        for z in (-8,-7):v.box(x,16,z,x+1,19,z,BOOK if x==26 else CUT)
    for x in (24,27,30):v.set(x,20,-7,AMETHYST if x==27 else GOLD)
    v.box(21,15,4,25,15,7,COPPER)
    for x in (22,24):v.column(x,5,16,20,COLUMN)
    v.set(23,21,5,LIGHT)

def coral(v):
    # Fisheries arm: a sheltered weighing counter and hanging drying lines,
    # with a clear 3-block market aisle. These are not repeated chest props.
    for x in (-21,-19,-17):
        v.column(x,-9,2,6,LOG)
        v.box(x-1,6,-10,x+1,6,-8,TEAL)
    v.box(-23,1,-12,-17,1,-11,WOOD)
    v.box(-22,2,-12,-18,3,-12,COPPER)
    v.set(-20,4,-12,LANTERN)
    for x in (-22,-18):v.column(x,-14,1,5,COLUMN)
    v.box(-22,6,-15,-18,6,-13,CUT)
    # Dockmaster arm: carved signal table, three route markers, a sheltered
    # brass bell frame, and a logbook rack separate it from the fish market.
    v.box(18,1,-12,22,1,-8,SLATE)
    for x,z,mat in ((19,-11,TEAL),(21,-11,GOLD),(20,-9,AMETHYST)):
        v.set(x,2,z,mat);v.set(x,3,z,LIGHT if mat==GOLD else IVORY)
    v.box(19,1,-15,21,1,-13,WOOD)
    for x in (18,22):v.column(x,-14,1,8,COLUMN)
    v.box(18,9,-15,22,9,-13,COPPER)
    v.set(20,10,-14,LANTERN)
    v.box(19,1,-5,21,1,-3,BOOK)
    for y in (2,3):v.box(19,y,-5,21,y,-5,CUT)

def marigold(v):
    # Upper keeper's lodge: a real maintenance desk with sluice controls,
    # ceramic channel markers, and a separate dry ledger alcove.
    v.box(-30,1,2,-24,1,4,WOOD)
    v.box(-29,2,2,-25,2,4,COPPER)
    for x,z,mat in ((-28,3,TEAL),(-26,3,GOLD),(-27,2,AMETHYST)):
        v.set(x,3,z,mat);v.set(x,4,z,LIGHT if mat==GOLD else IVORY)
    v.box(-31,1,7,-24,1,8,SLATE)
    for x in (-30,-27,-25):
        v.box(x,2,7,x,4,7,BOOK if x==-27 else CUT)
        v.set(x,5,7,AMETHYST if x==-27 else GOLD)
    # A small reading loggia under the upper viewing lodge's east eave: paired
    # benches, a broad folio stand, and three high colored clerestory panels.
    v.box(24,1,-5,26,1,-4,WOOD);v.box(30,1,-5,32,1,-4,WOOD)
    v.box(27,1,-4,29,1,-3,CUT)
    v.box(27,2,-4,29,3,-3,BOOK)
    for x,mat in ((25,TEAL),(28,GOLD),(31,AMETHYST)):
        v.column(x,-12,4,7,COLUMN)
        v.box(x,5,-12,x,6,-12,mat)
        v.set(x,7,-12,LIGHT)

