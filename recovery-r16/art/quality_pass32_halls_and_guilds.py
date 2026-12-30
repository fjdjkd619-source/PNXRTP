"""Pass32: distinct lived-in chambers within four monumental halls."""
from __future__ import annotations
from architecture import *

def mycelial(v):
    # Lower research chamber: a stepped fungal specimen table, separate
    # reagent benches and vaulted shelf niches. Keep the central approach
    # to the hidden-codex chest open at floor height.
    v.box(-18,-23,15,-10,-23,19,WOOD)
    for x in (-17,-14,-11):
        v.box(x,-22,16,x,-20,18,AMETHYST if x==-14 else COPPER)
        v.set(x,-19,17,LIGHT if x==-14 else GOLD)
    v.box(-5,-23,18,5,-23,20,CUT)
    v.box(-4,-22,18,4,-21,20,PRISM)
    for x in (-3,0,3):
        v.column(x,19,-20,-17,AMETHYST if x==0 else LOG)
        v.set(x,-16,19,LIGHT)
    # Distillery's west wall receives a hooded copper still and a service
    # counter; shelves are inset behind, not across the stair landing.
    v.box(-23,-11,15,-17,-11,17,WOOD)
    v.box(-22,-10,15,-18,-8,17,COPPER)
    v.box(-21,-7,16,-19,-7,16,AMETHYST)
    for x in (-24,-16):
        v.box(x,-11,12,x,-8,13,BOOK);v.set(x,-7,12,GOLD)
    # Five low, open vault ribs make the lower lab read as a constructed
    # civic hall instead of a bare excavated box; lamps are recessed between
    # the ribs and the central route stays open.
    for x in (-20,-10,0,10,20):
        for z in (3,20):v.column(x,z,-23,-16,COLUMN)
        v.box(x,-15,4,x,-15,19,AMETHYST if x==0 else WOOD)
        v.set(x,-16,11,LIGHT)
    # A set of three graduated spore presses in a side bay gives the
    # subterranean craft hall distinct working stations and storage.
    for x,z,mat in ((12,14,COPPER),(17,14,AMETHYST),(22,14,PRISM)):
        v.box(x,-23,z,x+3,-23,z+3,WOOD)
        v.box(x+1,-22,z+1,x+2,-20,z+2,mat)
        v.box(x,-19,z,x+3,-19,z+3,CUT)
        v.set(x+1,-18,z+1,LIGHT)

def elephant(v):
    # Belly gallery becomes a ceremonial route through the elephant's
    # hollow body: inset side niches, paired relief ribs and a clear aisle.
    for side in (-1,1):
        x=side*8
        for z in (-10,-2,6,12):
            v.box(x,20,z-1,x,23,z+1,IVORY)
            v.box(x-side,21,z,x-side,22,z,CUT)
            v.set(x-side,22,z,GOLD if z in (-10,12) else TEAL)
        v.box(side*6,20,-7,side*9,20,-4,WOOD)
        v.box(side*7,21,-6,side*8,22,-5,BOOK if side<0 else AMETHYST)
    # A raised genealogy lectern sits in the rear alcove, distinct from the
    # main floor's processional line and from the buried royal chest.
    v.box(-4,-7,-9,4,-7,-7,CUT)
    v.box(-3,-6,-9,3,-5,-8,WOOD)
    for x in (-3,0,3):
        v.column(x,-10,-6,-4,COLUMN)
        v.set(x,-3,-10,LIGHT)
    # Inlaid processional floor: a medallion and paired bands are flush with
    # the original slab so the avenue and all chest approaches remain usable.
    for z in range(-9,20):
        for x in range(-5,6):
            if abs(x)==4:v.set(x,0,z,GOLD if z%4==0 else TEAL)
            elif abs(x)<=2 and z%6 in (0,1):v.set(x,0,z,IVORY if (x+z)%2 else CUT)
    # The howdah's top landing gets carved balustrades and four corner
    # lantern piers; none cross the royal canopy approach at its center.
    for x in (-11,11):
        for z in (-8,8):
            v.column(x,z,44,47,COLUMN)
            v.set(x,48,z,GOLD)
        for z in range(-7,8,2):v.set(x,45,z,TEAL)

