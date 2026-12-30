"""P83: ruined gothic prison silhouette and inhabited rosewood canopy city."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
BLACK='blackstone'

def gaol(v):
    from flagship_thornsorrow_gaol import CHESTS
    protected={(x+dx,y+dy,z+dz):v.at(x+dx,y+dy,z+dz) for x,y,z in CHESTS for dx in (-1,0,1) for dy in (-1,0,1) for dz in (-1,0,1)}
    # A tall shattered Gothic gate, framing the existing entry with
    # asymmetric ruined stone ribs and high open lancet arch. The
    # shattered west tower stays ruined; east is a preserved watch spire.
    for side in (-1,1):
        cx=side*9
        for x in (cx-4,cx+4):
            pillar(v,x,-27,1,16 if side<0 else 19,COLUMN,SLATE)
            v.line((x,2,-28),(x,14,-27),STONE,1)
        for y in range(13,20 if side>0 else 17):
            rr=max(1,4-(y-13)//2)
            v.octagon(cx,-25,y,y,rr,BLACK,max(0,rr-1))
            if y%3==0:v.octagon(cx,-25,y,y,rr+1,SLATE,rr)
        v.column(cx,-25,12,17 if side<0 else 20,SLATE)
    for x in range(-10,11):
        y=13+round(6*(1-abs(x)/10))
        if x not in (-7,-6,-5):v.box(x,y-2,-28,x,y,-27,IVORY)
        if x%3==0:v.set(x,y+1,-28,MOSS)
    # The existing damaged chapel becomes an open dramatic nave:
    # broken ribs, rose-window tracery without glazing, two unequal
    # tall pillars, actual lower devotional passage untouched.
    for x in (8,17):
        for z,h in ((15,18),(20,21),(24,16)):
            pillar(v,x,z,1,h-2,COLUMN,SLATE)
            v.box(x-1,h-2,z-1,x+1,h-1,z+1,STONE)
            if z!=20:v.set(x,h,z,MOSS)
    for z in (15,20,24):
        for x in range(8,18):
            y=(18 if z==20 else 14)+round(3*(1-abs(x-12.5)/4.5))
            if not (z==24 and x in (11,12,13)):v.box(x,y-1,z,x,y,z,IVORY)
    for x in (8,17):
        v.line((x,5,16),(x,13,20),SLATE,1)
        v.line((x,5,24),(x,14,20),SLATE,1)
    # A roofed gothic watch gallery above prison cells with contrasting
    # open broken arches. Connected to the actual existing watch floor.
    v.box(9,8,-7,22,8,11,CUT);v.box(10,9,-7,22,13,11,AIR)
    for z in (-7,0,8):
        for x in (9,23):
            pillar(v,x,z,9,16,COLUMN,SLATE)
            v.box(x-1,15,z-1,x+1,16,z+1,IVORY)
    for z in (-7,8):
        arch(v,16,9,z,5,9,1,IVORY,SLATE)
    v.box(11,9,8,15,9,10,WOOD);v.set(13,10,9,BOOK)
    v.goal('Ruined watch gallery abandoned records desk',16,9,6)

    # Make the ruined prison's surviving entrance legible at distance:
    # deep ivory archivolt and crossed fallen lintel outside the gate,
    # open path beneath remains at its original width.
    for x in (-7,7):
        for y in range(1,17):
            v.box(x-1,y,-28,x+1,y,-27,STONE if y%4 else IVORY)
        v.box(x-2,16,-29,x+2,17,-27,IVORY)
    for x in range(-7,8):
        y=18-abs(x)//2
        if x not in (-6,-5):v.box(x,y,-28,x,y+1,-27,IVORY)
    v.line((-15,9,-26),(-10,16,-27),SLATE,1)
    v.line((-15,9,-26),(-19,4,-24),STONE,1)
    # Preserve the old rear escape roof and spawner chamber: every
    # added exterior stone is above the surface and non-emissive.
    supported_stair(v,13,-12,13,-4,0,8,1,CUT)

    for (x,y,z),mat in protected.items():v.a[y-v.low,z+v.radius,x+v.radius]=mat

def rosewood(v):
    # Three-tier inhabited living crown: branches carry a great raised
    # timber temple and two differently shaped canopy pavilions visibly
    # perched below the giant natural boughs. All new galleries are
    # connected to the old root temple by a real vertical route.
    v.octagon(0,0,33,33,10,CUT);v.octagon(0,0,34,40,8,AIR)
    ex,ez=supported_spiral(v,2,0,14,33,4)
    v.box(ex,34,ez,ex,36,ez,AIR)
    v.box(-5,34,-6,-2,34,-4,WOOD);v.set(-3,35,-5,BOOK)
    v.goal('Raised inner rosewood canopy register',0,34,0)
    for cx,cz,r,high in ((-25,-10,8,48),(25,-7,8,52)):
        # Actual volume under tree canopy is a light timber dwelling
        # rather than another anonymous leaf mound. The roots remain
        # load-bearing beneath the elevated rooms.
        v.octagon(cx,cz,33,33,r,CUT)
        v.octagon(cx,cz,34,high-7,r,LOG,r-2)
        v.octagon(cx,cz,34,high-8,r-2,AIR)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz
            v.line((x,30,z),(x,high-6,z),LOG,1)
            v.box(x-1,36,z-1,x+1,high-10,z+1,GLASS)
            v.box(x-2,35,z-2,x+2,35,z+2,IVORY)
            v.box(x-2,high-9,z-2,x+2,high-9,z+2,COPPER)
        # Unique roof geometry: west is a botanical glass barrel vault,
        # east a pointed petal crown with layered copper edges.
        if cx<0:
            for x in range(cx-r-1,cx+r+2):
                yy=high-6+round(7*(1-abs(x-cx)/(r+1)))
                v.box(x,yy-2,cz-r-1,x,yy,cz+r+1,GLASS)
                if x%3==0:v.box(x,yy+1,cz-r-1,x,yy+1,cz+r+1,LOG)
        else:
            for y in range(high-6,high+2):
                rr=max(1,round(r*((high+2-y)/8)**.72))
                v.octagon(cx,cz,y,y,rr,LEAF2,max(0,rr-2))
                if y%3==0:v.octagon(cx,cz,y,y,rr+1,COPPER,rr)
            v.column(cx,cz,high-6,high+2,LOG)
        for dz in (-5,5):
            v.line((round(cx*.45),24,0),(cx,33,cz+dz),LOG,2)
            v.line((cx,25,cz),(cx,33,cz+dz),LOG,2)
        v.box(cx-4,34,cz-4,cx-2,34,cz-2,WOOD);v.set(cx-3,35,cz-3,BOOK)
        v.box(cx+3,34,cz-3,cx+4,36,cz+2,BOOK)
        for i in range(19):
            x=round(cx/abs(cx)*(7+i));z=round(cz*i/18)
            v.box(x-1,32,z-2,x+1,33,z+2,LOG)
            v.box(x-1,33,z-1,x+1,33,z+1,CUT);v.box(x-1,34,z-1,x+1,36,z+1,AIR)
            if i%4==0:
                for zz in (z-2,z+2):pillar(v,x,zz,34,39,LOG,IVORY)
            v.box(x,40,z-2,x,40,z+2,LEAF2)
        v.goal('West canopy apothecary research pavilion' if cx<0 else 'East rosewood petal shrine',cx,34,cz)
    ex,ez=supported_spiral(v,2,0,14,33,4);v.box(ex,34,ez,ex,36,ez,AIR)
    # Reveal rather than bury the new arboreal houses in the old leaf
    # crowns. Only opaque leaves in front of actual glazing are pruned.
    for side in (-1,1):
        cx=side*25;cz=-10 if side<0 else -7;x=side*33
        for xx in range(min(x,x+side*7),max(x,x+side*7)+1):
            for y in range(34,48):
                for z in range(cz-6,cz+7):
                    if v.names[v.at(xx,y,z)] in (LEAF,LEAF2):
                        v.a[y-v.low,z+v.radius,xx+v.radius]=0
        v.box(x,33,cz-6,x+side*4,33,cz+6,CUT)
        for z in (cz-5,cz,cz+5):
            pillar(v,x+side*3,z,34,43,LOG,IVORY)
            v.line((x+side*3,33,z),(x,29,z),LOG,1)
        for z in range(cz-6,cz+7):
            yy=43+round((5 if side<0 else 8)*(1-abs(z-cz)/6))
            v.box(x+side*2,yy-2,z,x+side*4,yy,z,TEAL if side<0 else COPPER)
            v.set(x+side*4,yy+1,z,IVORY)
        for z in (cz-3,cz+3):
            v.box(x,37,z-1,x,41,z+1,ICE)
            v.box(x,36,z-2,x+side,36,z+2,IVORY)
            v.box(x,42,z-2,x+side,42,z+2,IVORY)
