"""Cloudbarley Pass: mountain hamlet on staggered natural terraces.

Three structurally connected ridges with different built forms: low stable
courtyard, mill/granary ward, higher herb terraces and alpine inn.
Unregistered original authored geometry. No animated mill claim.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_cloudbarley_pass'
CHESTS={
 (-26,1,7):('Cloudbarley stable dues',[(4,'iron_ingot',4),(13,'bread',3),(22,'emerald',3)]),
 (26,14,-3):('The miller grain chest',[(4,'gold_ingot',4),(13,'wheat',8),(22,'emerald',3)]),
 (-13,29,-22):('The innkeeper alpine relic',[(4,'enchanted_book',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)])
}
def rock_terrace(v,cx,cz,y,r,phase):
    # Gradually expanding angular strata with asymmetrical cliff veins,
    # anchored to the shared lower spur; not identical stacked platforms.
    for yy in range(-4,y+1):
        t=(yy+4)/max(1,y+4);rr=max(4,round(r*(.55+.45*t)))
        offx=round(2*math.sin(phase+t*2));offz=round(2*math.cos(phase+t*3))
        v.octagon(cx+offx,cz+offz,yy,yy,rr,STONE if yy%5 else ANDESITE)
        for k in range(5):
            a=k*math.tau/5+phase
            x=cx+offx+round((rr-1)*math.cos(a));z=cz+offz+round((rr-1)*math.sin(a))
            v.box(x-1,yy,z-1,x+1,yy,z+1,SLATE if k%2 else MOSS)
    v.octagon(cx,cz,y,y,r,STONE)
def cloudbarley_pass():
    v=Voxels(radius=65,low=-9,high=69)
    # Three broad stone terraces connected by graded roads and a common
    # low ridge. Higher terraces are irregular foundations, not floating.
    rock_terrace(v,-26,7,0,20,.7);rock_terrace(v,26,0,13,22,2.1);rock_terrace(v,-13,-22,28,21,4.4)
    v.box(-20,-3,-9,20,0,16,STONE)
    v.box(-4,-2,7,4,0,30,CUT)
    v.box(-3,1,8,3,4,30,AIR)
    # Lower stable: U-shaped stone pen with timber roof and separate
    # tack room. Broad entry and sheltered feed troughs.
    v.box(-40,0,-5,-12,0,18,STONE)
    v.box(-39,1,-4,-13,10,17,WOOD)
    v.box(-38,1,-3,-14,9,16,AIR)
    v.box(-29,1,16,-23,6,19,AIR)
    for x in (-37,-31,-21,-15):
        for z in (-3,15):pillar(v,x,z,1,10,LOG,STONE)
    for z in (-3,15):
        for x in (-34,-26,-18):
            v.box(x-1,4,z,x+1,7,z,ICE)
            if z==15:v.box(x-1,4,16,x+1,7,16,CUT)
    for y in range(11,18):
        w=max(2,11-(y-11))
        v.box(-40,y,7-w,-12,y,7-w+1,WOOD)
        v.box(-40,y,7+w-1,-12,y,7+w,WOOD)
        if y%2==0:
            v.box(-39,y,7-w,-38,y,7+w,CUT);v.box(-14,y,7-w,-13,y,7+w,CUT)
    v.box(-40,18,3,-12,18,11,CUT)
    for x in (-35,-31,-21,-17):
        v.box(x-1,1,-2,x+1,1,1,WOOD);v.set(x,2,0,GOLD)
    v.box(-34,1,10,-29,1,13,WOOD);v.set(-31,2,12,COPPER)
    v.box(-19,1,11,-16,4,14,BOOK)
    # Distinct lower smithy with real open working space and chimneystack.
    v.box(-20,1,-11,-10,8,-2,SLATE)
    v.box(-19,1,-10,-11,7,-3,AIR);v.box(-16,1,-3,-13,4,-1,AIR)
    v.box(-19,1,-9,-17,1,-7,STONE);v.set(-18,2,-8,'iron_block')
    v.box(-12,1,-10,-11,3,-8,BRICK);v.set(-12,4,-9,LIGHT)
    v.box(-20,9,-12,-10,9,-1,COPPER);v.box(-13,10,-11,-11,17,-9,BRICK)
    # Long upward graded road along the hillside, actual supported treads.
    supported_stair(v,-8,11,26,11,0,13,5,CUT)
    for x in range(-8,26,5):
        h=round((x+8)*13/34)
        for z in (8,14):
            v.box(x, h, min(z,11), x,h,max(z,11),CUT)
            v.column(x,z,h+1,h+3,COLUMN);v.set(x,h+4,z,LIGHT)
    # Upper mill ward: huge windmill built into a curved stone drum,
    # timber grain loft and full sail sculpture on the south face.
    v.octagon(28,-2,13,13,11,CUT)
    v.octagon(28,-2,14,32,10,STONE,8);v.octagon(28,-2,14,31,8,AIR)
    v.box(25,14,7,31,19,10,AIR)
    for y in (18,25,32):v.octagon(28,-2,y,y,11,CUT,9)
    for x,z in ((18,-2),(38,-2),(28,-12),(28,8)):
        v.column(x,z,14,32,COLUMN)
        v.box(x-1,22,z-1,x+1,28,z+1,ICE)
    for y in range(33,43):
        r=max(1,round(10*(1-(y-33)/10)**.65))
        v.octagon(28,-2,y,y,r,WOOD,max(0,r-2))
    v.disk(28,-2,42,42,3,WOOD);finial(v,28,-2,43,COPPER)
    v.box(26,26,8,30,30,10,COPPER)
    for k in range(4):
        a=k*math.pi/2+math.pi/4
        for t in range(1,19):
            x=28+round(t*math.cos(a));y=28+round(t*math.sin(a))
            v.box(x-1,y,10,x+1,y,10,LOG)
            if t>=6:v.box(x-2,y-1,10,x+2,y,10,WHITE)
    v.box(23,14,-6,26,14,-4,WOOD);v.set(24,15,-5,GOLD)
    # Mill adjacent granary barn and terrace beds, different roof and walls.
    v.box(36,14,-15,46,23,-4,BRICK)
    v.box(37,14,-14,45,22,-5,AIR)
    v.box(36,14,-11,38,18,-8,AIR)
    for z in (-13,-9):
        v.box(43,14,z-1,45,17,z+1,WOOD)
    for y in range(24,30):
        w=max(1,6-(y-24));v.box(41-w-1,y,-16,41-w+1,y,-3,COPPER);v.box(41+w-1,y,-16,41+w+1,y,-3,COPPER)
    v.box(39,30,-16,43,30,-3,GOLD)
    for x in range(13,20):
        for z in range(-15,-8):
            v.set(x,13,z,GARDEN);v.set(x,14,z,FLOWER if (x+z)%3==0 else LEAF)
    # Second road curves across high contour into the alpine inn terrace.
    supported_stair(v,16,-5,-13,-5,13,28,5,IVORY)
    v.box(-15,28,-8,-11,28,-5,CUT)
    v.box(-15,29,-8,-11,31,-5,AIR)
    # Alpine inn: deep sculpted timber-fronted hall with upper balcony,
    # exterior verandah, distinct lodging rooms and carved roof crest.
    v.box(-29,29,-34,3,43,-12,STONE)
    v.box(-28,29,-33,2,42,-13,AIR)
    v.box(-16,29,-13,-10,35,-11,AIR)
    for x in (-27,-20,-6,1):
        for z in (-33,-13):pillar(v,x,z,29,43,LOG,IVORY)
        v.box(x-1,35,-13,x+1,38,-13,ICE)
    v.box(-28,37,-33,2,37,-13,WOOD)
    supported_stair(v,-25,-14,-25,-31,28,37,3,IVORY)
    for x in (-24,-18,-9,-3):
        v.box(x-2,29,-31,x+2,29,-28,WOOD)
        v.box(x-2,30,-31,x-1,30,-28,IVORY)
        v.set(x+1,30,-31,LIGHT)
    v.box(-14,29,-26,-10,32,-24,WOOD)
    v.box(-15,29,-21,-11,29,-19,CUT)
    v.set(-13,30,-20,GOLD)
    v.box(-29,37,-12,3,37,-8,WOOD)
    for x in range(-28,3,3):v.set(x,38,-8,TEAL)
    for y in range(44,55):
        w=max(1,12-(y-44));v.box(-30,y,-23-w,-2,y,-23-w+1,TEAL);v.box(-30,y,-23+w-1,-2,y,-23+w,TEAL)
    v.box(-30,55,-24,-2,55,-22,GOLD)
    # Two outdoor herb courts and a recessed stone lookout.
    for x,z in ((9,-20),(-26,-8)):
        v.octagon(x,z,28,28,6,CUT)
        for dx in (-3,3):
            v.box(x+dx-1,29,z-2,x+dx+1,29,z+2,GARDEN)
            for dz in (-1,1):v.set(x+dx,30,z+dz,FLOWER)
    v.box(-15,28,-8,-11,28,-5,CUT)
    v.box(-15,29,-13,-11,32,-5,AIR)
    supported_stair(v,-8,11,26,11,0,13,5,CUT)
    supported_stair(v,16,-5,-13,-5,13,28,5,IVORY)
    v.goal('pass entry',0,1,29)
    v.goal('stable door',-26,1,16)
    v.goal('stable dues',-26,1,8)
    v.goal('smithy',-14,1,-5)
    v.goal('upper mill road',26,14,11)
    v.goal('mill grain chest',26,14,-2)
    v.goal('granary',38,14,-10)
    v.goal('inn terrace',-13,29,-9)
    v.goal('inn relic',-12,29,-22)
    v.goal('inn upper floor',-25,38,-31)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
