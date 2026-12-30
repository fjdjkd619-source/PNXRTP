"""Blackglass Dragon Gate: two fortified cliff bastions joined by a monumental
carved dragon-faced gateway. Guard halls and concealed cellars are traversable."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_blackglass_dragon_gate'
CHESTS={
 (-26,1,-7):('The basalt watch payroll',[(4,'iron_ingot',4),(13,'bread',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The dragon gate armory',[(4,'iron_ingot',4),(13,'coal',4),(22,'spyglass',1)]),
 (-26,16,5):('The west tower signal register',[(4,'paper',5),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (0,22,-4):('The dragon crown reliquary',[(4,'gold_ingot',3),(13,'amethyst_shard',4),(22,'enchanted_book',1)]),
 (5,-7,-16):('The buried oath of the gate',[(4,'echo_shard',2),(13,'book',3),(22,'enchanted_book',1)])
}
def blackglass_dragon_gate():
    v=Voxels(radius=61,low=-12,high=69)
    # Two distinct angled bastions, sculpted cliff skirts local to towers.
    for side in (-1,1):
        cx=side*26
        for y in range(-4,1):
            v.octagon(cx,0,y,y,17-y//2,BASALT)
        v.octagon(cx,0,1,29,15,DARK,12);v.octagon(cx,0,1,28,11,AIR)
        v.octagon(cx,0,15,15,12,SLATE)
        v.box(cx-3,1,11,cx+3,7,18,AIR)
        v.box(cx-6,0,12,cx+6,0,23,CUT)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(14*math.cos(a));z=round(14*math.sin(a))
            pillar(v,x,z,1,29,BASALT,COPPER)
            for y in (8,18,26):
                v.box(x-1,y,z-1,x+1,y+1,z+1,COPPER)
                if z<12:v.set(x,y+2,z,AMETHYST)
        for y in range(30,45):
            r=max(1,round(16*(1-(y-30)/15)**.7))
            v.octagon(cx,0,y,y,r,SLATE,max(0,r-2))
            if y%3==0:v.octagon(cx,0,y,y,r+1,BASALT,r)
        v.disk(cx,0,44,44,5,CUT);v.column(cx,0,44,48,COPPER);finial(v,cx,0,49,GOLD)
        supported_stair(v,cx-7,9,cx-7,-7,0,15,3,CUT)
        for z in (-8,-1,7):
            v.box(cx+3,1,z-1,cx+6,1,z+1,WOOD);v.set(cx+5,2,z,COPPER)
            v.box(cx+5,16,z-1,cx+7,19,z+1,BOOK)
    # Gate: deep multi-arched road and enclosed chamber above the arch.
    v.box(-18,0,-12,18,0,18,CUT)
    for x in (-16,16):v.box(x-4,1,-10,x+4,30,10,SLATE)
    for z in (-11,0,11):
        arch(v,0,1,z,12,20,3,BASALT,COPPER)
        v.box(-5,1,z-2,5,12,z+2,AIR)
    v.box(-17,21,-9,17,21,9,CUT)
    v.box(-17,22,-9,17,31,9,DARK);v.box(-15,22,-7,15,30,7,AIR)
    for side in (-1,1):
        v.box(side*17-2,22,-3,side*17+2,27,3,AIR)
        v.box(min(side*26,side*15),21,-3,max(side*26,side*15),21,3,CUT)
        supported_stair(v,side*26+2,-6,side*18+2,-6,15,21,3,CUT)
        v.box(side*26-2,22,-8,side*26+4,25,-4,AIR)
    # The huge dragon-mask face is actually attached to the gate front:
    # elongated muzzle, tiered jaw, asymmetric horns, glowing eyes,
    # cheek-ridges, swept membranous wing relief tied back into the towers.
    v.box(-13,26,10,13,35,13,BASALT)
    v.box(-9,23,11,9,29,16,SLATE)
    v.box(-6,21,15,6,25,20,DARK)
    v.box(-5,24,17,5,26,21,BASALT)
    for side in (-1,1):
        x=side*7
        v.box(x-3,30,13,x+3,33,16,COPPER)
        v.box(x-2,31,16,x+2,32,17,AMETHYST);v.set(x,32,18,LIGHT)
        v.box(x-2,33,16,x+2,34,17,SLATE)
        v.line((side*10,34,13),(side*15,41,12),DARK,2)
        v.line((side*15,41,12),(side*19,46,8),BASALT,1)
        v.line((side*11,29,14),(side*18,24,12),COPPER,1)
        for i in range(14):
            xx=side*(11+i);yy=33+round(10*math.sin(i*math.pi/20));zz=10-round(i*.35)
            v.box(xx-1,yy-2,zz-1,xx+1,yy+2,zz+1,SLATE)
            if i%2==0:v.line((side*13,29,12),(xx,yy,zz),BASALT,1)
        v.box(side*6-1,22,18,side*6+1,24,19,COPPER)
    v.set(0,25,22,GOLD)
    # Deep frontal tower facades: stepped buttresses, recessed glowing
    # lancets, visibly layered masonry bands and carved dragon wing relief.
    for side in (-1,1):
        cx=side*26
        for yy in (5,13,22,28):
            v.box(cx-10,yy,12,cx+10,yy,14,COPPER)
        for dx in (-8,0,8):
            v.box(cx+dx-1,1,13,cx+dx+1,4,15,SLATE)
            pillar(v,cx+dx,14,5,28,BASALT,COPPER)
            v.box(cx+dx-1,9,15,cx+dx+1,12,15,AMETHYST)
            v.box(cx+dx-1,18,15,cx+dx+1,20,15,AMETHYST)
            v.box(cx+dx-2,21,14,cx+dx+2,21,16,CUT)
        v.box(cx-3,1,11,cx+3,7,18,AIR)
        for i in range(10):
            x=side*(11+i);y=33+i//2
            v.line((side*12,28,16),(x,y,16),COPPER,1)
    v.box(-11,29,17,-4,30,18,CUT);v.box(4,29,17,11,30,18,CUT)
    v.box(-8,31,18,-6,32,19,AMETHYST);v.box(6,31,18,8,32,19,AMETHYST)
    v.box(-5,21,20,5,21,21,COPPER);v.box(-4,22,21,4,22,22,SLATE)
    # Crown chamber furnishings and secret basement reached by actual stair.
    v.box(-5,22,-6,5,22,-3,SLATE)
    for x in (-7,7):v.box(x-2,22,2,x+2,22,4,WOOD);v.set(x,23,3,BOOK)
    v.box(-12,-9,-23,12,-1,-8,BASALT);v.box(-11,-7,-22,11,-2,-9,AIR)
    supported_stair(v,8,2,8,-13,0,-8,3,CUT)
    v.box(-9,-7,-21,-7,-4,-19,BOOK);v.box(-3,-7,-21,3,-7,-18,SLATE)
    for x in (-4,4):v.column(x,-21,-6,-3,COLUMN);v.set(x,-2,-21,LIGHT)
    supported_stair(v,19,9,19,-7,0,15,3,CUT)
    v.box(20,15,-9,24,15,-5,CUT);v.box(20,16,-9,24,19,-5,AIR)
    v.goal('road entrance',0,1,17);v.goal('road beyond the gate',0,1,-10);v.goal('west guard hall',-26,1,5);v.goal('east guard hall',26,1,5)
    v.goal('west upper watch',-26,16,4);v.goal('east upper watch',26,16,7);v.goal('dragon crown hall',0,22,0);v.goal('buried oath chamber',0,-7,-15)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
