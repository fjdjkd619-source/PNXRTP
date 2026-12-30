"""P80: monumental elevated honey city and visible clockwork skyline."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from flagship_amber_honeycomb_fortress import hexcell
AMBER='orange_stained_glass'

def amber(v):
    # Occupied high royal hexagonal crown, an actual panoramic balcony
    # rather than another blank circular shell.  Its wide second-level
    # floor unites the outer cells into a single elevated city.
    hexcell(v,0,0,30,30,17,CUT)
    hexcell(v,0,0,31,34,14,AIR)
    ex,ez=supported_spiral(v,5,0,19,30,3)
    v.box(ex,31,ez,ex,33,ez,AIR)
    for x,z in ((-15,0),(-8,-11),(8,-11),(15,0),(8,11),(-8,11)):
        pillar(v,x,z,31,41,COLUMN,GOLD)
        v.box(x-2,30,z-2,x+2,31,z+2,IVORY)
        v.box(x-2,41,z-2,x+2,42,z+2,COPPER)
        for y in range(43,50):
            rr=max(1,4-(y-43)//2)
            v.octagon(x,z,y,y,rr,TEAL if z<0 else AMBER,max(0,rr-2))
        v.column(x,z,42,49,GOLD);v.set(x,50,z,LIGHT)
    for y,r in ((35,17),(39,15)):
        hexcell(v,0,0,y,y,r,IVORY,r-2)
    for x,z in ((-12,0),(12,0),(-6,10),(6,10),(-6,-10),(6,-10)):
        v.box(x-1,31,z-1,x+1,31,z+1,WOOD)
        v.set(x,32,z,BOOK if z<0 else AMETHYST)
    v.goal('High royal honeycomb panoramic hall',0,31,1)
    # Two distinct connecting skybridges from the crown to occupied
    # wax and resin towers, stepped giant arches and carved support
    # pylons connect them to the actual six-cell fortress geometry.
    for side in (-1,1):
        cx=side*25;deck=28 if side<0 else 31
        hexcell(v,cx,0,deck,deck,8,CUT);hexcell(v,cx,0,deck+1,deck+6,7,AIR)
        base=9 if side<0 else 0
        ex,ez=supported_spiral(v,cx,0,base,deck,4)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-3,deck+1,-4,cx-1,deck+1,-3,WOOD);v.set(cx-2,deck+2,-4,GOLD if side<0 else AMETHYST)
        for i in range(11):
            x=side*(15+i);y=30+round((deck-30)*i/10)
            v.box(x,y,-2,x,y,2,CUT);v.box(x,y+1,-2,x,y+3,2,AIR)
            for z in (-3,3):
                v.box(x,y-1,z,x,y,z,IVORY)
                if i%3==0:
                    v.line((x,y-8,z),(x,y,z),COLUMN,1)
                    pillar(v,x,z,y+1,y+5,COLUMN,COPPER)
            v.box(x,y+6,-3,x,y+6,3,TEAL if side>0 else AMBER)
        v.goal('West high apiary archive crossing' if side<0 else 'East high resin guild crossing',cx,deck+1,0)
        ex,ez=supported_spiral(v,cx,0,base,deck,4);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)


    # Existing cap fragments are carried by a real upper chamber
    # ceiling rather than left suspended by the newly carved rooms.
    hexcell(v,-25,0,33,33,8,COPPER)
    hexcell(v,25,0,36,36,8,TEAL)
    for cx,deck in ((-25,28),(25,31)):
        for x,z in ((cx-6,0),(cx+6,0),(cx,-5),(cx,5)):
            v.column(x,z,deck,deck+5,COLUMN)
    v.box(-1,34,-10,1,35,-8,IVORY)
    v.box(8,34,0,10,35,0,IVORY)
    v.column(0,-9,30,35,COLUMN);v.column(9,0,30,35,COLUMN)

def clockmarket(v):
    # Inhabited high gear tower and its two flanking visible weight
    # chambers. Mechanical forms are architectural/static; no unsupported
    # moving-clock claims. New masses preserve the old market footprints.
    for cx,cz,r,high,deck in ((-23,-6,6,48,34),(23,-6,6,43,29)):
        v.octagon(cx,cz,14,high,r,SLATE,r-2)
        v.octagon(cx,cz,15,high-1,r-2,AIR)
        v.octagon(cx,cz,14,14,r,CUT)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz
            v.line((x,14,z),(x,high,z),COLUMN,1)
            for y in range(19,high-6,9):
                v.box(x-1,y,z-1,x+1,y+5,z+1,ICE)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,COPPER)
                v.box(x-2,y+6,z-2,x+2,y+6,z+2,CUT)
        v.octagon(cx,cz,high,high,r+1,COPPER)
        for y in range(high+1,high+9):
            rr=max(1,r-(y-high-1)//2)
            v.octagon(cx,cz,y,y,rr,SLATE if cx<0 else TEAL,max(0,rr-2))
        v.column(cx,cz,high,high+8,COPPER)
        finial(v,cx,cz,high+8,GOLD)
        v.octagon(cx,cz,deck,deck,r-2,CUT)
        v.octagon(cx,cz,deck+1,deck+5,r-3,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        a,b=sorted((cx,-8 if cx<0 else 8))
        for i in range(abs(b-a)+1):
            x=a+i;start=34 if cx<0 else 29
            t=(x-cx)/(-8-cx if cx<0 else 8-cx)
            y=round(start+(34-start)*t)
            v.box(x,y,cz-1,x,y,cz+1,CUT);v.box(x,y+1,cz-1,x,y+3,cz+1,AIR)
            for z in (cz-2,cz+2):
                v.box(x,y,z,x,y+1,z,IVORY)
                if i%3==0:
                    v.line((x,y-5,z),(x,y,z),LOG,1)
                    pillar(v,x,z,y+2,y+5,COLUMN,COPPER)
            v.box(x,y+6,cz-2,x,y+6,cz+2,SLATE)
        v.goal('High west clockweight maintenance room' if cx<0 else 'High east bell counterweight ledger',cx,deck+1,cz)
    # Full accessible upper central gear loft, with a separate real floor
    # above the clock register and supported spiral through the old tower.
    v.box(-8,34,-10,8,34,10,CUT);v.box(-8,35,-10,8,40,10,AIR)
    ex,ez=supported_spiral(v,3,0,19,34,4)
    v.box(ex,35,ez,ex,37,ez,AIR)
    v.box(-5,35,-8,-2,35,-6,WOOD);v.set(-3,36,-7,BOOK)
    v.goal('Central high clock gear repair loft',0,35,0)
    # Magnificent exposed side gear dials and counterweighted bronze
    # skeleton: large visible radial gears, not a row of tiny lamps.
    for side in (-1,1):
        x=side*12
        for z in range(-9,10):
            for y in range(28,47):
                d=z*z+(y-37)**2
                if 52<=d<=85:
                    v.box(x,y,z,x+side,y,z,COPPER)
                    if (abs(z)+abs(y-37))%4==0:v.set(x+side*2,y,z,GOLD)
        for k in range(8):
            a=k*math.tau/8
            v.line((x,37,0),(x,37+round(8*math.sin(a)),round(8*math.cos(a))),COLUMN,1)
        v.box(x-1,36,-1,x+1,38,1,GOLD)
