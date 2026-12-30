"""P97: inhabited hydraulic regulator crown, lift headwork, Rimepass valley street."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def hydraulic(v):
    p=protected_routes(v)
    # Central hydraulic regulator becomes a monumental volumetric upper
    # control pavilion, with distinct elevated side inspection stations
    # and a high crown walkway. All seven original contained pools are intact.
    for cx,cz,deck,h,r in ((-8,-2,36,49,6),(8,2,34,46,5)):
        v.octagon(cx,cz,24,h-7,r,STONE,r-2);v.octagon(cx,cz,25,h-8,r-2,AIR)
        v.octagon(cx,cz,24,24,r,CUT)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            pillar(v,x,z,25,h-6,COLUMN,COPPER)
            for y in range(29,h-8,6):
                v.box(x-1,y,z-1,x+1,y+3,z+1,ICE)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
        for y in range(h-6,h+1):
            rr=max(1,round(r*((h+1-y)/7)**(.55 if cx<0 else 1.2)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else COPPER,max(1,rr-2))
        v.column(cx,cz,h-7,h+1,COLUMN)
        v.box(cx-1,25,cz+r-1,cx+1,29,cz+r+1,AIR)
        v.octagon(cx,cz,deck,deck,r-1,CUT);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        ex,ez=supported_spiral(v,cx,cz,24,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West reservoir pressure observation' if cx<0 else 'East lock balance survey chamber',cx,deck+1,cz)
    # Upper traversable regulator bridge joins the two towers. Recessed
    # arch ribs and copper beam sit above the current central pavilion.
    for x in range(-8,9):
        y=36-round((x+8)*2/16);z=round(x/4)
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%3==0:
                v.line((x,y-6,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL)
    for cx,cz,deck in ((-8,-2,36),(8,2,34)):
        ex,ez=supported_spiral(v,cx,cz,24,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    v.goal('Upper connected hydraulic regulator bridge',0,36,0)
    restore(v,p)

def runebound(v):
    p=protected_routes(v)
    # The liftwork's skyline gains an open counterweight headframe and
    # accessible tall service chambers, with exposed diagonal bronze
    # lattice and structural trusses visibly linked to the old axle.
    # No claim of moving entities or functioning mechanical lift.
    for cx,cz,deck,h in ((-11,4,34,47),(11,4,30,43)):
        for dx in (-5,5):
            for dz in (-4,4):
                x=cx+dx;z=cz+dz
                v.line((x,deck-9,z),(x,deck+9,z),COLUMN,1)
                v.line((x,deck-2,z),(cx-dx,deck+8,cz-dz),COPPER,1)
        v.box(cx-5,deck,cz-4,cx+5,deck,cz+4,CUT);v.box(cx-4,deck+1,cz-3,cx+4,deck+5,cz+3,AIR)
        for z in (cz-4,cz+4):arch(v,cx,deck+1,z,4,7,2,IVORY,GOLD)
        for y in range(deck+8,h+1):
            rr=max(1,6-(y-deck-8));v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else COPPER,max(1,rr-2))
        v.column(cx,cz,deck+7,h+1,COLUMN)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,1,cz+3,cx+2,5,cz+5,AIR)
        v.goal('West upper counterweight control room' if cx<0 else 'East axle inspection room',cx,deck+1,cz)
    for x in range(-11,12):
        y=34-round((x+11)*4/22);z=4
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%3==0:
                v.line((x,y-7,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL)
    for cx,deck in ((-11,34),(11,30)):
        ex,ez=supported_spiral(v,cx,4,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    v.goal('Upper lift headwork inspection crossing',0,33,4)
    restore(v,p)

def rime(v):
    p=protected_routes(v)
    # The open lower valley receives two different inhabited street
    # buildings, respecting the original meltwater channel on the east.
    # One is a carved alpine toll workshop, the other a timbered market
    # lodge with practical overhanging snow shelter and public arcade.
    for cx,cz,rx,rz,h,theme in ((-12,-23,5,6,9,0),(-12,23,5,5,7,1)):
        v.box(cx-rx,0,cz-rz,cx+rx,0,cz+rz,CUT)
        v.box(cx-rx,1,cz-rz,cx+rx,h,cz+rz,STONE if theme==0 else WOOD)
        v.box(cx-rx+1,1,cz-rz+1,cx+rx-1,h-1,cz+rz-1,AIR)
        v.box(cx+rx-1,1,cz-2,cx+rx+1,5,cz+2,AIR)
        for x in (cx-rx,cx+rx):
            for z in (cz-rz,cz,cz+rz):pillar(v,x,z,1,h+1,LOG,IVORY)
        for x in (cx-rx,cx+rx):
            for z in (cz-3,cz+3):v.box(x,3,z-1,x,5,z+1,ICE)
        for x in range(cx-rx-1,cx+rx+2):
            y=h+2+round((5 if theme==0 else 3)*(1-abs(x-cx)/(rx+1)))
            v.box(x,y-2,cz-rz-1,x,y,cz+rz+1,'spruce_planks' if theme==0 else COPPER)
            v.box(x,y+1,cz-rz-1,x,y+1,cz+rz+1,'snow_block')
        v.box(cx-rx+1,1,cz-3,cx-rx+3,1,cz+1,WOOD);v.set(cx-rx+2,2,cz-1,BOOK)
        v.box(cx+rx,0,cz-1,-3,0,cz+1,CUT);v.box(cx+rx,1,cz-1,-3,3,cz+1,AIR)
        v.goal('Valley winter toll and repair workshop' if theme==0 else 'Valley snowmarket lodge',cx,1,cz)
    # Real upper covered crossing joins the two upper town districts;
    # timber arched roof protects travellers, side braces read as a
    # distinctive elevated civic street and leave the old bridge intact.
    for x in range(-18,19):
        z=14
        if x%4==0:
            for dz in (-3,3):
                v.line((x,20,z+dz),(x,24,z+dz),COLUMN,1)
                pillar(v,x,z+dz,25,31,LOG,IVORY)
        for dz in range(-3,4):
            y=32+round(3*(1-(abs(dz)/3)))
            v.box(x,y-1,z+dz,x,y,z+dz,'spruce_planks')
            v.set(x,y+1,z+dz,'snow_block')
        if x%5==0:v.set(x,32,14,LIGHT)
    restore(v,p)
    # Attach the hanging lanterns to the wooden vault and remove
    # unsupported old fragments left by carving the snow-market hall.
    for x in range(-15,16,5):v.column(x,14,33,34,LOG)
    for pos in ((-14,3,26),(-14,4,23),(-14,4,24),(-14,4,25),(-14,5,22)):
        if v.names[v.at(*pos)]==STONE:v.set(*pos,AIR)
