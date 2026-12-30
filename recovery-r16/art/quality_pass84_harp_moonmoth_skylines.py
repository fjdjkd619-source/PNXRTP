"""P84: inhabited wind-harp sanctuary and recognizable moonmoth wings."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
PINK='pink_stained_glass';LAV='purple_terracotta';OX='oxidized_copper'

from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
def preserve(v,positions):
    p=protected_routes(v)
    for x,y,z in positions:
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):
                    q=(x+dx,y+dy,z+dz);p[q]=v.at(*q)
    return p
def zephyra(v):
    from flagship_zephyra_singing_arch import CHESTS
    protected=preserve(v,CHESTS)
    # The huge harp is now embraced by two genuinely large, unequal
    # rear score halls. The soaring musical centerpiece stays open.
    for cx,cz,r,high in ((-24,-10,8,27),(24,-11,7,32)):
        v.octagon(cx,cz,0,0,r,CUT)
        v.octagon(cx,cz,1,high-7,r,IVORY,r-2)
        v.octagon(cx,cz,1,high-8,r-2,AIR)
        v.box(cx-2,1,cz+r-2,cx+2,6,cz+r,AIR)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz
            v.line((x,1,z),(x,high-7,z),COLUMN,1)
            for y in range(6,high-9,9):
                v.box(x-1,y,z-1,x+1,y+4,z+1,ICE)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,OX)
                v.box(x-2,y+5,z-2,x+2,y+5,z+2,CUT)
        if cx<0:
            for y in range(high-6,high+1):
                rr=max(1,round(r*((high+1-y)/7)**.6))
                v.octagon(cx,cz,y,y,rr,TEAL,max(0,rr-2))
                if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
            v.column(cx,cz,high-7,high+1,COPPER)
        else:
            for x in range(cx-r-1,cx+r+2):
                yy=high-6+round(8*(1-abs(x-cx)/(r+1)))
                v.box(x,yy-2,cz-r-1,x,yy,cz+r+1,OX)
                if x%3==0:v.box(x,yy+1,cz-r-1,x,yy+1,cz+r+1,IVORY)
        v.octagon(cx,cz,14,14,r-2,CUT);v.octagon(cx,cz,15,19,r-3,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,14,3);v.box(ex,15,ez,ex,17,ez,AIR)
        v.box(cx-3,15,cz-4,cx-1,15,cz-2,WOOD);v.set(cx-2,16,cz-3,BOOK)
        v.box(cx+3,1,cz-4,cx+4,4,cz+2,BOOK)
        a,b=sorted((cx,-13 if cx<0 else 13))
        v.box(a,0,-7,b,0,-5,CUT);v.box(a,1,-7,b,3,-5,AIR)
        v.goal('West high choir scores recital room' if cx<0 else 'East high harpwright instrument study',cx,15,cz)
    # Grand suspended bridge above rear score archive, connecting both
    # music study towers without obstructing the monumental harp strings.
    v.box(-24,14,-11,24,14,-9,CUT);v.box(-24,15,-11,24,17,-9,AIR)
    for x in range(-22,23,5):
        for z in (-12,-8):
            v.line((x,9,z),(x,14,z),COLUMN,1)
            pillar(v,x,z,15,20,COLUMN,OX)
        v.box(x-1,21,-12,x+1,21,-8,TEAL)
    v.box(-24,22,-12,24,22,-8,IVORY)
    v.goal('Elevated wind-score crossing',0,15,-10)
    for cx,cz in ((-24,-10),(24,-11)):
        ex,ez=supported_spiral(v,cx,cz,0,14,3);v.box(ex,15,ez,ex,17,ez,AIR)

    restore(v,protected)

def moonmoth(v):
    from flagship_moonmoth_hatchery import CHESTS,SPAWNERS
    protected=preserve(v,set(CHESTS)|set(SPAWNERS))
    # Giant moth silhouette: two asymmetrically shaped pairs of real
    # curved glass wings, rose-lavender petal panels, strong dark veins
    # and contrasting edges. The wings root physically in the central
    # greenhouse and lateral nursery shells, with no arbitrary floating
    # ornament. It reads as a single moth from a distance.
    for side in (-1,1):
        for x in range(7,31):
            t=(x-7)/23
            yy=17+round(13*math.sin(math.pi*t*.82))
            depth=round(4*math.sin(math.pi*t))
            z=-4-depth
            height=max(2,round(10*math.sin(math.pi*t)))
            for y in range(yy-height,yy+3):
                # organic tapered positive shape and two contrasting
                # separated glass panels below a pale sculpted vein.
                xx=side*x
                mat=IVORY if y in (yy-height,yy+2) else PINK if (y-yy)%6<3 else 'purple_stained_glass'
                v.box(xx,y,z-1,xx,y,z+1,mat)
            if x%4==0:
                v.line((side*x,yy-height,z),(side*x,yy+2,z),LAV,1)
            # Structural wing root continuing to the original greenhouse.
            if x in (8,12,16,20,24,28):
                v.line((side*9,8,-4),(side*x,yy-height,z),IVORY,1)
        # Lower distinct fan lobe projects over original nursery pod.
        for i in range(17):
            x=side*(8+i);y=10+round(8*math.sin(math.pi*i/16));z=8+round(4*math.sin(math.pi*i/16))
            v.box(x-1,y-2,z-1,x+1,y,z+1,IVORY)
            v.box(x,y+1,z,x,y+3,z,PINK)
            if i%4==0:v.line((side*14,7,8),(x,y,z),LAV,1)
        v.line((side*7,9,0),(side*20,15,12),IVORY,1)
    # Broaden the forewings in depth to make a proper moth's wing
    # volume, and add two recognizable eye-spots on each upper panel.
    for side in (-1,1):
        for x in range(13,30):
            t=(x-13)/16
            yy=22+round(7*math.sin(math.pi*t))
            z=-7+round(4*t)
            for dy in range(-5,5):
                if (dy/6)**2+((x-21)/9)**2>1:continue
                xx=side*x
                for dz in range(-2,3):
                    v.set(xx,yy+dy,z+dz,PINK if abs(dy)<4 else IVORY)
            if x%4==0:v.line((side*x,yy-5,z),(side*x,yy+4,z),LAV,1)
        for cx,y0,z0 in ((side*21,25,-5),(side*27,23,-4)):
            for dy in range(-3,4):
                for dx in range(-3,4):
                    d=dx*dx+dy*dy
                    if 5<=d<=10:v.set(cx+dx,y0+dy,z0-3,IVORY)
                    elif d<=4:v.set(cx+dx,y0+dy,z0-3,AMETHYST)
            v.box(cx-1,y0-1,z0-2,cx+1,y0+1,z0,COPPER)
    # High internal greenhouse observation balcony connects the old
    # silk-chart gallery upward to the enormous stained-glass wings.
    v.octagon(0,-5,18,18,8,CUT);v.octagon(0,-5,19,23,7,AIR)
    supported_stair(v,-5,4,-5,-6,8,18,1,CUT)
    v.box(-6,18,-7,-4,18,-6,CUT);v.box(-6,19,-7,-4,21,-6,AIR)
    for side in (-1,1):
        x=side*6
        v.box(x-1,19,-7,x+1,19,-5,WOOD);v.set(x,20,-6,BOOK if side<0 else AMETHYST)
    v.goal('Upper celestial moth observation gallery',0,19,-4)
    supported_stair(v,-5,4,-5,-6,8,18,1,CUT)

    restore(v,protected)
