"""P118: mineral bath terrace, shipyard gantry, abbey cloister and tide gallery."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
BRONZE='cut_copper';PATINA='oxidized_copper';AMBER='orange_stained_glass';RUSSET='red_terracotta';PEARL='calcite'
def baths(v):
    import flagship_cinderwake_thermal_baths as m
    p=keep(v,m)
    # Genuine covered upper reception mineral terrace, extended from
    # extant loft. The mineral pools and hot-bath bounded water remain exact.
    v.box(-24,10,-4,-15,10,9,CUT);v.box(-23,11,-4,-16,14,8,AIR)
    for z in (-3,3,8):
        pillar(v,-24,z,11,17,COLUMN,BRONZE)
        v.line((-24,10,z),(-27,4,z),IVORY,1)
    for z in range(-5,10):
        y=17+round(5*(1-((z-2)/7)**2));v.box(-25,y-1,z,-22,y,z,AMBER);v.set(-25,y+1,z,BRONZE)
    v.box(-23,11,5,-21,11,7,WOOD);v.set(-22,12,6,BOOK)
    v.box(-21,10,5,-19,10,8,CUT);v.box(-21,11,5,-19,13,8,AIR)
    v.goal('Upper reception mineral therapy gallery',-19,11,2)
    # Add an ornamental three-layer cupola collar and side open arches,
    # offset from the clear hot-bath ring and existing correct pool rims.
    for x in (-9,9):
        for z in (-7,7):
            v.line((x,12,z),(x+(-1 if x<0 else 1),17,z),IVORY,1)
            v.line((x+(-1 if x<0 else 1),17,z),(x//2,23,z//2),BRONZE,1)
    for t in range(0,360,15):
        a=math.radians(t);x=round(8*math.cos(a));z=round(8*math.sin(a));v.set(x,26,z,IVORY)
    restore(v,p)

def pearlbreak(v):
    import flagship_pearlbreak_shipyard as m
    p=keep(v,m)
    # Functional raised shipwright inspection gantry over the dock's
    # west edge, not in the hull; true stair from previously occupied loft.
    v.box(-32,7,-20,-17,7,-12,CUT);v.box(-31,8,-20,-17,11,-12,AIR)
    for x in (-32,-25,-18):
        pillar(v,x,-12,8,15,LOG,IVORY)
        v.line((x,7,-12),(x,1,-17),LOG,1)
    for x in range(-33,-16):
        y=15+round(5*(1-((x+25)/9)**2));v.box(x,y-1,-14,x,y,-10,PATINA);v.set(x,y+1,-10,BRONZE)
    v.box(-21,8,-13,-18,8,-12,WOOD);v.set(-19,9,-12,BOOK)
    v.box(-32,7,-20,-30,7,-18,CUT);v.box(-32,8,-20,-30,10,-18,AIR)
    v.goal('Upper dock shipwright inspection gantry',-20,8,-16)
    # Sculptural diagonal hoist arms and pulley crossbar communicate real
    # shipyard identity without adding moving machinery or crossing hull deck.
    for z in (-12,10):
        v.line((-17,4,z),(-17,21,z),LOG,1)
        v.line((-17,21,z),(-7,25,z),LOG,1)
        v.line((-17,14,z),(-7,25,z),IVORY,1)
        v.box(-8,24,z-2,-6,25,z+2,BRONZE);v.column(-7,z,20,24,SLATE)
    # Proud stern ornament and light carved hull courses on both sides.
    for z in range(-18,20,5):
        for side in (-1,1):
            x=side*max(3,round(10*(1-abs(z)/24)**.58));v.box(x,4,z-1,x,5,z+1,IVORY)
    restore(v,p)

def mirrorwater(v):
    import flagship_mirrorwater_abbey as m
    p=keep(v,m)
    # The upper abbey library gains a genuine roofed, open loggia facing
    # mirror pools, with individually furnished scripture consultation alcoves.
    v.box(-32,10,-12,-15,10,4,CUT);v.box(-31,11,-12,-16,14,3,AIR)
    for x in (-31,-25,-19,-16):
        pillar(v,x,4,11,17,COLUMN,TEAL)
        v.line((x,10,4),(x,5,0),IVORY,1)
    for x in range(-33,-14):
        y=17+round(7*(1-((x+24)/9)**2));v.box(x,y-1,2,x,y,5,TEAL);v.set(x,y+1,5,GOLD)
    for x in (-28,-20):
        v.box(x-2,11,1,x+2,11,2,WOOD);v.set(x,12,2,BOOK)
    v.box(-26,10,-16,-24,10,-9,CUT);v.box(-26,11,-16,-24,13,-9,AIR)
    v.goal('West upper mirror-pool scripture loggia',-25,11,-3)
    # Different carved arcade crowns on the eastern chapter house and
    # western library, with deep gold/ivory ribs following the actual roof.
    for cx,c,h in ((-23,TEAL,26),(23,PATINA,30)):
        for z in (-20,-9):
            for i in range(-7,8):
                y=h-abs(i)//2;v.box(cx+i,y-1,z,cx+i,y,z,c);v.set(cx+i,y+1,z,IVORY)
            for x in (cx-7,cx+7):v.line((x,16,z),(x,h-3,z),COLUMN,1)
    restore(v,p)

def sable(v):
    import flagship_sable_tide_sanctuary as m
    p=keep(v,m)
    # High navigation keep acquires an extended occupied pressure-window
    # observer chapel, preserving exact dry/wet boundary and source actors.
    v.box(25,19,-9,36,19,2,CUT);v.box(26,20,-9,35,23,1,AIR)
    for x in (26,31,35):
        pillar(v,x,2,20,27,COLUMN,TEAL)
        v.line((x,19,2),(x,13,-2),IVORY,1)
    for x in range(25,38):
        y=27+round(4*(1-((x-31)/6)**2));v.box(x,y-1,0,x,y,3,ICE if x%3 else TEAL);v.set(x,y+1,3,IVORY)
    v.box(32,20,-1,35,20,1,WOOD);v.set(33,21,0,BOOK)
    v.box(31,19,-8,33,19,-4,CUT);v.box(31,20,-8,33,22,-4,AIR)
    v.goal('Upper tide navigation observation chapel',30,20,-1)
    # Sable's domes were visually near-identical, enrich only the west
    # pearl apse with its own deep ribbed fan-crown and pale spandrels.
    for z in (-12,-4):
        for x in range(-36,-21):
            y=23+round(6*(1-((x+29)/7)**2));v.box(x,y-1,z,x,y,z,IVORY);v.set(x,y+1,z,TEAL)
        for x in (-36,-22):v.line((x,12,z),(x,21,z),COLUMN,1)
    restore(v,p)
