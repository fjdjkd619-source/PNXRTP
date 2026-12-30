"""P49 draft: court functions and labyrinth architecture at different strata."""
from architecture import *
from architecture_study03 import supported_stair
OBSIDIAN="crying_obsidian"

def asteria(v):
    # The west forecourt embassy becomes a two-level diplomatic building.
    # Upper council office actually sits behind carved front windows, with
    # its own staircase and two distinct negotiation tables.
    v.box(-46,7,-48,-35,7,-41,CUT);v.box(-46,8,-48,-35,11,-41,AIR)
    supported_stair(v,-39,-41,-39,-48,0,7,1,CUT)
    v.box(-40,7,-48,-38,7,-48,CUT);v.box(-40,8,-48,-38,10,-48,AIR)
    v.box(-44,8,-47,-42,8,-45,WOOD);v.set(-43,9,-46,BOOK)
    v.box(-36,8,-47,-35,10,-43,BOOK)
    v.goal('West embassy upper treaty chamber',-39,8,-44)
    # East open sculpture garden acquires a carved low arcade with
    # contrasting column bases and two supported statues, not a closed box.
    for x,z in ((35,-47),(47,-47)):
        v.octagon(x,z,0,0,2,CUT);v.octagon(x,z,1,2,1,IVORY)
        v.box(x-1,3,z,x+1,3,z,COLUMN);v.set(x,4,z,AMETHYST)
    for x in range(34,49):
        y=11+round(4*(1-abs(x-41)/7));v.box(x,y,-49,x,y,-48,TEAL)
        v.set(x,y+1,-49,GOLD)
    v.goal('East sculpture garden curved promenade',41,1,-48)

def amber(v):
    # Rampart chart loft receives an archival niche and an actual raised
    # viewing station beyond the gate, but never a shortcut across rings.
    v.box(-29,13,-7,-25,13,5,CUT);v.box(-29,14,-7,-25,16,5,AIR)
    for z in range(-7,6,3):
        v.box(-30,14,z,-30,16,z+1,SLATE);v.box(-29,17,z,-25,17,z+1,COPPER)
    v.box(-30,17,-8,-24,17,6,CUT)
    supported_stair(v,-28,4,-28,-1,8,13,1,CUT)
    v.box(-29,13,-2,-27,13,-1,CUT);v.box(-29,14,-2,-27,16,-1,AIR)
    v.box(-26,14,-6,-25,14,-4,WOOD);v.set(-26,15,-5,GOLD)
    v.goal('West rampart upper gate observation station',-27,14,-4)
    # Opposite porch is a gold-inlaid columned caravan check-in rather than
    # another closed tower.  A pair of low luggage benches face the axis.
    for z in (-4,4):
        v.box(21,1,z-1,23,1,z+1,WOOD);v.set(22,2,z,COPPER)
        v.box(27,1,z-1,29,1,z+1,CUT);v.set(28,2,z,AMETHYST)
    v.goal('East gate caravan ledger desk',24,1,3)
    # Deep architectural crown relief on the northern and southern gate
    # towers differentiates the seventh gate axis from side gates.
    for z in (-35,35):
        for x in (-6,6):
            v.box(x-2,11,z-3,x+2,12,z-2,COPPER)
            v.box(x-1,13,z-3,x+1,15,z-3,'orange_stained_glass')
            v.box(x-2,16,z-4,x+2,16,z-3,IVORY)
        for x in range(-4,5):
            y=11+round(4*(1-abs(x)/4));v.box(x,y-1,z-2,x,y,z-1,CUT)
            v.set(x,y+1,z-2,GOLD)

def hollow(v):
    # Chasm's middle level opens into a tiered stone archive alcove cut
    # beyond the existing east rail.  It has its own angled plan, dry
    # landing and a stepped book-wall, outside every trial/vault floor.
    v.octagon(26,-13,-16,-16,5,CUT);v.octagon(26,-13,-15,-9,5,SLATE,3)
    v.octagon(26,-13,-15,-10,3,AIR);v.octagon(26,-13,-9,-9,5,SLATE)
    v.box(20,-16,-14,24,-16,-12,CUT);v.box(20,-15,-14,24,-12,-12,AIR)
    for z in (-15,-11):
        v.box(28,-15,z-1,28,-12,z+1,BOOK);v.box(29,-12,z-1,29,-12,z+1,TEAL)
    v.box(25,-15,-15,27,-15,-14,WOOD);v.set(26,-14,-15,AMETHYST)
    v.goal('Middle chasm east ritual archive',26,-15,-13)
    # Upper bridge has deep stone arch spandrels and small gilded keystone
    # relief below the deck, never intruding into the three-level route.
    for x in range(10,23):
        y=-1-round(5*(1-abs(x-16)/6))
        v.box(x,y,-17,x,y+1,-17,IVORY);v.box(x,y,-15,x,y+1,-15,OBSIDIAN)
    # Deep memorial wall receives a stepped sarcophagus backing panel,
    # ambient-light level in guarded chambers unchanged.
    for x in range(13,20):
        y=-28+round(3*(1-abs(x-16)/3));v.box(x,y,-20,x,y+1,-19,OBSIDIAN)
        v.set(x,y+2,-20,AMETHYST)

def umbral(v):
    # The three-level choir's upper wing has an independently cut
    # scriptorium niche beyond the old west gallery. A polygonal chamber
    # and offset doorway give it real depth, not a rectangular decoration.
    v.octagon(-20,-8,-4,-4,5,CUT);v.octagon(-20,-8,-3,3,5,SLATE,3)
    v.octagon(-20,-8,-3,2,3,AIR);v.octagon(-20,-8,3,3,5,SLATE)
    v.box(-18,-4,-5,-16,-4,-3,CUT);v.box(-18,-3,-5,-16,0,-3,AIR)
    for z in (-10,-7):v.box(-22,-3,z,-22,0,z+1,BOOK)
    v.box(-20,-3,-10,-19,-3,-9,WOOD);v.set(-19,-2,-10,AMETHYST)
    v.goal('Upper hidden scriptorium niche',-20,-3,-7)
    # Middle chasm rib has carved musical relief at the opposite side;
    # connected stones, no new light near hostile actors and no water edits.
    for x in range(-11,1):
        y=-16-round(3*(1-abs(x+5.5)/5.5));v.box(x,y,-10,x,y+1,-10,IVORY)
        v.box(x,y,-8,x,y+1,-8,SLATE)
    # In the deep memorial chamber, a distinct high arch surrounds a
    # recessed geometric relief and low record desk. No floating ornament.
    v.box(12,-26,15,16,-26,17,CUT)
    for x in (11,16):pillar(v,x,18,-25,-21,COLUMN,SLATE)
    v.box(11,-20,18,16,-20,18,IVORY)
    v.box(12,-25,17,13,-25,18,WOOD);v.set(12,-24,18,BOOK)
    v.goal('Deep memorial record desk',14,-25,16)
