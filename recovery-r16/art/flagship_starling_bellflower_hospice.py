"""Starling Bellflower Hospice: flower-shaped white and lavender healing
pavilion, surrounding small patient wards and herbal garden, hidden cellar."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_starling_bellflower_hospice'
CHESTS={
 (-15,1,-7):('Bellflower infirmary supplies',[(4,'bread',4),(13,'glass_bottle',4),(22,'enchanted_book',1)]),
 (15,1,-7):('The healer treasury',[(4,'apple',4),(13,'gold_ingot',3),(22,'spyglass',1)]),
 (0,10,5):('The bellflower herbarium',[(4,'paper',5),(13,'amethyst_shard',4),(22,'enchanted_book',1)]),
 (3,-7,-13):('The lost healing manuscript',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def starling_bellflower_hospice():
    v=Voxels(radius=42,low=-10,high=40)
    v.octagon(0,0,-1,0,20,IVORY)
    v.box(-5,0,18,5,0,29,CUT)
    # Eight radial floral ribs expand gradually to a bell-shaped glass
    # canopy. Real hollow flower architecture around a central gallery.
    for y in range(1,33):
        if y<=12:r=12+round(y*.25)
        elif y<=24:r=15+round((y-12)*.55)
        else:r=22-round((y-24)*.9)
        for k in range(8):
            a=k*math.tau/8;x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.box(x-1,y,z-1,x+1,y,z+1,IVORY)
            if y>=7:
                t=a+math.pi/8;xx=round((r-1)*math.cos(t));zz=round((r-1)*math.sin(t))
                v.line((x,y,z),(xx,y,zz),PURPLE if k%2 else GLASS,1)
                v.line((xx,y,zz),(round(r*math.cos(a+math.pi/4)),y,round(r*math.sin(a+math.pi/4))),GLASS,1)
        if y%5==0:v.disk(0,0,y,y,r+1,CUT,r-1)
    # Eight distinct petal brows rise out of the bell rim, each anchored
    # to the outer ribs and alternating lavender and pale translucent tips.
    for k in range(8):
        a=k*math.tau/8
        for j in range(7):
            r=20+j*.7;y=24+j
            x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.box(x-2,y,z-2,x+2,y,z+2,PURPLE if j<4 else IVORY)
            if j%2==0:v.set(x,y+1,z,LIGHT)
    v.disk(0,0,33,33,14,IVORY);v.disk(0,0,34,34,8,GLASS)
    v.column(0,0,1,34,COLUMN);finial(v,0,0,35,LIGHT)
    # Entry arch, radial corridors and two structurally different wings.
    v.box(-3,1,11,3,7,24,AIR);v.box(-4,0,12,4,0,26,CUT)
    arch(v,0,1,18,5,10,2,IVORY,GOLD)
    for side in (-1,1):
        cx=side*17
        v.octagon(cx,-7,0,0,11,CUT)
        v.octagon(cx,-7,1,11,10,IVORY,8);v.octagon(cx,-7,1,10,7,AIR)
        v.box(min(side*7,cx),0,-10,max(side*7,cx),0,-4,CUT);v.box(min(side*7,cx),1,-10,max(side*7,cx),5,-4,AIR)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(10*math.cos(a));z=-7+round(10*math.sin(a))
            pillar(v,x,z,1,11,COLUMN,PURPLE)
            if abs(x)>12:
                v.box(x-1,4,z-1,x+1,8,z+1,ICE)
                v.box(x-2,3,z-2,x+2,3,z+2,CUT)
        for y in range(12,21):
            r=max(1,round(11*(1-(y-12)/9)**.7))
            v.disk(cx,-7,y,y,r,PURPLE,max(0,r-3))
            if y%3==0:v.disk(cx,-7,y,y,r+1,IVORY,r)
        v.column(cx,-7,20,22,GOLD);v.set(cx,23,-7,LIGHT)
    # Beds represented only by carved couch blocks; no native bed actors.
    for z in (-12,-5,0):
        v.box(-21,1,z-1,-18,1,z+1,WOOD);v.box(-21,2,z-1,-20,2,z+1,IVORY)
        v.box(18,1,z-1,21,1,z+1,WOOD);v.set(20,2,z,BOOK)
    for x,z in ((-8,-4),(8,-4),(-8,7),(8,7)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,LEAF2)
    # Elevated botanic research ring with supported stair.
    v.octagon(0,0,9,9,12,WOOD)
    supported_stair(v,-8,9,-8,-2,0,9,3,CUT)
    for x,z in ((-6,-6),(6,-6),(-6,5),(6,5)):
        v.box(x-1,10,z-1,x+1,10,z+1,WOOD);v.set(x,11,z,LEAF2)
        v.box(x-1,11,z+1,x+1,12,z+1,BOOK)
    # Actual garden plots and independent Petal arch entrance.
    for side in (-1,1):
        for z in (12,19):
            cx=side*16
            v.box(cx-5,-1,z-3,cx+5,0,z+3,MOSS)
            v.box(cx-4,1,z-2,cx+4,1,z+2,GARDEN)
            for x in range(cx-3,cx+4,3):v.set(x,2,z,LEAF2)
            v.box(cx-6,0,z-4,cx+6,0,z-4,CUT)
        v.box(side*16-3,0,8,side*16+3,0,20,CUT)
    # Lower apothecaries' archive, dry chamber with explicit roof/floor.
    v.box(-10,-9,-20,10,-1,-5,STONE);v.box(-9,-7,-19,9,-2,-6,AIR)
    supported_stair(v,6,3,6,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.goal('healer gate',0,1,27);v.goal('center receiving hall',0,1,5);v.goal('west infirmary',-17,1,-4);v.goal('east medicine room',17,1,-4);v.goal('upper herbarium',0,10,2);v.goal('lower archive',0,-7,-10)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
