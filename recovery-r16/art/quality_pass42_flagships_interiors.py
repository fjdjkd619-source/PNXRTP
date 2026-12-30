"""Pass42: differentiated inhabited interiors for four high-impact landmarks."""
from __future__ import annotations
from architecture import *
SPRUCE='spruce_planks';BLUEICE='blue_ice';AMBER='orange_stained_glass';PALE=IVORY;SILVER=IVORY;GLASSICE=ICE

def winter(v):
    # A true ceremonial ice portal, two nested pointed arches deep enough to
    # cast shadows, set immediately outside (never inside) the existing door.
    # Its broad landing is supported by the royal forecourt floor.
    v.box(-10,0,-9,10,0,-3,PALE)
    for z,half,top,stone,trim in ((-6,7,17,BLUEICE,SILVER),(-4,10,21,PALE,BLUEICE)):
        for side in (-1,1):
            x=side*half
            v.column(x,z,1,top-2,stone)
            v.box(x-1,top-2,z-1,x+1,top,z+1,trim)
        for x in range(-half+1,half):
            y=top-abs(x)//2
            v.box(x,y,z,x,y,z+1,trim if x%3 else stone)
            if abs(x)%2==0:v.set(x,y+1,z,ICE if x else LIGHT)
    # Ice-carved buttresses climb the two lateral keep faces and flare into
    # the planted glacier, with four actual recessed glass bays per wing.
    for side in (-1,1):
        for zc in (-25,-11):
            v.line((side*21,0,zc),(side*17,21,zc),BLUEICE,2)
            v.line((side*20,0,zc+3),(side*17,22,zc+3),SILVER,1)
            for y in (5,12,19,26):
                v.box(side*18,y,zc-3,side*18,y+1,zc+3,COPPER if y==19 else BLUEICE)
                v.box(side*19,y+1,zc-2,side*19,y+6,zc+2,GLASSICE)
                v.box(side*20,y+6,zc-3,side*20,y+6,zc+3,SILVER)
        # A snow-crystal emblem above each doorway-side bay gives the facade
        # a non-repeating heraldic mark rather than another copied cap.
        x=side*12
        v.column(x,-30,10,25,BLUEICE)
        for y in (12,16,20,24):v.box(x-2,y,-31,x+2,y,-30,SILVER if y%8 else GOLD)
        v.set(x,18,-32,AMETHYST);v.set(x,19,-32,LIGHT)
    # The royal gallery becomes a lived-in winter court: an elevated oath dais,
    # three named record stations and flank benches.  The central route to the
    # balcony/chest remains clear; furnishings sit against the side/back walls.
    v.box(-5,15,-26,5,15,-24,SPRUCE)
    v.box(-4,16,-26,4,18,-26,BLUE)
    v.box(-2,16,-28,2,16,-27,GOLD)
    v.box(-2,17,-28,2,20,-28,IVORY)
    v.set(0,20,-28,LIGHT)
    for side in (-1,1):
        x=side*12
        # Back-wall record cases are deliberately set at z=-26, away from
        # the eastern spiral route at x=10,z=-18.
        v.box(x-1,15,-28,x+1,19,-26,BOOK if side<0 else AMETHYST)
        v.box(x-side,15,-29,x-side,15,-25,SPRUCE)
        v.set(x-side,16,-27,GOLD if side<0 else LIGHT)
        # Service desk and warming basin, distinct on each side of the hall.
        v.box(side*7,15,-29,side*10,15,-27,SPRUCE)
        v.box(side*8,16,-29,side*9,17,-28,AMETHYST if side<0 else BLUE)
        v.set(side*8,18,-28,LIGHT)
    # Furnish the already-connected mezzanines without touching their clear
    # approach at z=5 or either lower-floor chest.
    for side in (-1,1):
        cx=side*29
        if side<0:
            # Frostwarden loft: bunks, weapon/coat racks and a beacon map.
            for x,z,mat in ((cx-5,10,SPRUCE),(cx+4,10,SPRUCE)):
                v.box(x,8,z,x+3,8,z+2,mat);v.box(x,9,z,x+3,9,z,BLUEICE)
            for z,mat in ((2,BLUE),(6,AMETHYST),(10,GOLD)):
                v.column(cx+5,z,9,13,WOOD);v.set(cx+5,14,z,mat)
            v.box(cx-2,8,10,cx+2,8,12,SPRUCE)
            v.box(cx-1,9,10,cx+1,10,10,BLUE)
        else:
            # Crystal scholars' room: chart table, lens stand and archive wall.
            v.box(cx-5,8,9,cx+5,8,11,SPRUCE)
            for x,mat in ((cx-3,BLUE),(cx,AMETHYST),(cx+3,GOLD)):
                v.set(x,9,10,mat);v.set(x,10,10,LIGHT if x==cx else IVORY)
            for z in (2,4,8,10,12):v.box(cx+5,8,z,cx+5,11,z,BOOK)
            pillar(v,cx-5,3,9,13,COLUMN,BLUEICE)
            v.set(cx-5,14,3,LIGHT)

