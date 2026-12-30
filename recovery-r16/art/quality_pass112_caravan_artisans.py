"""P112: caravanserai terraces and sparse desert artisan/medical/solar courts."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
CREAM='smooth_sandstone';SANDSTONE='red_sandstone';OCHRE='orange_terracotta';BLUE='cyan_terracotta';RED='red_terracotta';PATINA='oxidized_copper';TIMBER='acacia_planks'
def saltglass(v):
    import flagship_saltglass_caravanserai as m
    p=keep(v,m)
    # A true raised lodging promenade crosses the eastern wing with open
    # shaded seating and a reading alcove under a new curved clay canopy.
    v.box(17,7,-9,24,7,10,CUT);v.box(17,8,-9,24,11,9,AIR)
    for z in (-8,-2,4,10):
        pillar(v,24,z,8,14,COLUMN,GOLD)
        v.line((24,7,z),(27,3,z),IVORY,1)
    for z in range(-10,12):
        y=14+round(4*(1-((z-1)/11)**2));v.box(21,y-1,z,25,y,z,BLUE if z%3 else CREAM)
        v.set(25,y+1,z,COPPER)
    v.box(22,8,4,24,8,6,WOOD);v.set(23,9,5,BOOK)
    v.goal('East upper caravan evening reading gallery',19,8,4)
    # Western Iwan's gateway gets a layered patterned stone surround
    # independent from the eastern crenellations and unchanged cistern.
    for x in (-17,-10):
        for z in (-14,14):
            v.line((x,3,z),(x,13,z),CREAM,1)
            v.box(x-1,12,z-1,x+1,13,z+1,BLUE)
    for z in (-14,14):
        for x in range(-17,-9):
            yy=13+round(5*(1-abs(x+13.5)/4));v.box(x,yy-1,z,x,yy,z,COPPER);v.set(x,yy+1,z,CREAM)
    restore(v,p)

def hospice(v):
    import flagship_rocky_desert_camel_hospice as m
    p=keep(v,m)
    # Distinct eastern saddlewright raised storage deck with actual stair
    # and frames, contrasting west medical lodging. Sparse footing intact.
    v.box(11,7,-6,21,7,6,CREAM);v.box(11,8,-6,21,10,6,AIR)
    supported_stair(v,11,5,11,0,2,7,1,CREAM)
    v.box(11,7,0,13,7,1,CREAM);v.box(11,8,0,13,10,1,AIR)
    supported_stair(v,11,5,11,0,2,7,1,CREAM)
    for z in (-4,3):
        v.box(17,8,z-1,19,8,z+1,WOOD)
        for x in (17,19):v.column(x,z,9,10,LOG)
        v.box(17,10,z,19,10,z,BLUE)
    v.goal('Upper saddle fitting and storage deck',15,8,1)
    # Readable camel jewelry is part of the monument, not new support:
    # deeper saddle blanket edges and distinct embossed bridle/headgear.
    for side in (-1,1):
        z=side*7
        for x in range(-11,12):
            y=34-abs(x)//4;v.box(x,y-2,z,x,y,z,BLUE if x<0 else RED)
            if x%3==0:v.set(x,y-1,z+side,GOLD)
        for x,y in ((17,37),(18,41),(20,44),(23,46)):
            v.box(x,y,side*2,x+1,y+1,side*3,GOLD)
        v.line((side*7,12,8),(side*13,17,8),CREAM,1)
        v.line((side*13,17,8),(side*20,13,8),RED,1)
    restore(v,p)

def mosaicguild(v):
    import flagship_orange_desert_mosaic_guild as m
    p=keep(v,m)
    # West studio gets a contrasting upper ceramic glazing gallery focused
    # on display shelves and light wells; ground sparse supports unchanged.
    v.box(-19,7,-6,-9,7,6,CREAM);v.box(-19,8,-6,-9,10,6,AIR)
    for z in (-5,0,5):
        v.box(-19,8,z-1,-17,8,z+1,WOOD);v.set(-18,9,z,BLUE if z<0 else OCHRE)
        for x in (-18,-16):v.column(x,z,9,10,LOG)
        v.box(-18,10,z,-16,10,z,CREAM)
    supported_stair(v,-11,5,-11,0,2,7,1,CREAM)
    v.box(-13,7,0,-11,7,1,CREAM);v.box(-13,8,0,-11,10,1,AIR)
    supported_stair(v,-11,5,-11,0,2,7,1,CREAM)
    v.goal('West upper ceramic glazing studio',-14,8,1)
    # The giant fan's supporting frame becomes a carved open arch and
    # layered color panel; visible at both front and rear.
    for side in (-1,1):
        for i in range(10):
            x=side*(8-i//2);y=20+i;z=4
            v.box(x-1,y,z,x+1,y+1,z+1,CREAM)
            if i%2==0:v.set(x,y,z+2,GOLD)
        v.line((side*8,12,5),(side*8,20,5),BLUE,1)
    for x in range(-20,21,5):
        for z in (-9,9):
            v.box(x-1,10,z-1,x+1,11,z+1,CREAM)
            v.set(x,11,z+(1 if z>0 else -1),BLUE)
    restore(v,p)

def sundial(v):
    import flagship_savanna_sundial_caravan_court as m
    p=keep(v,m)
    # Upper gnomon keeper's veranda projects forward over the lodge and
    # can actually be reached from the existing observation room.
    v.box(-6,10,-13,6,10,-7,TIMBER);v.box(-5,11,-13,5,14,-7,AIR)
    for x in (-5,0,5):
        pillar(v,x,-7,11,16,LOG,CREAM)
        v.line((x,10,-7),(x,5,-10),LOG,1)
    for x in range(-7,8):
        y=16+round(4*(1-((x)/7)**2));v.box(x,y-1,-9,x,y,-6,OCHRE);v.set(x,y+1,-6,CREAM)
    v.box(3,11,-9,5,11,-8,WOOD);v.set(4,12,-8,BOOK)
    v.box(-2,10,-15,2,10,-11,TIMBER);v.box(-2,11,-15,2,13,-11,AIR)
    v.goal('Upper sun chart covered observation veranda',-3,11,-9)
    # Two distinct awnings receive sculptured roofs in locally appropriate
    # fabric colors, with open stall sides kept. No extra ground bearings.
    for cx,c in ((-16,BLUE),(16,RED)):
        for z in range(-9,4):
            y=14+round(3*(1-((z+3)/6)**2));v.box(cx-2,y-1,z,cx+2,y,z,c)
            if z%3==0:v.set(cx,y+1,z,GOLD)
        for z in (-8,2):v.column(cx,z,10,15,LOG)
    restore(v,p)
