"""P116: canopy seed galleries, gossamer weaving, peacock and crane courts."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
PATINA='oxidized_copper';BRONZE='cut_copper';VIOLET='purple_terracotta';ROSE='pink_terracotta';JADE='green_terracotta';PEARL='calcite'
def nacre(v):
    import flagship_nacre_canopy_conservatory as m
    p=keep(v,m)
    # Upper conservatory crescent continues across a real viewing bridge,
    # opening seasonal plant display bays beneath the central glass roof.
    v.box(-12,14,-16,12,14,-9,CUT);v.box(-11,15,-16,11,18,-9,AIR)
    for x in (-10,-4,4,10):
        pillar(v,x,-9,15,22,COLUMN,TEAL)
        v.line((x,14,-9),(x,8,-11),IVORY,1)
    for x in range(-13,14):
        y=22+round(4*(1-((x)/13)**2));v.box(x,y-1,-11,x,y,-8,ICE if x%3 else TEAL)
    for x in (-8,8):
        v.box(x-2,15,-11,x+2,15,-10,GARDEN);v.set(x,16,-11,LEAF2)
    v.box(-2,14,-17,2,14,-11,CUT);v.box(-2,15,-17,2,17,-11,AIR)
    v.goal('Upper canopy seasonal orchid viewing bridge',0,15,-12)
    # Clarify the glass silhouette with continuous carved ribs, distinct
    # finial collars and tiered side gables, not additional arbitrary noise.
    for cx,h,r in ((-23,17,10),(23,20,10)):
        for z in (-12,10):
            for i in range(-r+2,r-1):
                y=h-5+round(5*(1-((i)/(r-2))**2));v.box(cx+i,y,z,cx+i,y+1,z,IVORY)
                if i%4==0:v.set(cx+i,y+2,z,TEAL)
        for x in (cx-r+2,cx+r-2):v.column(x,10,7,h-4,COLUMN)
    restore(v,p)

def gossamer(v):
    import flagship_gossamer_spire_silk_guild as m
    p=keep(v,m)
    # High weave gallery becomes an actual projecting merchant inspection
    # promenade with side loggias, supported by loom framework.
    v.box(-12,26,10,12,26,18,CUT);v.box(-11,27,10,11,31,17,AIR)
    for x in (-11,-5,5,11):
        pillar(v,x,18,27,34,COLUMN,GOLD)
        v.line((x,26,18),(x,18,11),IVORY,1)
    for x in range(-13,14):
        y=34+round(5*(1-((x)/13)**2));v.box(x,y-1,15,x,y,19,VIOLET if x%3 else ROSE);v.set(x,y+1,19,GOLD)
    for x in (-8,8):
        v.box(x-2,27,15,x+2,27,17,WOOD);v.set(x,28,16,BOOK)
    v.box(-3,26,14,3,26,17,CUT);v.box(-3,27,14,3,29,17,AIR)
    v.goal('Upper woven merchant gallery',7,27,13)
    # Two tall loom towers previously had near-identical band patterns.
    # West receives an asymmetric projecting balcony bay; east receives
    # taller light carved vertical ribs and an angular gilded accent.
    for cx,h in ((-13,50),(13,58)):
        for z in (-12,-4):
            for side in (-1,1):
                x=cx+side*7
                v.line((x,20,z),(x+side,36,z),IVORY,1)
                v.line((x+side,36,z),(x,h-5,z),COLUMN,1)
        if cx<0:
            v.box(cx-9,38,-10,cx-6,38,-5,CUT);v.box(cx-9,39,-10,cx-9,40,-5,GOLD)
            for z in (-10,-5):v.line((cx-9,38,z),(cx-6,32,z),IVORY,1)
        else:
            for i in range(7):
                y=48+i;v.box(cx-3, y,-15,cx+3,y,-14,IVORY if i%2 else ROSE)
                v.set(cx,y,-16,GOLD)
    restore(v,p)

def peacock(v):
    import flagship_emerald_peacock_court as m
    p=keep(v,m)
    # Upper audience gallery extends onto a covered diplomatic loggia,
    # distinguishing the previously similar domed side buildings.
    v.box(-23,14,-8,-11,14,7,CUT);v.box(-22,15,-8,-11,18,6,AIR)
    for z in (-8,-1,6):
        pillar(v,-23,z,15,21,COLUMN,TEAL)
        v.line((-23,14,z),(-25,7,z),IVORY,1)
    for z in range(-9,8):
        y=21+round(5*(1-((z+1)/8)**2));v.box(-24,y-1,z,-21,y,z,TEAL);v.set(-24,y+1,z,GOLD)
    v.box(-20,15,4,-17,15,6,WOOD);v.set(-19,16,5,BOOK)
    v.box(-14,14,-4,-10,14,-2,CUT);v.box(-14,15,-4,-10,17,-2,AIR)
    v.goal('Upper west ambassador ceremonial loggia',-18,15,1)
    # Rich sculpted fan-like porticos diversify the two dome bases. The
    # peacock remains recognizably avian, no generic towering enlargement.
    for cx,base,h,c in ((-20,13,22,TEAL),(20,13,19,PRISM)):
        for x in range(cx-6,cx+7):
            y=base+round((h-base)*(1-((x-cx)/6)**2));v.box(x,y-1,7,x,y,10,c);v.set(x,y+1,10,GOLD)
        for x in (cx-6,cx+6):v.line((x,2,8),(x,14,8),IVORY,1)
    for x in (-12,12):v.line((x,24,7),(x,29,3),GOLD,1)
    for x in (-12,12):v.line((x,24,7),(x,19,14),IVORY,1)
    restore(v,p)

def crane(v):
    import flagship_windlace_crane_court as m
    p=keep(v,m)
    # East upper birdwatch platform extends to a shaded veranda with
    # actual seated survey station, preserving koi water cells.
    v.box(18,6,7,27,6,15,WOOD);v.box(19,7,7,26,10,14,AIR)
    for x in (19,23,26):
        pillar(v,x,15,7,13,LOG,PEARL)
        v.line((x,6,15),(x,2,13),LOG,1)
    for x in range(18,28):
        y=13+round(4*(1-((x-22.5)/5)**2));v.box(x,y-1,12,x,y,16,TEAL if x%3 else PEARL);v.set(x,y+1,16,COPPER)
    v.box(24,7,13,26,7,14,WOOD);v.set(25,8,14,BOOK)
    v.box(21,6,8,23,6,12,WOOD);v.box(21,7,8,23,9,12,AIR)
    v.goal('Upper covered crane migration survey veranda',21,7,13)
    # Articulated trailing feathers: high contrasting edged curves rather
    # than an unreadable flat white sculpture; original avian silhouette kept.
    for side in (-1,1):
        for k in range(4):
            x=side*(8+k*3);y=27+round(k*.7);z=16+k//2
            v.line((x,y,z),(x+side*2,y-2,z+3),IVORY,1)
            v.line((x+side*2,y-2,z+3),(x+side*3,y-3,z+5),PEARL,1)
            v.set(x+side*3,y-3,z+5,COPPER)
    restore(v,p)
