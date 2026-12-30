"""P45: distinctive astronomical, windcatcher, quarry and liftworks spaces."""
from architecture import *

def duskglass(v):
    # The upper deck becomes an actual astronomical observatory workshop:
    # central star chart stays clear, telescope and atlas furniture in north.
    v.box(-4,24,-10,-2,24,-8,WOOD)
    v.box(-3,25,-10,-3,27,-10,BOOK);v.set(-3,28,-10,LIGHT)
    v.box(6,24,-9,8,24,-8,CUT);v.column(7,-9,25,26,COPPER)
    v.line((7,27,-9),(10,28,-12),COPPER,1);v.set(10,28,-12,ICE)
    # Separate guild laboratories at the northern radial arms.
    v.box(-26,1,-25,-23,1,-23,WOOD)
    for x,mat in ((-25,BOOK),(-23,BLUE)):v.set(x,2,-25,mat);v.set(x,3,-25,LIGHT)
    v.box(23,1,-25,26,1,-23,CUT)
    for x,mat in ((23,COPPER),(25,AMETHYST)):v.column(x,-25,2,4,mat);v.set(x,5,-25,LIGHT)
    # Actual dimensional celestial map panel under the portico, with a
    # curved frame attached to the front entrance's existing top beam.
    for x in range(-8,9):
        y=20+round(5*(1-abs(x)/8));v.box(x,19,20,x,y,22,TEAL)
        v.set(x,y,21,IVORY if x%2 else GOLD)
    for x,z in ((-6,-6),(6,-6),(-6,6),(6,6)):
        v.set(x,14,z,GOLD);v.set(x,23,z,TEAL)

    v.goal("western chartmaker atlas bench",-22,1,-23)

def saffron(v):
    # Perfumer's stills and court scholar's manuscript cabinet in the
    # existing two upper wings.  Different room silhouettes, no water edits.
    v.box(-34,7,-20,-31,7,-17,WOOD)
    for x,mat in ((-33,GOLD),(-31,AMETHYST)):
        v.octagon(x,-19,8,9,1,mat);v.column(x,-19,10,11,COPPER)
    v.box(31,7,-20,34,7,-17,WOOD)
    for x in (31,33):v.box(x,8,-20,x,9,-20,BOOK);v.set(x,10,-20,LIGHT)
    v.box(-33,7,-2,-31,7,0,WOOD);v.set(-32,8,-1,LEAF2)
    v.box(31,7,-2,33,7,0,CUT);v.set(32,8,-1,AMETHYST)
    # Rear royal iwan's existing mezzanine gets a separate ceremonial screen,
    # flanking record stations, not a blocking wall on the public corridor.
    for side in (-1,1):
        x=side*10
        v.box(x-1,9,29,x+1,9,30,WOOD);v.set(x,10,29,GOLD)
        pillar(v,x,30,10,15,COLUMN,COPPER)
    # Recessed mathematical tile motifs on existing iwan pillars.
    for x in (-17,17):
        for yy in (6,12,18):
            v.box(x-2,yy,18,x+2,yy+1,20,COPPER)
            v.box(x-1,yy+1,18,x+1,yy+2,18,BLUE)
            v.set(x,yy+2,17,GOLD);v.set(x,yy+2,18,TEAL)

    v.goal("upper scent distillation bench",-30,7,-17)

def marblewake(v):
    # Upper terrace is a sculptor's open-air gallery: contrasting relief
    # plinths, carving bench and independent polished specimen displays.
    v.box(-13,11,-14,-9,11,-11,WOOD);v.box(-12,12,-14,-10,12,-13,WHITE)
    v.box(9,11,-14,13,11,-11,CUT);v.box(10,12,-13,12,13,-12,IVORY)
    for x in (-14,14):
        v.box(x-1,11,-9,x+1,11,-7,STONE);v.column(x,-8,12,14,COLUMN);v.set(x,15,-8,LIGHT)
    # West studio's templates and east showroom carved model on a pedestal.
    v.box(-25,1,5,-23,1,8,WOOD);v.box(-24,2,5,-24,5,5,BOOK)
    v.box(24,1,5,26,1,8,CUT);v.octagon(25,6,2,3,1,IVORY);v.set(25,4,6,GOLD)
    # Distinct dimensional statues in courtyard; all stone and no fake
    # entities. Existing sculpture bases are incorporated into the relief.
    for x,z in ((-8,12),(8,15)):
        v.box(x-1,4,z-1,x+1,5,z+1,IVORY)
        v.box(x-2,4,z,x+2,4,z,COLUMN)
        v.set(x,6,z,WHITE)

    v.goal("sculptor terrace specimen bench",-10,11,-10)

def runebound(v):
    # Upper maintenance gallery acquires a genuine static diagnostic rack
    # and chalkboard, lower forge has moulds and three worked material bays.
    v.box(-14,13,17,-12,13,18,WOOD)
    for x,mat in ((-14,COPPER),(-12,GOLD)):v.set(x,14,18,mat);v.set(x,15,18,LIGHT)
    v.box(-21,1,4,-19,1,6,WOOD);v.box(-21,2,4,-21,4,4,BOOK)
    v.box(-22,1,7,-20,1,9,CUT);v.octagon(-21,8,2,3,1,COPPER);v.set(-21,4,8,GOLD)
    # Bolted gantry braces on the actual existing mechanical structure.
    # The sloped stone beams and copper tie plates connect to piers.
    for x in (-12,12):
        for z in (-12,-9):
            v.line((x,25,z),(x,31,z+3),SLATE,1)
            v.box(x-1,25,z-1,x+1,25,z+1,COPPER)
            v.box(x-1,31,z+2,x+1,31,z+4,COPPER)
    v.goal("lower forge casting station",-19,1,8)
