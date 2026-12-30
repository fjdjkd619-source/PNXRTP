"""P105: cozy honey terraces, sparse bamboo teaching veranda, mushroom canopy lanes."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
HONEY='yellow_stained_glass';BAMBOO='bamboo_planks';MOSAIC='bamboo_mosaic';JADE='oxidized_copper';GREEN='green_terracotta';STEM='mushroom_stem';CAP='red_mushroom_block';BROWN='brown_mushroom_block'

def honeyveil(v):
    p=protected_routes(v)
    # A cozy upper honey-market walkway embraces the existing skep,
    # with hexagonal amber lantern bays and two distinct workshops.
    # Deliberately keep the apiary's intimate scale, no giant towers.
    for cx,cz,deck,r,h in ((-15,12,10,4,19),(15,12,9,4,18)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,deck-6,z),(x,deck,z),COLUMN,1);pillar(v,x,z,deck+1,deck+5,COLUMN,COPPER)
        for y in range(deck+6,h+1):
            rr=max(1,4-(y-deck-6));v.octagon(cx,cz,y,y,rr,HONEY if cx<0 else COPPER,max(1,rr-2))
        v.column(cx,cz,deck+5,h+1,COLUMN)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West honey wax display balcony' if cx<0 else 'East upper nectar tasting veranda',cx,deck+1,cz)
        z0=7 if cx<0 else 3
        v.box(cx-1,deck,min(z0,cz),cx+1,deck,max(z0,cz),CUT);v.box(cx-1,deck+1,min(z0,cz),cx+1,deck+3,max(z0,cz),AIR)
    for x in range(-15,16):
        y=10-round((x+15)/30);z=12+round(3*(1-(x/15)**2))
        v.box(x,y,z-1,x,y,z+1,CUT);v.box(x,y+1,z-1,x,y+3,z+1,AIR)
        for dz in (-2,2):
            v.set(x,y+1,z+dz,IVORY)
            if x%3==0:
                v.line((x,y-6,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
        if x%3==0:v.disk(x,z,y+6,y+6,2,HONEY)
    v.goal('Warm honeycomb upper herb walkway',0,11,15)
    restore(v,p)
    v.column(16,5,13,16,LOG)

def bamboo(v):
    p=protected_routes(v)
    # Retain exact sparse foothold policy: all new geometry sits above
    # the existing raised deck, within the original bounding box. One
    # open paper-drying leaf veranda contrasts the existing western tower.
    cx=14;cz=0;deck=18
    v.box(cx-5,deck,cz-5,cx+5,deck,cz+5,MOSAIC)
    v.box(cx-4,deck+1,cz-4,cx+4,deck+5,cz+4,AIR)
    for dx,dz in ((-4,-4),(4,-4),(-4,4),(4,4)):
        x=cx+dx;z=cz+dz;v.line((x,12,z),(x,deck,z),LOG,1);pillar(v,x,z,deck+1,deck+7,LOG,MOSAIC)
    for x in range(cx-6,cx+7):
        y=deck+8+round(5*(1-((x-cx)/6)**2))
        v.box(x,y-2,cz-5,x,y,cz+5,JADE if x%3 else GREEN)
        v.set(x,y+1,cz-5,MOSAIC)
    for x in (11,17):
        v.box(x-1,deck+1,-3,x+1,deck+1,-1,BAMBOO);v.set(x,deck+2,-2,BOOK)
    # Real ascending link from central rain ledger to the east veranda.
    for x in range(5,15):
        y=13+round(5*(x-5)/9);z=0
        v.box(x,y,z-1,x,y,z+1,MOSAIC);v.box(x,y+1,z-1,x,y+3,z+1,AIR)
        for dz in (-2,2):v.set(x,y+1,z+dz,JADE)
        if x%3==0:
            for dz in (-2,2):pillar(v,x,z+dz,y+2,y+5,LOG,MOSAIC)
        v.box(x,y+6,z-2,x,y+6,z+2,GREEN)
    v.goal('East upper bamboo paper drying veranda',14,19,0)
    # Delicate lattice and curved frontal awnings, grounded only on the
    # existing raised deck, make the campus feel intentionally crafted.
    for cx in (-14,14):
        for x in (cx-6,cx+6):pillar(v,x,10,3,10,LOG,MOSAIC)
        for x in range(cx-6,cx+7):
            y=10+round(3*(1-abs(x-cx)/6));v.box(x,y-1,10,x,y,11,JADE)
            if x%3==0:v.set(x,y+1,11,MOSAIC)
    restore(v,p)
    v.column(14,2,24,30,LOG)

def fablecap(v):
    p=protected_routes(v)
    from flagship_fablecap_canopy_hamlet import CHESTS
    for pos in CHESTS:p[pos]=v.at(*pos)
    # Cozy high canopy walkways are now covered with tiny leaf-like
    # fungal awnings. New perches below two different caps remain
    # modest artisan balconies rather than oversized city architecture.
    for x in range(-3,16):
        y=10+round(2*(x+3)/18);z=5
        if x%3==0:
            for dz in (-2,2):v.column(x,z+dz,y+1,y+5,STEM)
        v.disk(x,z,y+6,y+6,2,CAP if x<5 else BROWN)
        if x%4==0:v.set(x,y+5,z,LIGHT)
    for cx,cz,ground,deck,r,h in ((-10,5,10,16,4,23),(15,3,12,18,4,25)):
        v.octagon(cx,cz,deck,deck,r,WOOD);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,deck-5,z),(x,deck,z),STEM,1);pillar(v,x,z,deck+1,deck+5,STEM,IVORY)
        for y in range(deck+6,h+1):
            rr=max(1,4-(y-deck-6));v.disk(cx,cz,y,y,rr,CAP if cx<0 else BROWN,max(1,rr-2))
        v.column(cx,cz,deck+5,h+1,STEM)
        v.box(cx-3,deck,cz-2,cx,deck,cz,CUT);v.box(cx-3,deck+1,cz-2,cx,deck+3,cz,AIR)
        supported_stair(v,cx-3,cz+5,cx-3,cz-1,ground,deck,1,WOOD)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West canopy herbalist basket perch' if cx<0 else 'East fairy-cap seed storage balcony',cx,deck+1,cz)
    restore(v,p)
