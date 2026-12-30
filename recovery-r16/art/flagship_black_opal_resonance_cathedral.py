"""Black Opal Resonance Cathedral: dark Gothic organ facade with three functional choristers' levels."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_black_opal_resonance_cathedral"
CHESTS={
(-19,1,7):("Resonance organwright cabinet",[(4,"copper_ingot",3),(13,"iron_ingot",3),(22,"enchanted_book",1)]),
(19,1,7):("Resonance choir offerings",[(4,"gold_ingot",2),(13,"lapis_lazuli",3),(22,"emerald",1)]),
(0,14,-4):("Resonance upper choir scores",[(4,"paper",4),(13,"bookshelf",1),(22,"enchanted_book",1)]),
(0,-7,-13):("Resonance sealed crypt",[(4,"echo_shard",2),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def black_opal_resonance_cathedral():
    v=Voxels(radius=65,low=-18,high=87)
    for x in range(-39,40):
        for z in range(-43,44):
            d=(x/39)**2+(z/44)**2
            if d<1+.10*math.sin(x*.7+z*.5):
                v.box(x,-5,z,x,0,z,SLATE if (x+z)%4 else MOSS)
    # nave with deep alternating buttresses, cut stained-glass lancets and clerestory
    v.box(-15,0,-28,15,23,22,DARK);v.box(-13,1,-26,13,22,20,AIR)
    v.box(-13,0,-26,13,0,20,CUT)
    for z in (-22,-13,-4,5,14):
        for side in (-1,1):
            x=side*15
            v.box(x-side,3,z-2,x+side,16,z+2,PURPLE)
            for y in range(16,21):
                rr=max(0,2-(y-16)//2)
                v.box(x-side,y,z-rr,x+side,y,z+rr,PURPLE)
            for dz in (-3,3):
                pillar(v,x+side,z+dz,1,23,SLATE,CUT)
                v.box(x+side*2,4,z+dz-1,x+side*3,11,z+dz+1,SLATE)
                v.box(x+side*4,1,z+dz-2,x+side*5,7,z+dz+2,DARK)
            v.box(x+side,2,z-3,x+side,2,z+3,CUT)
            v.box(x+side,21,z-3,x+side,22,z+3,CUT)
    for z in (-23,-12,-1,10,19):
        arch(v,0,1,z,12,23,1,SLATE,IVORY)
    for y in range(24,44):
        r=max(0,15-(y-24))
        v.box(-r,y,-29,r,y,23,SLATE if y%3 else DARK)
        if r>2:v.box(-r+1,y,-27,r-1,y,21,AIR)
    # semicircular transept and choir apse
    v.disk(0,-27,0,17,13,SLATE);v.disk(0,-27,1,16,11,AIR)
    v.box(-10,1,-27,10,17,-22,AIR)
    for y in range(18,34):
        r=max(1,round(13*math.cos((y-18)*math.pi/31)))
        v.disk(0,-27,y,y,r,SLATE if y%4 else CUT,max(0,r-2))
    for x,z in circle_points(0,-27,13):
        if (x+z)%5==0:v.column(x,z,1,17,COLUMN)
    # giant static stepped bronze organ pipes framed by ornamental stone arch
    for i,x in enumerate(range(-12,13,3)):
        h=33+round(16*(1-abs(x)/12))
        v.box(x-1,4,-35,x+1,h,-33,COPPER)
        for y in (8,16,25,h-3):v.box(x-2,y,-36,x+2,y,-32,GOLD)
        v.box(x-1,h+1,-35,x+1,h+1,-33,DARK)
        v.box(x,6,-36,x,10,-36,SLATE)
    # portal and sculpted rose aperture with three pointed towers
    arch(v,0,1,23,5,15,2,SLATE,IVORY);v.box(-4,1,20,4,8,26,AIR)
    for cx,cz,h,r in ((-19,18,55,7),(19,18,61,7),(0,23,64,5)):
        v.box(cx-r,12 if cx==0 else 0,cz-r,cx+r,h-15,cz+r,DARK)
        if cx!=0:v.box(cx-r+1,1,cz-r+1,cx+r-1,12,cz+r-1,AIR)
        for y in range(16,h-15,7):
            v.box(cx-2,y,cz+r,cx+2,y+4,cz+r,PURPLE)
            v.box(cx-3,y-1,cz+r,cx+3,y-1,cz+r,CUT)
        for dx in (-r,r):
            for dz in (-r,r):pillar(v,cx+dx,cz+dz,max(1,12 if cx==0 else 1),h-15,COLUMN,DARK)
        for y in range(h-14,h+1):
            rr=max(0,round(r*((h-y)/14)**.72))
            v.octagon(cx,cz,y,y,rr,SLATE if y%4 else CUT)
        finial(v,cx,cz,h+1,GOLD)
    # clear actual entry under the central tower, wall rose detail
    v.box(-4,1,19,4,9,29,AIR)
    for y in range(14,26):
        for x in range(-6,7):
            if (x/6)**2+((y-20)/6)**2<=1:
                v.set(x,y,29,IVORY if x==0 or y==20 or abs(x)==abs(y-20) else PURPLE)
    # transept wings, furnished organwright workshop and choir vestry
    for side in (-1,1):
        cx=side*21
        v.box(cx-7,0,-8,cx+7,9,15,SLATE);v.box(cx-6,1,-7,cx+6,8,14,AIR)
        v.box(cx-7,1,3,cx+7,6,6,AIR)
        for z in (-4,9):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+4,1,z,cx+5,4,z+2,BOOK)
            pillar(v,cx+6,z,1,8,COLUMN,GOLD)
        for y in range(10,22):
            r=max(0,7-(y-10)//2)
            v.box(cx-r,y,-9,cx+r,y,16,SLATE)
            if r>2:v.box(cx-r+1,y,-8,cx+r-1,y,15,AIR)
    # choir balcony and real graded central aisle access
    v.box(-11,13,-13,11,13,0,CUT);v.box(-11,14,-13,11,17,0,AIR)
    for x in (-9,9):
        v.box(x-1,14,-10,x+1,14,-7,WOOD);v.box(x,14,-12,x,16,-11,BOOK)
    for x in range(-11,12,3):v.set(x,14,0,COLUMN)
    supported_stair(v,-8,14,-8,0,0,13,3,CUT)
    v.box(-9,13,-1,-7,13,0,CUT);v.box(-9,14,-1,-7,16,0,AIR)
    for z in (-14,1):
        for side in (-1,1):
            v.box(side*11,15,z,side*13,15,z,IVORY);v.box(side*10,16,z,side*13,16,z,CUT);v.box(side*9,17,z,side*13,17,z,SLATE)
    v.box(-25,0,-36,-16,0,-36,STONE)
    # Fine flying buttresses, carved lateral stone ribs and intricate portal frame.
    for side in (-1,1):
        for z in (-22,-13,-4,5,14):
            x=side*17
            v.box(x-side,0,z-2,x+side*5,1,z+2,CUT)
            pillar(v,x+side*5,z,1,14,SLATE,CUT)
            for i in range(8):
                q=side*(22-i)
                y=15+i
                v.box(q,y,z-1,q+side,y+1,z+1,SLATE)
                v.box(q,y+2,z,q+side,y+2,z,CUT)
            v.box(side*21,14,z-2,side*23,14,z+2,CUT)
            finial(v,side*22,z,15,GOLD)
            for y in (5,10):
                v.box(side*21,y,z-2,side*23,y,z+2,CUT)
        for z in (-18,-9,0,9):
            for y in (3,7,11,15,19):
                v.box(side*15,y,z-1,side*16,y,z+1,CUT)
    for x in (-9,-7,7,9):
        pillar(v,x,30,1,17,SLATE,CUT);finial(v,x,30,18,GOLD)
    for x in range(-10,11):
        y=9+round(12*(1-(abs(x)/10)**.65))
        v.box(x,y,30,x,y+1,30,CUT)
        v.box(x,y,29,x,y,29,SLATE)
    # low crypt with individual sarcophagi, reading walls and descending side stair
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR);v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,7,1,7,-10,0,-8,3,CUT)
    for x in (-8,8):v.box(x,-7,-16,x,-4,-10,BOOK);v.set(x,-3,-13,LIGHT)
    for x in (-4,4):v.box(x-1,-7,-15,x+1,-7,-13,SLATE);v.set(x,-6,-14,IVORY)
    v.box(-4,0,26,4,0,34,CUT)
    v.goal('gothic portal avenue',0,1,31);v.goal('organwright workshop',-21,1,8);v.goal('choir vestry',21,1,8);v.goal('nave aisle',0,1,10);v.goal('upper choir loft',0,14,-7);v.goal('sealed crypt',0,-7,-11)
    # Distinct auxiliary west organwright loft and east choir practice chamber.
    for side in (-1,1):
        cx=side*21
        v.box(cx-6,6,-7,cx+6,6,14,CUT)
        v.box(cx-6,7,-7,cx+6,8,14,AIR)
        for z in (-4,3,10):
            x=cx+side*7
            v.box(x,7,z-1,x,8,z+1,PURPLE)
            v.box(x+side,6,z-2,x+side*2,6,z+2,IVORY)
            for dz in (-2,2):pillar(v,x+side,z+dz,6,10,COLUMN,GOLD)
        v.box(cx-5,7,-5,cx-3,7,-2,WOOD);v.set(cx-4,8,-3,LANTERN)
        v.box(cx+3,7,9,cx+5,8,11,BOOK)
        supported_stair(v,cx-4,13,cx-4,5,0,6,3,CUT)
        v.goal('west organ tuning gallery' if side<0 else 'east choir rehearsal loft',cx,7,1)
    # High clerestory organ deck overlooking the rear apse and true upper stairs.
    v.box(-11,20,-21,11,20,-14,CUT);v.box(-11,21,-21,11,24,-14,AIR)
    supported_stair(v,8,-8,8,-16,13,20,3,CUT)
    v.box(7,20,-18,9,20,-16,CUT);v.box(7,21,-18,9,23,-16,AIR)
    for x in (-9,-4,4,9):
        v.box(x-1,21,-20,x+1,21,-19,WOOD);v.set(x,22,-20,LIGHT)
        v.box(x-1,21,-15,x+1,21,-15,BOOK)
    for x in range(-10,11,4):v.set(x,21,-14,COLUMN)
    v.box(7,13,-10,7,19,-10,CUT)
    # Choir benches with backs, score shelves and small gilt static organ consoles.
    for x in (-7,-3,3):
        v.box(x-1,21,-20,x+1,21,-19,WOOD)
        v.box(x-1,22,-20,x+1,22,-20,WOOD)
        v.box(x-1,21,-15,x+1,21,-15,CUT)
        v.set(x,22,-15,BOOK)
    for cx in (-21,21):
        for z in (-6,7,12):
            v.box(cx-1,7,z,cx+1,7,z,WOOD);v.set(cx,8,z,LIGHT)
    v.goal('high resonance score gallery',0,21,-17)
    # Deep secondary gabled archivolts around tall stained glass and pinnacles.
    for side in (-1,1):
        for z in (-22,-13,-4,5,14):
            x=side*17
            for dz in (-3,3):
                pillar(v,x+side*2,z+dz,5,20,SLATE,IVORY)
                v.box(x+side*2,12,z+dz-1,x+side*3,13,z+dz+1,CUT)
            for j in range(4):
                v.box(x+side*2,20+j,z-3+j,x+side*3,20+j,z+3-j,IVORY)
            for zz in (z-3,z+3):
                v.column(x+side*2,zz,21,26,SLATE);v.set(x+side*2,27,zz,GOLD)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
