"""Pass31: lived-in bathing, toll, mine and hydraulic services."""
from __future__ import annotations
from architecture import *

def baths(v):
    # Staff treatment/staging bays are built into the reception loft's rear
    # wall, distinct from its long public counter and the geothermal pool.
    for z in (-7,-2,3):
        v.box(-25,11,z,-24,11,z+2,WOOD)
        v.box(-25,12,z,-25,14,z+2,BOOK if z==-7 else COPPER)
        v.set(-24,12,z+1,LIGHT if z==-2 else GOLD)
        v.box(-24,15,z-1,-21,15,z+3,CUT)
    # Private linen cupboards and a foot-wash basin occupy the far corner
    # away from the reception loft stair and named chest approach.
    v.box(-17,11,-8,-15,11,-5,CUT)
    v.box(-17,12,-8,-17,14,-5,WOOD)
    v.box(-16,12,-7,-15,13,-6,AMETHYST)
    v.box(-17,11,7,-14,11,9,PRISM)
    for x in (-17,-14):v.column(x,8,12,14,COLUMN)
    v.set(-15,12,8,LIGHT)

def viaduct(v):
    # Both toll halls receive distinct registrar stations, route boards and
    # lantern desks. The broad bridge centerline remains open for passage.
    for cx,side in ((-36,-1),(36,1)):
        for z in (-5,5):
            x=cx-side*5
            v.box(min(x,x+side*2),1,z-1,max(x,x+side*2),1,z+1,WOOD)
            v.box(x,2,z-1,x,4,z+1,BOOK if z<0 else CUT)
            v.set(x,5,z,GOLD if side<0 else LIGHT)
        x=cx+side*7
        v.box(x,2,-3,x,7,-3,SLATE)
        v.box(x-side,3,-2,x-side,6,1,AMETHYST)
        v.box(x-side,1,-2,x-side,2,1,SLATE)
        for z in (-1,0,1):v.set(x-side,4,z,TEAL if z==0 else GOLD)

def mining_city(v):
    # Residential lane: a shared miner's mess table, sleeping alcoves and
    # ore-lamp shelves, laid along the west wall clear of its mapped route.
    v.box(-34,-7,-15,-28,-7,-13,WOOD)
    for x in (-33,-31,-29):
        v.box(x,-6,-15,x,-5,-13,BOOK if x==-31 else COPPER)
        v.set(x,-4,-14,LIGHT if x==-31 else GOLD)
    for z in (-12,-8):
        v.box(-34,-7,z,-33,-7,z+2,CUT)
        v.box(-34,-6,z,-34,-4,z+2,WOOD)
        v.set(-33,-5,z+1,AMETHYST)
    # The east assay exchange gets a visibly separate specimen counter and
    # suspended crystal drawers, not more generic pillar repetition.
    v.box(27,-18,11,32,-18,13,WOOD)
    for z in (11,13):
        v.box(28,-17,z,31,-16,z,AMETHYST if z==11 else GOLD)
    for x in (27,32):
        v.column(x,12,-17,-14,COLUMN)
        v.set(x,-13,12,LIGHT)

def hydraulic(v):
    # Upper lockmaster/surveyor control lofts receive separate machinery
    # desks and plan cabinets. All detail is above basin level; water cells
    # and gate openings are untouched.
    for side in (-1,1):
        cx=side*48
        for z in (-1,3):
            x=cx-side*3
            v.box(min(x,x+side*2),8,z,max(x,x+side*2),8,z+2,WOOD)
            v.box(x,9,z,x,11,z+2,BOOK if side<0 else CUT)
            v.set(x+side,12,z+1,GOLD if side<0 else LIGHT)
        # Carved wheel motif against the outside wall distinguishes the two
        # roles: paired gauge plaques on west, compass rose on east.
        x=cx+side*7
        v.box(x,6,2,x,10,6,SLATE)
        for z in (3,5):v.box(x-side,7,z,x-side,9,z,COPPER if side<0 else TEAL)
        v.set(x-side,8,4,AMETHYST if side<0 else GOLD)
