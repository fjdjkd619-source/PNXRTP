"""P87: contrasting desert glassworks and distinctive living season crowns."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
RED='red_sandstone';CREAM='smooth_sandstone';AZURE='cyan_stained_glass';OX='oxidized_copper'

def saffron(v):
    protected=protected_routes(v)
    # Large rear elevated cooling hall and a distinct furnace chimney
    # tower create a layered industrial skyline behind the courtyard,
    # contrasting turquoise glazing against ochre sandstone.
    for cx,cz,r,high,deck in ((-18,-17,8,31,20),(18,-17,7,28,17)):
        v.octagon(cx,cz,0,high-7,r,CREAM,r-2)
        v.octagon(cx,cz,1,high-8,r-2,AIR)
        v.octagon(cx,cz,0,0,r,CUT)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz
            v.line((x,1,z),(x,high-7,z),COLUMN,1)
            for y in range(6,high-10,8):
                v.box(x-1,y,z-1,x+1,y+4,z+1,AZURE)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,RED)
                v.box(x-2,y+5,z-2,x+2,y+5,z+2,OX)
        if cx<0:
            # Warm kiln crown with massive tapered flue and copper rings.
            for y in range(high-6,high+5):
                rr=max(1,round(r*((high+5-y)/11)**.9))
                v.octagon(cx,cz,y,y,rr,RED,max(0,rr-2))
                if y%3==0:v.octagon(cx,cz,y,y,rr+1,COPPER,rr)
            v.column(cx,cz,high-7,high+6,SLATE)
        else:
            # Distinct open cooling lantern, deeply vaulted and
            # strongly turquoise contrasting against the other tower.
            for y in range(high-6,high+3):
                rr=max(1,round(r*((high+3-y)/9)**.55))
                v.octagon(cx,cz,y,y,rr,AZURE,max(0,rr-2))
                if y%2==0:v.octagon(cx,cz,y,y,rr+1,OX,rr)
            v.column(cx,cz,high-6,high+3,COPPER)
        v.octagon(cx,cz,deck,deck,r-2,CUT);v.octagon(cx,cz,deck+1,deck+4,r-3,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,AMETHYST if cx<0 else GLASS)
        v.box(cx-2,0,cz+3,cx+2,0,cz+r,CUT);v.box(cx-2,1,cz+3,cx+2,3,cz+r,AIR)
        v.goal('West high glass furnace survey chamber' if cx<0 else 'East high cooling and glass color gallery',cx,deck+1,cz)
    # Monumental contrasting rear vault unites the two different
    # volumes while leaving the original ground entry and fountain open.
    for x in range(-18,19):
        y=20-round((x+18)*3/36);z=-17
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for zz in (z-3,z+3):
            v.box(x,y,zz,x,y+1,zz,CREAM)
            if x%4==0:
                v.line((x,y-6,zz),(x,y,zz),COLUMN,1)
                pillar(v,x,zz,y+2,y+5,COLUMN,OX)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL)
    v.goal('Elevated saffron glass sorting bridge',0,19,-17)
    for cx,deck in ((-18,20),(18,17)):
        ex,ez=supported_spiral(v,cx,-17,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    restore(v,protected)

def hourglass(v):
    protected=protected_routes(v)
    # The upper two timekeeper crowns become drastically different
    # inhabited seasonal sanctuaries. A spring glass botanical crown
    # and winter clock belfry both have actual accessible floor decks.
    for cx,accent in ((-56,'pink_stained_glass'),(56,ICE)):
        v.octagon(cx,0,96,96,13,CUT)
        v.octagon(cx,0,97,103,10,AIR)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(12*math.cos(a));z=round(12*math.sin(a))
            pillar(v,x,z,97,108,COLUMN,COPPER)
            v.box(x-2,106,z-2,x+2,107,z+2,IVORY)
        if cx<0:
            # Floral conservatory with open petal lobes and a rounded
            # glass crown, distinct from the original conical tube.
            for y in range(104,114):
                r=max(2,round(13*((114-y)/10)**.55))
                v.octagon(cx,0,y,y,r,accent,max(0,r-2))
                if y%3==0:v.octagon(cx,0,y,y,r+1,IVORY,r)
            for x,z in ((cx-7,-6),(cx+7,-6),(cx-7,6),(cx+7,6)):
                v.box(x-2,97,z-2,x+2,97,z+2,GARDEN)
                v.column(x,z,98,102,LOG);v.disk(x,z,102,103,3,LEAF2);v.set(x,104,z,FLOWER)
            v.column(cx,0,104,115,OX);v.set(cx,116,0,GOLD)
            v.octagon(cx,0,112,112,6,COPPER)
        else:
            # Tall winter belfry with ice buttresses, sharp open
            # cathedral needle and independently framed clock faces.
            for x in range(cx-13,cx+14):
                yy=105+round(10*(1-abs(x-cx)/13))
                v.box(x,yy-2,-12,x,yy,12,BLUE)
                if x%3==0:v.box(x,yy+1,-12,x,yy+1,12,IVORY)
            for x,z in ((cx-10,-9),(cx+10,-9),(cx-10,9),(cx+10,9)):
                v.line((x,99,z),(x,112,z),COLUMN,1)
                v.set(x,113,z,AMETHYST)
            for x,z in ((cx-8,-7),(cx+8,-7)):
                v.box(x-2,97,z-2,x+2,97,z+2,SNOW)
                v.column(x,z,98,103,ICE);v.set(x,104,z,AMETHYST)
            v.column(cx,0,107,117,COPPER);v.set(cx,118,0,GOLD)
        # Real interior approach from existing last stair landings.
        v.box(cx-4,96,8,cx+4,96,20,CUT);v.box(cx-4,97,8,cx+4,99,20,AIR)
        v.box(cx-4,97,-7,cx-1,97,-5,WOOD);v.set(cx-3,98,-6,BOOK)
        v.goal('High spring living crown conservatory' if cx<0 else 'High winter clock belfry',cx,97,0)
    # Distinct seasonal terraces on the outside of the two lower
    # tower stages, actual horticulture galleries rather than more
    # repeating mechanical floors. No water added or guard cells changed.
    for cx,level,cz,summer in ((-56,72,-20,True),(56,48,20,False)):
        v.box(cx-12,level,cz-6,cx+12,level,cz+6,CUT)
        v.box(cx-11,level+1,cz-5,cx+11,level+4,cz+5,AIR)
        for x in (cx-9,cx,cx+9):
            for z in (cz-5,cz+5):
                pillar(v,x,z,level+1,level+8,COLUMN,COPPER)
        for x in (cx-6,cx+6):
            v.box(x-2,level+1,cz-4,x+2,level+1,cz-2,GARDEN if summer else 'podzol')
            v.column(x,cz-3,level+2,level+5,LOG)
            v.disk(x,cz-3,level+5,level+6,3,LEAF2 if summer else LEAF)
        for x in range(cx-12,cx+13):
            yy=level+9+round(6*(1-abs(x-cx)/12))
            v.box(x,yy-1,cz-6,x,yy,cz+6,TEAL if summer else 'orange_stained_glass')
        v.goal('High summer canopy study terrace' if summer else 'Autumn elevated orchard gallery',cx,level+1,cz)
    restore(v,protected)
