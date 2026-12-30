"""P53: waterway and submerged landmarks with real differentiated rooms.
Leviathan stays a water-requiring wet-lab, no claim of actual flooded terrain.
"""
from architecture import *
from architecture_study03 import supported_stair

def leviathan(v):
    # Distinct ritual display on the south court's existing floor, and
    # inert sealed-navigator relief in the eastern court. No emitted light
    # near existing drowned ward, no explicit air/water writes.
    for x,z in ((-6,43),(6,45)):
        v.octagon(x,z,13,13,2,PRISM)
        v.column(x,z,14,18,IVORY);v.set(x,19,z,AMETHYST)
        v.box(x-1,18,z-1,x+1,18,z+1,TEAL)
    for z in (-5,5):
        x=53
        v.box(x-1,15,z-1,x+1,15,z+1,CUT)
        v.column(x,z,16,20,COLUMN);v.box(x-1,20,z-1,x+1,20,z+1,GOLD)
        v.set(x,21,z,AMETHYST)
    # Upper altar's radial compass crest is connected to its floor; keep
    # the central altar and all gate/treasure swim lanes free.
    for x,z in ((-10,-9),(10,-9),(-10,9),(10,9)):
        v.box(x-1,31,z-1,x+1,31,z+1,PRISM)
        v.column(x,z,32,35,COLUMN);v.set(x,36,z,AMETHYST)
    # Give the compass entry a vertically layered, recognizable portal:
    # curved asymmetric crest fins grow out of its two massive shoulders.
    for side in (-1,1):
        x=side*10
        for k in range(8):
            yy=13+k;xx=x+side*round(3*math.sin(k*math.pi/14))
            v.box(xx-1,yy,-74,xx+1,yy,-72,PRISM if k%3 else IVORY)
        v.line((x+side*3,20,-73),(x+side*5,25,-67),IVORY,1)
        v.line((x+side*5,25,-67),(x,24,-64),TEAL,1)
    v.goal('south pearl seal exhibit',-3,15,43)
    v.goal('upper altar compass recess',8,34,8)

