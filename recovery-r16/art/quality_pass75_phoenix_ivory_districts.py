"""P75: inhabited phoenix rear wards and high ninefold civic heart."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral

def phoenix(v):
    # Rebuild the vacant rear of this sacred citadel into two substantially
    # different inhabited quarters. The ash archive has a tiered dome;
    # sunrise artisans have a pointed, multi-bay lantern hall.
    for side in (-1,1):
        cx=side*33
        v.box(cx-8,0,-18,cx+8,0,-9,CUT)
        v.box(cx-8,1,-18,cx+8,17,-9,SLATE)
        v.box(cx-6,1,-16,cx+6,16,-10,AIR)
        v.box(cx-3,1,-11,cx+3,6,-9,AIR)
        v.box(cx-8,1,-19,cx+8,3,-17,IVORY)
        for x in (cx-7,cx,cx+7):
            pillar(v,x,-19,1,18,COLUMN,COPPER)
            v.box(x-2,1,-20,x+2,2,-18,CUT)
            v.box(x-2,17,-20,x+2,18,-18,GOLD)
        for x in (cx-4,cx+4):
            for y in (5,12):
                v.box(x-1,y,-18,x+1,y+3,-18,'orange_stained_glass')
                v.box(x-2,y-1,-19,x+2,y-1,-17,IVORY)
                v.box(x-2,y+4,-19,x+2,y+4,-17,GOLD)
        if side<0:
            for y in range(18,30):
                r=max(1,round(8*(1-(y-18)/12)**.65))
                v.octagon(cx,-14,y,y,r,'red_terracotta',max(0,r-2))
                if y%3==0:v.octagon(cx,-14,y,y,r+1,GOLD,r)
            v.column(cx,-14,18,30,COLUMN);finial(v,cx,-14,30,GOLD)
        else:
            for x in range(cx-9,cx+10):
                yy=18+round(10*(1-abs(x-cx)/9))
                v.box(x,yy-2,-20,x,yy,-8,'orange_terracotta')
                if x%3==0:v.box(x,yy+1,-20,x,yy+1,-8,GOLD)
        v.box(cx-6,9,-16,cx+6,9,-10,CUT)
        v.box(cx-6,10,-16,cx+6,15,-10,AIR)
        v.box(cx-5,1,-16,cx-3,3,-14,BOOK)
        v.box(cx+3,1,-16,cx+5,1,-13,WOOD);v.set(cx+4,2,-15,AMETHYST)
        v.box(cx-5,10,-16,cx-3,10,-14,WOOD);v.set(cx-4,11,-15,GOLD)
        # Bridge joins existing upper wing gallery x +/-30 floor 9,
        # while ground hall remains open and chest route untouched.
        vx=side*30
        v.box(vx-2,9,-10,vx+2,9,-5,CUT);v.box(vx-2,10,-10,vx+2,12,-5,AIR)
        v.box(cx-2,9,-12,cx+2,9,-10,CUT);v.box(cx-2,10,-12,cx+2,12,-10,AIR)
        v.goal('West ash funerary records hall' if side<0 else 'East sunrise glass artisans hall',cx,1,-13)
        v.goal('West upper archive copy gallery' if side<0 else 'East upper glazing design gallery',cx,10,-13)
    # Thick feather relief: three distinct engraved barbs along each
    # existing wing, anchored to the actual warm-colour structural fans.
    for side in (-1,1):
        for i in (2,4,6,8):
            root=(side*5,42+i//3,-12+i//2)
            mid=(side*(23+i),43+i*3,-15-i//2)
            tip=(side*(53+round(8*math.sin(math.pi*i/10))),40+i*4,-21-i//2)
            for a,b in ((root,mid),(mid,tip)):
                a=(a[0],a[1]+1,a[2]-2);b=(b[0],b[1]+1,b[2]-2)
                v.line(a,b,'yellow_terracotta',1)
                v.line((a[0],a[1]-1,a[2]+1),(b[0],b[1]-1,b[2]+1),'red_terracotta',1)

def ivory(v):
    # Both spire towers are now usable high civic chambers with real
    # spiral stairs and a multi-bay hanging bridge above the central keep.
    for cx,deck in ((-10,40),(10,32)):
        v.octagon(cx,-10,16,16,4,CUT)
        v.octagon(cx,-10,17,20,3,AIR)
        v.octagon(cx,-10,deck,deck,4,CUT)
        v.octagon(cx,-10,deck+1,deck+6,3,AIR)
        ex,ez=supported_spiral(v,cx,-10,16,deck,2)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-1,deck+1,-12,cx+1,deck+1,-12,WOOD)
        v.set(cx,deck+2,-12,BOOK if cx<0 else AMETHYST)
        v.box(cx-2,16,-9,cx+2,16,-7,CUT)
        v.box(cx-2,17,-9,cx+2,19,-7,AIR)
        # Carve a full approach from the council platform to the spiral start.
        a,b=sorted((cx,-6 if cx<0 else 6))
        v.box(a,16,-7,b,16,-6,CUT);v.box(a,17,-7,b,19,-6,AIR)
        v.box(cx-3,16,-12,cx-3,16,-7,CUT);v.box(cx-3,17,-12,cx-3,19,-7,AIR)
        v.box(cx-3,16,-7,cx,16,-7,CUT);v.box(cx-3,17,-7,cx,19,-7,AIR)
        ex,ez=supported_spiral(v,cx,-10,16,deck,2)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.goal('High west canal survey observatory' if cx<0 else 'High east bridge guild plan room',cx,deck+1,-10)
        # Facade articulation extends beyond the original single window
        # row, with projecting slender buttresses and sculpted crowns.
        for x in (cx-4,cx+4):
            for z in (-13,-7):
                v.line((x,25,z),(x,deck+4,z),COLUMN,1)
                v.box(x-1,deck+3,z-1,x+1,deck+4,z+1,IVORY)
                v.set(x,deck+5,z,TEAL)
    # Skybridge spans the height difference at a gentle one-block rise.
    v.box(-11,40,-11,-8,40,-9,CUT);v.box(-11,41,-11,-8,43,-9,AIR)
    v.box(8,32,-11,11,32,-9,CUT);v.box(8,33,-11,11,35,-9,AIR)
    for x in range(-8,9):
        y=40-round((x+8)*8/16)
        v.box(x,y,-11,x,y,-9,CUT)
        v.box(x,y+1,-11,x,y+3,-9,AIR)
        for z in (-12,-8):
            v.box(x,y,z,x,y+1,z,PRISM)
            if x%4==0:v.column(x,z,y+2,y+5,COLUMN)
        v.box(x,y+6,-12,x,y+6,-8,TEAL)
        if x%4==0:v.line((x,y-6,-10),(x,y,-10),COLUMN,1)
    v.goal('Suspended bridge-city high survey crossing',0,37,-10)
    # Distinct southwest canal-front house of books and north-east
    # stonework guild's raised showroom; deeper actual street elevation.
    for cx,cz,h,mat in ((-27,24,16,TEAL),(28,-24,14,'blue_terracotta')):
        z=cz+(6 if cz>0 else -6);sgn=1 if cz>0 else -1
        for x in (cx-6,cx,cx+6):
            pillar(v,x,z,1,h,COLUMN,PRISM)
            v.box(x-2,3,z+sgn,x+2,4,z,IVORY)
            v.box(x-2,h-1,z+sgn,x+2,h,z,PRISM)
        for x in (cx-3,cx+3):
            v.box(x-1,6,z,x+1,10,z,'blue_stained_glass')
            v.box(x-2,5,z+sgn,x+2,5,z,IVORY)
            v.box(x-2,11,z+sgn,x+2,11,z,mat)
    # Restore graded spiral risers last where the skybridge crosses their
    # envelope, preserving full headroom immediately before each landing.
    for cx,deck in ((-10,40),(10,32)):
        ex,ez=supported_spiral(v,cx,-10,16,deck,2)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx,deck,-10,cx,deck,-9,CUT);v.box(cx,deck+1,-10,cx,deck+3,-9,AIR)
