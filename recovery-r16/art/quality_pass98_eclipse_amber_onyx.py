"""P98: high funerary cloisters, monumental labyrinth gate, open chess loggias."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
AMBER='orange_stained_glass';OCHRE='yellow_terracotta';BLACK='polished_blackstone';PALE='smooth_quartz'

def eclipse(v):
    p=protected_routes(v)
    # Two distinct diagonal funerary pavilions occupy the previously
    # empty sky quadrants between the four existing ceremonial wings.
    # Curved cantilevered ribs tie them into the original pedestal;
    # actual walking decks connect to the common high promenade.
    for cx,cz,r,high in ((-31,-31,10,57),(31,31,9,60)):
        v.octagon(cx,cz,34,36,r,CUT);v.octagon(cx,cz,37,44,r-2,AIR)
        for i in range(8):
            a=i*math.tau/8;x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((round(x*.45),18,round(z*.45)),(x,35,z),DARK,2)
            v.line((round(x*.45),20,round(z*.45)),(x,36,z),IVORY,1)
            pillar(v,x,z,37,48,COLUMN,TEAL)
        for y in range(49,high+1):
            rr=max(1,round(r*((high+1-y)/(high-48))**(.55 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else PURPLE,max(1,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        v.column(cx,cz,48,high+1,COLUMN)
        for dx in (-5,5):
            v.box(cx+dx-1,37,cz-4,cx+dx+1,37,cz+3,WOOD);v.set(cx+dx,38,cz-3,BOOK)
        v.goal('West diagonal mourning manuscript cloister' if cx<0 else 'East sky memorial atlas pavilion',cx,37,cz)
        # Broad angled ambulatory with sculpted open quarter arches.
        for i in range(22):
            t=i/21;x=round(cx*t);z=round(cz*t);y=36
            v.box(x-2,y,z-2,x+2,y,z+2,CUT);v.box(x-2,y+1,z-2,x+2,y+4,z+2,AIR)
            if i>=9 and i%3==0:
                for dz in (-3,3):
                    v.line((x,28,z+dz),(x,36,z+dz),COLUMN,1)
                    pillar(v,x,z+dz,37,43,COLUMN,TEAL)
            if i>=9:v.box(x-2,44,z-2,x+2,44,z+2,TEAL if cx<0 else PURPLE)
    restore(v,p)
    for cx,cz,r in ((-31,-31,10),(31,31,9)):
        v.line((cx,48,cz),(cx+r,48,cz),COLUMN,1)
        v.line((cx,48,cz),(cx-r,48,cz),COLUMN,1)
    v.line((31,60,31),(33,60,31),COLUMN,1)
    v.column(-9,-10,36,38,STONE);v.column(-8,-10,37,39,STONE)

def amber(v):
    p=protected_routes(v)
    # Grandeur belongs to the gate sequence itself, not only the central
    # archive. Build a full asymmetric south gatehouse whose crossing
    # remains confined to the outer ring; no route bypasses the maze.
    for cx,cz,r,h,deck in ((-8,34,5,28,12),(8,34,5,24,12)):
        if cx<0:
            v.box(cx-r,0,cz-r,cx+r,h-5,cz+r,DARK);v.box(cx-r+1,1,cz-r+1,cx+r-1,h-6,cz+r-1,AIR)
        else:
            v.octagon(cx,cz,0,h-5,r,DARK,r-2);v.octagon(cx,cz,1,h-6,r-2,AIR)
        v.octagon(cx,cz,0,0,r,CUT)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz;pillar(v,x,z,1,h-4,COLUMN,OCHRE)
            for y in (6,13,20):
                if y+3<h-4:v.box(x-1,y,z-1,x+1,y+3,z+1,AMBER)
        v.box(cx-1,1,cz-r-1,cx+1,5,cz-r+1,AIR)
        v.octagon(cx,cz,deck,deck,r-1,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for y in range(h-4,h+1):
            rr=max(1,5-(y-h+4));v.octagon(cx,cz,y,y,rr,OCHRE if cx<0 else SLATE,max(1,rr-2))
        v.column(cx,cz,h-5,h+1,COLUMN)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West outer gate herald loft' if cx<0 else 'East outer gate caravan signal loft',cx,deck+1,cz)
    v.box(-8,12,31,8,12,37,CUT);v.box(-8,13,31,8,16,37,AIR)
    for z in (30,38):
        arch(v,0,1,z,6,11,2,IVORY,GOLD)
        for x in range(-8,9,3):v.box(x,13,z,x+1,14,z,OCHRE)
    for x in range(-7,8):
        y=17+round(4*(1-abs(x)/7));v.box(x,y-1,30,x,y,38,SLATE)
    for cx in (-8,8):
        ex,ez=supported_spiral(v,cx,34,0,12,2);v.box(ex,13,ez,ex,15,ez,AIR)
    v.goal('Outer gate upper procession crossing',0,13,34)
    restore(v,p)
    # The retained outer ceremonial arch needs its original front support.
    arch(v,0,1,38,5,8,2,IVORY,GOLD)
    for x in (-4,4):v.set(x,4,41,IVORY)

def onyx(v):
    p=protected_routes(v)
    # The chess court's identity remains centered on distinct giant
    # pieces. Add an actual elevated spectators' street with a white
    # open loggia on one side and dark manuscript pavilion on the other.
    for cx,cz,deck,r,h in ((-29,23,9,6,22),(29,23,9,6,20)):
        v.box(cx-r,deck,cz-r,cx+r,deck,cz+r,CUT)
        v.box(cx-r+1,deck+1,cz-r+1,cx+r-1,deck+5,cz+r-1,AIR)
        for dx in (-r,0,r):
            for dz in (-r,r):
                x=cx+dx;z=cz+dz;v.line((x,1,z),(x,deck,z),COLUMN,1)
                pillar(v,x,z,deck+1,deck+7,COLUMN,BLACK if cx<0 else IVORY)
        for z in (cz-r,cz+r):
            for x in (cx-3,cx+3):arch(v,x,deck+1,z,3,6,1,IVORY,BLACK)
        for x in range(cx-r-1,cx+r+2):
            y=deck+8+round((5 if cx<0 else 3)*(1-abs(x-cx)/(r+1)))
            v.box(x,y-1,cz-r-1,x,y,cz+r+1,BLACK if cx<0 else PALE)
            v.set(x,y+1,cz-r-1,GOLD)
        for z in (cz-3,cz+3):
            v.box(cx-4,deck+1,z,cx+4,deck+1,z,WOOD);v.box(cx-4,deck+2,z,cx+4,deck+2,z,SLATE)
        v.box(cx-2,deck+1,cz-1,cx+2,deck+1,cz+1,WOOD);v.set(cx,deck+2,cz,BOOK)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.goal('West onyx stratagem spectators loggia' if cx<0 else 'East ivory royal tournament loggia',cx+(-3 if cx<0 else 0),deck+1,cz+2)
        # Link to original strategy hall without covering the board.
        for x in range(min(cx,0),max(cx,0)+1):
            z=23;v.box(x,9,z-2,x,9,z+2,CUT);v.box(x,10,z-2,x,12,z+2,AIR)
            for dz in (-3,3):
                v.set(x,10,z+dz,IVORY if cx>0 else BLACK)
                if x%4==0:
                    v.line((x,3,z+dz),(x,9,z+dz),COLUMN,1)
                    pillar(v,x,z+dz,11,14,COLUMN,GOLD)
            if abs(x)>11:v.box(x,15,z-3,x,15,z+3,BLACK if cx<0 else PALE)
    restore(v,p)
    # The retained side sculptural pillars and royal ceiling ornament
    # receive actual bracket connections after the new passages are cut.
    for x in (-27,31):
        for z,target in ((15,17),(31,29)):
            v.line((x,10,z),(x,9,target),COLUMN,1)
    v.column(0,20,14,16,GOLD)
