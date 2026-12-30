"""P46: distinguish alpine abbeys and sacred care institutions through function.
All geometry is static; no actor, healing, season, or moving-mechanism claim.
"""
from architecture import *

def frostfall(v):
    # The upper pilgrim dormitory gains actual sleeping alcoves, warm
    # common-room sideboards and timber screens under the existing roof.
    for z in (-12,-7,0,5):
        v.box(-37,8,z-1,-35,8,z+1,WOOD)
        v.box(-37,9,z-1,-36,9,z+1,IVORY)
        v.set(-36,10,z,LIGHT)
        v.box(-38,8,z+2,-35,10,z+2,LOG)
    v.box(-26,8,-13,-22,8,-11,WOOD);v.set(-24,9,-12,BOOK)
    # East botanical gallery becomes a real seed bank: glass specimen bays,
    # sorting desks and timber drying racks attached to the floor.
    for z in (-11,-6,1,6):
        v.box(35,8,z-1,37,8,z+1,CUT)
        v.box(36,9,z-1,36,10,z+1,GLASS)
        v.set(36,11,z,LEAF2 if z<0 else AMETHYST)
    v.box(23,8,-13,27,8,-11,WOOD)
    for x,mat in ((24,LEAF),(26,GARDEN)):
        v.set(x,9,-12,mat);v.set(x,10,-12,LIGHT)
    # Main choir: altar-side music and manuscript stations sheltered by
    # a shaped pale stone canopy, separate from the pilgrimage route.
    for side in (-1,1):
        x=side*12
        v.box(x-1,15,-32,x+1,15,-29,WOOD)
        v.box(x-1,16,-32,x+1,17,-32,BOOK)
        pillar(v,x,-34,15,22,COLUMN,TEAL)
        v.box(x-2,22,-34,x+2,22,-31,IVORY)
        v.set(x,23,-32,LIGHT)
    # Two distinct secondary side-window profiles: arched snow crown
    # above the west dormitory, herbarium teal roof eaves east.
    for cx in (-28,28):
        for dx in (-8,8):
            x=cx+dx;pillar(v,x,10,1,14,LOG if cx<0 else COLUMN,TEAL)
            v.box(x-1,13,9,x+1,14,11,IVORY)
        for dx in range(-9,10):
            y=14+round(5*(1-abs(dx)/9))
            v.box(cx+dx,y,10,cx+dx,y,12,SNOW if cx<0 else TEAL)
            v.box(cx+dx,y-1,10,cx+dx,y-1,10,IVORY)
    v.goal('west upper enclosed pilgrim sleeping alcove',-34,8,-7)
    v.goal('east upper herbarium specimen station',34,8,-6)

def silverbirch(v):
    # Each subsidiary chapel has its own identity, rather than six copies
    # of the central altar. Low furnishings avoid the existing axial routes.
    for cx,cz,role in ((-19,-17,'scriptorium'),(19,-17,'choir'),(-22,8,'candle'),(22,8,'icon'),(-8,-27,'record'),(8,-27,'pilgrim')):
        x=cx-3;z=cz+3 if cx==-22 else cz-3
        v.box(x,1,z,x+1,1,z+1,WOOD)
        mat={'scriptorium':BOOK,'choir':COPPER,'candle':GOLD,'icon':AMETHYST,'record':BOOK,'pilgrim':IVORY}[role]
        v.set(x,2,z,mat);v.set(x,3,z,LIGHT)
    # Refectory and icon workshop use distinct three-dimensional fittings.
    v.box(-30,1,8,-27,1,12,WOOD);v.box(-30,2,8,-30,3,12,BOOK)
    v.box(-29,1,16,-26,1,17,WOOD);v.set(-28,2,16,GOLD)
    v.box(27,1,8,30,1,12,WOOD)
    for z,mat in ((8,AMETHYST),(10,BLUE),(12,GOLD)):
        v.set(29,2,z,mat);v.set(29,3,z,LIGHT)
    # A lit carved icon screen in the upper main choir, with two recessed
    # niches and a central gap. No collision with the east stair throat.
    for x in (-7,7):
        pillar(v,x,-13,21,26,LOG,CUT)
        v.box(x-1,22,-14,x+1,24,-14,AMETHYST)
        v.box(x-2,25,-14,x+2,25,-13,GOLD)
        v.set(x,26,-14,LIGHT)
    # Carved timber narthex reliefs anchored to the front entrance posts.
    for x in (-5,5):
        v.box(x-1,1,13,x+1,12,14,LOG)
        for y in (4,8,11):v.box(x-2,y,13,x+2,y,14,CUT)
    for x in range(-6,7):
        y=12+round(3*(1-abs(x)/6));v.box(x,y,13,x,y,14,IVORY)
    v.goal('pilgrim refectory serving counter',-29,1,13)
    v.goal('icon painter pigment workbench',26,1,11)

