"""P55: organic rural dwellings and more expressive estate architecture."""
from architecture import *
from architecture_study03 import supported_stair

def fablecap(v):
    STEM='mushroom_stem';RED='red_mushroom_block';BROWN='brown_mushroom_block'
    # The east basket house sprouts a crescent-shaped woven gallery
    # anchored to its existing loft. Curving timber ribs and little plant
    # boxes give it a separate living function beneath the mushroom cap.
    v.octagon(24,16,16,16,4,WOOD)
    v.box(23,16,13,25,16,16,WOOD);v.box(23,17,13,25,19,16,AIR)
    for x,z in ((21,16),(24,19),(27,16)):
        v.line((x,12,14),(x,16,z),LOG,1);pillar(v,x,z,17,21,LOG,STEM)
        v.box(x-1,17,z-1,x+1,17,z+1,STEM);v.set(x,18,z,LEAF2)
    for x in range(20,29):
        y=22+round(3*(1-abs(x-24)/4));v.box(x,y-1,15,x,y,18,BROWN)
        v.set(x,y+1,18,STEM)
    v.box(23,17,15,25,19,16,AIR)
    supported_stair(v,21,12,25,12,12,16,1,WOOD)
    v.goal('east upper basket crescent garden gallery',24,17,17)
    # Northern woodland shelter gains a tiny habitable raised reading
    # alcove under its organic cap, with real staircase and root columns.
    v.box(5,3,-23,10,3,-18,WOOD)
    supported_stair(v,6,-18,6,-21,0,3,1,WOOD)
    v.box(6,3,-21,7,3,-21,WOOD);v.box(6,4,-21,7,6,-21,AIR)
    for x in (5,10):
        v.column(x,-23,1,6,STEM);v.column(x,-18,1,6,STEM)
    v.box(8,4,-22,9,4,-21,WOOD);v.set(9,5,-22,BOOK)
    v.goal('north woodland cap reading alcove',7,4,-21)

def frosthollow(v):
    # The little brewhouse becomes architecturally distinct: tall open
    # rafter trusses, a curved barrel-shaped chimney/cap, and raised brewing
    # ledger mezzanine rather than another low generic shed.
    v.box(-30,4,2,-25,4,11,WOOD);v.box(-30,5,2,-25,7,11,AIR)
    supported_stair(v,-26,10,-26,6,0,4,1,CUT)
    v.box(-27,4,6,-26,4,6,CUT);v.box(-27,5,6,-26,7,6,AIR)
    v.box(-29,5,3,-28,5,5,WOOD);v.set(-29,6,4,BOOK)
    v.goal('winter brewhouse upper records gallery',-28,5,8)
    # Offset chimney and circular copper still, static representative
    # sculptural volumes on existing timber roof and floor.
    v.octagon(-29,2,7,12,2,STONE,1);v.octagon(-29,2,13,13,3,COPPER,1)
    v.octagon(-29,2,14,15,2,COPPER,1);v.column(-29,2,7,15,COPPER);v.set(-29,16,2,GOLD)
    v.column(-31,11,4,7,LOG)
    v.box(-30,1,9,-28,2,11,WOOD);v.octagon(-29,10,3,4,1,COPPER)
    # East steward's gallery acquires carved high window seating and a
    # sheltered chart stand while keeping its upper route clear.
    v.box(10,9,7,12,9,9,WOOD);v.set(11,10,8,BOOK)
    v.goal('east steward winter chart bench',9,9,7)

def blueglass(v):
    # The long icehouse gets an actual upper gallery across one wing,
    # accessible via a long stone stair that does not change the below-
    # ground cold-vault passages or guardian chamber.
    v.box(-17,7,-17,-3,7,-10,CUT);v.box(-17,8,-17,-3,10,-10,AIR)
    supported_stair(v,-15,-10,-15,-16,1,7,1,CUT)
    v.box(-15,7,-16,-14,7,-16,CUT);v.box(-15,8,-16,-14,10,-16,AIR)
    v.box(-9,8,-16,-5,8,-14,WOOD);v.set(-7,9,-15,BOOK)
    v.box(-17,8,-13,-16,10,-11,ICE)
    v.goal('upper icehouse temperature ledger gallery',-10,8,-12)
    # Rooted frost-glazed oriel and projecting stepped ice crown break
    # the original flat timber roof and give the north facade greater depth.
    for x in (-8,0,8):
        v.box(x-3,8,-20,x+3,8,-19,CUT)
        for dx in (-3,3):pillar(v,x+dx,-20,9,15,COLUMN,'blue_ice')
        v.box(x-2,10,-20,x+2,14,-20,ICE)
        for dx in range(-4,5):
            yy=16+round(3*(1-abs(dx)/4));v.box(x+dx,yy-1,-21,x+dx,yy,-19,'blue_ice')
            v.set(x+dx,yy+1,-21,SNOW)
    # Eastern market furnishing and awning distinguish ice-supply storage
    # from the west merchant chamber. Exact original chest approach clear.
    v.box(16,1,9,17,1,11,WOOD);v.set(16,2,10,AMETHYST)
    v.goal('east ice market specimen counter',15,1,10)

def valewine(v):
    # Transform the modest harvest lodge into an estate manor with a real
    # second-floor tasting room and deeply articulated central portico.
    v.box(-22,5,-20,-7,5,-7,WOOD);v.box(-22,6,-20,-7,8,-7,AIR)
    supported_stair(v,-20,-9,-20,-14,0,5,1,CUT)
    v.box(-20,5,-14,-19,5,-14,CUT);v.box(-20,6,-14,-19,8,-14,AIR)
    v.box(-15,6,-18,-10,6,-16,WOOD);v.set(-12,7,-17,GOLD)
    v.box(-22,6,-19,-21,8,-16,BOOK)
    v.goal('manor upper vintage tasting gallery',-13,6,-13)
    # The front terrace has a curved open portico with varied bay sizes,
    # deep masonry columns and its own ceremonial gable attached to house.
    v.box(-22,0,-5,-7,0,-2,CUT)
    for x in (-22,-17,-12,-7):pillar(v,x,-3,1,9,COLUMN,WOOD)
    for x in (-19,-14,-9):arch(v,x,1,-3,2,7,1,IVORY,BRICK)
    for x in range(-23,-5):
        yy=10+round(5*(1-abs(x+14.5)/9));v.box(x,yy-1,-5,x,yy,-2,BRICK)
        v.set(x,yy+1,-2,COPPER)
    # Presshouse east end receives an offset octagonal rooftop ventilator
    # with a copper crown and varied clerestory, no duplicated roof form.
    v.box(18,16,7,24,16,13,CUT)
    for x in (19,23):
        for z in (8,12):pillar(v,x,z,17,21,COLUMN,COPPER)
    for z in (8,12):arch(v,21,17,z,2,5,1,IVORY,COPPER)
    v.octagon(21,10,22,22,4,COPPER);v.octagon(21,10,23,23,3,TEAL)
    v.octagon(21,10,24,24,2,IVORY);v.set(21,24,10,GOLD)
    # Cellar gains a separate dry sampling counter, not a second loot copy.
    v.box(-16,-5,5,-13,-5,7,WOOD);v.set(-14,-4,6,BOOK)
    v.goal('cellar vintage sampling counter',-12,-5,7)
