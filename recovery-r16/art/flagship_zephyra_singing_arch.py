"""Zephyra Singing Arch: wind-harp sanctuary with tall stone supports,
non-moving copper strings, an accessible music terrace and sheltered archive."""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_zephyra_singing_arch"
CHESTS={
    (-21,1,7):("Zephyra Windkeeper's Gift",[]),
    (20,1,8):("Zephyra Harpwright's Cache",[]),
    (-3,1,-8):("Zephyra Silent Score",[]),
    (17,15,0):("Zephyra High Gallery Offering",[]),
}
SPAWNERS={}
COP="cut_copper"; OX="oxidized_copper"; BLUEGREEN="cyan_terracotta"; TUFF="tuff"
def zephyra_singing_arch():
    v=Voxels(radius=55,low=-12,high=72)
    # Divergent terraced slopes and gorge-like open centre, no rectangular podium.
    for cx,cz,r in ((-25,0,15),(25,1,15),(0,14,15),(0,-11,11)):
        for y in range(-6,1):v.octagon(cx,cz,y,y,max(2,r-(y+6)//2),TUFF)
        v.octagon(cx,cz,0,0,r-4,GARDEN)
    v.box(-26,0,-3,26,0,5,STONE)
    # Twin swept stone arms converge above the performance terrace.
    for side in (-1,1):
        for y in range(1,56):
            x=side*round(23-17*(y/55)**1.5)
            r=max(2,5-y//12)
            v.octagon(x,0,y,y,r,IVORY)
            for z in (-r,r):
                v.box(x-1,y,z,x+1,y,z,BLUEGREEN)
            if y%5==1:v.octagon(x,0,y,y,r+1,COLUMN,r-1)
            if y>1:
                last=side*round(23-17*((y-1)/55)**1.5)
                v.box(min(x,last)-r,y-1,-1,max(x,last)+r,y,1,IVORY)
        v.box(side*23-5,0,-5,side*23+5,4,5,STONE)
        v.octagon(side*23,0,5,5,6,CUT,4)
        # Buttress along outer embrace and ornamented pedestal.
        for z in (-5,5):
            pillar(v,side*28,z,0,13,STONE,COLUMN)
            v.line((side*28,13,z),(side*20,24,0),CUT,thick=1)
    # Crown arch and finial silhouette; strings all physically supported.
    for x in range(-7,8):
        y=55+round(5*(1-(x/7)**2))
        v.box(x,y-2,-2,x,y,2,IVORY)
        v.box(x,y+1,-1,x,y+1,1,OX)
    v.box(-6,53,-2,6,54,2,CUT)
    finial(v,0,0,61,GOLD)
    for x in range(-16,17,4):
        top=50 if abs(x)<=6 else round(55*((23-abs(x))/17)**(2/3))
        v.column(x,0,8,top,COP)
        v.box(x-1,7,-1,x+1,7,1,OX)
        v.set(x,8,0,GOLD)
    v.box(-18,6,-2,18,6,2,IVORY)
    # Engraved bronze ribbon friezes follow the two soaring arms. Deep
    # outside buttresses double as the harp's carved ornamental wings.
    for side in (-1,1):
        for y in range(10,48):
            x=side*round(23-17*(y/55)**1.5)
            r=max(2,5-y//12)
            for zsign in (-1,1):
                z=zsign*r
                if y%4 in (0,1):v.box(x-1,y,min(z,z+zsign),x+1,y,max(z,z+zsign),OX)
                if y%8==0:v.set(x,y,z+zsign,GOLD)
        for z in (-3,3):
            v.line((side*29,3,z),(side*22,24,z),STONE,thick=1)
            v.line((side*22,24,z),(side*18,33,z),CUT,thick=1)
    # Music hall beneath the harp, with stepped public amphitheatre.
    v.box(-10,0,6,10,0,20,CUT)
    mosaic(v,0,7,0,6,IVORY,BLUEGREEN)
    for z in (12,15,18,21):
        h=1+(z-12)//3
        v.box(-11,0,z,11,h,z,STONE)
        v.box(-2,0,z,2,h-1,z,CUT)
    for x in (-11,11):
        for z in (9,17):pillar(v,x,z,0,5,COLUMN,IVORY)
    # Rear score archive: curved vault actual room and book-lined walls.
    v.box(-8,0,-16,8,0,-5,CUT)
    v.octagon(0,-10,1,8,9,STONE,7)
    v.octagon(0,-10,1,7,7,AIR)
    v.box(-2,1,-5,2,4,0,AIR)
    for r in range(9,0,-1):v.octagon(0,-10,8+round((9-r)/2),8+round((9-r)/2),r,OX,max(0,r-2))
    for x in (-5,5):v.box(x,1,-14,x,4,-7,BOOK)
    # Side open pavilion and enclosed harpwright's workshop in different styles.
    for x,z in ((-22,9),(-30,9),(-22,15),(-30,15)):pillar(v,x,z,0,6,LOG,CUT)
    v.box(-31,6,8,-21,6,16,WOOD)
    for x in range(-32,-20):
        y=7+round(4*(1-abs(x+26)/6))
        v.box(x,y,7,x,y,17,WOOD)
        v.box(x,6,8,x,y-1,8,WOOD);v.box(x,6,16,x,y-1,16,WOOD)
    v.box(17,0,6,30,0,16,STONE)
    v.box(17,1,6,30,7,16,BLUEGREEN);v.box(19,1,8,28,6,14,AIR);v.box(22,1,16,25,4,17,AIR)
    for z in (6,16):
        for x in (18,23,29):pillar(v,x,z,1,8,STONE,COLUMN)
    for x in range(16,32):
        y=8+round(5*(1-abs(x-23.5)/7.5))
        v.box(x,y,5,x,y,17,OX);v.box(x,8,6,x,y-1,6,BLUEGREEN);v.box(x,8,16,x,y-1,16,BLUEGREEN)
    v.box(25,1,9,27,1,11,WOOD);v.set(26,2,10,LANTERN)
    # Continuous stone/grass paths and the raked central stair.
    v.box(-30,0,4,30,0,8,STONE)
    v.box(-29,0,8,-20,0,14,STONE)
    v.box(19,0,4,25,0,9,CUT)
    v.box(16,0,-6,25,0,-3,CUT)
    v.box(0,0,-6,20,0,-3,STONE)
    for z in range(10,22):
        y=max(0,(z-10)//3)
        v.box(-2,0,z,2,y,z,CUT);v.box(-2,y+1,z,2,y+3,z,AIR)
    # Accessible gallery follows the right support. Stair in its own stone tower.
    v.octagon(24,-1,0,14,5,STONE,3)
    v.box(20,1,-5,22,4,-3,AIR)
    v.box(23,1,3,25,4,5,AIR)
    supported_spiral(v,24,-1,0,14,3)
    cells=[(x,-3) for x in range(-3,4)]+[(3,z) for z in range(-2,4)]+[(x,3) for x in range(2,-4,-1)]+[(-3,z) for z in range(2,-3,-1)]
    for i,y in enumerate(range(0,15)):
        dx,dz=cells[i%len(cells)];v.box(24+dx,y+1,-1+dz,24+dx,y+3,-1+dz,AIR)
    v.box(15,14,-3,27,14,3,STONE);v.box(15,15,-3,27,17,3,AIR)
    v.box(18,14,2,25,14,3,STONE);v.box(18,15,2,25,17,3,AIR)
    for i,y in enumerate(range(11,15)):
        dx,dz=cells[(11+i)%len(cells)];v.box(24+dx,y+1,-1+dz,24+dx,y+3,-1+dz,AIR)
    for x in (15,18,21):
        v.column(x,-3,15,17,'iron_bars')
    # Explicit accessible workshop entrances and side cache approaches.
    v.box(0,0,5,20,0,7,CUT);v.box(0,1,5,20,3,7,AIR)
    v.box(19,0,4,22,0,14,CUT);v.box(19,1,4,22,3,14,AIR)
    v.box(22,0,10,26,0,13,CUT);v.box(22,1,10,26,3,13,AIR)
    v.box(-23,0,4,-19,0,8,CUT);v.box(-23,1,4,-19,3,8,AIR)
    for label,x,y,z in [('Music road',0,1,10),('Central string court',0,1,3),('West pavilion',-26,1,12),('Harpwright',24,1,12),('Score archive',0,1,-10),('Amphitheatre aisle',0,4,21),('Right spiral entry',21,1,-4),('High side gallery',18,15,1)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
