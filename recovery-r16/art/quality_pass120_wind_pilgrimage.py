"""P120: windglass beacon, courier aerie, floating cloister, sun pilgrimage."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
PATINA='oxidized_copper';BRONZE='cut_copper';AMBER='orange_stained_glass';PEARL='calcite'
def diksam(v):
    import flagship_diksam_windglass_beacon as m
    p=keep(v,m)
    # Existing high observatory opens onto a real exterior navigation
    # balcony, hanging from upper tower beams rather than new sparse footing.
    v.box(-8,28,-5,8,28,8,CUT);v.box(-7,29,-5,7,32,8,AIR)
    for x in (-7,-3,3,7):
        pillar(v,x,8,29,35,COLUMN,BRONZE)
        v.line((x,28,8),(x,21,5),IVORY,1)
    for x in range(-9,10):
        y=35+round(5*(1-((x)/9)**2));v.box(x,y-1,5,x,y,9,PATINA);v.set(x,y+1,9,GOLD)
    v.box(-5,29,6,-3,29,7,WOOD);v.set(-4,30,7,BOOK)
    v.box(-2,28,-3,2,28,5,CUT);v.box(-2,29,-3,2,31,5,AIR)
    v.goal('High windglass navigation sky balcony',0,29,6)
    # Two distinct cantilever wing roof lanterns and side lattice motifs
    # make the silhouette more readable in a small-footprint design.
    for cx,c,h in ((-20,BRONZE,33),(20,TEAL,30)):
        for z in range(-5,8):
            yy=h-abs(z-1)//2;v.box(cx-3,yy-1,z,cx+3,yy,z,c);v.set(cx+3,yy+1,z,IVORY)
        for z in (-5,7):v.line((cx,22,z),(cx,32,z),COLUMN,1)
    restore(v,p)

    for x in (-5,5):v.column(x,-6,28,31,COLUMN)
    for x in (-4,4):
        v.line((x,35,4),(x,37,8),COLUMN,1)
        v.set(x,36,4,COLUMN)

def thornveil(v):
    import flagship_thornveil_courier_aerie as m
    p=keep(v,m)
    # Courier wing acquires another real high lookout with independent
    # cartographic benches and an actual sheltered balcony on ridge edge.
    v.box(-32,25,1,-17,25,8,CUT);v.box(-31,26,1,-18,29,7,AIR)
    for x in (-31,-25,-18):
        pillar(v,x,8,26,33,COLUMN,TEAL)
        v.line((x,25,8),(x+3,18,5),IVORY,1)
    for x in range(-33,-16):
        y=33+round(5*(1-((x+25)/8.5)**2));v.box(x,y-1,6,x,y,9,TEAL);v.set(x,y+1,9,GOLD)
    v.box(-23,26,6,-21,26,7,WOOD);v.set(-22,27,6,BOOK)
    v.box(-31,25,-1,-29,25,4,CUT);v.box(-31,26,-1,-29,28,4,AIR)
    v.goal('High dispatch sheltered wind-facing lookout',-24,26,3)
    # Carved crag-anchored supports and high needle buttresses retain
    # slender proportions; no second instance of generic tower.
    for z in (-5,5):
        for x in (-6,6):
            v.line((x,24,z),(x*2,30,z),IVORY,1)
            v.line((x*2,30,z),(x,39,z),BRONZE,1)
        v.box(-3,34,z,3,35,z,GOLD)
    restore(v,p)

    v.column(-20,5,25,30,COLUMN)

def zephyrglass(v):
    import flagship_zephyrglass_sky_cloister as m
    p=keep(v,m)
    # The east observatory's actual upper crescent extends into a small
    # roofed star-gazer arcade, retaining island and existing bridge footprint.
    v.box(28,30,8,40,30,13,CUT);v.box(29,31,8,39,34,12,AIR)
    for x in (29,34,39):
        pillar(v,x,13,31,38,COLUMN,TEAL)
        v.line((x,30,13),(x,24,10),IVORY,1)
    for x in range(28,41):
        y=38+round(5*(1-((x-34)/6)**2));v.box(x,y-1,11,x,y,14,ICE if x%3 else TEAL);v.set(x,y+1,14,GOLD)
    v.box(36,31,11,38,31,12,WOOD);v.set(37,32,12,BOOK)
    v.box(34,30,8,36,30,11,CUT);v.box(34,31,8,36,33,11,AIR)
    v.goal('East roofed star-gazing cloister terrace',32,31,10)
    # Suspended ramps have a recognizable succession of pointed frames;
    # add masonry rib depth overhead, no claim of actual flying machinery.
    for side,n in ((-1,12),(1,16)):
        for i in range(2,n-1,4):
            x=side*(15+i);y=18+round((6 if side<0 else 12)*i/(n-1));z=5 if side<0 else 6
            for dz in (-2,2):pillar(v,x,z+dz,y+1,y+5,COLUMN,TEAL)
            v.box(x-1,y+6,z-2,x+1,y+6,z+2,IVORY)
            v.set(x,y+7,z,GOLD)
    restore(v,p)

    v.column(-16,3,18,19,COLUMN)

def sunscar(v):
    import flagship_sunscar_pilgrimage as m
    p=keep(v,m)
    # Upper solar altar terrace becomes an actual flanking sheltered
    # processional gallery, with distinct east astronomical consultation
    # alcove reached from existing great steps. Do not disturb pools.
    v.box(-13,25,-32,13,25,-28,CUT);v.box(-12,26,-32,12,29,-28,AIR)
    for x in (-12,-6,6,12):
        pillar(v,x,-32,26,33,COLUMN,GOLD)
        v.line((x,25,-32),(x,18,-35),IVORY,1)
    for x in range(-14,15):
        y=33+round(6*(1-((x)/14)**2));v.box(x,y-1,-35,x,y,-31,AMBER if x%3 else GOLD);v.set(x,y+1,-35,IVORY)
    v.box(7,26,-31,11,26,-30,WOOD);v.set(9,27,-30,BOOK)
    v.box(-2,25,-29,2,25,-27,CUT);v.box(-2,26,-29,2,28,-27,AIR)
    v.goal('Upper solar altar astronomical audience loggia',7,26,-29)
    # Deep carved reliefs along middle pyramid terrace sides, alternate
    # angular sun columns and colored gold courses on the massive stair mass.
    for side in (-1,1):
        for z in (-30,-21,-12):
            x=side*20
            v.line((x,14,z),(x+side*2,23,z),IVORY,1)
            v.box(x-1,21,z-2,x+1,22,z+2,GOLD)
            v.line((x+side*2,23,z),(x,28,z),TEAL,1)
    restore(v,p)
