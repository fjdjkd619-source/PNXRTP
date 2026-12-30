"""P47 draft: inhabited urban districts with additional rooms and real stairs."""
from architecture import *
from architecture_study03 import supported_stair

def aurelia(v):
    # Western potter and weaver homes get deliberately different functional
    # plans: a wheel/kiln room and a textile workshop with hanging looms.
    v.box(-51,1,25,-49,1,26,WOOD);v.octagon(-50,25,2,2,1,COPPER);v.set(-50,3,25,BRICK)
    v.box(-45,1,24,-44,3,26,BRICK);v.set(-45,2,24,SLATE);v.set(-45,4,25,GOLD)
    v.box(-37,1,24,-35,1,26,WOOD)
    for x in (-37,-35):v.column(x,25,2,5,LOG)
    v.box(-37,5,24,-35,5,26,LOG);v.box(-36,3,25,-36,4,25,TEAL)
    # East garden civic annex acquires a second inhabited chamber reached
    # by a supported staircase; archive loft and lower reception retain
    # independent furnished areas. Original city roads/bridges remain open.
    v.box(31,23,20,40,23,27,CUT);v.box(31,24,20,40,26,27,AIR)
    supported_stair(v,39,19,39,24,18,23,1,CUT)
    v.box(38,23,24,40,23,25,CUT);v.box(38,24,24,40,26,25,AIR)
    v.box(31,24,25,33,24,27,WOOD);v.set(32,25,26,LIGHT)
    v.box(31,24,20,32,26,22,BOOK)
    v.box(34,24,26,36,24,27,WOOD);v.set(35,25,27,AMETHYST)
    for x in (31,35,39):v.box(x,24,29,x+1,26,29,ICE)
    v.goal('east garden civic upper records room',35,24,24)
    v.goal('southern potter kiln workshop',-47,1,25)
    v.goal('southern weaver loom workshop',-33,1,25)
    # The suspended bridge customs chamber gains an opposed inspection
    # station and a roof-level copper sign anchored to the existing eaves.
    v.box(-2,13,20,-1,13,22,WOOD);v.set(-2,14,21,BOOK)
    v.box(-2,20,23,4,20,24,COPPER)
    for x in (-2,1,4):v.column(x,23,21,22,COLUMN);v.set(x,23,23,GOLD)

def emberwadi(v):
    # The crest workshops become distinctive occupied houses instead of
    # generic walls: weaving and ceramic dye stores arranged off the lane.
    v.box(-13,33,24,-11,33,26,WOOD)
    v.box(-13,34,25,-13,36,25,LOG);v.box(-11,34,25,-11,36,25,LOG)
    v.box(-13,36,25,-11,36,25,LOG);v.set(-12,35,25,TEAL)
    v.box(-6,33,29,-5,33,30,CUT);v.set(-6,34,29,COPPER);v.set(-5,34,29,GOLD)
    # A true second floor in a rear sandstone house, with compact stair
    # and additional record room distinct from the original ground shop.
    v.box(-35,25,34,-31,25,38,CUT);v.box(-35,26,34,-31,28,38,AIR)
    # Stair within the back room, crossing from lower floor to loft.
    supported_stair(v,-34,33,-34,38,20,25,1,CUT)
    v.box(-34,25,38,-32,25,38,CUT);v.box(-34,26,38,-32,28,38,AIR)
    v.box(-32,26,34,-31,26,36,WOOD);v.box(-31,27,34,-31,28,35,BOOK)
    v.goal('rear residential upper ledger room',-32,26,37)
    # Crest merchant pavilion uses a stone display counter with canopy
    # behind, keeping the public way open and original furniture intact.
    v.box(17,33,20,18,33,21,CUT);v.set(18,34,20,AMETHYST)
    v.box(18,34,21,18,36,21,WOOD);v.set(18,37,21,LIGHT)
    v.goal('crest artisan display counter',16,33,20)

def jade(v):
    # Upper west classroom gains an independently reachable reference loft,
    # with a low record gallery above the teaching floor. Existing stone
    # platform is preserved and the entrance remains separate.
    v.box(-37,21,-6,-32,21,3,CUT);v.box(-37,22,-6,-32,24,3,AIR)
    supported_stair(v,-35,4,-35,-1,16,21,1,CUT)
    v.box(-36,21,-2,-34,21,-1,CUT);v.box(-36,22,-2,-34,24,-1,AIR)
    v.box(-37,22,-6,-36,22,-4,WOOD);v.set(-36,23,-5,BOOK)
    v.box(-33,22,-6,-32,24,-4,BOOK)
    v.goal('raised priests reference loft',-34,22,-4)
    # East astronomical gardens receive a compact star dial on a supported
    # plinth and deeper botanical display beds, preserving the original
    # terrace irrigation cells and corridor.
    v.box(34,17,-8,36,17,-6,CUT)
    v.octagon(35,-7,18,18,1,COPPER);v.set(35,19,-7,AMETHYST)
    for x,z in ((29,4),(36,6)):
        v.box(x-1,17,z-1,x+1,17,z+1,GARDEN);v.set(x,18,z,LEAF)
    v.goal('east astronomical star dial',35,17,-5)
    # Sculptural contrasting stone classroom/civic heraldic reliefs.
    for x in (-39,-30):
        pillar(v,x,6,17,25,COLUMN,TEAL)
        for y in (19,23):v.box(x-1,y,6,x+1,y+1,7,GOLD)

def blackrose(v):
    # West artisan loft is a real weaving atelier: rows of weighted loom
    # supports and dye desks with distinct colored material samples.
    v.box(-47,8,2,-44,8,3,WOOD)
    for x in (-47,-44):v.column(x,3,9,12,LOG)
    v.box(-47,12,3,-44,12,3,LOG);v.box(-46,10,3,-45,11,3,PURPLE)
    v.box(-48,8,-2,-47,8,0,WOOD);v.set(-48,9,-1,AMETHYST)
    v.goal('west loom fabrication aisle',-46,8,1)
    # East lantern market contains three different static stalls and a
    # guarded small raised display stage rather than one sparse table.
    for x,z,mat in ((41,-3,AMETHYST),(49,-3,GOLD),(47,5,BLUE)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,mat)
        v.column(x,z,3,5,COLUMN);v.set(x,6,z,LIGHT)
    v.box(43,1,3,46,1,5,CUT);v.box(43,2,5,46,2,5,PURPLE)
    v.goal('east lantern display arcade',44,1,2)
    # Market ledger and upper cathedral council have independent record
    # furniture, and the rear apse acquired a recessed relic cabinet.
    v.box(-33,8,-22,-31,8,-20,WOOD);v.box(-33,9,-22,-31,10,-22,BOOK)
    v.box(-2,1,-27,-1,1,-25,WOOD);v.set(-2,2,-26,LIGHT)
    v.box(1,1,-27,2,1,-25,WOOD);v.set(2,2,-26,LIGHT)