def staghorn(v):
    # West alpine medicinal archive: full drying trellis with hanging herb
    # glyphs, seed drawers and a separate patient consultation desk.
    v.box(-31,11,-18,-29,11,-16,WOOD)
    for x in (-31,-29):v.column(x,-18,12,15,LOG)
    v.box(-31,15,-18,-29,15,-16,LOG)
    for z in (-18,-16):v.set(-30,14,z,LEAF2);v.set(-30,15,z,LOG)
    v.box(-31,11,-13,-29,11,-11,WOOD);v.box(-31,12,-12,-30,14,-12,BOOK)
    v.box(-20,11,-12,-18,11,-9,CUT);v.set(-19,12,-10,LIGHT)
    # East upper circular chapel: low radial stone seats, separate reading
    # altar, and crown-like tracery above the main east wall.
    for x,z in ((23,-17),(30,-18),(30,-10)):
        v.box(x-1,13,z-1,x+1,13,z+1,WOOD);v.set(x,14,z,LANTERN)
    v.box(26,13,-19,28,13,-18,CUT);v.set(27,14,-19,AMETHYST)
    for z in (-18,-10):
        pillar(v,34,z,13,23,COLUMN,SLATE)
        v.box(33,22,z-1,35,22,z+1,IVORY);v.set(34,23,z,GOLD)
    # Ground pilgrim wing: bed-shaped static couches and benches; western
    # cloister gets a communal recipe counter and medicine shelves.
    for z in (4,9,13):
        v.box(27,1,z-1,29,1,z+1,WOOD);v.box(29,2,z-1,29,2,z+1,IVORY)
    v.box(-29,1,4,-27,1,9,WOOD)
    for z,mat in ((4,LEAF2),(6,AMETHYST),(8,BOOK)):v.set(-28,2,z,mat);v.set(-28,3,z,LIGHT)
    v.goal('upper medicinal consultation desk',-21,11,-11)
    v.goal('pilgrim cloister sleeping alcoves',26,1,10)

def starling(v):
    # The infirmary is converted from a row of exposed couches to individual
    # alcoves: low screens preserve the central walking route and open air.
    for z in (-12,-5,0):
        v.box(-23,1,z-2,-20,1,z-2,WOOD)
        v.box(-23,2,z-2,-21,3,z-2,IVORY)
        v.column(-23,z-2,4,5,COLUMN)
        v.set(-23,6,z-2,LIGHT)
    # Distinct herbal apothecary workstations, cabinets and visible specimen
    # jars in the eastern wing; all blocks are static decorations.
    v.box(22,1,-12,24,1,-9,CUT)
    for z,mat in ((-12,AMETHYST),(-11,LEAF2),(-10,BLUE)):
        v.set(23,2,z,mat);v.set(23,3,z,LIGHT)
    v.box(22,1,-4,24,1,0,WOOD);v.box(24,2,-4,24,5,0,BOOK)
    # Upper botanical research has a true display cabinet, drying pergola
    # and atlas workspace placed along different wall segments.
    v.box(7,10,-5,9,10,-2,WOOD)
    for z in (-5,-3):v.box(9,11,z,9,13,z,GLASS);v.set(9,14,z,LEAF2)
    v.box(-7,10,-8,-4,10,-7,WOOD)
    for x in (-7,-5):v.column(x,-8,11,14,LOG)
    v.box(-7,14,-8,-5,14,-7,LOG);v.set(-6,13,-8,LEAF)
    # The entrance receives a bellflower-shaped carved portal above the
    # existing route, with sweeping twin petal lobes and contrasting ribs.
    for x in range(-7,8):
        y=12+round(5*(1-abs(x)/7));v.box(x,y-2,18,x,y,19,PURPLE)
        v.set(x,y,20,IVORY);v.set(x,y,19,GOLD if x%3==0 else PURPLE)
    for x in (-6,6):pillar(v,x,18,1,13,COLUMN,PURPLE)
    v.goal('infirmary private screened couch',-19,1,-10)
    v.goal('medicine specimen counter',20,1,-10)