def northwind(v):
    # Jarl's saga bay is furnished as a raised story circle: semicircular
    # carved benches face a lectern and a rune-inlaid hearth, not more tables.
    for x,z in ((-14,3),(-11,6),(-6,8),(0,9),(6,8),(11,6),(14,3)):
        v.box(x,15,z,x+2,15,z+1,WOOD)
        v.box(x,16,z,x+2,17,z,ICE if x%2 else COPPER)
    v.box(-3,15,-9,3,15,-6,CUT)
    v.box(-2,16,-8,2,18,-7,BOOK)
    v.set(0,19,-7,GOLD)
    # The west roof-side guild gets a proper shipwright's loft rack with
    # separated hull ribs and a suspended keel model above its work table.
    v.box(-31,8,21,-21,8,23,WOOD)
    for x in (-30,-27,-24,-21):
        v.column(x,22,9,13,LOG)
        v.set(x,14,22,COPPER)
        v.box(x-1,14,21,x+1,14,23,ICE)
    v.line((-30,15,22),(-22,18,22),COPPER,1)
    v.box(-28,9,21,-24,9,23,WOOD)
    # A row of shield-and-oar niches under the great roof gives the feast
    # hall a specific saga-gallery identity instead of repeating tables.
    for x in (-22,-14,-6,6,14,22):
        v.box(x-2,7,9,x+2,11,9,WOOD)
        v.box(x-1,8,8,x+1,10,8,COPPER if x<0 else ICE)
        v.set(x,11,8,GOLD)
        v.line((x,12,8),(x,14,7),LOG,1)
    # Distinct north workshop fixtures: a two-bay tool bench, carved keel
    # templates and a loft shelf; the shipwright entry remains clear.
    for x in (20,24,28,32):
        v.box(x,1,-11,x+1,1,-9,WOOD)
        v.box(x,2,-11,x+1,4,-10,COPPER if x%2==0 else BOOK)
        v.set(x,5,-10,LIGHT)
    v.box(21,6,-12,31,6,-12,SLATE)
    for x in (22,26,30):v.set(x,7,-12,ICE)

def geode(v):
    # Faculty lecture rotunda: individualized crystal lecterns sit in the
    # lateral alcoves, leaving the central route to the high faculty chamber
    # completely clear.
    for x,z,mat in ((-8,-4,AMETHYST),(10,-4,TEAL),(-6,1,PURPLE),(6,1,CYAN),(-4,-14,AMETHYST),(4,-14,TEAL)):
        v.box(x-1,15,z-1,x+1,15,z+1,WOOD)
        v.column(x,z,16,19,mat)
        v.set(x,20,z,GOLD)
        v.box(x-2,21,z-1,x+2,21,z+1,IVORY)
    # Thin, staggered crystal ribs rise to the vaulted ceiling in side bays,
    # with a contrasting band at every third course; no new supports cross
    # the central faculty route.
    for side in (-1,1):
        for z in (-24,-18,-12,-6,0):
            x=side*12
            v.line((x,16,z),(x+side*2,22,z),AMETHYST,1)
            v.set(x+side*2,23,z,WHITE)
    # Two real teaching suites receive separate lectern rows, specimen
    # plinths and wall cabinets. Existing marked classroom entry tiles are
    # left untouched; all fixtures sit behind the entry clear zone.
    for side in (-1,1):
        cx=side*27
        for z in (-11,-4,3):
            for dx in (-8,8):
                x=cx+dx
                v.box(x-1,1,z,x+1,1,z+2,WOOD)
                v.box(x,2,z+1,x,3,z+1,BOOK if side<0 else AMETHYST)
                v.set(x,4,z+1,GOLD if dx==0 else LIGHT)
        for z in (-13,5):
            v.box(cx-7,1,z,cx+7,4,z,SLATE)
            for x in (cx-5,cx,cx+5):v.box(x,5,z,x,6,z,TEAL if side<0 else PURPLE)
        v.box(cx-3,1,7,cx+3,1,8,CUT)
        v.box(cx-2,2,7,cx+2,3,7,AMETHYST if side<0 else TEAL)
