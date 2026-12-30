"""P94: distinct fortress gatehouse, funerary pylon courts, crystalline terraces."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def ravencrag(v):
    p=protected_routes(v)
    # Fortress entrance becomes a full asymmetric defensive gatehouse,
    # with a square western command tower and octagonal eastern belfry.
    # The upper gate gallery has a real route and a clear central throat.
    for cx,cz,h,deck,r in ((-9,-31,31,16,5),(9,-31,27,16,5)):
        if cx<0:
            v.box(cx-r,0,cz-r,cx+r,h-5,cz+r,DARK);v.box(cx-r+1,1,cz-r+1,cx+r-1,h-6,cz+r-1,AIR)
        else:
            v.octagon(cx,cz,0,h-5,r,DARK,r-2);v.octagon(cx,cz,1,h-6,r-2,AIR)
        v.octagon(cx,cz,0,0,r,CUT)
        for dx,dz in ((-r,0),(r,0),(0,-r),(0,r)):
            x=cx+dx;z=cz+dz;pillar(v,x,z,1,h-4,SLATE,IVORY)
            for y in (7,15,22):
                if y+3<h-4:
                    v.box(x-1,y,z-1,x+1,y+3,z+1,"red_stained_glass")
                    v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
        v.box(cx-2,1,cz+r-1,cx+2,5,cz+r+1,AIR)
        v.octagon(cx,cz,deck,deck,r-1,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        if cx<0:
            v.box(cx-6,h-4,cz-6,cx+6,h-3,cz+6,IVORY)
            for x in range(cx-6,cx+7,3):
                for z in (cz-6,cz+6):v.box(x,h-2,z,x+1,h,z,DARK)
            for z in range(cz-6,cz+7,3):
                for x in (cx-6,cx+6):v.box(x,h-2,z,x,h,z+1,DARK)
        else:
            for y in range(h-4,h+1):
                rr=max(1,5-(y-h+4));v.octagon(cx,cz,y,y,rr,TEAL,max(1,rr-2))
            v.column(cx,cz,h-5,h+1,COLUMN)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West barbican command post' if cx<0 else 'East gate signal belfry',cx,deck+1,cz)
    v.box(-9,16,-34,9,16,-28,CUT);v.box(-9,17,-34,9,20,-28,AIR)
    for z in (-35,-27):
        arch(v,0,7,z,6,9,2,IVORY,GOLD)
        for x in range(-9,10,3):v.box(x,17,z,x+1,18,z,DARK)
    for x in range(-8,9):
        y=21+round(4*(1-abs(x)/8));v.box(x,y-1,-35,x,y,-27,SLATE)
    for cx in (-9,9):
        ex,ez=supported_spiral(v,cx,-31,0,16,2);v.box(ex,17,ez,ex,19,ez,AIR)
    v.goal('Guarded upper barbican crossing',0,17,-31)
    restore(v,p)
    v.box(3,17,-27,6,17,-27,SLATE);v.line((9,23,-31),(13,23,-31),COLUMN,1)

def scarab(v):
    p=protected_routes(v)
    # Monumental Egyptian-inspired pylon court, built as broad tapered
    # masses with dark recessed surfaces, turquoise sun-glyph bands,
    # actual ceremonial chambers, and a continuous processional gallery.
    for cx,cz,rx,rz,high,deck in ((-15,23,9,6,26,12),(15,23,8,7,23,12)):
        for y in range(0,high+1):
            r=max(4,rx-y//6);q=max(3,rz-y//8)
            v.box(cx-r,y,cz-q,cx+r,y,cz+q,SAND if y%6 else CUT)
            if 1<=y<high-2:v.box(cx-r+2,y,cz-q+2,cx+r-2,y,cz+q-2,AIR)
        v.box(cx-2,1,cz+rz-1,cx+2,6,cz+rz+1,AIR)
        for side in (-1,1):
            for z in (cz-rz,cz+rz):
                v.line((cx+side*(rx-1),2,z),(cx+side*4,high-1,z),COLUMN,1)
                for y in (7,14,20):
                    if y+3<high:v.box(cx+side*2-1,y,z,cx+side*2+1,y+3,z,TEAL)
        for y in (high-2,high):v.box(cx-6,y,cz-5,cx+6,y,cz+5,GOLD if y==high-2 else TEAL)
        v.box(cx-4,deck,cz-4,cx+4,deck,cz+4,CUT);v.box(cx-3,deck+1,cz-3,cx+3,deck+5,cz+3,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West embalmer high pylon chamber' if cx<0 else 'East solar litany pylon chamber',cx,deck+1,cz)
    # Wide double colonnade across the funeral avenue, with readable
    # stone-sun geometry and actual open elevated processional bridge.
    v.box(-15,12,20,15,12,26,CUT);v.box(-15,13,20,15,16,26,AIR)
    for x in range(-14,15,4):
        for z in (19,27):
            pillar(v,x,z,1,11,COLUMN,GOLD)
            v.box(x-1,11,z-1,x+1,12,z+1,TEAL)
    for z in (20,26):
        for x in range(-15,16):v.set(x,13,z,GOLD if x%4==0 else IVORY)
    v.box(-15,18,19,15,18,27,TEAL)
    for side in (-1,1):
        for i in range(11):
            x=side*round(6+i);y=19+round(3*math.sin(i*math.pi/10));z=27
            v.box(x,y,z,x,y+1,z+1,GOLD)
    for cx in (-15,15):
        ex,ez=supported_spiral(v,cx,23,0,12,2);v.box(ex,13,ez,ex,15,ez,AIR)
    v.goal('Elevated funeral procession arcade',0,13,23)
    restore(v,p)

def geode(v):
    p=protected_routes(v)
    # The violet mountain becomes explicitly inhabitable high on both
    # cliff faces. Carved galleries grow from the dark rock and project
    # into the landscape, their pale rib structure embracing crystalline
    # growths. Side guilds have distinct roof profiles and functions.
    for cx,cz,deck,r,h in ((-27,4,30,7,43),(27,4,34,6,45)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+6,r-2,AIR)
        for dx,dz in ((-r,0),(r,0),(0,-r),(0,r)):
            x=cx+dx;z=cz+dz
            v.line((x,deck-13,z-4),(x,deck,z),COLUMN,1)
            pillar(v,x,z,deck+1,deck+7,COLUMN,AMETHYST)
            for y in (deck-6,deck-2):v.box(x-1,y,z-1,x+1,y,z+1,IVORY)
        for z in (cz-r,cz+r):
            arch(v,cx,deck+1,z,r-1,7,2,IVORY,TEAL)
            v.box(cx-r,deck+8,z-1,cx+r,deck+8,z+1,CUT)
        for y in range(deck+9,h+1):
            rr=max(1,round(r*((h+1-y)/(h-deck-8))**(.6 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,AMETHYST if cx<0 else TEAL,max(1,rr-2))
        v.column(cx,cz,deck+8,h+1,COLUMN)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,1,cz+4,cx+2,5,cz+7,AIR)
        v.goal('West elevated crystal assay pavilion' if cx<0 else 'East high geomantic observatory',cx,deck+1,cz)
    # Central curved cross-mountain faculty bridge. Asymmetric gradual
    # rises connect the original high faculty chamber to the new levels.
    for x in range(-27,28):
        y=30+round((x+27)*4/54);z=4+round(7*math.sin((x+27)*math.pi/54))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%4==0:
                v.line((x,y-9,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,AMETHYST)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL)
    v.goal('High geode faculty cliff bridge',0,33,11)
    for cx,deck in ((-27,30),(27,34)):
        ex,ez=supported_spiral(v,cx,4,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    restore(v,p)
    v.column(25,4,42,45,COLUMN);v.column(29,4,42,45,COLUMN)
