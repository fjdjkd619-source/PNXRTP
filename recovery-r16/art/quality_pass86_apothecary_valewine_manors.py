"""P86: expressive crooked apothecary towers and expansive vineyard manor."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
PINK='pink_stained_glass';LAV='purple_terracotta';OX='oxidized_copper'

def pharmacy(v):
    protected=protected_routes(v)
    # Two tall genuinely crooked workshop wings: one a witch's herbal
    # drying tower with curling green roof, the other a lavender
    # alchemical oriel, both with actual rooms and timber supports.
    for cx,cz,r,high,deck in ((-16,-11,7,30,17),(14,-11,6,26,15)):
        v.octagon(cx,cz,9,high-7,r,LOG,r-2)
        v.octagon(cx,cz,10,high-8,r-2,AIR)
        v.octagon(cx,cz,9,9,r,CUT)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz
            v.line((x,9,z),(x,high-7,z),COLUMN,1)
            for y in range(13,high-9,7):
                v.box(x-1,y,z-1,x+1,y+3,z+1,PINK if cx<0 else ICE)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
                v.box(x-2,y+4,z-2,x+2,y+4,z+2,COPPER)
        # Warped conical roof deliberately curls sideways, with broad
        # lower brim, uneven raised eaves and pointed taper.
        for y in range(high-6,high+7):
            t=(y-high+6)/13
            rr=max(1,round((r+1)*(1-t)**.8))
            xx=cx+round((5 if cx<0 else -4)*t**1.5)
            v.octagon(xx,cz,y,y,rr,TEAL if cx<0 else LAV,max(0,rr-2))
            if y%3==0:v.octagon(xx,cz,y,y,rr+1,COPPER,rr)
            if y>high-6:v.line((cx+round((5 if cx<0 else -4)*((y-high+5)/13)**1.5),y-1,cz),(xx,y,cz),LOG,1)
        v.octagon(cx,cz,deck,deck,r-2,CUT);v.octagon(cx,cz,deck+1,deck+5,r-3,AIR)
        # New full circulation from the ground cottage to the high
        # botanical workshop, not a hollow purely ornamental turret.
        ex,ez=supported_spiral(v,cx,cz,0,deck,3)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD)
        v.set(cx,deck+2,cz-2,LEAF2 if cx<0 else AMETHYST)
        v.box(cx-2,0,cz+3,cx+2,0,cz+6,CUT);v.box(cx-2,1,cz+3,cx+2,3,cz+6,AIR)
        v.goal('West high crooked herbal drying tower' if cx<0 else 'East high alchemical distilling lookout',cx,deck+1,cz)
    # The central apothecary now has a hanging witch's glazed oriel
    # above its old roof eaves and a twisted branch support, distinct
    # silhouette without changing the existing front arch.
    for side in (-1,1):
        x=side*10;z=12
        v.line((x,11,z),(x+side*3,20,z),LOG,2)
        for dy in (0,5):
            v.box(x+side*2,20+dy,z-3,x+side*5,20+dy,z+3,IVORY)
        v.box(x+side*4,21,z-2,x+side*4,24,z+2,PINK)
        for zz in (z-3,z+3):pillar(v,x+side*3,zz,21,26,LOG,COPPER)
        for y in range(27,32):
            rr=max(1,4-(y-27))
            v.octagon(x+side*3,z,y,y,rr,LAV if side<0 else TEAL,max(0,rr-2))
        v.column(x+side*3,z,27,32,COPPER)
    restore(v,protected)

def valewine(v):
    protected=protected_routes(v)
    # Two substantial hillside manor wings flank the top vineyard
    # approach, with asymmetric pavilion massing, roofed porch,
    # distinctive carved timberwork and productive vine beds.
    for cx,cz,w,d,h in ((-17,25,9,6,18),(17,26,9,6,17)):
        v.box(cx-w,8,cz-d,cx+w,8,cz+d,CUT)
        v.box(cx-w,9,cz-d,cx+w,h,cz+d,IVORY)
        v.box(cx-w+1,9,cz-d+1,cx+w-1,h-1,cz+d-1,AIR)
        v.box(cx-3,9,cz-d,cx+3,13,cz-d+1,AIR)
        for x in (cx-w,cx,cx+w):
            for z in (cz-d,cz+d):pillar(v,x,z,9,h,LOG,COPPER)
        for x in (cx-5,cx+5):
            for z in (cz-d,cz+d):
                v.box(x-1,12,z,x+1,15,z,'yellow_stained_glass')
                v.box(x-2,11,z-1,x+2,11,z+1,LOG)
                v.box(x-2,16,z-1,x+2,16,z+1,WOOD)
                v.line((x-2,9,z),(x+2,16,z),LOG,1)
        # A broad red roof over the west estate's barrel register,
        # eastern garden salon has a stepped green glazed roof.
        if cx<0:
            for x in range(cx-w-1,cx+w+2):
                yy=h+1+round(4*(1-abs(x-cx)/(w+1)))
                v.box(x,yy-1,cz-d-1,x,yy,cz+d+1,BRICK)
                if x%3==0:v.set(x,yy+1,cz-d-1,COPPER)
        else:
            for y in range(h+1,h+7):
                rr=max(2,w-(y-h-1))
                v.box(cx-rr,y,cz-d-1,cx+rr,y,cz+d+1,OX if y%2 else TEAL)
        v.box(cx-6,9,cz+1,cx-3,9,cz+3,WOOD);v.set(cx-4,10,cz+2,BOOK)
        v.box(cx+3,9,cz+1,cx+6,10,cz+3,LOG)
        v.set(cx+4,11,cz+2,AMETHYST if cx<0 else GOLD)
        a,b=sorted((cx,0));v.box(a,8,cz-d-1,b,8,cz-d+1,CUT);v.box(a,9,cz-d-1,b,11,cz-d+1,AIR)
        v.goal('West estate upper barrel and vintage registry' if cx<0 else 'East manor garden banquet salon',cx,9,cz)
    # Ornate arbour links the top manor quarter to the existing gazebo
    # while maintaining direct approach space. Its green canopy gives
    # a real landscaped connection to existing productive vines.
    for x in range(-14,15,4):
        for z in (19,21):
            pillar(v,x,z,9,14,LOG,IVORY)
            v.disk(x,z,15,15,2,LEAF2)
        v.box(x-1,15,19,x+1,15,21,WOOD)
    v.box(-14,16,19,14,16,21,LEAF)
    # Retain visible cultivated vines on the manor's outer terrace
    # lanes after reallocating some upper garden area to the new wings.
    for side in (-1,1):
        v.box(min(side*25,side*33),7,20,max(side*25,side*33),8,29,CUT)
        for x in (side*29,side*32):
            for z in range(20,30):
                v.box(x-1,8,z,x+1,8,z,GARDEN)
                if z%3==0:v.column(x,z,9,12,LOG)
                v.set(x,12,z,WOOD);v.set(x,11,z,WOOD);v.set(x+side,11,z,LEAF)
                if z%2==0:v.set(x-side,11,z,LEAF2)
    restore(v,protected)
