"""Valewine hillside estate: terraced vineyards, press hall, cellar and harvest lodge."""
from architecture import *
ROOT="fantasy_valewine_estate"
CHESTS={
    (-10,1,-10):("Valewine Harvest Tally",[]),
    (17,5,8):("Valewine Presskeeper",[]),
    (-9,-5,9):("Valewine Vintage Reserve",[]),
    (1,9,23):("Valewine Gardener's Gift",[]),
}
SPAWNERS={}
TERR="terracotta"; BRONZE="cut_copper"; VINE="oak_leaves"; OAK="oak_planks"; SBRICK="mud_bricks"

def valewine_estate():
    v=Voxels(radius=48,low=-12,high=40)
    # Rising southern hillside, independent terraces with rough curved edges.
    for z in range(-28,33):
        top=0 if z<0 else 4 if z<18 else 8
        half=30-abs(z)//5+(z%7)//3
        for y in range(-9,top):
            width=half+(top-y)//4
            v.box(-width,y,z,width,y,z,'tuff')
        v.box(-half,top,z,half,top,z,GARDEN)
        for side in (-1,1):
            for i in range(1,4):
                x=side*(half+i)
                yy=top-i*3
                if yy>=-9:v.box(x,yy,z,x,yy,z,GARDEN if (z+i)%4 else MOSS)
    for z,y in ((-1,0),(0,1),(1,2),(2,3),(3,4),(17,4),(18,5),(19,6),(20,7),(21,8)):
        v.box(-2,-9,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for y,z in ((0,-16),(4,9),(8,25)):
        for x in range(-25,26,5):
            if -3<=x<=3 or (y==0 and x<0) or (y==4 and x>0):continue
            for zz in range(z-4,z+5):
                v.set(x,y,zz,'dirt')
                if zz%4==0:v.column(x,zz,y+1,y+3,LOG)
                v.set(x,y+3,zz,OAK)
                v.set(x+1,y+2,zz,VINE)
                if zz%2==0:v.set(x-1,y+3,zz,LEAF)
                if zz%3==0:v.set(x+1,y+1,zz,LEAF2)
    # Harvest lodge timber and plaster, deep bay windows, projecting eaves.
    v.box(-24,0,-22,-5,0,-5,STONE)
    for y in range(1,9):
        v.box(-24,y,-22,-5,y,-5,WHITE)
        v.box(-22,y,-20,-7,y,-7,AIR)
    for x in (-24,-18,-12,-5):
        for z in (-22,-5):pillar(v,x,z,1,9,LOG,WOOD)
    for z in (-22,-5):
        for x in (-20,-15,-9):
            v.box(x-1,3,z,x+1,6,z,'yellow_stained_glass')
            v.box(x-2,2,z+(1 if z==-5 else -1),x+2,2,z+(1 if z==-5 else -1),WOOD)
            v.box(x-2,7,z,x+2,7,z,LOG)
    v.box(-7,1,-14,-4,4,-10,AIR)
    for x in range(-26,-3):
        y=10+round(6*(1-abs(x+14.5)/11.5))
        v.box(x,y,-24,x,y+1,-3,TERR)
        if x%3==0:v.box(x,y+2,-24,x,y+2,-3,BRICK)
    # Side elevation articulated with three deep timber-framed bays each.
    for x,side in ((-24,-1),(-5,1)):
        for z in (-19,-15,-9):
            if x==-5 and z==-15:continue
            v.box(x,3,z-1,x,6,z+1,'yellow_stained_glass')
            for dz in (-2,2):v.column(x+side,z+dz,1,7,LOG)
            v.box(x+side,2,z-2,x+side,2,z+2,WOOD)
            v.box(x+side,7,z-2,x+side,7,z+2,WOOD)
        v.box(x+side,8,-22,x+side,8,-5,WOOD)
    # Roof dormer, projecting chimney and masonry base.
    for z in (-17,-10):
        v.box(-19,12,z-2,-14,15,z+2,WOOD)
        v.box(-19,13,z-1,-19,14,z+1,'yellow_stained_glass')
        v.box(-20,16,z-3,-13,16,z+3,BRICK)
        v.box(-19,17,z-2,-14,17,z+2,TERR)
    v.box(-23,0,-8,-21,17,-6,SBRICK);v.box(-24,17,-9,-20,18,-5,BRICK)
    # Sparse gable timbers and harvest storage.
    for x in range(-24,-4):
        h=10+round(6*(1-abs(x+14.5)/11.5))
        v.box(x,9,-22,x,h-1,-22,WOOD);v.box(x,9,-5,x,h-1,-5,WOOD)
    for z in (-17,-8):
        v.box(-21,1,z,-19,1,z+2,WOOD);v.set(-20,2,z+1,LANTERN)
    # Presshouse upper terrace with an open barrel vault and a real press sculpture.
    v.box(6,4,4,24,4,15,STONE)
    v.box(6,5,4,24,12,15,SBRICK);v.box(8,5,6,22,11,13,AIR)
    v.box(5,5,8,8,8,11,AIR)
    for x in (8,13,18,23):
        arch(v,x,5,4,2,7,1,STONE,SAND)
        for z in (4,15):pillar(v,x,z,5,13,STONE,CUT)
    for z in range(2,18):
        h=13+round(5*(1-((z-9.5)/7.5)**2))
        v.box(5,h,z,25,h+1,z,BRICK)
    for x,z in ((14,8),(20,11)):
        v.box(x-2,5,z-2,x+2,5,z+2,OAK)
        for dx in (-2,2):v.column(x+dx,z,6,10,LOG)
        v.box(x-2,10,z,x+2,10,z,LOG);v.column(x,z,7,10,BRONZE)
        v.box(x-1,7,z-1,x+1,7,z+1,WOOD)
    # Secondary side arcade and timber braces on the press hall.
    for x in range(9,24,4):
        arch(v,x,5,16,2,6,1,STONE,SAND)
        v.box(x-1,7,15,x+1,9,15,'yellow_stained_glass')
    for z in (5,10,14):pillar(v,25,z,4,12,STONE,SAND)
    # Cut into hillside: two cellar rooms, stone ribs, aging barrels and descent.
    v.box(-20,-8,2,4,-1,15,STONE);v.box(-18,-5,4,2,-2,13,AIR)
    v.box(-18,-6,4,2,-6,13,CUT)
    for x in range(-18,-2,4):
        for z in (5,12):
            v.box(x,-5,z,x+2,-4,z+1,WOOD);v.column(x+1,z,-5,-3,LOG)
    for z in range(-3,4):
        y=-z-3
        v.box(-1,-9,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-2,-6,3,2,-6,7,STONE);v.box(-2,-5,3,2,-2,7,AIR)
    # Garden gazebo with octagonal rustic lantern roof and carved stone bases.
    v.octagon(0,25,8,8,6,CUT)
    for x,z in circle_points(0,25,5)[::4]:pillar(v,x,z,9,14,COLUMN,WOOD)
    for r in range(6,0,-1):v.octagon(0,25,15+6-r,15+6-r,r,TERR,max(0,r-2))
    finial(v,0,25,21,GOLD)
    for x,z in ((-4,29),(5,30),(-6,21)):v.column(x,z,8,11,LOG);v.disk(x,z,11,12,3,LEAF2)
    # Stone retaining ribs and planted corners give the hillside a cultivated edge.
    for z,top in ((-1,4),(17,8)):
        for side in (-1,1):
            for x in range(6,25,5):
                xx=side*x
                v.box(xx-1,top-4,z-1,xx+1,top-1,z,STONE)
                v.box(xx-2,top-1,z-1,xx+2,top-1,z,MOSS)
    # Keep a generous ramp clear after gazebo supports and plantings.
    for z in range(17,25):
        y=min(8,4+z-17)
        v.box(-2,-9,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for label,x,y,z in [('Estate road',0,1,-25),('Lodge entry',-6,1,-12),('Harvest hall',-12,1,-14),('Lower terrace',4,1,-9),('Middle terrace',3,5,7),('Press entrance',6,5,9),('Press aisle',10,5,10),('Cellar stair',0,1,-3),('Cellar aisle',0,-5,8),('Upper terrace',0,9,22),('Garden pavilion',0,9,25)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
