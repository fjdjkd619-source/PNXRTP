"""Pass37: dry-space furnishing for reef, botanical, apiary and forge roots."""
from __future__ import annotations
from architecture import *
COP="cut_copper"
BLACK="blackstone"
def abyssal(v):
    # Tidemaster's dry vault: paired tide-record cabinets and a protected
    # seal console against the back wall. Center chest aisle stays open.
    for side in (-1,1):
        x=side*4
        v.box(x,-11,7,x,-11,15,SLATE)
        for z in (8,10,12,14):
            v.box(x,-10,z,x,-8,z,BOOK if side<0 else PRISM)
            v.set(x,-7,z,AMETHYST if z==10 else COP)
        v.column(x,15,-11,-8,COLUMN)
        v.box(x-side,-9,14,x-side,-7,14,ICE if side<0 else TEAL)
    v.box(-2,-11,15,2,-11,15,CUT)
    for x in (-1,0,1):
        v.set(x,-10,15,GOLD if x==0 else LIGHT)
    # Dry seawall observatory receives a true charting sight: an octagonal
    # brass pedestal, viewing slit and two map drawers, kept behind the path.
    v.box(13,8,-30,18,8,-28,SLATE)
    v.octagon(15,-29,9,12,2,COP)
    v.column(15,-29,13,16,COLUMN)
    v.octagon(15,-29,17,17,4,TEAL,3)
    v.line((15,17,-29),(15,17,-25),COP)
    v.set(15,18,-29,LIGHT)
    v.box(13,8,-26,17,8,-25,WOOD)
    v.box(14,9,-26,16,11,-26,BOOK)

def jade(v):
    # Upper bloom library: differentiated seed drawers and two raised
    # specimen planters at the perimeter, leaving the sacred center route.
    for side in (-1,1):
        x=side*5
        v.box(x-1,23,-4,x+1,23,-2,WOOD)
        for z,mat in ((-3,TEAL),(-2,AMETHYST),(-1,GOLD)):
            v.box(x,24,z,x,26,z,BOOK if mat!=GOLD else CUT)
            v.set(x,27,z,mat)
        v.box(x-side,23,4,x-side,23,6,GARDEN)
        for z in (4,6):v.column(x-side,z,24,27,COLUMN)
        v.column(x-side,5,23,28,COLUMN)
        v.set(x-side,29,5,LEAF2)
    # Deep pearl archive gets a dry specimen counter, labels and an inset
    # seed map on the north/east wall; no water blocks are introduced.
    v.box(24,-23,7,27,-23,9,CUT)
    for x,mat in ((24,AMETHYST),(25,TEAL),(26,GOLD)):
        v.box(x,-22,8,x,-20,8,BOOK if mat!=GOLD else COP)
        v.set(x,-19,8,mat)
    v.box(25,-23,14,28,-23,16,WOOD)
    for x in (26,27):v.column(x,14,-22,-20,COLUMN)
    v.box(26,-19,14,27,-19,16,WHITE)

def honeyveil(v):
    # Wax workshop: six cooling moulds, heated double press and a separate
    # packed-honey shelf. Surfaces are grounded on the existing shop floor.
    v.box(-18,2,0,-12,2,3,WOOD)
    v.box(-17,3,1,-13,3,2,COP)
    for x in (-17,-15,-13):
        for z in (0,3):
            v.box(x,4,z,x,6,z,'yellow_stained_glass' if z==0 else GOLD)
            v.set(x,7,z,LIGHT if x==-15 else COP)
    v.column(-18,1,2,7,COLUMN);v.column(-12,1,2,7,COLUMN)
    v.box(-18,8,1,-12,8,3,SLATE)
    # Herbal terrace gains an accessible potting counter and seedling rows
    # under the trellis, with its approach lane on the west kept clear.
    v.box(18,5,8,22,5,10,WOOD)
    for x,mat in ((19,GARDEN),(20,AMETHYST),(21,LEAF2)):
        v.box(x,6,8,x,7,10,mat)
        v.set(x,8,9,GOLD if x==20 else LIGHT)
    for x in (18,22):v.column(x,11,5,9,COLUMN)
    v.box(18,10,11,22,10,11,COP)
    v.box(20,11,11,20,13,11,TEAL)

def dawnforge(v):
    # Casting hall gets a staged sand mould and pour channel, plus a cooling
    # rack along its outer wall. Leave the chest and west-hall approach clear.
    v.box(-34,1,3,-30,1,7,BLACK)
    v.box(-33,2,4,-31,2,6,'sand')
    v.box(-33,3,5,-31,3,5,COP)
    for z in (4,6):v.column(-32,z,3,7,COP)
    v.box(-34,8,3,-30,8,7,SLATE)
    v.set(-32,9,5,LIGHT)
    # Guild shop receives a finished-object display and measured stock rack,
    # distinct from the western casting rig.
    v.box(29,1,3,33,1,6,WOOD)
    for x,mat in ((30,GOLD),(32,AMETHYST)):
        v.box(x,2,4,x,4,4,IVORY)
        v.set(x,5,4,mat)
    v.box(29,1,8,33,1,9,SLATE)
    for y in (2,3,4):v.box(29,y,8,33,y,8,BOOK if y==3 else COP)
    # Archive volumes are organized as sealed alloy specimens along the rear
    # wall; the one-block access line to the named chest remains untouched.
    for side in (-1,1):
        x=side*8
        for z,mat in ((-17,AMETHYST),(-15,COP),(-8,TEAL)):
            v.box(x,-7,z,x,-4,z+1,BOOK if side<0 else SLATE)
            v.set(x,-3,z,mat)
            v.set(x,-2,z,LIGHT if z==-15 else IVORY)
