"""P111: inhabited double bridge, heron maintenance, millrace and canal lock galleries."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
PATINA='oxidized_copper';BRONZE='cut_copper';AMBER='orange_stained_glass';RUSSET='red_terracotta';ASH='polished_diorite'
def amber(v):
    import flagship_amber_span as m
    p=keep(v,m)
    # True elevated secondary pedestrian route along the bridge's north
    # roof, with graceful shaded arcades connecting the two settled sides.
    for x in range(-32,26):
        y=12;z=6
        v.box(x,y,z-1,x,y,z+1,CUT);v.box(x,y+1,z-1,x,y+4,z+1,AIR)
        if x%5==0:
            for dz in (-2,2):
                pillar(v,x,z+dz,y+1,y+5,COLUMN,GOLD)
                v.line((x,y,z+dz),(x,y-6,z+dz),IVORY,1)
        v.box(x,y+6,z-2,x,y+6,z+2,TEAL if x<0 else PATINA)
    v.box(-32,12,4,-30,12,6,CUT);v.box(-32,13,4,-30,15,6,AIR)
    v.box(23,12,-1,25,12,6,CUT);v.box(23,13,-1,25,15,6,AIR)
    v.goal('Upper trade bridge north covered gallery',0,13,6)
    # Add actual recessed-shaped arch curves and bronze medallions to
    # underside of main masonry span, without new footing cells.
    for x in range(-18,19):
        y=-13+round(10*math.sqrt(max(0,1-(x/21)**2)))
        for z in (-6,6):
            v.box(x,y+1,z,x,y+2,z,IVORY)
            if x%4==0:v.box(x,y+3,z,x,y+4,z,BRONZE)
    for x in (-17,17):
        for z in (-6,6):v.line((x,-8,z),(x,-1,z),COLUMN,1)
    restore(v,p)

    # Tie the preserved gold post to the customs gallery beam.
    v.set(26,12,3,CUT)

def viaduct(v):
    import flagship_gilded_heron_viaduct as m
    p=keep(v,m)
    # Raise a viewing platform over the eastern toll hall's existing route,
    # plus a different lower west stair-side repair room without new piers.
    v.box(31,5,5,41,5,10,CUT);v.box(32,6,5,40,9,10,AIR)
    for x in (32,36,40):
        pillar(v,x,10,6,12,ASH,BRONZE)
        v.line((x,5,10),(x,1,7),ASH,1)
    for x in range(30,43):
        y=12+round(5*(1-((x-36)/6)**2));v.box(x,y-1,8,x,y,11,PATINA);v.set(x,y+1,11,BRONZE)
    v.box(38,6,8,40,6,9,WOOD);v.set(39,7,9,BOOK)
    v.box(35,5,3,37,5,8,CUT);v.box(35,6,3,37,8,8,AIR)
    v.goal('East upper arch survey balcony',35,6,8)
    # Lower repetitive arch spandrels receive a rhythm of carved reliefs
    # with different lengths; no obstruction in the actual arch openings.
    for cx in (-36,-12,12,36):
        for x in range(cx-8,cx+9):
            bottom=round(-19+16*math.sqrt(max(0,1-((x-cx)/12)**2)))
            for side in (-1,1):
                z=side*8
                if bottom<-5:
                    v.box(x,bottom+1,z,x,min(-3,bottom+2),z,ASH)
                    v.set(x,bottom+3,z,BRONZE if x%3 else IVORY)
        for side in (-1,1):
            z=side*8
            v.line((cx-8,-10,z),(cx-5,-3,z),ASH,1)
            v.line((cx+8,-10,z),(cx+5,-3,z),ASH,1)
    restore(v,p)

def rainspoke(v):
    import flagship_rainspoke_mill as m
    p=keep(v,m)
    # Raised covered mill loft terrace: a distinct public grain weighing
    # veranda, separate from the extant interior workbench and mill wheel.
    v.box(-21,8,9,-7,8,14,WOOD);v.box(-20,9,9,-8,12,13,AIR)
    for x in (-20,-15,-9):
        pillar(v,x,14,9,14,LOG,IVORY)
        v.line((x,8,14),(x,3,12),LOG,1)
    for x in range(-22,-6):
        y=15+round(5*(1-((x+14)/8)**2));v.box(x,y-1,11,x,y,15,PATINA if x%3 else WOOD)
        v.set(x,y+1,15,BRONZE)
    v.box(-12,9,12,-10,9,13,WOOD);v.set(-11,10,13,BOOK)
    v.box(-11,8,5,-10,8,11,WOOD);v.box(-11,9,5,-10,11,11,AIR)
    v.goal('Upper mill raised grain-weighing veranda',-15,9,11)
    # A true projecting curved roof dormer and a visible beam pulley
    # housing complement the original mechanically meaningful waterwheel.
    for z in (-8,6):
        for x in range(-20,-6):
            y=20+round(4*(1-((x+13)/7)**2));v.box(x,y-1,z-1,x,y,z+1,WOOD);v.set(x,y+1,z+1,IVORY)
    for x in (-19,-7):v.column(x,6,13,21,LOG)
    restore(v,p)

def siltreed(v):
    import flagship_siltreed_canal_gateworks as m
    p=keep(v,m)
    # Raised counterweight loft receives dry maintenance catwalk along
    # upper western lock wall, supported entirely above existing water.
    v.box(-18,12,7,-10,12,18,CUT);v.box(-17,13,7,-10,16,17,AIR)
    for z in (8,13,17):
        pillar(v,-11,z,13,19,COLUMN,BRONZE)
        v.line((-11,12,z),(-13,6,z),IVORY,1)
    for z in range(7,19):
        y=19+round(4*(1-((z-13)/6)**2));v.box(-13,y-1,z,-10,y,z,PATINA);v.set(-10,y+1,z,GOLD)
    v.box(-13,13,15,-11,13,17,WOOD);v.set(-12,14,16,BOOK)
    v.box(-15,12,7,-12,12,10,CUT);v.box(-15,13,7,-12,15,10,AIR)
    v.goal('West lock raised dry maintenance catwalk',-15,13,15)
    # Each dam portal gains an individual cap and sculptural bronze winch
    # sign; maintain distinct elevations and exact old water/towpaths.
    for zz,lev in ((-12,4),(12,8)):
        for x in (-10,10):
            h=lev+17
            for y in range(h,h+5):v.octagon(x,zz,y,y,max(1,h+5-y),PATINA if x<0 else BRONZE,max(1,h+3-y))
            v.column(x,zz,h-1,h+4,COLUMN)
        for x in range(-6,7):
            yy=lev+15+round(3*(1-((x)/6)**2));v.box(x,yy-1,zz,x,yy,zz,IVORY)
            if x%3==0:v.set(x,yy+1,zz,GOLD)
    restore(v,p)