def aqueduct(v):
    # Independent sheltered altar-side observatory in the upper terrace.
    # Its raised alcove floor is within existing sanctuary roof and water
    # channels remain physically untouched.
    v.box(-11,22,-30,-7,22,-28,WOOD);v.set(-9,23,-29,BOOK)
    v.box(7,22,-30,10,22,-28,CUT);v.set(9,23,-29,AMETHYST)
    for x in (-9,9):
        pillar(v,x,-31,22,29,COLUMN,TEAL)
        v.box(x-1,29,-32,x+1,29,-30,IVORY)
    # Outer sanctuary crown now has unequal open lantern towers and a
    # deeply carved front gable; supported on actual sanctuary stone floor.
    for x,z,h,r,mat in ((-10,-17,38,3,TEAL),(10,-17,34,2,COPPER)):
        v.octagon(x,z,22,22,r,CUT)
        for dx in (-r+1,r-1):pillar(v,x+dx,z,23,h-5,COLUMN,mat)
        v.octagon(x,z,h-5,h-5,r,IVORY)
        for i in range(5):v.octagon(x,z,h-4+i,h-4+i,max(1,r-i//2),mat)
        v.set(x,h+1,z,GOLD)
    arch(v,0,22,-15,6,9,1,IVORY,TEAL)
    for x in range(-7,8):
        y=31+round(5*(1-abs(x)/7));v.box(x,y-1,-15,x,y,-14,IVORY);v.set(x,y+1,-14,GOLD if x%3==0 else TEAL)
    v.goal('upper west lunar archive desk',-7,22,-25)
    # Dry archive in the lower service tunnel: two distinct alcoves and
    # stepped reliefs alongside the real stair, not a maze bypass.
    v.box(-4,-5,9,-2,-5,11,WOOD);v.set(-3,-4,10,BOOK)
    v.box(3,-5,11,4,-5,13,CUT);v.set(3,-4,12,AMETHYST)
    v.goal('lower dry aqueduct ledger station',-1,-5,11)
    # Deep support spandrel reliefs remain above dry courtyard floors and
    # are anchored in the existing sluice towers, no lining changes.
    for x in (-39,39):
        for z in (-12,-4):
            v.box(x-1,7,z-1,x+1,8,z+1,IVORY)
            v.box(x-1,12,z-1,x+1,12,z+1,COPPER)

def siltreed(v):
    # Upper lockkeeper hall becomes an accessible two-level map room;
    # stairs and floor stay on dry deck above floodgate structures.
    v.box(16,12,14,23,12,20,CUT);v.box(16,13,14,23,16,20,AIR)
    supported_stair(v,21,19,21,15,8,12,1,IVORY)
    v.box(20,12,15,21,12,15,CUT);v.box(20,13,15,21,15,15,AIR)
    v.box(17,13,19,19,13,20,WOOD);v.set(18,14,19,BOOK)
    v.box(22,13,14,23,15,16,BOOK)
    # Distinct offset roof lantern crowns the upper lockkeeper rather
    # than another matching gable.  Ribs root on the existing roof skin.
    v.box(16,23,14,22,23,20,CUT)
    for x in (17,21):
        for z in (15,19):pillar(v,x,z,24,29,COLUMN,COPPER)
    for z in (15,19):arch(v,19,24,z,2,5,1,IVORY,TEAL)
    v.octagon(19,17,30,30,4,COPPER)
    v.octagon(19,17,31,31,3,TEAL);v.octagon(19,17,32,32,2,IVORY);v.set(19,33,17,GOLD)
    v.goal('Upper lockkeeper raised tide-map room',19,13,17)
    # Dockhouse cargo loft gains material survey cabinet and ledger desk,
    # while the mooring kiosk gets a distinct open service station.
    v.box(-21,7,-24,-19,7,-23,WOOD);v.set(-20,8,-24,BOOK)
    v.box(20,1,-29,22,1,-28,WOOD);v.set(21,2,-28,COPPER)
    v.goal('Lower mooring service counter',19,1,-27)

def rainspoke(v):
    # Actual new dry upper mill loft, separate milling and grain workstations
    # in the existing structures. No edits to races/sluice water.
    v.box(-17,8,-25,-14,8,-24,WOOD)
    for x,mat in ((-16,SAND),(-14,GOLD)):v.set(x,9,-25,mat)
    v.box(-9,8,-25,-8,8,-23,CUT);v.set(-9,9,-24,BOOK)
    # Deep rear mill oriel is a three-layered projecting window, supported
    # by timber corbels from the actual back facade.  This changes the
    # exterior silhouette, not just its trim color.
    for x in (-19,-13,-7):
        v.box(x-2,8,-13,x+2,8,-11,CUT)
        v.line((x,5,-11),(x,8,-13),LOG,1)
        for dx in (-2,2):pillar(v,x+dx,-13,9,12,LOG,IVORY)
        v.box(x-1,9,-13,x+1,11,-13,ICE)
        for dx in range(-2,3):
            y=13+round(2*(1-abs(dx)/2));v.box(x+dx,y,-14,x+dx,y,-11,COPPER)
    v.goal('granary sorting and bagging bench',-12,8,-24)
    # Distinct kiln mould rack and glazier station in the dry chamber.
    v.box(-34,1,-2,-33,1,0,WOOD);v.box(-34,2,-2,-34,4,-1,BRICK)
    v.box(-30,1,-2,-29,1,0,CUT);v.set(-30,2,-1,COPPER)
    v.goal('kiln glaze display station',-31,1,1)
    # Observation platform sees the wheel through sculpted side braces
    # above its existing floor, never occupying the actual walking lane.
    for z in (-4,4):
        pillar(v,9,z,9,13,COLUMN,COPPER)
        v.box(8,13,z-1,10,13,z+1,IVORY)
