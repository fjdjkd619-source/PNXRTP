"""P50: distinct rural guild and village craft rooms. Preserve sparse ground bearings."""
from architecture import *
from architecture_study03 import supported_stair

def bamboo(v):
    B='bamboo_planks';M='bamboo_mosaic'
    # East paper artisans' drying loft and low angular lattice frames,
    # reached by an interior stair from the original raised floor.
    v.box(9,7,-6,19,7,6,B);v.box(9,8,-6,19,10,6,AIR)
    supported_stair(v,11,5,11,0,2,7,1,B)
    v.box(11,7,0,12,7,0,B);v.box(11,8,0,12,10,0,AIR)
    v.box(16,8,-5,18,8,-3,M)
    for x in (16,18):v.column(x,-5,9,10,LOG)
    v.box(16,10,-5,18,10,-4,WOOD);v.set(17,9,-5,WHITE)
    v.box(17,8,3,19,8,5,B);v.set(18,9,4,LIGHT)
    v.goal('east elevated paper drying gallery',15,8,0)
    # West upper observatory becomes a seated tea tasting circle.  Low
    # trays and carved side screen preserve the original approach.
    v.box(-16,20,3,-13,20,4,WOOD);v.set(-14,21,3,GOLD)
    v.box(-18,20,-1,-18,22,1,M);v.set(-18,23,0,LIGHT)
    v.goal('west tea tasting window',-15,20,2)
    # Cantilevered decorative bamboo lattice over the paper wing's
    # existing outer windows; no blocks at y<=2 are added or removed.
    for z in (-6,0,6):
        for yy in (5,8):v.box(21,yy,z-2,23,yy,z+2,M)
        v.line((22,5,z-2),(22,9,z+2),LOG)
        v.line((22,5,z+2),(22,9,z-2),LOG)

def celadon(v):
    # Upper granary's rice records now occupy a distinct loft.  A real
    # sequence of five treads climbs from the raised granary floor.
    v.box(14,9,6,25,9,13,WOOD);v.box(14,10,6,25,12,13,AIR)
    supported_stair(v,15,12,15,7,4,9,1,CUT)
    v.box(15,9,7,16,9,7,CUT);v.box(15,10,7,16,12,7,AIR)
    v.box(20,10,11,24,10,12,WOOD);v.box(23,11,11,24,12,11,BOOK)
    v.box(22,10,6,25,10,7,WOOD);v.set(23,11,7,GOLD)
    v.goal('upper granary seed inventory loft',19,10,9)
    # Tea-house has screened guest dining and a separate herb preparation
    # counter rather than copied tables.  No paddy, water or terrace edits.
    v.box(-25,1,-20,-22,1,-18,WOOD);v.set(-24,2,-20,LEAF2)
    v.box(-25,1,-12,-24,1,-11,WOOD);v.set(-24,2,-11,LIGHT)
    for x in (-25,-21):v.column(x,-13,1,5,LOG)
    v.box(-25,5,-13,-21,5,-13,WOOD);v.box(-24,3,-13,-22,4,-13,IVORY)
    v.goal('tea-house screened guest dining',-23,1,-14)

def pine(v):
    # Joiners use an internal elevated timber seasoning loft. It is a
    # separate workplace with supported treads and exact base bearings.
    v.box(9,8,-7,19,8,7,WOOD);v.box(9,9,-7,19,12,7,AIR)
    supported_stair(v,11,5,11,-1,2,8,1,WOOD)
    v.box(11,8,-1,12,8,-1,WOOD);v.box(11,9,-1,12,11,-1,AIR)
    for z in (-5,4):
        v.box(16,9,z-1,18,9,z+1,LOG)
        v.column(16,z,10,11,WOOD);v.column(18,z,10,11,WOOD);v.box(16,12,z,18,12,z,LOG)
    v.box(18,9,-1,19,9,1,WOOD);v.set(18,10,0,BOOK)
    v.goal('upper joinery timber seasoning loft',14,9,0)
    # Ground western workshop has a carved static cutting table and
    # material bins, visually tied to the existing timber beam bays.
    v.box(-18,3,-2,-16,3,2,LOG);v.box(-17,4,-1,-16,4,1,COPPER)
    v.box(-19,3,6,-18,3,7,WOOD);v.set(-18,4,6,BOOK)
    v.goal('west sawyer cutting bench',-15,3,1)
    # Deep stepped gable louver and branch-like wooden brackets remain
    # entirely within the existing roof footprint, no extra foundation.
    for z in (-8,-4,4,8):
        y=14+round(8*(1-abs(z)/10))
        v.box(-23,y-3,z-1,-22,y-1,z+1,LOG);v.box(-24,y-1,z,-23,y,z,IVORY)

def falcon(v):
    # The west saddle hall gains an upper stable register and rest gallery
    # inside its already tall timber shell; steps stay on the raised deck.
    v.box(-26,13,-5,-14,13,9,WOOD);v.box(-26,14,-5,-14,15,9,AIR)
    supported_stair(v,-24,7,-24,2,8,13,1,CUT)
    v.box(-24,13,2,-23,13,2,CUT);v.box(-24,14,2,-23,16,2,AIR)
    v.box(-20,14,-4,-17,14,-2,WOOD);v.set(-19,15,-3,BOOK)
    v.box(-26,14,-4,-25,14,0,WOOD);v.set(-25,15,-1,LIGHT)
    v.goal('upper west caravan saddle register',-20,14,1)
    # East route hall remains open and gets a distinct map planning bench,
    # display cabinet and observation windows on the existing wall.
    v.box(15,9,-5,18,9,-3,WOOD);v.set(16,10,-4,BOOK)
    v.box(24,9,-5,26,9,-3,CUT);v.set(25,10,-4,AMETHYST)
    v.goal('east route map planning station',19,9,-3)
    # Falconfan crest supporting beam has contrasting gilded spandrels,
    # cut back to the original roof silhouette and not a moving entity.
    for x in (-8,8):
        v.line((x,37,-5),(x*2,42,-5),COPPER,1)
        v.box(x-1,38,-6,x+1,39,-4,GOLD)
