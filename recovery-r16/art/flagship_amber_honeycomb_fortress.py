"""Amber Honeycomb Fortress: inhabitable cell-shaped sandstone citadel, secret royal archive."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_amber_honeycomb_fortress"
CHESTS={
(-24,1,8):("Honeycomb western wax guild",[(4,"honeycomb",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(24,1,8):("Honeycomb eastern resin guild",[(4,"honey_bottle",2),(13,"copper_ingot",3),(22,"emerald",1)]),
(0,20,-7):("Honeycomb queen's gallery",[(4,"gold_ingot",3),(13,"amethyst_shard",3),(22,"enchanted_book",1)]),
(0,-7,-13):("Honeycomb ancient hive record",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def hexcell(v,cx,cz,y0,y1,r,m,inner=0):
    for x in range(cx-r,cx+r+1):
        for z in range(cz-r,cz+r+1):
            a=abs(x-cx);b=abs(z-cz)
            if a<=r and b<=round(r*.866) and a+b*.577<=r:
                if not inner or a>inner or b>round(inner*.866) or a+b*.577>inner:
                    v.box(x,y0,z,x,y1,z,m)
def amber_honeycomb_fortress():
    v=Voxels(radius=65,low=-18,high=87)
    for x in range(-43,44):
        for z in range(-39,40):
            d=(x/43)**2+(z/40)**2
            if d<1+.08*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,SAND if (x+z)%4 else STONE)
    # six individually sized inhabited hexagonal cells around central royal chamber
    cells=((-25,0,13,22),(25,0,13,25),(-12,-22,12,32),(12,-22,12,29),(-12,22,10,19),(12,22,10,23))
    for cx,cz,r,h in cells:
        hexcell(v,cx,cz,0,0,r,CUT)
        hexcell(v,cx,cz,1,h,r,SAND,r-2)
        hexcell(v,cx,cz,1,h-1,r-2,AIR)
        # open connecting passages on all façades, strong corner ribs and translucent amber tracery
        v.box(cx-3,1,cz-r,cx+3,7,cz+r,AIR)
        v.box(cx-r,1,cz-3,cx+r,7,cz+3,AIR)
        for dx,dz in ((r,0),(-r,0),(r//2,round(r*.866)),(-r//2,round(r*.866)),(r//2,-round(r*.866)),(-r//2,-round(r*.866))):
            pillar(v,cx+dx,cz+dz,1,h,COLUMN,GOLD)
            for y in range(10,h,5):
                v.box(cx+dx-1,y,cz+dz-1,cx+dx+1,y+1,cz+dz+1,COPPER)
        for y in (8,14,h):
            hexcell(v,cx,cz,y,y,r+1,CUT,r-1)
        for y in range(h+1,h+11):
            rr=max(1,round(r*((h+10-y)/10)**.68))
            hexcell(v,cx,cz,y,y,rr,COPPER if y%3 else CUT,max(0,rr-2))
        v.box(cx-r//2,h+5,cz,cx+r//2,h+5,cz,CUT);hexcell(v,cx,cz,h+5,h+11,2,COPPER);hexcell(v,cx,cz,h+9,h+11,3,GOLD);finial(v,cx,cz,h+12,GOLD)
        for x in (cx-r//2,cx+r//2):
            for z in (cz-4,cz+4):
                v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,LIGHT)
        for x in (cx-4,cx+4):v.box(x,1,cz-6,x,4,cz-4,BOOK)
    # Each outer chamber has a different deep carved entrance, colorful amber inset and heraldic seal.
    for i,(cx,cz,r,h) in enumerate(cells):
        z=cz+round(r*.866)
        for dx in (-5,5):
            pillar(v,cx+dx,z,1,10,COLUMN,GOLD)
            v.box(cx+dx-1,10,z-1,cx+dx+1,11,z+1,COPPER)
        arch(v,cx,1,z,4,9,1,CUT,GOLD)
        v.box(cx-3,1,z-1,cx+3,5,z+2,AIR)
        for y in range(13,20):
            for dx in range(-4,5):
                if abs(dx)+abs(y-16)<=4:
                    v.set(cx+dx,y,z, 'orange_stained_glass' if (dx+y+i)%3 else GOLD)
                    if abs(dx)+abs(y-16)==4:v.set(cx+dx,y,z+1,CUT)
        for dx in (-6,6):
            v.column(cx+dx,z,11,min(h,20),COLUMN)
    # broad honeycomb royal citadel with ornate multi-cell elevation and top glazed honey lantern
    hexcell(v,0,0,0,0,16,CUT);hexcell(v,0,0,1,32,16,BRICK,13)
    hexcell(v,0,0,1,31,13,AIR)
    for y in (8,18,25,32):hexcell(v,0,0,y,y,17,CUT,14)
    for h in range(33,53):
        r=max(1,round(16*math.cos((h-33)*math.pi/39)))
        hexcell(v,0,0,h,h,r,'orange_stained_glass',max(0,r-2))
        if h%4==0:hexcell(v,0,0,h,h,r+1,COPPER,max(0,r-1))
    hexcell(v,0,0,46,53,4,COPPER);finial(v,0,0,54,GOLD)
    for side in (-1,1):
        for z in (-8,0,8):
            x=side*12
            pillar(v,x,z,1,31,COLUMN,GOLD)
            v.box(x-1,17,z-1,x+1,18,z+1,CUT)
        for z in (-11,11):
            x=side*8
            v.box(x-2,10,z,x+2,15,z,'orange_stained_glass')
            v.box(x-3,9,z-1,x+3,9,z+1,CUT)
    # central ceremonial avenue and six distinct cell connectors
    v.box(-4,0,-29,4,0,34,CUT);v.box(-4,1,-29,4,6,34,AIR)
    v.box(-34,0,-3,34,0,3,CUT);v.box(-34,1,-3,34,6,3,AIR)
    for x in (-12,12):
        v.box(x-2,0,-23,x+2,0,23,CUT)
        v.box(x-2,1,-23,x+2,4,23,AIR)
    # inner honey-colored crown frieze with suspended filigree
    for z in (-13,13):
        for x in range(-10,11,5):
            arch(v,x,15,z,2,8,1,CUT,GOLD)
    v.column(-1,11,0,14,COLUMN);v.column(4,11,0,14,COLUMN)
    # actual upper gallery and connected stair, secret lower archive
    v.box(-10,19,-12,10,19,8,CUT);v.box(-10,20,-12,10,24,8,AIR)
    for x in (-9,9):
        v.box(x-1,20,-10,x+1,20,-7,WOOD);v.set(x,21,-8,LIGHT);v.box(x,20,2,x,23,5,BOOK)
    supported_stair(v,-6,26,-6,7,0,19,3,CUT)
    v.box(-7,19,6,-5,19,7,CUT);v.box(-7,20,6,-5,22,7,AIR)
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR);v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,7,6,7,-10,0,-8,3,CUT)
    for x in (-8,8):v.box(x,-7,-16,x,-4,-10,BOOK);v.set(x,-3,-13,LIGHT)
    # small courtyards, flower islands and secondary bee-shaped sculptures kept static
    for x,z in ((-32,21),(32,21),(-29,-20),(29,-20)):
        v.octagon(x,z,0,0,4,CUT);v.octagon(x,z,1,1,3,GARDEN)
        v.column(x,z,2,6,LOG);v.disk(x,z,5,7,3,LEAF);v.set(x,8,z,LEAF2)
    v.goal('hive causeway',0,1,31);v.goal('wax guild',-25,1,6);v.goal('resin guild',25,1,6);v.goal('royal chamber',0,1,5);v.goal('queen gallery',0,20,-3);v.goal('hive archive',0,-7,-11)
    for i,(cx,cz,r,h) in enumerate(cells):
        if i not in (0,1):v.goal('outer hive cell '+str(i),cx,1,cz)
    # Three upper cells have distinct professions and different internal sections.
    for cx,cz,r,yfloor,role in ((-25,0,13,9,'wax artisans upper studio'),(12,-22,12,12,'honey lantern artisans'),(-12,22,10,8,'southern herbal study')):
        hexcell(v,cx,cz,yfloor,yfloor,r-3,CUT)
        hexcell(v,cx,cz,yfloor+1,yfloor+5,r-3,AIR)
        for z in (cz-5,cz+4):
            v.box(cx-5,yfloor+1,z,cx-3,yfloor+1,z+2,WOOD)
            v.set(cx-4,yfloor+2,z+1,LIGHT)
            v.box(cx+3,yfloor+1,z,cx+4,yfloor+3,z+2,BOOK)
        supported_stair(v,cx-4,cz+8,cx-4,cz-6,0,yfloor,3,CUT)
        v.goal(role,cx,yfloor+1,cz)
    # Raised processional bridge connecting royal gallery to the western hive studio.
    v.box(-23,9,-2,-13,9,2,CUT);v.box(-23,10,-2,-13,13,2,AIR)
    for x in range(-23,-12,3):
        for z in (-3,3):
            pillar(v,x,z,7,10,COLUMN,GOLD);v.set(x,11,z,LIGHT)
    v.box(-14,9,-2,-10,9,2,CUT);v.box(-14,10,-2,-10,13,2,AIR)
    v.goal('western elevated honey bridge',-18,10,0)
    # Asymmetric external faceted galleries and eaves: left-hand resin-vitrage
    # and south-facing amber relief tracery give different building faces depth.
    for cx,cz,r,h in cells:
        for zz in (-1,1):
            z=cz+zz*round(r*.866)
            for x in (cx-4,cx+4):
                v.box(x-1,11,z,x+1,14,z,'orange_stained_glass')
                v.box(x-2,10,z-1,x+2,10,z+1,COPPER)
                v.box(x-2,15,z-1,x+2,15,z+1,CUT)
                pillar(v,x-2,z,10,15,COLUMN,GOLD)
                pillar(v,x+2,z,10,15,COLUMN,GOLD)
        if cz<0:
            v.box(cx-2,h,cz-3,cx+2,h+4,cz+3,COPPER)
            v.box(cx-1,h+1,cz-4,cx+1,h+3,cz-4,BLUE)
    # Retain exact original central stair headroom after the added upper cell floors.
    supported_stair(v,-6,26,-6,7,0,19,3,CUT)
    v.box(-7,19,6,-5,19,7,CUT);v.box(-7,20,6,-5,22,7,AIR)
    v.box(7,0,-13,13,0,-10,CUT);v.box(7,1,-13,13,3,-10,AIR)
    v.box(7,0,-14,9,0,-12,CUT);v.box(7,1,-14,9,3,-12,AIR)
    supported_stair(v,8,-14,8,-28,0,12,3,CUT)
    v.box(7,12,-29,13,12,-27,CUT);v.box(7,13,-29,13,15,-27,AIR)
    v.box(7,13,-25,9,13,-25,AIR)
    v.box(8,14,-26,8,14,-25,AIR)
    supported_stair(v,8,-14,8,-28,0,12,3,CUT)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
