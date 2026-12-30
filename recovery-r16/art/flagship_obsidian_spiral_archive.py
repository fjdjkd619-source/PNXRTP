"""Obsidian Spiral Archive: monumental helical magical archive with
stepped exterior ribs, actual inner stacked libraries and deep forbidden vault."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
ROOT='fantasy_obsidian_spiral_archive'
CHESTS={
 (-26,1,-7):('The obsidian librarian stock',[(4,'book',3),(13,'paper',5),(22,'enchanted_book',1)]),
 (26,1,-7):('The spiral scribe records',[(4,'paper',5),(13,'emerald',3),(22,'spyglass',1)]),
 (0,15,4):('The upper spiral manuscript',[(4,'amethyst_shard',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (0,29,-4):('The high astrological index',[(4,'book',3),(13,'emerald',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('Forbidden Spiral Chronicle',[(4,'echo_shard',2),(13,'book',3),(22,'enchanted_book',1)])
}
def obsidian_spiral_archive():
    v=Voxels(radius=61,low=-12,high=87)
    v.octagon(0,0,-2,0,32,CUT);v.box(-7,0,30,7,0,43,CUT)
    # Hollow twisting dark-stone archive shell, actual vertical corridors
    # and contrasting raised helical structural bands around the exterior.
    for y in range(1,63):
        r=20-(y//14)
        v.octagon(0,0,y,y,r,SLATE,r-2)
        v.octagon(0,0,y,y,r-3,AIR)
        for k in range(4):
            a=y*.125+k*math.pi/2;x=round((r+1)*math.cos(a));z=round((r+1)*math.sin(a))
            v.box(x-2,y,z-2,x+2,y,z+2,AMETHYST if k%2 else IVORY)
            if y%5==0:v.set(x,y+1,z,GOLD)
        if y%7==0:v.octagon(0,0,y,y,r+2,COPPER,r)
    for y in range(63,77):
        r=max(1,round(16*(1-(y-63)/14)**.75))
        v.octagon(0,0,y,y,r,PURPLE,max(0,r-2))
        if y%3==0:v.octagon(0,0,y,y,r+1,IVORY,r)
    v.disk(0,0,73,73,8,CUT);v.column(0,0,1,77,COLUMN);finial(v,0,0,78,GOLD)
    # Two distinct ground-floor archive wings: public catalogue and
    # illuminated manuscript workshop; rooms join central core.
    for side in (-1,1):
        cx=side*26
        v.box(cx-11,0,-15,cx+11,0,11,CUT)
        v.box(cx-11,1,-15,cx+11,13,11,DARK if side<0 else IVORY)
        v.box(cx-10,1,-14,cx+10,12,10,AIR)
        v.box(cx-4,1,10,cx+4,7,14,AIR)
        v.box(min(side*12,cx),1,-5,max(side*12,cx),7,5,AIR)
        for z in (-12,-4,4):
            x=cx+side*11;pillar(v,x,z,1,13,COLUMN,TEAL)
            v.box(x-1,5,z-2,x+1,9,z+2,AMETHYST)
            v.box(x-2,4,z-3,x+2,4,z+3,GOLD)
        for y in range(14,26):
            r=max(1,12-(y-14));v.box(cx-r-1,y,-16,cx-r+1,y,12,SLATE if side<0 else COPPER)
            v.box(cx+r-1,y,-16,cx+r+1,y,12,SLATE if side<0 else COPPER)
        v.box(cx-3,26,-16,cx+3,26,12,GOLD)
        for z in (-12,-4,4):
            v.box(cx-6,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,BOOK)
            v.box(cx+5,1,z-1,cx+7,5,z+1,BOOK);v.set(cx+6,6,z,LIGHT)
    # Genuine floor plates and accessible lower three archive levels;
    # broad axial stair switchbacks plus a separate decorative spiral.
    for y in (14,28,42,56):v.octagon(0,0,y,y,13,CUT)
    supported_stair(v,-11,13,-11,-4,0,14,3,IVORY)
    supported_stair(v,-11,-4,-11,13,14,28,3,IVORY)
    supported_stair(v,-11,13,-11,-4,28,42,3,IVORY)
    supported_spiral(v,0,0,0,34,5)
    ring=[(x,-5) for x in range(-5,6)]+[(5,z) for z in range(-4,6)]+[(x,5) for x in range(4,-6,-1)]+[(-5,z) for z in range(4,-5,-1)]
    for i,y in enumerate(range(0,35)):
        x,z=ring[i%len(ring)];v.box(x,y+1,z,x,y+3,z,AIR)
    for y in (15,29,43):
        for x,z in ((-8,-7),(8,-7),(-8,7),(8,7)):
            v.box(x-1,y,z-1,x+1,y+1,z+1,WOOD);v.set(x,y+2,z,BOOK)
    # Huge ornate exterior arch and entry relief, different from generic tower.
    for x in (-7,7):pillar(v,x,18,1,20,COLUMN,GOLD)
    arch(v,0,1,19,7,15,2,IVORY,COPPER);v.box(-4,1,17,4,8,43,AIR)
    v.box(-8,20,18,8,21,21,CUT)
    for x in range(-7,8):
        if abs(x)%2==0:v.set(x,22,20,AMETHYST)
    # Hidden forbidden archive under the shell.
    v.box(-11,-9,-20,11,-1,-5,DARK);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    # Distinct high observatory reading corner on the third actual deck.
    v.box(-8,43,-5,-5,43,-3,WOOD);v.set(-6,44,-4,AMETHYST)
    v.box(5,43,-8,8,47,-7,BOOK)
    supported_stair(v,11,-9,11,8,28,42,3,IVORY)
    v.box(8,42,7,11,42,9,CUT);v.box(8,43,7,11,46,9,AIR)
    v.goal('archive gate',0,1,41);v.goal('west public archive',-26,1,-4);v.goal('east scriptorium',26,1,-4);v.goal('upper first library',0,15,2);v.goal('upper astrological archive',0,29,-2);v.goal('forbidden vault',0,-7,-11);v.goal('third spiral observatory',2,43,0)
    # Fourth library deck with an actual stair above the original third observatory.
    supported_stair(v,8,8,8,-8,42,56,3,IVORY)
    v.box(7,56,-9,11,56,-7,CUT);v.box(7,57,-9,11,59,-7,AIR)
    for x,z in ((-8,-7),(8,-7),(-8,7),(8,7)):
        v.box(x-1,57,z-1,x+1,57,z+1,WOOD);v.set(x,58,z,BOOK)
        v.box(x+1,57,z-1,x+2,59,z+1,BOOK);v.set(x+2,60,z,LIGHT)
    v.goal('fourth celestial translation deck',2,57,1)
    # Asymmetric external high balcony and glass reading bay between spiral ribs.
    v.box(12,56,-8,24,56,8,CUT);v.box(12,57,-7,23,60,7,AIR)
    for x in (20,24):
        for z in (-8,8):pillar(v,x,z,57,63,COLUMN,COPPER)
    for x in range(12,25):
        yy=64+round(3*(1-abs(x-18)/6))
        v.box(x,yy-2,-9,x,yy,9,SLATE)
        if x%3==0:v.box(x,yy+1,-9,x,yy+1,9,IVORY)
    v.box(24,58,-6,24,61,6,PURPLE)
    for z in (-6,0,6):pillar(v,25,z,57,63,COLUMN,GOLD)
    for z in (-8,8):
        v.line((13,48,z),(24,56,z),SLATE,1)
        v.box(13,56,z,24,56,z,IVORY)
    v.box(10,56,-2,18,56,2,CUT);v.box(10,57,-2,18,59,2,AIR)
    v.box(20,57,-4,22,57,-2,WOOD);v.set(21,58,-3,LIGHT)
    v.box(7,42,7,10,42,9,CUT);v.box(7,43,7,10,45,9,AIR)
    supported_stair(v,8,8,8,-8,42,56,3,IVORY)
    v.goal('high exterior astrological reading bay',20,57,2)
    # Ground flanking archive external window tracery, projecting eaves and deep moldings.
    for side in (-1,1):
        cx=side*26;x=cx+side*11
        for z in (-12,-4,4):
            for y in (4,10):
                v.box(x+side,y-1,z-3,x+side*2,y-1,z+3,CUT)
                for dz in (-3,3):pillar(v,x+side*2,z+dz,y,y+3,COLUMN,COPPER)
                v.box(x+side*2,y+4,z-2,x+side*2,y+4,z+2,IVORY)
                v.box(x,y,z-1,x,y+2,z+1,PURPLE)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
