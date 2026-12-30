"""P74: Asymmetric archive towers and substantial carved cliff necropolis."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral

def obsidian(v):
    # Two distinct tower wings transform the central cylinder into an
    # actual scholarly institution; the high west tower houses the archive
    # copies and the east lower tower houses a separate observatory.
    for cx,cz,r,top,deck,accent in ((-27,-9,10,52,42,PURPLE),(27,-10,8,36,28,TEAL)):
        v.octagon(cx,cz,14,top,r,SLATE,r-2)
        v.octagon(cx,cz,15,top-1,r-3,AIR)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            for y in range(15,top-5,10):
                x=cx+dx;z=cz+dz
                v.box(x-1,y,z-1,x+1,y+5,z+1,PURPLE if cx<0 else CYAN)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
                v.box(x-2,y+6,z-2,x+2,y+6,z+2,COPPER)
                v.column(x,z,y,y+5,COLUMN)
        for y in (14,28,42):
            if y>=top:continue
            v.octagon(cx,cz,y,y,r+1,COPPER,r-1)
            v.octagon(cx,cz,y,y,r-2,CUT)
            v.octagon(cx,cz,y+1,y+4,r-3,AIR)
            v.box(cx-3,y+1,cz-4,cx-1,y+1,cz-3,WOOD)
            v.set(cx-2,y+2,cz-4,BOOK)
            v.box(cx+3,y+1,cz+1,cx+3,y+4,cz+3,BOOK)
        # Crown geometry deliberately independent: lantern belfry and tall
        # ribbed peaked cone, with four projecting stone finials.
        v.octagon(cx,cz,top,top,r+1,IVORY)
        for y in range(top+1,top+12 if cx<0 else top+8):
            rr=max(1,round(r*(1-(y-top)/(12 if cx<0 else 8))**(.65 if cx<0 else 1.4)))
            v.octagon(cx,cz,y,y,rr,accent,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        for dx,dz in ((r-2,0),(-r+2,0),(0,r-2),(0,-r+2)):
            v.line((cx+dx,top-8,cz+dz),(cx+dx,top+3,cz+dz),COLUMN,1)
            v.set(cx+dx,top+4,cz+dz,GOLD)
        v.column(cx,cz,top,top+9 if cx<0 else top+6,COPPER)
        # Access from the existing central deck by a real buttressed bridge.
        x0,x1=sorted((cx,(-13 if cx<0 else 13)))
        v.box(x0,deck,cz-1,x1,deck,cz+1,CUT);v.box(x0,deck+1,cz-1,x1,deck+3,cz+1,AIR)
        for x in range(x0+2,x1,4):
            for z in (cz-2,cz+2):
                v.line((x,deck-4,z),(x,deck,z),COLUMN,1)
                v.column(x,z,deck+1,deck+4,IVORY)
            v.box(x,deck+5,cz-2,x,deck+5,cz+2,COPPER)
        v.box(x0,deck+6,cz-2,x1,deck+6,cz+2,SLATE)
        v.goal('West tower forbidden manuscript copying hall' if cx<0 else 'East tower meridian observation chamber',cx,deck+1,cz)
        ex,ez=supported_spiral(v,cx,cz,14,deck,3)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,14,cz-2,cx+2,14,cz+2,CUT)
        v.box(cx-2,15,cz-2,cx+2,17,cz+2,AIR)
        v.goal('West tower lower archival catalogue' if cx<0 else 'East tower lower instrument store',cx,15,cz)
    v.box(-23,25,-16,-23,26,-16,IVORY)
    v.box(-23,25,-16,-23,25,-15,IVORY)
    # Keep exact path to the original stair and high reading decks.
    v.box(-15,42,-9,-12,42,-7,CUT);v.box(-15,43,-9,-12,45,-7,AIR)
    v.box(12,28,-10,15,28,-7,CUT);v.box(12,29,-10,15,31,-7,AIR)

def blackamber(v):
    # Two broad colonnaded galleries cut out of the blank rear mountains,
    # joined to the original ancestor register. Rock roots are preserved.
    for side in (-1,1):
        cx=side*18
        v.box(cx-9,14,-30,cx+9,14,-21,CUT)
        v.box(cx-8,15,-29,cx+8,22,-21,AIR)
        v.box(cx-9,15,-31,cx+9,23,-30,SLATE)
        for x in range(cx-8,cx+9,4):
            pillar(v,x,-31,15,23,COLUMN,COPPER)
            v.box(x-1,14,-33,x+1,15,-29,IVORY)
            v.box(x-1,23,-33,x+1,24,-29,GOLD)
        for x in (cx-6,cx,cx+6):
            arch(v,x,15,-32,2,6,1,IVORY,GOLD)
            v.box(x-1,18,-30,x+1,20,-30,AMETHYST)
        for x in range(cx-9,cx+10):
            y=24+round((5 if side<0 else 8)*(1-abs(x-cx)/9))
            v.box(x,y-2,-33,x,y,-29,SLATE)
            if x%3==0:v.box(x,y+1,-33,x,y+1,-31,COPPER)
        # Different internal funerary rooms instead of identical alcoves.
        if side<0:
            for x in (cx-6,cx,cx+6):
                v.box(x-1,15,-27,x+1,16,-25,SLATE)
                v.set(x,17,-26,AMETHYST)
        else:
            for x in (cx-6,cx+6):
                v.box(x-1,15,-27,x+1,18,-25,BOOK)
            v.box(cx-3,15,-28,cx+3,15,-26,WOOD);v.set(cx,16,-27,GOLD)
        a,b=sorted((cx,0))
        v.box(a,14,-25,b,14,-23,CUT)
        v.box(a,15,-25,b,18,-23,AIR)
        v.goal('West carved ancestor sarcophagus gallery' if side<0 else 'East carved hereditary ledger court',cx,15,-24)
    # A third rear high chamber, actual upper platform above lower archive,
    # with a real staircase carved through the rock and a grand high portal.
    v.box(-7,26,-32,7,26,-19,CUT)
    v.box(-6,27,-31,6,34,-20,AIR)
    v.box(-8,27,-33,8,36,-32,SLATE)
    for x in (-7,-3,3,7):
        pillar(v,x,-34,27,36,COLUMN,IVORY)
        v.box(x-1,26,-35,x+1,27,-32,COPPER)
        v.box(x-1,36,-35,x+1,37,-32,GOLD)
    arch(v,0,27,-34,5,8,2,IVORY,AMETHYST)
    v.box(-5,27,-32,5,33,-31,AIR)
    v.box(-5,27,-29,-3,27,-26,WOOD);v.set(-4,28,-28,BOOK)
    v.box(3,27,-29,5,29,-26,SLATE);v.set(4,30,-28,AMETHYST)
    supported_stair(v,-5,-22,-5,-34,14,26,1,CUT)
    v.box(-5,26,-34,-2,26,-30,CUT);v.box(-5,27,-34,-2,29,-30,AIR)
    v.box(-6,14,-23,-4,14,-21,CUT);v.box(-6,15,-23,-4,17,-21,AIR)
    supported_stair(v,-5,-22,-5,-34,14,26,1,CUT)
    v.box(-4,26,-34,-2,26,-30,CUT);v.box(-4,27,-34,-2,29,-30,AIR)
    v.goal('High carved oath chamber overlooking rear necropolis',0,27,-28)
