"""Moonrift cliff sanctuary: temple carved in a monumental stone crescent.
The cliff is authored masonry/rock; no external terrain replacement assumed.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_moonrift_cliff_sanctuary"
CHESTS={
    (-8,2,7):("Moonrift Pilgrim's Reliquary",[(4,"book",2),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (8,13,9):("Moonrift Upper Moonward Shrine",[(4,"spyglass",1),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,-7,14):("Moonrift Secret Star Chamber",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def moonrift_sanctuary():
    v=Voxels(radius=42,low=-13,high=69)
    # Rocky crescent is a continuous tapered cliff, asymmetric peaks and
    # actual lower foundation, not a hollow cube. The front court is usable.
    v.octagon(0,0,-4,0,29,DARK)
    v.octagon(0,0,0,0,27,STONE)
    for x in range(-27,28):
        for z in range(0,25):
            distance=(x/28)**2+((z-13)/14)**2
            height=round(37*max(0,1-distance)**0.55)+round(3*math.sin(x/5))+round(z/4)
            if distance<=1:
                h=max(3,height)
                for y in range(1,h+1):
                    v.set(x,y,z,BASALT if (x+y+z)%5 else DARK)
    # Monumental crescent cut into front of cliff. Triple Gothic arch,
    # recessed ambulatory and huge stained lunette, actual interior nave.
    v.box(-18,1,-1,18,1,17,CUT)
    v.box(-16,2,1,16,19,17,AIR)
    v.box(-12,20,3,12,23,15,AIR)
    v.box(-13,2,-2,13,15,2,AIR)
    for z,half,height in ((-3,13,21),(0,11,19),(3,9,17)):
        arch(v,0,2,z,half,height,2,IVORY,GOLD)
    # Actual carved archivolt with a crescent ornament.
    for x in range(-12,13):
        y=24+round(8*max(0,1-(x/13)**2)**0.5)
        v.box(x,y-1,-1,x,y+1,1,CUT)
        v.box(x,y-1,2,x,y+1,8,CUT)
        if abs(x)%3==0:v.set(x,y, -2, LIGHT)
    for x in (-17,17):
        for z in (-2,4,10,16):pillar(v,x,z,2,21,COLUMN,TEAL)
        v.box(x-2,22,-3,x+2,23,17,IVORY)
        for z in (-1,6,13):v.box(x-1,24,z-1,x+1,27,z+1,AMETHYST)
    # Cortile steps and immense side buttress flights carved into the rock.
    v.box(-14,0,-22,14,0,-4,CUT)
    mosaic(v,0,-12,0,9,CUT,PRISM)
    for x in (-19,19):
        for i in range(12):
            xx=x+(i//3 if x<0 else -i//3);y=2+i;z=-7+i
            v.box(xx-1,1,z,xx+1,y,z,CUT)
            v.set(xx,y+1,z,GOLD if i%3==0 else IVORY)
        for z in (-9,-3):
            pillar(v,x,z,1,12,COLUMN,PRISM)
    # Distinct nave interior: central aisle, side relic shelves, tall
    # ribbed groin vault and carved moon altar on raised dais.
    for x in (-12,12):
        for z in (5,10,15):
            pillar(v,x,z,2,18,COLUMN,TEAL)
            v.box(x-1,19,z-1,x+1,20,z+1,COPPER)
        for z in (6,13):
            v.box(x-1,2,z-1,x+1,2,z+1,WOOD)
            v.set(x,3,z,AMETHYST)
    for z in (5,10,15):
        for x in range(-11,12):
            y=19+round(5*(1-(x/11)**2))
            v.box(x,y-1,z,x,y,z,CUT)
    v.box(-5,2,13,5,3,16,CUT)
    v.box(-3,4,14,3,4,16,PRISM)
    for x in (-3,3):pillar(v,x,15,5,12,COLUMN,GOLD)
    v.box(-3,13,14,3,13,16,CUT)
    v.disk(0,15,14,14,3,AMETHYST)
    # Carved upper crescent ambulatory linked by a staircase inside the
    # eastern cliff. Balcony looks onto nave and a glazed inner shrine.
    v.box(17,2,3,24,17,14,AIR)
    for z in range(3,15):
        y=2+z-3
        v.box(19,1,z,21,y,z,CUT)
        v.box(19,y+1,z,21,y+3,z,AIR)
    v.box(13,12,12,20,12,16,STONE)
    v.box(13,13,12,20,15,16,AIR)
    v.box(5,12,6,14,12,16,CUT)
    v.box(5,13,6,14,17,16,AIR)
    for z in range(6,17,3):
        v.set(5,13,z,GOLD);v.set(5,14,z,CUT)
    v.box(6,13,13,11,13,15,WOOD)
    v.box(8,14,14,9,15,14,AMETHYST)
    # Western carved lantern chamber with perched open tower crown.
    v.box(-24,2,1,-18,14,10,AIR)
    v.box(-25,1,1,-18,1,10,CUT)
    for x in (-24,-19):
        for z in (2,9):
            pillar(v,x,z,2,14,COLUMN,PRISM)
    v.box(-25,15,0,-17,16,11,IVORY)
    for y,r in ((17,5),(18,5),(19,4),(20,4),(21,3),(22,2)):
        v.disk(-21,5,y,y,r,TEAL,max(1,r-2))
    v.disk(-21,5,23,23,2,CUT);finial(v,-21,5,24,GOLD)
    # Secret lower star chamber. The hidden stair descends from front court
    # below the floor; carved vault and discrete contained spring are real.
    v.box(-9,-11,7,9,-5,20,SLATE)
    v.box(-7,-7,9,7,-4,18,AIR)
    v.box(-7,-8,9,7,-8,18,CUT)
    for z in range(0,9):
        y=-z
        v.box(-1,-11,z,1,y,z,STONE)
        v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,8,1,-8,11,CUT)
    v.box(-1,-7,8,1,-5,11,AIR)
    mosaic(v,0,13,-8,5,IVORY,AMETHYST)
    for cx in (-5,5):
        v.box(cx-1,-8,14,cx+1,-8,17,PRISM)
        v.set(cx,-7,16,WATER)
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):v.set(cx+dx,-7,16+dz,PRISM)
        pillar(v,cx,10,-7,-4,COLUMN,GOLD)
        pillar(v,cx,18,-7,-4,COLUMN,GOLD)
        v.box(cx-1,-7,12,cx+1,-6,12,BOOK)
    # Decorative cliff crowns are anchored into actual rock. Carved bright
    # relief signals the sanctuary from a distant valley.
    for cx,cz,h in ((-16,15,39),(7,19,47),(17,15,36)):
        v.column(cx,cz,15,h,CUT)
        for y in range(h-14,h,4):
            v.box(cx-1,y,cz-1,cx+1,y,cz+1,IVORY)
            v.set(cx,y+1,cz,GOLD)
        finial(v,cx,cz,h,TEAL)
    # Sculpted cliff-side gallery niches and layered crescent crest:
    # white stone visibly cuts across the dark geological massif.
    for sign in (-1,1):
        for i in range(3):
            x=sign*(12+i*2);y=29-i*3
            v.box(x-1,y,2,x+1,y+1,12,CUT)
            v.box(x-1,y+2,3,x+1,y+3,10,IVORY)
            v.set(x,y+3,2,GOLD)
            for yy in range(y-3,y):
                v.box(x,yy,5,x,yy,12,COLUMN)
        # a deep stained slit with stone surrounds on each side of the crown
        x=sign*9
        v.box(x-2,26,6,x+2,31,9,CUT)
        v.box(x-1,27,5,x+1,30,6,PURPLE)
        v.box(x-2,26,5,x+2,26,5,GOLD)
    # Large asymmetrical crescent in the central rock-face, with solid
    # stone backing extending to the natural cliff mass.
    for x in range(-7,8):
        for y in range(31,43):
            if x*x+(y-36)**2<=36 and (x-2)**2+(y-38)**2>=25:
                v.box(x,y,7,x,y,14,IVORY)
                v.set(x,y,6,GOLD if (x+y)%3==0 else CUT)
    for label,x,y,z in [('Moon court',0,1,-22),('Outer nave',0,2,4),('Moon altar approach',0,2,12),('West relic aisle',-10,2,10),('Eastern stair bottom',20,3,3),('Upper gallery',14,13,14),('Upper moon shrine',8,13,10),('Secret descent',0,1,0),('Secret star chamber',0,-7,13)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
