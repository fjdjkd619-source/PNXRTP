"""P78: high floating civic crossing and inhabited giant-seed branch crown."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
PALE='calcite';IRIS='purple_terracotta';JADE='oxidized_copper'

def nimbus(v):
    # A dramatic second-level bridge above the lower graded crossing:
    # full series of pointed stone apertures, arched hanging ribs and
    # high occupied gate towers mark the archipelago from far away.
    for cx,cz,base,deck,top in ((14,-12,10,27,51),(43,-7,20,36,49)):
        if cx==43:
            v.octagon(cx,cz,base,top,7,PALE,5)
            v.octagon(cx,cz,base+1,top-1,4,AIR)
            for x,z in circle_points(cx,cz,6)[::3]:pillar(v,x,z,base+1,top,COLUMN,JADE)
            for y in range(base+5,top-4,9):
                v.octagon(cx,cz,y,y,8,IRIS,6)
            for y in range(top+1,top+9):
                r=max(1,7-(y-top-1)//2)
                v.octagon(cx,cz,y,y,r,JADE,max(0,r-2))
            v.column(cx,cz,top,top+9,PALE);finial(v,cx,cz,top+9,GOLD)
            v.box(cx-6,top,cz-1,cx+6,top,cz+1,PALE)
            v.box(cx-3,base+1,cz+3,cx+3,base+6,cz+7,AIR)
        v.octagon(cx,cz,base,base,4,CUT)
        v.octagon(cx,cz,base+1,base+4,3,AIR)
        v.octagon(cx,cz,deck,deck,5,CUT);v.octagon(cx,cz,deck+1,deck+5,4,AIR)
        ex,ez=supported_spiral(v,cx,cz,base,deck,3)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.box(cx-2,base,cz+3,cx+2,base,cz+6,CUT);v.box(cx-2,base+1,cz+3,cx+2,base+3,cz+6,AIR)
        v.goal('High central wind-council outlook' if cx==14 else 'High east aerial bridge gatekeeper',cx,deck+1,cz)
    # Continuous graded span rises diagonally to the new east gate.
    # Structural trusses link the two rooted tower masses below the deck.
    for x in range(14,44):
        t=(x-14)/29;z=-12+round(5*t);y=27+round(9*t)
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-1,x,y+3,z+1,AIR)
        for side in (-1,1):
            zz=z+side*2;yy=y-round(9*math.sin(math.pi*t))
            v.box(x,yy-2,zz,x,yy,zz,PALE)
            v.box(x,y-1,zz,x,y,zz,JADE)
            if (x-14)%4==0:
                v.column(x,zz,yy,y+5,COLUMN)
                v.box(x-1,y+5,zz-1,x+1,y+5,zz+1,PALE)
        v.box(x,y+6,z-3,x,y+6,z+3,IRIS)
    # Overhead arches frame the high suspended avenue while leaving
    # an actual complete walkable staircase beneath.
    for x in (19,25,31,37):
        t=(x-14)/29;z=-12+round(5*t);y=27+round(9*t)
        for zz in range(z-2,z+3):
            yy=y+5+round(3*(1-abs(zz-z)/2));v.box(x,yy-1,zz,x,yy,zz,IVORY)
    v.goal('High windwright suspended avenue',29,33,-9)
    # Keep lower access, previously authored crossing and galleries.
    v.box(10,10,-10,14,10,-8,CUT);v.box(10,11,-10,14,13,-8,AIR)
    v.box(41,20,-7,45,20,-3,CUT);v.box(41,21,-7,45,23,-3,AIR)
    for cx,cz,base,deck in ((14,-12,10,27),(43,-7,20,36)):
        ex,ez=supported_spiral(v,cx,cz,base,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    # Lower bridge retains its original grade and headroom.
    supported_stair(v,16,-7,43,-7,10,20,5,IVORY)
    v.box(43,20,-8,66,20,-6,CUT);v.box(43,21,-8,66,23,-6,AIR)

def cloudseed(v):
    # Two monumental habitable branch pods emerge above the existing
    # side greenhouses. Different leaf vault geometries, tall glazed
    # panels, and carved root struts create a new distant silhouette.
    for cx,cz,r,high in ((-23,-5,7,50),(24,6,6,46)):
        v.octagon(cx,cz,34,34,r,CUT)
        v.octagon(cx,cz,35,high-8,r,WOOD,r-2)
        v.octagon(cx,cz,35,high-9,r-2,AIR)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz
            v.line((x,25,z),(x,high-6,z),LOG,1)
            v.box(x-1,37,z-1,x+1,high-10,z+1,ICE if cx<0 else GLASS)
            v.box(x-2,36,z-2,x+2,36,z+2,IVORY)
            v.box(x-2,high-9,z-2,x+2,high-9,z+2,COPPER)
        for y in range(high-7,high+1):
            rr=max(1,round(r*(1-(y-high+7)/8)**(.5 if cx<0 else 1.3)))
            v.octagon(cx,cz,y,y,rr,LEAF2 if cx<0 else LEAF,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,LOG,rr)
        v.column(cx,cz,high-8,high,COPPER)
        # Multiple branching load paths grow from existing greenhouse
        # roof/trunk, not floating unsupported bulb houses.
        for dz in (-4,4):
            v.line((cx,22,cz+dz),(cx- (3 if cx>0 else -3),34,cz+dz),LOG,2)
            v.line((cx-(8 if cx>0 else -8),24,cz),(cx,34,cz+dz),LOG,2)
        v.box(cx-3,35,cz-3,cx-1,35,cz-1,WOOD);v.set(cx-2,36,cz-2,AMETHYST)
        v.box(cx+2,35,cz-2,cx+3,37,cz+2,BOOK)
        a,b=sorted((cx,-10 if cx<0 else 10))
        v.box(a,34,cz-1,b,34,cz+1,CUT);v.box(a,35,cz-1,b,37,cz+1,AIR)
        for x in range(a+2,b,4):
            for z in (cz-2,cz+2):
                v.line((x,29,z),(x,34,z),LOG,1)
                pillar(v,x,z,35,40,LOG,IVORY)
            v.box(x-1,41,cz-2,x+1,41,cz+2,LEAF2)
        v.box(a,42,cz-2,b,42,cz+2,LEAF)
        v.goal('West suspended seed germination observatory' if cx<0 else 'East hanging botanical field library',cx,35,cz)
