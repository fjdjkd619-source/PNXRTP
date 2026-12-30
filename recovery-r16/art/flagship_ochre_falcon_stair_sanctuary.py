"""Ochre Falcon Stair Sanctuary: monumental desert rock-cut shrine with
a stylised falcon relief, stepped colonnades and a concealed dry archive."""
from architecture import *
ROOT="fantasy_ochre_falcon_stair_sanctuary"
CHESTS={
    (-23,1,7):("Ochre Caravan Pilgrim",[]),
    (23,1,7):("Ochre Carved Offerings",[]),
    (0,12,-9):("Ochre Falcon Relic",[]),
    (0,-5,9):("Ochre Hidden Tablet",[]),
}
SPAWNERS={}
SANDSTONE="smooth_sandstone"; REDSAND="red_sandstone"; TERR="orange_terracotta"; BRONZE="cut_copper"; SKY="cyan_stained_glass"
def ochre_falcon_stair_sanctuary():
    v=Voxels(radius=61,low=-12,high=69)
    # Broad mesa rises irregularly behind the temple; geological strata
    # differ in colour, angle and depth, encasing the actual rock-cut chambers.
    for cx,cz,r,h in ((-24,-26,20,25),(0,-31,24,36),(25,-26,20,27),(-33,-7,13,13),(33,-6,13,12)):
        for y in range(-7,h+1):
            rr=max(2,r-max(0,y)//4-(y+7)//9)
            x=cx+round(2*math.sin(y*.2+cx));z=cz+round(2*math.cos(y*.18+cz))
            for xx in range(x-rr-2,x+rr+3):
                for zz in range(z-rr-2,z+rr+3):
                    d=((xx-x)**2+(zz-z)**2)/(rr*rr)
                    ridge=.11*math.sin(xx*.32+zz*.39+cx)+.08*math.cos(zz*.46+y*.18)+.05*math.sin(xx*.62-y*.2)
                    if d<1+ridge:v.set(xx,y,zz,REDSAND if (xx+zz+y)%11 else SANDSTONE)
    v.box(-30,-3,-16,30,0,23,SANDSTONE)
    # Central rock-cut shrine with full stair to elevated interior and
    # massive winged falcon relief projecting from the sculpted stone.
    v.box(-14,11,-22,14,11,-5,SANDSTONE)
    v.box(-14,12,-22,14,25,-5,REDSAND)
    v.box(-12,12,-20,12,24,-7,AIR)
    v.box(-3,12,-7,3,17,-4,AIR)
    for x in (-12,-6,6,12):
        pillar(v,x,-5,12,26,COLUMN,TERR)
        v.box(x-1,18,-6,x+1,20,-4,SKY)
        v.box(x-2,16,-6,x+2,17,-4,SANDSTONE)
    for x in (-8,0,8):arch(v,x,13,-4,4,10,1,SANDSTONE,BRONZE)
    v.box(-3,12,-6,3,17,-3,AIR)
    v.box(-15,26,-23,15,27,-4,SANDSTONE)
    v.box(-14,11,-5,14,11,-2,CUT)
    v.box(-14,19,-4,14,20,-2,SANDSTONE)
    # Falcon head with actual sculpted beak and contrasting eye recess.
    for y in range(28,43):
        r=max(2,round(8*math.sqrt(max(.12,1-((y-35)/9)**2))))
        v.octagon(0,-14,y,y,r,REDSAND)
    v.box(-4,34,-8,4,39,-6,SANDSTONE)
    v.box(-2,33,-7,2,36,-2,SANDSTONE)
    v.box(-1,31,-4,1,33,-2,BRONZE)
    for x in (-4,4):
        v.box(x-1,37,-6,x+1,38,-5,'blackstone')
        v.set(x,38,-4,GOLD)
        v.set(x,38,-5,GOLD)
    for y in range(40,47):
        r=max(1,5-(y-40)//2)
        v.octagon(0,-14,y,y,r,SANDSTONE,max(0,r-2))
    v.column(0,-14,44,48,BRONZE)
    # Spread wings carved as staggered feathered fins, each wing anchored
    # in the shrine roof and relief body. Not interchangeable recoloured wings.
    for side in (-1,1):
        for x in range(6,29):
            y=34+round(7*math.sin(math.pi*(x-6)/23))
            xx=side*x
            v.box(xx-1,y-2,-15,xx+1,y+1,-11,REDSAND)
            if x%3==0:
                v.box(xx-1,y-6,-14,xx+1,y-2,-12,SANDSTONE)
                v.box(xx-1,y-7,-14,xx+1,y-5,-13,BRONZE)
            if x>6:
                py=34+round(7*math.sin(math.pi*(x-7)/23))
                v.box(xx,min(py,y)-1,-14,xx,max(py,y),-12,REDSAND)
        v.line((side*7,29,-14),(side*24,36,-14),SANDSTONE,1)
    # Wing faces are now pale carved feather reliefs with turquoise and
    # burnished metal pinions, visible in silhouette against the ochre mesa.
    for side in (-1,1):
        for x in range(7,28,2):
            yy=34+round(7*math.sin(math.pi*(x-6)/23))
            xx=side*x
            v.box(xx-1,yy-3,-10,xx+1,yy,-10,SANDSTONE)
            v.box(xx,yy-4,-10,xx,yy-2,-10,BRONZE)
            v.box(xx,yy-1,-9,xx,yy,-9,SKY)
        v.line((side*8,34,-10),(side*24,39,-10),SANDSTONE,1)
    v.box(-5,39,-6,5,40,-4,SANDSTONE)
    for x in (-4,4):v.box(x-1,37,-4,x+1,39,-3,SKY);v.set(x,38,-2,GOLD)
    v.box(-1,32,-3,1,37,-2,BRONZE)
    # Broad lower ceremonial staircase with decorative flank obelisks.
    for z in range(8,-4,-1):
        y=8-z
        v.box(-3,0,z,3,y,z,SANDSTONE);v.box(-3,y+1,z,3,y+3,z,AIR)
    v.box(-3,11,-7,3,11,-3,CUT);v.box(-3,12,-7,3,14,-3,AIR)
    for x in (-9,9):
        for z in (-19,-12):pillar(v,x,z,12,24,COLUMN,BRONZE)
        v.box(x-2,12,-13,x+2,12,-11,WOOD);v.set(x,13,-12,LANTERN)
    v.box(-4,11,-19,4,11,-16,BRONZE);v.box(-3,12,-19,3,12,-18,GOLD)
    # Two distinct pilgrim side courts, one open shaded caravan shelter,
    # one enclosed carved tablet gallery at lower level.
    for cx,cz,h in ((-23,8,7),(23,8,11)):
        v.box(cx-8,0,cz-6,cx+8,0,cz+8,SANDSTONE)
        v.box(cx-8,1,cz-6,cx+8,h,cz+8,REDSAND)
        v.box(cx-6,1,cz-4,cx+6,h-1,cz+6,AIR)
        v.box(cx-2,1,cz+6,cx+2,4,cz+9,AIR)
        for x in (cx-8,cx,cx+8):
            for z in (cz-6,cz+8):pillar(v,x,z,1,h+1,COLUMN,TERR)
        for x in range(cx-6,cx+7,4):arch(v,x,2,cz+9,2,6,1,SANDSTONE,BRONZE)
        v.box(cx-8,0,cz+8,cx+8,0,cz+11,CUT)
        v.box(cx-8,6,cz+9,cx+8,6,cz+11,SANDSTONE)
        v.box(cx-2,1,cz+8,cx+2,4,cz+10,AIR)
        for x in range(cx-9,cx+10):
            y=h+2+round((4 if cx<0 else 8)*(1-abs(x-cx)/9))
            v.box(x,y,cz-8,x,y,cz+10,TERR)
            if x%3==0:v.box(x,y+1,cz-8,x,y+1,cz+10,BRONZE)
            v.box(x,h+1,cz-6,x,y-1,cz-6,REDSAND)
        for x in (cx-4,cx+4):
            if cx<0:v.box(x-2,1,cz-3,x+2,1,cz-1,WOOD)
            else:v.box(x-2,1,cz-3,x+2,3,cz-1,BOOK)
            v.set(x,2 if cx<0 else 4,cz-2,LANTERN)
    # Deeper cut sandstone ledges and fractured side ridges interrupt the
    # round mesa outline without hiding the shrine's ornate front.
    for cx,cz,h in ((-38,-21,14),(37,-24,17),(-18,-39,18),(15,-40,21)):
        for y in range(-4,h+1):
            r=max(2,7-max(0,y)//4)
            v.octagon(cx,cz,y,y,r,REDSAND if y%3 else SANDSTONE)
    # Temple forecourt with two sculpted obelisk pedestals, intricate
    # spiral inlay and side terraces that follow canyon relief.
    mosaic(v,0,15,0,9,SANDSTONE,TERR)
    for cx,cz,h in ((-13,17,17),(13,17,21)):
        v.octagon(cx,cz,0,2,4,SANDSTONE)
        for y in range(3,h+1):
            r=max(1,round(3*(1-y/(h+4))))
            v.octagon(cx,cz,y,y,r,REDSAND)
            if y%5==0:v.octagon(cx,cz,y,y,r+1,TERR,r)
        v.column(cx,cz,h,h+2,BRONZE);v.set(cx,h+3,cz,GOLD)
    # Secret archive inside cliff base, dry traversable descending stair.
    v.box(-8,-8,4,8,-1,18,SLATE);v.box(-6,-5,6,6,-2,16,AIR)
    v.box(-6,-6,6,6,-6,16,SANDSTONE)
    for z in range(25,19,-1):
        y=z-25
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,15,2,-6,20,CUT);v.box(-2,-5,15,2,-2,20,AIR)
    for x in (-5,5):v.box(x,-5,8,x,-3,14,BOOK)
    for x,z in ((-30,18),(30,18),(-21,24),(21,24)):
        v.column(x,z,0,5,LOG);v.disk(x,z,5,6,3,LEAF);v.disk(x,z,7,7,2,LEAF2)
    v.box(-3,0,23,5,0,25,CUT)
    for z in range(25,19,-1):
        y=z-25
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for z in range(8,-4,-1):
        y=8-z
        v.box(-3,0,z,3,y,z,SANDSTONE);v.box(-3,y+1,z,3,y+3,z,AIR)
    v.box(-3,11,-7,3,11,-3,CUT);v.box(-3,12,-7,3,14,-3,AIR)
    for label,x,y,z in [('Pilgrim road',5,1,23),('Lower forecourt',0,1,15),('Caravan shelter',-23,1,11),('Tablet gallery',23,1,11),('Falcon stair',0,1,8),('Falcon inner shrine',0,12,-14),('Secret descent',0,1,25),('Hidden archive',0,-5,14)]:
        v.goal(label,x,y,z)
    # Distinct carved side sanctuaries open at second terrace height, with
    # multiple furnished bays and real graded stairs from the lower courts.
    from architecture_study03 import supported_stair
    for side in (-1,1):
        cx=side*24
        v.box(cx-7,7,-20,cx+7,7,-6,CUT)
        v.box(cx-6,8,-19,cx+6,15,-7,AIR)
        v.box(cx-7,8,-20,cx+7,15,-20,REDSAND)
        v.box(cx-7,8,-20,cx-7,15,-6,SANDSTONE)
        v.box(cx+7,8,-20,cx+7,15,-6,SANDSTONE)
        for x in (cx-6,cx,cx+6):
            pillar(v,x,-6,8,16,COLUMN,BRONZE)
            v.box(x-1,16,-7,x+1,17,-5,SANDSTONE)
        for x in (cx-3,cx+3):arch(v,x,8,-5,2,7,1,SANDSTONE,BRONZE)
        v.box(cx-5,8,-7,cx+5,12,-5,AIR)
        for z in (-18,-13,-9):
            v.box(cx-5,8,z,cx-3,8,z+1,WOOD);v.set(cx-4,9,z,LANTERN)
            v.box(cx+4,8,z,cx+5,11,z+1,BOOK)
        mosaic(v,cx,-13,7,4,SANDSTONE,TERR)
        v.box(cx-2,8,-19,cx+2,9,-18,BRONZE);v.set(cx,10,-19,AMETHYST)
        v.box(cx-7,16,-20,cx+7,16,-6,REDSAND)
        v.box(cx-8,17,-21,cx+8,17,-5,SANDSTONE)
        supported_stair(v,cx-4,4,cx-4,-6,0,7,3,CUT)
        v.goal('western falcon ritual archive' if side<0 else 'eastern sculptors carved studio',cx,8,-13)
    # Graduated carved wing collar, layered architectural cornices and
    # slender pilasters rather than broad unornamented stone.
    for side in (-1,1):
        for x in (9,17,25):
            xx=side*x
            v.box(xx-2,9,-6,xx+2,10,-4,SANDSTONE)
            for dx in (-2,2):pillar(v,xx+dx,-4,11,20,COLUMN,BRONZE)
            v.box(xx-2,21,-6,xx+2,22,-3,TERR)
            v.box(xx-1,23,-4,xx+1,23,-3,SANDSTONE);v.set(xx,24,-3,GOLD)
    # Real furnished low archive extension with a separate carved study.
    v.box(6,-8,6,16,-1,16,SLATE);v.box(7,-5,7,15,-2,15,AIR)
    v.box(7,-6,7,15,-6,15,SANDSTONE);v.box(5,-5,10,9,-2,12,AIR)
    v.box(5,-6,10,9,-6,12,SANDSTONE)
    for z in (8,14):pillar(v,14,z,-5,-2,COLUMN,BRONZE)
    v.box(12,-5,9,13,-3,10,BOOK);v.box(12,-5,12,14,-5,13,WOOD);v.set(13,-4,13,LANTERN)
    v.goal('hidden tablet interpretation chamber',10,-5,11)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
