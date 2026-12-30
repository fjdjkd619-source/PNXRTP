"""Mossback Turtle Caravan Hall: a monumental turtle-shaped caravan house,
rooted stone flippers, living green shell roofs, upper sanctuary, secret storeroom."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_mossback_turtle_caravan_hall'
CHESTS={
 (-15,1,-7):('The mossback merchant reserve',[(4,'emerald',4),(13,'bread',4),(22,'enchanted_book',1)]),
 (15,1,-7):('The caravan tack chest',[(4,'leather',4),(13,'string',5),(22,'spyglass',1)]),
 (0,15,4):('The shell keeper offering',[(4,'gold_ingot',3),(13,'apple',5),(22,'enchanted_book',1)]),
 (0,-7,-13):('The secret route tablets',[(4,'paper',5),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def mossback_turtle_caravan_hall():
    v=Voxels(radius=61,low=-12,high=40)
    # A single broad turtle carapace, oval plan and four sculpted stone
    # flippers supported on irregular local rock toes.
    for y in range(-2,1):
        for x in range(-32,33):
            for z in range(-25,26):
                if (x/32)**2+(z/25)**2<=1:v.set(x,y,z,MOSS if y<0 else CUT)
    for side in (-1,1):
        for z,sz in ((-15,-1),(15,1)):
            for k in range(13):
                x=side*(21+k);zz=z+sz*k//2;r=7-k//3
                v.disk(x,zz,-2,3,r,MOSS if k%2 else STONE)
            v.box(side*33-1,4,z+sz*5-2,side*33+1,4,z+sz*5+2,CUT)
    # Head, neck, eyes and tapered tail with stone scale patterns.
    for y in range(0,12):
        t=(y-5)/7
        r=max(3,round(10*math.sqrt(max(.08,1-t*t))))
        v.disk(0,30,y,y,r,STONE)
    for y in range(1,7):v.box(-7,y,19,7,y,30,MOSS)
    for x in (-7,7):v.box(x-1,7,33,x+1,9,35,IVORY);v.set(x,8,36,DARK)
    v.box(-4,3,35,4,4,38,SLATE)
    for k in range(12):v.disk(0,-23-k,0,max(1,5-k//3),max(1,6-k//2),MOSS)
    # Shell wall/rib system and patterned, layered shell plates. Whole
    # shell is hollow inside, a usable multi-bay hall rather than statue.
    for y in range(1,29):
        f=math.sqrt(max(.02,1-((y-1)/29)**2));rx=max(2,round(33*f));rz=max(2,round(25*f))
        for x in range(-rx,rx+1):
            for z in range(-rz,rz+1):
                d=(x/rx)**2+(z/rz)**2
                if .80<=d<=1.05:
                    seam=(abs(x)%9<=1 or abs(z)%9<=1)
                    mat=CUT if seam else GARDEN if (x//9+z//9)%2 else MOSS
                    v.set(x,y,z,mat)
    v.box(-4,29,-4,4,29,4,CUT);v.column(0,0,1,29,COLUMN)
    v.box(-12,28,-1,12,28,1,CUT);v.box(-1,28,-9,1,28,9,CUT)
    # Entrances located behind the flippers, with stone arches and pillars.
    for x in (-27,27):
        v.box(x-4,0,-5,x+4,0,5,CUT);v.box(x-5,1,-4,x+5,6,4,AIR)
        for z in (-6,6):pillar(v,x,z,1,9,COLUMN,TEAL)
        v.box(x-3,7,-6,x+3,8,6,IVORY)
    # Merchant stalls and traveller bunks, carved shell rib gallery.
    for sign in (-1,1):
        for z in (-15,-7,6,14):
            x=sign*17
            v.box(x-3,1,z-2,x+3,1,z+2,WOOD)
            v.box(x+sign*2,2,z-2,x+sign*3,3,z+2,LOG)
            v.set(x,2,z,GOLD if sign<0 else BOOK)
        for z in (-15,0,15):
            pillar(v,sign*22,z,1,14,COLUMN,TEAL)
    v.octagon(0,0,14,14,16,IVORY)
    supported_stair(v,-13,11,-13,-6,0,14,3,CUT)
    for x,z in [(9,7),(-8,-8),(8,-8)]:
        v.box(x-2,15,z-1,x+2,15,z+1,WOOD);v.set(x,16,z,LANTERN)
    for k in range(12):
        a=k*math.tau/12;x=round(14*math.cos(a));z=round(14*math.sin(a))
        v.column(x,z,15,18,LOG);v.set(x,19,z,LIGHT)
    # A miniature carved ornamental lantern crowns the living shell.
    v.octagon(0,0,29,30,8,CUT);v.octagon(0,0,31,37,7,IVORY,5)
    for k in range(8):
        a=k*math.tau/8;x=round(7*math.cos(a));z=round(7*math.sin(a))
        pillar(v,x,z,31,37,COLUMN,COPPER);v.set(x,34,z,GLASS)
    v.octagon(0,0,38,38,8,TEAL);v.octagon(0,0,39,39,6,CUT);v.set(0,40,0,GOLD)
    for x in (-7,7):
        v.box(x-1,5,34,x+1,6,36,CUT);v.set(x,9,36,GOLD)
    # Concealed lower archive accessible via stone stair.
    v.box(-11,-9,-20,11,-1,-5,STONE);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,2,7,-12,0,-8,3,CUT)
    for x in (-8,8):
        v.box(x-1,-7,-18,x+1,-4,-16,BOOK)
        v.box(x-1,-7,-12,x+1,-7,-10,WOOD);v.set(x,-6,-11,AMETHYST)
    v.goal('west caravan door',-31,1,0);v.goal('east caravan door',31,1,0)
    v.goal('merchant court',-11,1,-5);v.goal('resting court',11,1,-5);v.goal('shell sanctuary',0,15,7);v.goal('secret archive',0,-7,-10)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
