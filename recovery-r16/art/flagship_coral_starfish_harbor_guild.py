"""Coral Starfish Harbor Guild: pentaradial raised coastal architecture,
actual separate loading arms, fish market, navigation chamber and hidden vault."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_coral_starfish_harbor_guild'
CHESTS={
 (-15,1,-7):('Coral harbor fisher reserve',[(4,'cod',4),(13,'bread',3),(22,'enchanted_book',1)]),
 (15,1,-7):('Starfish dockmaster inventory',[(4,'iron_ingot',4),(13,'string',3),(22,'spyglass',1)]),
 (0,10,5):('The coral navigation library',[(4,'paper',5),(13,'nautilus_shell',1),(22,'enchanted_book',1)]),
 (3,-7,-13):('The hidden tide ledger',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def coral_starfish_harbor_guild():
    v=Voxels(radius=42,low=-10,high=40)
    v.octagon(0,0,-1,0,19,CUT)
    # Five radiating, tapered harbor arms with grainy stone supports.
    for k in range(5):
        a=math.pi/2+k*math.tau/5
        for r in range(12,33):
            cx=round(r*math.cos(a));cz=round(r*math.sin(a))
            w=max(2,7-(r-12)//4)
            v.disk(cx,cz,-2,0,w,IVORY)
            if r%4==0:v.disk(cx,cz,-5,-3,w-1,STONE)
            if r%5==0:
                x=cx+round(w*math.cos(a+math.pi/2));z=cz+round(w*math.sin(a+math.pi/2))
                v.column(x,z,1,5,COLUMN);v.set(x,6,z,LIGHT)
        cx=round(30*math.cos(a));cz=round(30*math.sin(a))
        v.disk(cx,cz,0,0,5,CUT);v.disk(cx,cz,1,1,4,PRISM,2)
    # Central pentagonal star-shaped guild hall, arched porticoes and
    # a stepped radial roof looking like large coral starfish scales.
    for k in range(5):
        a=math.pi/2+k*math.tau/5
        for r in (11,16):
            cx=round(r*math.cos(a));cz=round(r*math.sin(a))
            for y in range(1,13):
                if y==1 or y>6:v.disk(cx,cz,y,y,4,IVORY,2)
            v.column(cx,cz,1,12,COLUMN)
        x=round(15*math.cos(a));z=round(15*math.sin(a))
        v.line((x,13,z),(0,21,0),PRISM,1)
    for y in range(12,25):
        r=max(1,round(16*(1-(y-12)/13)**.8))
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                a=math.atan2(z,x);limit=r*(.78+.22*math.cos(5*(a-math.pi/2)))
                if limit-3<=math.hypot(x,z)<=limit:v.set(x,y,z,PRISM if y%3 else IVORY)
    v.disk(0,0,25,25,5,IVORY);v.column(0,0,1,26,COLUMN);finial(v,0,0,27,GOLD)
    # Functional fish-drying racks and tiny open freight shelters on
    # actual outer arms; independent regional palette and tied supports.
    for k in range(5):
        a=math.pi/2+k*math.tau/5;cx=round(28*math.cos(a));cz=round(28*math.sin(a))
        for dx in (-2,2):
            for dz in (-2,2):v.column(cx+dx,cz+dz,1,6,LOG)
        v.box(cx-3,6,cz-3,cx+3,6,cz+3,TEAL if k%2 else COPPER)
        v.box(cx-2,7,cz-2,cx+2,7,cz+2,IVORY)
        v.box(cx-2,1,cz-1,cx+2,1,cz-1,WOOD)
        v.set(cx,2,cz-1,BOOK);v.set(cx,6,cz-3,LANTERN)
    # Distinct fisheries market and dockmaster office sit in two arms.
    for side in (-1,1):
        cx=side*15
        v.box(cx-7,0,-15,cx+7,0,1,CUT)
        v.box(cx-7,1,-15,cx+7,9,1,PRISM);v.box(cx-6,1,-14,cx+6,8,0,AIR)
        v.box(cx-3,1,0,cx+3,5,2,AIR)
        for x in (cx-6,cx+6):
            pillar(v,x,1,1,9,COLUMN,TEAL)
            v.box(x-1,4,1,x+1,7,1,ICE)
            v.box(x-2,3,1,x+2,3,2,GOLD)
        for y in range(10,18):
            r=max(1,8-(y-10));v.box(cx-r-1,y,-16,cx-r+1,y,2,TEAL if side<0 else COPPER)
            v.box(cx+r-1,y,-16,cx+r+1,y,2,TEAL if side<0 else COPPER)
        v.box(cx-3,18,-16,cx+3,18,2,IVORY)
        for z in (-12,-6,-2):
            v.box(cx-5,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,BOOK if side<0 else GOLD)
    # Two real contained tide pools flanking the entrance arm, gardens,
    # weathered bollards, and roof-level navigation library.
    for cx in (-9,9):
        cz=15;v.disk(cx,cz,0,0,6,CUT)
        v.disk(cx,cz,1,1,5,IVORY);v.disk(cx,cz,1,1,3,WATER)
        v.disk(cx,cz,2,2,3,AIR);v.disk(cx,cz,2,2,5,TEAL,4)
        for z in (10,20):v.column(cx,z,1,4,COLUMN);v.set(cx,5,z,AMETHYST)
    v.octagon(0,0,9,9,9,CUT)
    supported_stair(v,-6,9,-6,-2,0,9,3,CUT)
    for x,z in ((-4,-4),(4,-4),(-4,5),(4,5)):
        v.box(x-1,10,z-1,x+1,10,z+1,WOOD);v.set(x,11,z,BOOK)
    # Concealed lower archive reached from a distinct arm.
    v.box(-10,-9,-20,10,-1,-5,DARK);v.box(-9,-7,-19,9,-2,-6,AIR)
    supported_stair(v,6,3,6,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.box(22,0,11,24,0,13,CUT)
    v.box(-7,1,15,-7,3,15,COLUMN)
    v.goal('south pier approach',0,1,29);v.goal('guild receiving hall',0,1,5);v.goal('fish market',-15,1,-4);v.goal('dockmaster office',15,1,-4);v.goal('navigation gallery',0,10,2);v.goal('tide ledger vault',0,-7,-10)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
