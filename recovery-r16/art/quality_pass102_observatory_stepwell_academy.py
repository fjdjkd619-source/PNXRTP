"""P102: high research crossways, stepwell rim cloisters, Inkspire faculty bridges."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def stormglass(v):
    p=protected_routes(v)
    from flagship_stormglass_observatory import CHESTS,SPAWNERS
    for x,y,z in set(CHESTS)|set(SPAWNERS):
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):q=(x+dx,y+dy,z+dz);p[q]=v.at(*q)
    # The already expressive telescope remains dominant. Add physically
    # connected elevated scientific galleries between the existing two
    # research terraces and central meridian deck; no extra giant wheel.
    for side in (-1,1):
        cx=side*43;cz=-22
        v.octagon(cx,cz,46,46,7,CUT);v.octagon(cx,cz,47,51,5,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(7*math.cos(a));z=cz+round(7*math.sin(a))
            pillar(v,x,z,47,53,COLUMN,COPPER)
        for y in range(54,63 if side<0 else 60):
            rr=max(1,7-(y-54)//2);v.octagon(cx,cz,y,y,rr,TEAL if side<0 else COPPER,max(1,rr-2))
        v.column(cx,cz,53,63 if side<0 else 60,COLUMN)
        v.box(cx-3,47,cz-3,cx+3,47,cz-2,WOOD);v.set(cx,48,cz-3,BOOK)
        v.goal('West high meridian optics loggia' if side<0 else 'East celestial instrument loggia',cx+2,47,cz+1)
        for i in range(37):
            t=i/36;x=side*round(43-35*t);y=46-round(2*t);z=-22+round(5*math.sin(t*math.pi))
            v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
            for dz in (-3,3):
                v.set(x,y+1,z+dz,IVORY)
                if i%5==0:
                    v.line((x,y-8,z+dz),(x,y,z+dz),COLUMN,1)
                    pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
            if i<25:v.box(x,y+6,z-3,x,y+6,z+3,TEAL if side<0 else COPPER)
    restore(v,p)

def marigold(v):
    p=protected_routes(v)
    # The stepwell's open architecture is its identity. Add two real
    # upper rim cloisters on the north terrace, not a roof over the
    # descending well. One ochre reading tower and one open jade loggia.
    for cx,cz,deck,h,r in ((-20,-28,8,22,6),(20,-28,7,18,6)):
        v.octagon(cx,cz,0,h-7,r,SAND,r-2);v.octagon(cx,cz,1,h-8,r-2,AIR)
        v.octagon(cx,cz,0,0,r,CUT)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            pillar(v,x,z,1,h-6,COLUMN,TEAL)
            if t%120==0:v.box(x-1,4,z-1,x+1,7,z+1,'orange_stained_glass')
        v.octagon(cx,cz,deck,deck,r-1,CUT);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        for y in range(h-6,h+1):
            rr=max(1,round(r*((h+1-y)/7)**(.55 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,BRICK if cx<0 else TEAL,max(1,rr-2))
        v.column(cx,cz,h-7,h+1,COLUMN)
        v.box(cx-2,1,cz+r-1,cx+2,5,cz+r+1,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West upper marigold inscription cloister' if cx<0 else 'East upper water steward viewing arcade',cx,deck+1,cz)
    # Upper rim promenade extends across the north edge, outside the
    # main well void, giving a real elevated view of all descending tiers.
    for x in range(-20,21):
        y=8-round((x+20)/40);z=-28
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%4==0:
                v.line((x,0,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,TEAL)
        if abs(x)>6:v.box(x,y+6,z-3,x,y+6,z+3,BRICK)
    for cx,deck in ((-20,8),(20,7)):
        ex,ez=supported_spiral(v,cx,-28,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    v.goal('North elevated stepwell rim promenade',0,9,-28)
    restore(v,p)

def inkspire(v):
    p=protected_routes(v)
    # The academy's campus gains genuinely linked high teaching rooms
    # around the central library. Western open reading loggia differs
    # from the eastern enclosed alchemical archive, with separate roofs.
    for cx,cz,deck,h,r in ((-24,0,13,28,6),(23,5,14,30,6)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for dx,dz in ((-r,0),(r,0),(0,-r),(0,r)):
            x=cx+dx;z=cz+dz;v.line((x,deck-8,z),(x,deck,z),COLUMN,1);pillar(v,x,z,deck+1,deck+7,COLUMN,COPPER)
            v.box(x-1,deck+3,z-1,x+1,deck+5,z+1,PURPLE)
        for y in range(deck+8,h+1):
            rr=max(1,round(r*((h+1-y)/(h-deck-7))**(.55 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,SLATE if cx<0 else COPPER,max(1,rr-2))
        v.column(cx,cz,deck+7,h+1,COLUMN)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-3,deck+1,cz-3,cx+3,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        v.goal('West elevated manuscript seminar loggia' if cx<0 else 'East high alchemical research annex',cx,deck+1,cz)
        for i in range(25):
            t=i/24;x=round(cx*(1-t));z=round(cz+(12-cz)*t);y=deck+round((14-deck)*t)
            v.box(x-1,y,z-2,x+1,y,z+2,CUT);v.box(x-1,y+1,z-2,x+1,y+3,z+2,AIR)
            for dz in (-3,3):
                v.set(x,y+1,z+dz,IVORY)
                if i%4==0:
                    v.line((x,y-7,z+dz),(x,y,z+dz),COLUMN,1)
                    pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
            if abs(x)>7:v.box(x-1,y+6,z-3,x+1,y+6,z+3,SLATE if cx<0 else COPPER)
    restore(v,p)
    # The upper ceiling ornament joins adjacent actual masonry after
    # the new faculty opening; remove two detached copper fragments.
    v.box(1,18,8,3,18,8,COPPER)
    for pos in ((1,16,8),(1,16,10)):
        if v.names[v.at(*pos)]==COPPER:v.set(*pos,AIR)
