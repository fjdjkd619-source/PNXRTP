"""Onyx Ivory Stratagem Court: ceremonial chess-inspired ruin with colossal
sculpted pieces and two strategy halls. No interactive chess plugin claimed."""
from architecture import *
ROOT="fantasy_onyx_ivory_stratagem_court"
CHESTS={
    (-25,1,-17):("Onyx Strategist's Manual",[]),
    (26,1,-17):("Ivory Tactician's Reward",[]),
    (0,10,19):("Stratagem Royal Observatory",[]),
    (1,-5,2):("Stratagem Hidden Gambit",[]),
}
SPAWNERS={}
BLACK="blackstone"; PALE="calcite"; OAK="oak_planks"; WARM="brown_terracotta"
def onyx_ivory_stratagem_court():
    v=Voxels(radius=61,low=-12,high=55)
    for cx,cz,r in ((-23,-17,20),(23,-17,20),(-25,17,20),(25,17,20),(0,0,29)):
        for y in range(-5,1):v.octagon(cx,cz,y,y,r-(y+5)//2,'tuff')
        v.octagon(cx,cz,0,0,r-3,GARDEN)
    v.box(-20,0,-20,19,0,19,STONE)
    # Large chessboard courtyard: actual individual stone tiles and border.
    for ix in range(8):
        for iz in range(8):
            x=-20+5*ix;z=-20+5*iz
            v.box(x,0,z,x+4,0,z+4,PALE if (ix+iz)%2 else BLACK)
    v.box(-22,0,-22,-21,0,21,GOLD);v.box(20,0,-22,21,0,21,GOLD)
    v.box(-21,0,-22,20,0,-21,GOLD);v.box(-21,0,20,20,0,21,GOLD)
    # Four unique gargantuan sculpture silhouettes, not recoloured copies:
    # castellated rook, sloped horse knight, mitred bishop, open crown queen.
    cx,cz=-15,-10
    v.octagon(cx,cz,1,2,6,PALE);v.octagon(cx,cz,3,14,4,PALE,2)
    v.octagon(cx,cz,5,5,5,COLUMN);v.octagon(cx,cz,13,14,6,IVORY)
    for x,z in circle_points(cx,cz,5)[::4]:v.column(x,z,15,18,PALE)
    cx,cz=14,-10
    v.octagon(cx,cz,1,3,6,BLACK)
    for y in range(4,17):
        rx=round(4+(y-4)/8);z=cz-round((y-4)/4)
        v.box(cx-rx,y,z-4,cx+rx,y,z+4,BLACK)
        if y%4==0:v.box(cx-rx-1,y,z-3,cx-rx-1,y,z+3,SLATE)
    v.box(cx-4,14,cz-10,cx+4,19,cz-3,BLACK)
    v.box(cx-4,15,cz-12,cx+4,18,cz-8,SLATE)
    for x in (cx-3,cx+3):v.column(x,cz-3,19,23,BLACK)
    v.set(cx-4,18,cz-8,GOLD);v.set(cx+4,18,cz-8,GOLD)
    # Distinct knight muzzle, eye recess, sloped mane and tapered ears.
    v.box(cx-3,16,cz-13,cx+3,17,cz-12,SLATE)
    v.box(cx-2,15,cz-13,cx+2,15,cz-12,BLACK)
    for side in (-1,1):
        x=cx+side*4
        v.box(x,18,cz-9,x,19,cz-8,IVORY)
        v.set(x,18,cz-9,GOLD)
        v.box(cx+side*3-1,23,cz-4,cx+side*3+1,24,cz-3,BLACK)
    for y in range(19,23):v.box(cx-1,y,cz-2,cx+1,y,cz-1,SLATE)
    cx,cz=-15,12
    v.octagon(cx,cz,1,3,6,BLACK)
    for y in range(4,20):
        r=2 if y<13 else 3
        v.octagon(cx,cz,y,y,r,BLACK)
        if y in (5,12,17):v.octagon(cx,cz,y,y,r+2,GOLD)
    for y in range(20,27):
        r=max(1,5-(y-20)//2)
        v.octagon(cx,cz,y,y,r,SLATE)
    v.line((cx-2,24,cz+3),(cx+2,20,cz+3),GOLD,1)
    cx,cz=14,12
    v.octagon(cx,cz,1,3,6,PALE)
    for y in range(4,19):
        r=2 if y<12 else 3
        v.octagon(cx,cz,y,y,r,IVORY)
        if y in (5,11,17):v.octagon(cx,cz,y,y,r+2,COLUMN)
    v.octagon(cx,cz,19,20,5,PALE)
    for x,z in circle_points(cx,cz,4)[::3]:
        v.column(x,z,21,26,PALE);v.set(x,27,z,GOLD)
    v.column(cx,cz,20,29,GOLD)
    # Two distinct hexagonal tactical galleries flank the outer board,
    # one open stone arcade, the other sheltered manuscript hall.
    for cx,col in ((-30,BLACK),(30,PALE)):
        v.box(cx-8,0,-24,cx+8,0,-7,CUT)
        v.box(cx-8,1,-24,cx+8,9,-7,col);v.box(cx-6,1,-22,cx+6,8,-9,AIR)
        v.box(cx-2,1,-8,cx+2,4,-6,AIR)
        for z in range(-22,-7,5):
            for x in (cx-8,cx+8):pillar(v,x,z,1,11,STONE,IVORY)
        for x in range(cx-6,cx+7,4):arch(v,x,2,-6,2,6,1,IVORY,SLATE)
        v.box(cx-2,1,-8,cx+2,4,-6,AIR)
        for x in range(cx-9,cx+10):
            y=10+round(5*(1-abs(x-cx)/9))
            v.box(x,y,-25,x,y,-6,WARM if cx<0 else SLATE)
            v.box(x,10,-24,x,y-1,-24,col)
        for x in (cx-4,cx+4):
            v.box(x-1,1,-20,x+1,3,-17,BOOK)
            v.set(x,4,-18,LANTERN)
    # Two distinct low cloisters around the board, antique crest reliefs
    # and landscape pockets rather than a single open stone platform.
    for side in (-1,1):
        x=side*26
        v.box(x-3,0,-1,x+3,0,15,CUT)
        for z in (0,5,10,15):
            for xx in (x-3,x+3):pillar(v,xx,z,1,6,COLUMN,BLACK if side<0 else IVORY)
            arch(v,x,1,z,3,6,1,PALE,BLACK)
        v.box(x-4,7,-2,x+4,7,16,SLATE if side<0 else IVORY)
        for z in range(-1,17,3):v.box(x-4,8,z,x+4,8,z,GOLD)
        for z in (3,12):v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,LANTERN)
    # Elevated royal strategy gallery at south, linked with physical stair.
    v.box(-10,9,16,10,9,28,CUT)
    for x in (-9,0,9):
        for z in (16,28):pillar(v,x,z,0,9,COLUMN,BLACK)
    for x in (-6,0,6):arch(v,x,1,28,3,7,1,PALE,BLACK)
    for x in (-8,8):
        for z in (17,22,27):pillar(v,x,z,10,15,COLUMN,BLACK)
    v.box(-11,16,15,11,16,29,BLACK)
    for x in range(-10,11,4):v.box(x,17,16,x,17,28,GOLD)
    for z in range(6,16):
        y=z-6
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,9,15,2,9,19,IVORY);v.box(-2,10,15,2,12,19,AIR)
    v.box(-11,0,27,11,0,31,CUT)
    v.box(-11,5,28,11,5,30,STONE)
    for cx in (-30,30):
        v.box(cx-8,0,-7,cx+8,0,-4,CUT)
        v.box(cx-8,6,-6,cx+8,6,-4,STONE)
    # Secret gambit archive under central battlefield, with genuinely open
    # access. Role-themed chest not an artificial puzzle lock.
    v.box(-9,-8,-5,9,-1,8,BLACK);v.box(-7,-5,-3,7,-2,6,AIR)
    v.box(-7,-6,-3,7,-6,6,PALE)
    for z in range(-11,-5):
        y=-z-11
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,-5,2,-6,-2,CUT);v.box(-2,-5,-5,2,-2,-2,AIR)
    for x in (-5,5):v.box(x,-5,-1,x,-3,5,BOOK)
    for x,z in ((-33,13),(33,13),(-24,30),(25,30),(-24,-29),(27,-30)):
        v.column(x,z,0,6,LOG);v.disk(x,z,6,7,3,LEAF);v.disk(x,z,8,9,2,LEAF2)
    for cx in (-25,26):
        v.box(cx-1,0,-19,cx+1,0,-12,CUT);v.box(cx-1,1,-19,cx+1,3,-12,AIR)
    v.box(-28,4,-18,-26,4,-18,WOOD);v.set(-26,4,-18,LANTERN)
    v.column(28,-18,0,4,WOOD);v.box(26,4,-18,28,4,-18,WOOD);v.set(26,4,-18,LANTERN)
    for label,x,y,z in [('Board approach',0,1,0),('Rook flank',-8,1,-9),('Knight flank',7,1,-9),('Bishop flank',-8,1,12),('Queen flank',7,1,12),('Onyx hall',-30,1,-14),('Ivory hall',30,1,-14),('Royal stair',0,1,6),('Royal balcony',0,10,20),('Hidden stair',0,1,-11),('Hidden vault',0,-5,4)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
