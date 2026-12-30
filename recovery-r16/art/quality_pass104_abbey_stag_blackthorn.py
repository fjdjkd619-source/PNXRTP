"""P104: alpine cloister terraces, stag shrine galleries, Gothic bell crossing."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def frostfall(v):
    p=protected_routes(v)
    # Upper snow-covered cloisters are physically connected to the
    # abbey choir through two real rising bridges. Distinct architecture
    # between west pilgrim library and east botanical observation hall.
    for cx,cz,deck,h,r in ((-28,-5,14,30,6),(28,-5,14,27,6)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,deck-9,z),(x,deck,z),COLUMN,1);pillar(v,x,z,deck+1,deck+7,COLUMN,TEAL)
        for y in range(deck+8,h+1):
            rr=max(1,round(r*((h+1-y)/(h-deck-7))**(.55 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,SLATE if cx<0 else BLUE,max(1,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        v.column(cx,cz,deck+7,h+1,COLUMN)
        # Reuse the already inhabited y7 loft rather than disturb water
        # around the lower garden or the original central main stair.
        supported_stair(v,cx+4,3,cx+4,-4,7,deck,1,CUT)
        v.box(cx-1,deck,-6,cx+4,deck,-3,CUT);v.box(cx-1,deck+1,-6,cx+4,deck+3,-3,AIR)
        supported_stair(v,cx+4,3,cx+4,-4,7,deck,1,CUT)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        v.goal('West snow pilgrim upper reading cloister' if cx<0 else 'East alpine herb specimen gallery',cx,deck+1,cz)
        for i in range(17):
            t=i/16;x=round(cx*(1-t)+(-11 if cx<0 else 11)*t);z=round(cz+(-18-cz)*t);y=14
            v.box(x-1,y,z-2,x+1,y,z+2,CUT);v.box(x-1,y+1,z-2,x+1,y+3,z+2,AIR)
            if i%4==0:
                for dz in (-3,3):
                    v.line((x,7,z+dz),(x,y,z+dz),COLUMN,1);pillar(v,x,z+dz,y+2,y+5,COLUMN,TEAL)
            v.box(x-1,y+6,z-3,x+1,y+6,z+3,BLUE if cx>0 else SLATE)
    restore(v,p)

def staghorn(v):
    p=protected_routes(v)
    # Strengthen the recognizable carved stag head with dark recessed
    # eyes, articulated brow and nose inlay, and ornamental antler roots.
    for side in (-1,1):
        for i in range(9):
            x=side*(7+i);y=36+round(i*.65);z=3-round(i*.85)
            v.box(x-1,y-1,z-1,x+1,y+1,z+1,IVORY)
            v.set(x,y+2,z,GOLD if i%3==0 else CUT)
        for i in range(8):
            x=side*(10+i);y=41+round(1.3*i);z=-8+round(i*.3)
            v.box(x-1,y,z-1,x+1,y+1,z+1,'bone_block')
            if i%3==0:v.set(x,y,z+2,GOLD)
    v.box(-2,25,11,2,27,12,SLATE);v.set(0,28,12,GOLD)
    # Two inhabitable cliffside prayer galleries just below the carved
    # crown, open to the mountainous landscape and actually linked to
    # the existing high sanctuary through stone supported terraces.
    for cx,cz,deck,r,h in ((-14,0,19,5,32),(14,0,19,5,29)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for dx,dz in ((-r,0),(r,0),(0,-r),(0,r)):
            x=cx+dx;z=cz+dz;v.line((x,deck-10,z),(x,deck,z),COLUMN,1)
            pillar(v,x,z,deck+1,deck+6,COLUMN,GOLD)
        for y in range(deck+7,h+1):
            rr=max(1,round(r*((h+1-y)/(h-deck-6))**(.55 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,SLATE if cx<0 else 'spruce_planks',max(1,rr-2))
        v.column(cx,cz,deck+6,h+1,COLUMN)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        v.box(min(cx,0),deck,cz-2,max(cx,0),deck,cz+2,CUT);v.box(min(cx,0),deck+1,cz-2,max(cx,0),deck+3,cz+2,AIR)
        v.goal('West carved antler herb prayer terrace' if cx<0 else 'East high stag sanctuary loggia',cx,deck+1,cz)
    restore(v,p)
    for cx in (-14,14):v.line((cx,25,0),(cx,25,5),COLUMN,1)
    v.column(12,0,26,28,COLUMN);v.column(16,0,26,28,COLUMN)

def blackthorn(v):
    p=protected_routes(v)
    # The huge Gothic exterior now has an open bell gallery bridging
    # the two front towers, with deeply recessed tracery, red glass
    # and light sculpted stone ribbing. Original main nave stays open.
    for cx,deck in ((-26,24),(26,26)):
        v.octagon(cx,-22,deck,deck,7,CUT);v.octagon(cx,-22,deck+1,deck+5,5,AIR)
        for dx,dz in ((-7,0),(7,0),(0,-7),(0,7)):
            x=cx+dx;z=-22+dz;pillar(v,x,z,deck-4,deck+7,COLUMN,IVORY)
            v.box(x-1,deck+2,z-1,x+1,deck+5,z+1,'red_stained_glass')
        v.box(cx-3,deck+1,-25,cx+3,deck+1,-24,WOOD);v.set(cx,deck+2,-25,BOOK)
        if cx>0:
            ex,ez=supported_spiral(v,cx,-22,1,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck,-29,cx+2,deck,-20,CUT);v.box(cx-2,deck+1,-29,cx+2,deck+4,-20,AIR)
        v.goal('West upper Blackthorn bell crossing station' if cx<0 else 'East high carillon keeper gallery',cx,deck+1,-27)
    for x in range(-26,27):
        y=24+round((x+26)*2/52);z=-29
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%4==0:
                v.line((x,y-8,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+7,COLUMN,IVORY)
                v.box(x-1,y+6,z+dz-1,x+1,y+7,z+dz+1,SLATE)
        if abs(x)>5:v.box(x,y+8,z-3,x,y+8,z+3,SLATE)
    v.goal('Blackthorn elevated central bell crossing',0,26,-29)
    restore(v,p)
