"""Nacre Canopy Conservatory: a botanists' glasshouse over living gardens.

A three-lobed glazed orchid shell, seed bank, plant laboratory, real contained
reflecting basins, and ascending canopy walk with lookout. Unregistered art.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_nacre_canopy_conservatory'
CHESTS={
 (-24,1,7):('The orchid keeper',[(4,'golden_carrot',3),(13,'emerald',4),(22,'book',1)]),
 (24,1,-7):('The seed catalogue',[(4,'enchanted_book',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
 (0,15,-18):('The canopy pollinator',[(4,'spyglass',1),(13,'diamond',1),(22,'emerald',3)])
}
def nacre_canopy_conservatory():
    v=Voxels(radius=44,low=-7,high=40)
    v.box(-31,-3,-27,31,-1,27,STONE)
    v.box(-32,0,-28,32,0,28,IVORY)
    v.box(-8,0,28,8,0,36,CUT);v.box(-4,1,27,4,5,36,AIR)
    # Three lobes of an articulated glasshouse roof: central tall nave,
    # lower asymmetrical seed and orchid rooms with opening into the aisle.
    for cx,rx,rz,h in ((0,16,24,28),(-23,10,19,17),(23,10,17,20)):
        for y in range(1,h+1):
            t=y/h;xx=max(1,round(rx*math.sqrt(max(.01,1-t*t))));zz=max(1,round(rz*math.sqrt(max(.01,1-t*t))))
            for x in range(cx-xx,cx+xx+1):
                for z in range(-zz,zz+1):
                    q=((x-cx)/xx)**2+(z/zz)**2
                    if .50<q<=1.12:
                        a=math.atan2(z/zz,(x-cx)/xx)
                        mat=COLUMN if abs(math.sin(a*6))<.17 else ICE if (y+x+z)%8 else CYAN
                        v.set(x,y,z,mat)
            if y%5==0:
                for k in range(72):
                    a=k*math.tau/72;x=cx+round(xx*math.cos(a));z=round(zz*math.sin(a))
                    v.set(x,y,z,TEAL)
        v.disk(cx,0,h-2,h,5,CUT);v.box(cx-2,h,-2,cx+2,h+1,2,CUT);v.set(cx,h+2,0,GOLD)
    # Architectural seams and buttresses reinforce the different lobes
    # rather than leaving glass faces as disconnected sculptural fragments.
    for x in (-30,-15,15,30):
        for z in (-16,-7,7,16):
            pillar(v,x,z,1,12,COLUMN,TEAL)
            v.box(x-1,12,z-1,x+1,13,z+1,CUT)
    for z in (-18,-9,0,9,18):
        arch(v,0,1,z,13,22,1,IVORY,GOLD)
    # Independent orchards, seed beds and path around real bounded water.
    for cx,cz in ((-11,13),(11,13),(0,-13)):
        v.disk(cx,cz,0,0,5,CUT);v.disk(cx,cz,1,1,5,IVORY)
        v.disk(cx,cz,1,1,3,WATER);v.disk(cx,cz,2,2,3,AIR)
        v.disk(cx,cz,2,2,5,TEAL,4)
    for x,z in ((-23,-14),(-23,14),(-30,-6),(23,-13),(23,13),(30,5)):
        v.box(x-2,1,z-2,x+2,1,z+2,GARDEN)
        v.column(x,z,2,7,LOG)
        v.disk(x,z,7,8,4,LEAF2);v.disk(x,z,9,9,3,LEAF);v.set(x,10,z,FLOWER)
    # West orchid laboratory: raised beds, tiered display banks, potting
    # bench and carved trellis. East is a formal seed archive instead.
    for z in (-10,0,10):
        v.box(-29,1,z-2,-26,1,z+2,GARDEN)
        for k in range(-1,2):v.set(-28,2,z+k,FLOWER if k else LEAF2)
        v.box(-29,3,z-2,-29,5,z+2,COLUMN)
        v.box(-28,5,z-2,-27,5,z+2,LEAF)
    v.box(-23,1,-4,-20,1,-2,WOOD);v.set(-22,2,-3,GOLD)
    v.box(19,1,-10,28,1,-8,WOOD)
    for x in (20,24,27):v.set(x,2,-9,BOOK)
    for z in (-12,0,10):
        v.box(29,1,z-2,30,4,z+2,BOOK)
        v.box(28,5,z-2,30,5,z+2,CUT)
    v.box(21,1,4,26,1,7,GARDEN)
    for x in (22,25):v.set(x,2,6,FLOWER)
    # Layered elevated orchid walk traces a crescent through the glass
    # nave; the upper lookout is genuinely accessible by a broad stair.
    v.box(-14,14,-20,14,14,-15,CUT)
    v.box(-14,14,-20,-10,14,6,IVORY)
    v.box(10,14,-20,14,14,6,IVORY)
    for z in range(-19,7,4):
        for x in (-14,14):
            pillar(v,x,z,1,14,COLUMN,TEAL)
            v.set(x,15,z,GOLD)
    for x in range(-13,14,3):v.set(x,15,-20,TEAL)
    supported_stair(v,-12,18,-12,-12,0,14,3,IVORY)
    v.box(-13,14,-17,-11,14,-12,CUT);v.box(-13,15,-17,-11,17,-12,AIR)
    # Detail the walkway: a bench, leaf-and-flower display and a small
    # botanical instrument; leave the central route intact.
    v.box(-8,15,-19,-4,15,-18,WOOD)
    v.box(4,15,-19,8,15,-18,GARDEN);v.set(5,16,-19,FLOWER);v.set(7,16,-19,LEAF2)
    v.column(11,-19,15,19,COLUMN);v.set(11,20,-19,AMETHYST)
    v.box(-4,1,24,4,5,36,AIR)
    v.box(-16,1,-3,-10,5,3,AIR);v.box(10,1,-3,16,5,3,AIR)
    supported_stair(v,-12,18,-12,-12,0,14,3,IVORY)
    v.box(-13,14,-18,13,14,-16,CUT);v.box(-13,15,-18,13,17,-16,AIR)
    v.box(-13,14,-16,-11,14,-12,CUT);v.box(-13,15,-16,-11,17,-12,AIR)
    v.goal('garden gate',0,1,35)
    v.goal('central nave',0,1,3)
    v.goal('orchid keeper',-24,1,8)
    v.goal('western beds',-22,1,-6)
    v.goal('seed catalogue',24,1,-6)
    v.goal('eastern seed beds',24,1,3)
    v.goal('upper stair exit',-12,15,-12)
    v.goal('canopy lookout',0,15,-17)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