def amber(v):
    # Turn the central queen's court into a functional hexagonal hall rather
    # than a hollow honey-colored cylinder.  Furniture is off the axial route
    # and preserves the exact royalty/chest anchors.
    for x,z in ((-9,-8),(9,-8),(-9,8),(9,8)):
        pillar(v,x,z,1,10,COLUMN,GOLD)
        v.set(x,11,z,LIGHT)
    # West wax registry: casting table, numbered drawers, heat basin.
    v.box(-31,1,-2,-27,1,2,WOOD)
    for z,mat in ((-2,GOLD),(0,AMBER),(2,COPPER)):
        v.box(-32,2,z,-32,4,z,mat);v.set(-32,5,z,LIGHT)
    v.octagon(-31,0,1,2,2,COPPER,1);v.octagon(-31,0,3,3,1,GOLD)
    # East apothecary: counter, distinct bottle-color niches, and cabinet.
    v.box(27,1,-3,31,1,1,WOOD)
    v.box(32,1,-2,32,1,0,WOOD)
    for z,mat in ((-2,BLUE),(-1,AMETHYST),(0,GOLD)):
        v.box(32,2,z,32,3,z,mat);v.set(32,4,z,LIGHT)
    v.box(31,1,3,33,1,5,WOOD);v.box(31,2,3,33,5,5,BRICK);v.box(32,2,4,32,4,4,AIR)
    # North survey cell and south herbarium are separate room types, with
    # small walk-in apertures kept on their original floor paths.
    v.box(-12,1,-29,-8,1,-25,WOOD)
    for x in (-11,-9):
        pillar(v,x,-27,2,6,COLUMN,GOLD);v.set(x,7,-27,LIGHT)
    v.box(-11,2,-28,-9,3,-26,BLUE)
    v.box(8,1,25,12,1,29,WOOD)
    for x,mat in ((9,LEAF),(10,LEAF2),(11,GARDEN)):
        v.set(x,2,27,mat);v.set(x,3,27,LIGHT if x==10 else GOLD)
    for side in (-1,1):
        # Two differing wall-gable profiles at existing cells replace a row
        # of repeated caps with a wax guild crown and a stepped apothecary roof.
        cx=side*25;cz=0
        v.box(cx-6,20,cz-12,cx+6,20,cz-10,COPPER if side<0 else PRISM)
        for rise in range(1,6):
            half=6-rise
            v.box(cx-half,20+rise,cz-12,cx+half,20+rise,cz-10,
                  GOLD if side<0 and rise%2 else AMBER if side<0 else TEAL if rise%2 else IVORY)
        v.set(cx,26,cz-11,LIGHT)
    # Six civic cells receive genuinely different roof identities: two
    # rounded guild lanterns, an astronomy cupola, a greenhouse ridge, a
    # garden pergola, and a narrow archive spire.  Each rests on its own
    # authored roof; no repeated scale/rotation copies.
    v.octagon(-25,0,33,33,6,COPPER)
    v.column(-25,0,30,33,COPPER)
    v.octagon(-25,0,34,37,4,AMBER,2)
    v.box(-28,38,0,-22,38,0,GOLD);v.set(-25,39,0,LIGHT)
    v.octagon(25,0,36,36,7,TEAL)
    v.column(25,0,33,36,COPPER)
    v.octagon(25,0,37,41,5,BLUE,3)
    for z in (-3,3):pillar(v,25,z,37,42,COLUMN,COPPER)
    v.octagon(-12,-22,43,43,6,COPPER,3)
    v.octagon(-12,-22,44,48,4,GOLD,2)
    for x in (-15,-12,-9):v.column(x,-22,44,48,IVORY)
    pillar(v,12,-22,39,47,COLUMN,TEAL)
    v.box(9,40,-25,15,40,-19,WOOD)
    for x in (10,12,14):
        pillar(v,x,-24,41,46,COLUMN,TEAL);v.set(x,47,-24,LIGHT)
    v.box(-18,30,19,-6,30,25,CUT)
    for x in (-17,-13,-9,-7):pillar(v,x,20,31,37,LOG,GOLD)
    v.box(-18,38,19,-6,38,25,LEAF2)
    v.octagon(12,22,34,34,5,COPPER)
    v.column(12,22,31,34,COPPER)
    for y,r,mat in ((35,4,TEAL),(36,3,IVORY),(37,2,GOLD),(38,1,LIGHT)):
        v.octagon(12,22,y,y,r,mat)

