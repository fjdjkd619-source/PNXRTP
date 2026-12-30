"""P103: aqueduct garden loggias, harbour loading cranes, canal merchant gallery."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
PALE='smooth_quartz';AQUA='prismarine_bricks';BRONZE='cut_copper'

def aqueduct(v):
    p=protected_routes(v)
    # Two inhabitable elevated garden buildings and a raised vine arcade
    # parallel the water race, emphasizing the huge garden geography.
    # The source contains real bounded water; no water cells are changed.
    for cx,cz,deck,r,h in ((-29,8,14,6,26),(28,13,12,6,23)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,deck-9,z),(x,deck,z),COLUMN,1);pillar(v,x,z,deck+1,deck+6,COLUMN,AQUA)
        for y in range(deck+7,h+1):
            rr=max(1,round(r*((h+1-y)/(h-deck-6))**(.55 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else BRONZE,max(1,rr-2))
        v.column(cx,cz,deck+6,h+1,COLUMN)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West raised orchard seed catalogue' if cx<0 else 'East raised water-garden reading pavilion',cx,deck+1,cz)
    # The curving pedestrian garden arcade is supported above original
    # land and water surface, not a new aqueduct shortcut.
    for x in range(-29,29):
        t=(x+29)/57;y=14-round(2*t);z=8+round(5*t)+round(5*math.sin(t*math.pi))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,PALE)
            if x%4==0:
                v.line((x,1,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,AQUA)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL if x%5 else PALE)
        if x%5==0:v.box(x,y+7,z-2,x,y+7,z+2,LEAF2)
    for cx,cz,deck in ((-29,8,14),(28,13,12)):
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    v.goal('Moonlit elevated orchard promenade',0,14,16)
    restore(v,p)
    v.column(-29,13,14,18,COLUMN)
    for x in (25,31):v.column(x,13,18,22,COLUMN)

def tidebreak(v):
    p=protected_routes(v)
    # Harbor industry needs recognizable loading gear. Two asymmetric
    # tower cranes stand on the existing dry deck elevation y4 and
    # project solid timber/bronze spars over the basin, without changing
    # water, creating new entities, or claiming actual crane movement.
    for cx,cz,deck,h in ((-21,19,12,32),(21,19,13,30)):
        for dx in (-2,2):
            for dz in (-3,3):
                x=cx+dx;z=cz+dz;v.box(x-1,4,z-1,x+1,6,z+1,WOOD)
                v.line((x,6,z),(x,h-6,z),LOG,1)
                v.line((x,8,z),(cx-dx,h-8,cz-dz),COPPER,1)
        v.box(cx-3,deck,cz-3,cx+3,deck,cz+3,CUT);v.box(cx-2,deck+1,cz-2,cx+2,deck+4,cz+2,AIR)
        for dx,dz in ((-3,-3),(3,-3),(-3,3),(3,3)):pillar(v,cx+dx,cz+dz,deck+1,deck+5,LOG,COPPER)
        v.box(cx-4,deck+6,cz-4,cx+4,deck+6,cz+4,WOOD)
        v.column(cx,cz,deck+6,h,LOG)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        ex,ez=supported_spiral(v,cx,cz,4,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.goal('West harbour freight hoist inspection' if cx<0 else 'East customs loading crane station',cx,deck+1,cz)
        # Distinct sparse crane profiles, not interchangeable masts.
        side=-1 if cx<0 else 1
        tip=(cx-side*(12 if side<0 else 10),h-5,cz+(1 if side<0 else -2))
        v.line((cx,h,cz),tip,LOG,2)
        v.line((cx,deck+6,cz),tip,COLUMN,1)
        v.line((cx,h,cz),(cx+side*7,h-4,cz),COPPER,1)
        tx,ty,tz=tip;v.column(tx,tz,deck+3,ty,COPPER)
        v.box(tx-2,deck+1,tz-2,tx+2,deck+2,tz+2,WOOD)
        v.set(tx,ty+1,tz,GOLD)
    # East crane has an independent straight pier stair so the original
    # cargo route remains open around the spiral.
    v.box(20,13,17,23,13,19,CUT);v.box(20,14,17,23,16,19,AIR)
    supported_stair(v,22,26,22,17,4,13,1,CUT)
    restore(v,p)

def mariners(v):
    p=protected_routes(v)
    # The canal district acquires a full guild exchange above the water,
    # connecting actual second-floor merchant lofts. Deep brick-and-
    # timber arcades and a subdivided gabled roof form a genuine street.
    for cx,cz in ((-20,-2),(21,-2)):
        v.box(cx-5,7,cz-5,cx+5,7,cz+5,WOOD);v.box(cx-4,8,cz-4,cx+4,11,cz+4,AIR)
        for dx,dz in ((-4,-4),(4,-4),(-4,4),(4,4)):
            x=cx+dx;z=cz+dz;pillar(v,x,z,8,13,LOG,COPPER)
        for z in (cz-5,cz+5):
            arch(v,cx,8,z,4,6,1,IVORY,BRICK)
        for x in range(cx-6,cx+7):
            y=14+round(4*(1-abs(x-cx)/6));v.box(x,y-1,cz-6,x,y,cz+6,SLATE if cx<0 else WOOD)
        v.box(cx-3,8,cz-3,cx+3,8,cz-2,WOOD);v.set(cx,9,cz-3,BOOK)
        v.goal('West merchant guild upper charter lodge' if cx<0 else 'East trading factor upper market lodge',cx+2 if cx<0 else cx,8,cz+1 if cx<0 else cz+2)
    for x in range(-20,22):
        y=7;z=-2
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%4==0:
                if abs(x)>=9:v.line((x,0,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,LOG,COPPER)
        for dz in (-3,-2,-1,0,1,2,3):
            yy=13+round(3*(1-abs(dz)/3));v.box(x,yy-1,z+dz,x,yy,z+dz,SLATE)
        if x%4==0:v.set(x,17,z,GOLD)
    v.goal('Upper crossing of the merchant canal guild',0,8,-2)
    restore(v,p)
