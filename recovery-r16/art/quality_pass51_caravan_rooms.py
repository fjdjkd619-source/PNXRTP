"""P51: four climate-adapted caravan institutions with real work/lodging zones."""
from architecture import *
from architecture_study03 import supported_stair

def silk(v):
    # The upper suspended ledger is divided into separate open counting
    # bays; a narrow roof canopy and carved curved timber braces are
    # carried by original overhead supports rather than extra footings.
    for x,z in ((-7,-9),(7,-9),(-7,1),(7,1)):
        v.column(x,z,12,17,LOG);v.box(x-1,17,z-1,x+1,17,z+1,COPPER)
    for x in range(-8,9):
        y=18+round(4*(1-abs(x)/8));v.box(x,y,-10,x,y,-6,'red_wool')
        v.box(x,y+1,-10,x,y+1,-9,'yellow_wool')
        v.box(x,y,-1,x,y,3,'white_wool');v.set(x,y+1,3,GOLD)
    for x in (-7,7):v.column(x,-9,17,20,LOG);v.column(x,1,17,20,LOG)
    v.box(-7,12,-5,-5,12,-4,WOOD);v.set(-6,13,-5,BOOK)
    v.box(5,12,-5,7,12,-4,WOOD);v.set(6,13,-5,GOLD)
    v.goal('guild upper west dye ledger station',-4,12,-5)
    v.goal('guild upper east caravan weighing station',4,12,-5)
    # Six kiosks get genuine different sales fixtures, not a row of
    # repeated material colors: hanging cloth, spice jars, tools, baskets.
    v.box(-21,2,8,-20,4,8,'red_wool');v.set(-20,5,8,LOG)
    v.box(20,2,8,21,2,8,WOOD);v.set(20,3,8,AMETHYST);v.set(21,3,8,GOLD)
    for x,z,mat in ((-21,-9,TEAL),(21,-9,COPPER),(-11,18,BOOK),(11,18,LEAF2)):
        v.box(x-1,2,z,x,2,z,WOOD);v.set(x,3,z,mat)

def sundial(v):
    # Rear survey lodge becomes an astronomical cabinet with distinct
    # desks and a wall-mounted graduated static dial. No new ground slab.
    v.box(-4,11,-18,-2,11,-16,WOOD);v.set(-3,12,-17,BOOK)
    v.box(3,11,-18,5,11,-16,CUT);v.set(4,12,-17,AMETHYST)
    for dx in range(-3,4):
        for dy in range(-2,3):
            if dx*dx+dy*dy<=10:v.set(dx,13+dy,-18,GOLD if abs(dx)+abs(dy)>2 else COPPER)
    v.goal('upper gnomon sky chart desk',2,11,-16)
    # Morning market is a food and navigation desk; afternoon market
    # holds a metalwork bench and cargo sorting racks. Separate alcoves
    # under the original shade roofs improve legibility.
    v.box(-21,3,-8,-19,3,-6,WOOD);v.set(-20,4,-7,BOOK)
    v.box(19,3,-8,21,3,-6,CUT);v.set(20,4,-7,COPPER)
    v.box(20,3,0,21,3,2,WOOD);v.set(20,4,1,GOLD)
    v.goal('dusk cargo sorting table',18,3,1)
    # Bronze gnomon's broad stepped edge receives carved inlaid fins,
    # tied to its existing solid diagonal (not a rotating mechanism).
    for y in range(10,27,3):
        z=-13+round((y-8)*.72)
        for x in (-4,4):v.box(x,y,z-1,x,y+1,z+1,GOLD);v.set(x,y+2,z,COPPER)

def hospice(v):
    # West healer ward obtains a real upper sleeping gallery over the
    # ground treatment floor, with stairs and low privacy screens.
    v.box(-22,7,-6,-10,7,6,CUT);v.box(-22,8,-6,-10,10,6,AIR)
    supported_stair(v,-20,5,-20,0,2,7,1,CUT)
    v.box(-20,7,0,-19,7,0,CUT);v.box(-20,8,0,-19,10,0,AIR)
    for z in (-5,3):
        v.box(-22,8,z-1,-21,8,z+1,WOOD);v.set(-22,9,z,IVORY)
        v.box(-22,8,z+2,-20,9,z+2,WOOD)
    v.box(-13,8,-5,-11,8,-3,CUT);v.set(-12,9,-4,LEAF2)
    v.goal('upper caravan healer lodging gallery',-16,8,1)
    # East saddle workshop needs tools, leather and repair space, not
    # identical beds.  Frame loom over an established clear floor.
    v.box(18,3,1,21,3,3,WOOD);v.set(19,4,2,COPPER)
    for x in (18,21):v.column(x,3,4,7,LOG)
    v.box(18,7,3,21,7,3,WOOD);v.box(19,5,3,20,6,3,BRICK)
    v.goal('saddlewright frame workshop',17,3,2)

def sled(v):
    # Sleeping bunks and storage occupy the west lodging cabin, while
    # eastern cartographers get a long map table and distinct record racks.
    for z in (-6,4):
        v.box(-19,4,z-1,-17,4,z+1,WOOD);v.box(-19,5,z-1,-19,5,z+1,IVORY)
        v.box(-19,4,z+2,-16,6,z+2,LOG)
    v.box(16,4,-6,18,4,-4,WOOD);v.set(17,5,-5,BOOK)
    v.box(18,4,5,19,7,7,BOOK)
    v.goal('west private sleeping berth',-16,4,-6)
    v.goal('east cartography workbench',15,4,-2)
    # Roof signal cabin has two opposite observation desks and an
    # ornamental spherical sighting lens on an actual pedestal.
    for x,mat in ((-5,BLUE),(5,AMETHYST)):
        v.box(x-1,14,2,x+1,14,3,CUT);v.column(x,3,15,16,COPPER);v.set(x,17,3,mat)
    # Raised sled prow panel carved into existing side structure and
    # scalloped eaves; keep exact runner feet and all world coordinates.
    for x in (-20,20):
        for z in (-5,5):
            v.box(x,12,z-2,x,13,z+2,IVORY);v.set(x,14,z,GOLD)