def obsidian(v):
    # Each existing deck gains a distinct scholarly function.  The stair
    # cores, central routes, and source chests stay clear; all pieces land on
    # authored floor plates rather than hanging in air.
    # Level 1's original axial route is kept clear; the elevated decks below
    # receive the new room furnishing.
    # Level 2: a compact Meridian Orrery is tucked into the north alcove,
    # beyond the central stair/chest route rather than spanning the room.
    for r,mat in ((4,COPPER),(3,TEAL),(2,AMETHYST)):
        v.octagon(0,-11,30,30,r,mat,max(1,r-1))
    for x,z,mat in ((-2,-13,BLUE),(2,-13,GOLD),(-2,-9,AMETHYST),(2,-9,TEAL)):
        v.box(x-1,29,z-1,x+1,29,z+1,CUT)
        pillar(v,x,z,30,33,COLUMN,mat);v.set(x,34,z,LIGHT)
    v.column(0,-11,31,36,AMETHYST);v.set(0,37,-11,LIGHT)
    # Level 3: inhabited translation lab, with bench, specimen cabinet,
    # multiple individual reading lamps and a high window-facing telescope.
    v.box(-7,43,-11,-3,43,-9,WOOD);v.box(-6,44,-11,-4,45,-11,BLUE)
    v.box(3,43,-11,7,43,-9,CUT)
    for x,mat in ((4,BOOK),(6,AMETHYST)):
        v.box(x,44,-11,x,47,-11,mat);v.set(x,48,-11,LIGHT)
    v.box(-7,43,9,-3,43,11,WOOD)
    v.column(-4,10,44,47,COPPER);v.set(-4,48,10,LIGHT)
    # Level 4: a celestial reading gallery with separated atlas table and
    # map cabinets; preserve the raised exterior reading bay approach.
    v.box(-6,57,-9,1,57,-7,WOOD)
    for x in (-5,-3,-1):
        v.box(x,58,-9,x,60,-9,BOOK)
    v.box(-8,57,4,-5,57,8,CUT)
    for z in (5,7):v.box(-8,58,z,-8,60,z,BOOK)

def cloudseed(v):
    # Functional seed-bank laboratory on the original upper nave: cold/warm
    # germination trays, labeled drawers and separate sorting bench.  The
    # axial path and named atlas/treasure coordinates are not overwritten.
    v.box(-8,20,-9,-4,20,-6,WOOD)
    for x,mat in ((-7,LEAF),( -5,LEAF2)):
        v.box(x,21,-9,x,22,-9,GLASS);v.set(x,23,-9,GOLD if x==-7 else AMETHYST)
    v.box(5,20,-10,9,20,-8,CUT)
    for x,mat in ((6,LEAF),(7,GARDEN),(8,LEAF2)):
        v.set(x,21,-9,mat);v.set(x,22,-9,LIGHT if x==7 else GOLD)
    # Drawers are deliberately arranged as one real cabinet, not a row of
    # floating labels; an aisle is left toward the existing spiral stair.
    v.box(-10,20,2,-9,25,7,WOOD)
    for y in (21,23,25):
        v.box(-9,y,3,-9,y,6,BOOK if y!=23 else COPPER)
        for z in (3,6):v.set(-8,y,z,GOLD if y==23 else LIGHT)
    v.box(7,20,2,10,20,5,WOOD)
    v.box(8,21,2,9,23,2,BLUE);v.set(8,24,2,LIGHT)
    # Upper library: paired inhabited desks, herbarium cases, and a distinct
    # map wall; leave the central ladder/stair landing around (0,35,3) open.
    v.box(-8,35,-6,-4,35,-4,WOOD);v.box(-7,36,-6,-5,37,-6,BOOK)
    v.box(4,35,-6,8,35,-4,WOOD)
    for x,mat in ((5,LEAF),(6,LEAF2),(7,GARDEN)):
        v.set(x,36,-6,mat);v.set(x,37,-6,LIGHT if x==6 else GOLD)
    for x in (-9,9):
        for z in (-5,0,5):
            v.box(x-1,35,z-1,x+1,35,z+1,WOOD)
            v.set(x,36,z,AMETHYST if z==0 else GOLD)
            v.box(x,37,z,x,39,z,BOOK)
    # Ceiling ribs visibly tie the seed-pod shell into the library floor,
    # while the original long stair remains unobstructed.
    for x in (-10,-7,7,10):
        pillar(v,x,8,39,43,COLUMN,LOG)
        v.set(x,44,8,LEAF2 if x<0 else LIGHT)
