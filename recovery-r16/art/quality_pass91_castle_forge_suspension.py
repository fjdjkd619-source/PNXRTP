"""P91: gothic keep front and inhabited lower Worldheart suspension."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def morrowveil(v):
    p=protected_routes(v)
    # Central keep gains a true gothic hall front, with sculpted twin
    # transept wings, multi-depth lancets and elevated royal audience
    # galleries looking out over the labyrinth courtyards.
    for cx,cz,h,deck,r in ((-12,-6,43,14,6),(12,-6,37,14,6)):
        v.octagon(cx,cz,0,h-9,r,DARK,r-2)
        v.octagon(cx,cz,1,h-10,r-2,AIR)
        v.octagon(cx,cz,0,0,r,CUT)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,1,z),(x,h-8,z),COLUMN,1)
            for y in range(7,h-10,9):
                v.box(x-1,y,z-1,x+1,y+5,z+1,AMETHYST)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
                v.box(x-2,y+6,z-2,x+2,y+6,z+2,TEAL)
        # Contrasting steep spire and asymmetrical crown with ribs.
        for y in range(h-8,h+1):
            rr=max(1,round(r*((h+1-y)/9)**(.55 if cx<0 else 1.2)))
            v.octagon(cx,cz,y,y,rr,SLATE if cx<0 else COPPER,max(1,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,CUT,rr)
        v.column(cx,cz,h-9,h+1,COLUMN)
        v.octagon(cx,cz,deck,deck,r-1,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        v.box(cx-2,1,cz+r-1,cx+2,5,cz+r+1,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West royal chamberlain tribune' if cx<0 else 'East royal herald tribune',cx,deck+1,cz)
    # Three nested pointed arcades project well forward of the keep;
    # actual entrance remains open at all depths and the audience
    # bridge joins the original royal gallery rather than blocking it.
    for z,rx,h,mat in ((-2,10,26,IVORY),(-4,8,24,COLUMN),(-6,7,22,TEAL)):
        arch(v,0,1,z,rx,h,2,mat,GOLD)
        for side in (-1,1):
            x=side*rx;v.box(x-1,0,z-1,x+1,2,z+1,SLATE)
    v.box(-12,14,-7,12,14,-3,CUT);v.box(-12,15,-7,12,18,-3,AIR)
    for x in range(-12,13):
        v.set(x,15,-2,IVORY if x%4 else GOLD)
        if abs(x)>2 and x%3==0:v.line((x,7,-2),(x,14,-2),COLUMN,1)
    v.box(-2,14,-13,2,14,-5,CUT);v.box(-2,15,-13,2,18,-5,AIR)
    for cx in (-12,12):
        ex,ez=supported_spiral(v,cx,-6,0,14,2);v.box(ex,15,ez,ex,17,ez,AIR)
    v.goal('Royal audience overlook above labyrinth',0,15,-5)
    restore(v,p)
    for cx in (-12,12):v.line((cx,30 if cx<0 else 26,-6),(cx,30 if cx<0 else 26,-12),COLUMN,1)

def worldheart(v):
    p=protected_routes(v)
    # The suspended forge now has a genuinely inhabited lower hanging
    # borough: distinct smiths' duty platforms braced to the mountain
    # ribs and reached by the original pilgrim approach. This is a
    # separate architectural layer below the existing forge and crypts.
    for side in (-1,1):
        cx=side*25;cz=-22 if side<0 else -18;deck=11 if side<0 else 13
        for y in range(4,deck):
            rr=max(2,round(8*(y-3)/(deck-3)))
            v.octagon(cx,cz,y,y,rr,SLATE if side<0 else DARK)
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,COPPER,rr)
        v.octagon(cx,cz,deck,deck,8,CUT);v.octagon(cx,cz,deck+1,deck+6,7,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(8*math.cos(a));z=cz+round(8*math.sin(a))
            pillar(v,x,z,deck+1,deck+7,COLUMN,COPPER)
            if t%90==0:v.line((x,deck+7,z),(round(x*1.35),deck+16,round(z*1.22)),SLATE,1)
        for y in range(deck+8,deck+14):
            rr=max(1,8-(y-deck-8));v.octagon(cx,cz,y,y,rr,COPPER if side<0 else TEAL,max(1,rr-2))
        v.column(cx,cz,deck+7,deck+14,COLUMN)
        # Individual station furniture: ore receiving and cooling
        # inspections, no artificial lava added or moved.
        v.box(cx-4,deck+1,cz-3,cx-1,deck+1,cz-1,WOOD);v.set(cx-3,deck+2,cz-2,LIGHT)
        v.box(cx+3,deck+1,cz-3,cx+4,deck+3,cz-1,BOOK);v.set(cx+3,deck+4,cz-2,AMETHYST)
        v.goal('West suspended raw ore receiving lodge' if side<0 else 'East hanging cooling inspection lodge',cx,deck+1,cz)
        # Two actual stepped routes from the visible entrance. Strong
        # tapered supporting ribs carry each platform into the pedestal.
        v.box(0,0,cz-1,side*7,0,cz+1,CUT);v.box(0,1,cz-1,side*7,3,cz+1,AIR)
        supported_stair(v,side*6,cz,side*25,cz,0,deck,3,CUT)
        v.box(cx-2,deck,cz-2,cx+2,deck,cz+2,CUT);v.box(cx-2,deck+1,cz-2,cx+2,deck+4,cz+2,AIR)
        v.line((side*12,2,-13),(side*23,deck-2,cz),SLATE,2)
        v.line((side*12,3,-13),(side*23,deck-1,cz),COPPER,1)
    restore(v,p)
