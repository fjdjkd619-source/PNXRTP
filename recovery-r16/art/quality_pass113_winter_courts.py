"""P113: boreal crown ice gallery, ranger watch, clan hearth and aurora refuge."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
FROST='packed_ice';DEEP='blue_ice';SNOW='snow_block';TIMBER='spruce_planks';RED='red_terracotta';CYAN='cyan_stained_glass'
def boreal(v):
    import flagship_boreal_crown as m
    p=keep(v,m)
    # High crown ring acquires two different radial pavilion galleries,
    # each genuinely occupied and reached from the existing second tier.
    for cx,cz,h,r in ((-32,-16,40,9),(30,17,34,8)):
        v.octagon(cx,cz,20,20,r,CUT)
        v.octagon(cx,cz,21,26,r-2,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            pillar(v,x,z,21,28,COLUMN,DEEP)
            v.line((x,20,z),(cx,13,cz),IVORY,1)
        for y in range(29,h+1):
            rr=max(1,round(r*((h-y)/max(1,h-29))**(.65 if cx<0 else 1.25)))
            v.octagon(cx,cz,y,y,rr,FROST if cx<0 else DEEP,max(1,rr-2))
        v.column(cx,cz,28,h,COLUMN);v.box(cx-r,29,cz,cx+r,29,cz,DEEP)
        v.box(cx-3,21,cz+2,cx+3,21,cz+4,WOOD);v.set(cx,22,cz+3,BOOK)
        v.goal('West upper aurora winter herbarium' if cx<0 else 'East upper frostwright council loggia',cx,21,cz)
    # Carved multi-depth flying buttresses of different heights enrich the
    # outer ring; contrast icy pale rails with dark-blue crystalline spine.
    for side in (-1,1):
        for z,h in ((-24,39),(0,48),(24,35)):
            x=side*37
            v.line((x,21,z),(side*43,29,z),IVORY,1)
            v.line((side*43,29,z),(side*34,h,z),DEEP,1)
            v.box(side*43-2,28,z-2,side*43+2,29,z+2,IVORY)
    restore(v,p)

def icebound(v):
    import flagship_snowy_badlands_icebound_rampart as m
    p=keep(v,m)
    # High watch tower's upper band becomes a genuine enclosed lookout
    # above ledger hall, connected by a supported north-wall staircase.
    v.octagon(0,-5,25,25,6,CUT);v.octagon(0,-5,26,29,5,AIR)
    supported_stair(v,-5,4,-5,-5,16,25,1,CUT)
    v.box(-5,25,-5,-2,25,-4,CUT);v.box(-5,26,-5,-2,28,-4,AIR)
    supported_stair(v,-5,4,-5,-5,16,25,1,CUT)
    for x,z in ((-3,-8),(3,-8),(3,-2)):
        v.box(x-1,26,z-1,x+1,26,z+1,TIMBER);v.set(x,27,z,BOOK)
    v.goal('High north watch sealed winter observation room',0,26,-5)
    # Two distinct winter-themed roof dormers on the side barracks and
    # new stepped carvings on tower face break repetitive striping.
    for cx,h in ((-16,24),(16,21)):
        for x in range(cx-4,cx+5):
            y=h-abs(x-cx);v.box(x,y-1,4,x,y,9,SLATE);v.set(x,y+1,9,SNOW)
        for x in (cx-4,cx+4):v.column(x,8,13,h-2,COLUMN)
    for x in (-7,7):
        v.line((x,18,0),(x,31,-1),FROST,1)
        v.box(x-1,24,-1,x+1,25,1,IVORY)
    restore(v,p)

def frosthollow(v):
    import flagship_frosthollow_clan_hall as m
    p=keep(v,m)
    # A true upper timber crosswalk connecting the opposite lofts, with
    # carved hearth-view balcony on the south end of the longhouse.
    v.box(-8,8,8,8,8,12,TIMBER);v.box(-7,9,8,7,12,11,AIR)
    for x in (-7,-3,3,7):
        pillar(v,x,12,9,14,LOG,IVORY)
        v.line((x,8,12),(x,3,15),LOG,1)
    v.box(6,8,5,8,8,10,TIMBER);v.box(6,9,5,8,11,10,AIR)
    v.box(-8,8,8,-6,8,10,TIMBER);v.box(-8,9,8,-6,11,10,AIR)
    v.box(-2,9,11,2,9,12,WOOD);v.set(0,10,12,BOOK)
    v.goal('Winter clan upper communal saga balcony',0,9,9)
    # Distinct half-timber dormer bays rise across the snow roof, with
    # contrasting shingle gables and carved wolf/antler beam silhouettes.
    for cx,cz,h in ((-9,-5,25),(8,7,26)):
        for z in range(cz-4,cz+5):
            y=h-abs(z-cz);v.box(cx-4,y-1,z,cx+4,y,z,TIMBER);v.set(cx-4,y+1,z,SNOW);v.set(cx+4,y+1,z,SNOW)
        for z in (cz-4,cz+4):v.line((cx,17,z),(cx,22,z),LOG,1)
    for side in (-1,1):
        for z in (-12,0,12):
            v.line((side*14,8,z),(side*14,13,z),LOG,1)
            v.box(side*14-1,11,z-1,side*14+1,11,z+1,IVORY)
    restore(v,p)

def sled(v):
    import flagship_tundra_aurora_sled_refuge as m
    p=keep(v,m)
    # Elevated aurora viewing veranda at the back of the roof signal
    # cabin, preserving original sled runners and exact sparse bearings.
    v.box(-7,13,4,7,13,8,TIMBER);v.box(-6,14,4,6,17,8,AIR)
    for x in (-6,0,6):
        pillar(v,x,8,14,21,LOG,RED)
        v.line((x,13,8),(x,8,7),LOG,1)
    for x in range(-8,9):
        y=21+round(4*(1-((x)/8)**2));v.box(x,y-1,6,x,y,9,RED);v.set(x,y+1,9,SNOW)
    v.box(3,14,7,5,14,8,WOOD);v.set(4,15,7,BOOK)
    v.box(-2,13,0,2,13,6,TIMBER);v.box(-2,14,0,2,16,6,AIR)
    v.goal('Aurora covered rear viewing veranda',-3,14,6)
    # Carved sled scrolls and colored upper flank inlays enrich the wooden
    # shelter without pretending the immobile sculpture can travel.
    for side in (-1,1):
        z=side*9
        for x in (-18,-12,-6,6,12,18):
            v.box(x-1,11,z,x+1,12,z,RED);v.set(x,12,z+side,GOLD)
            v.line((x,12,z),(x,15,z),FROST,1)
        for sx in (-1,1):
            v.line((sx*23,10,side*7),(sx*26,13,side*7),GOLD,1)
    restore(v,p)
    v.column(8,7,16,19,LOG)
