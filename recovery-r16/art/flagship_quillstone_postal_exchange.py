"""Quillstone Postal Exchange: a mountain mail guild climbing a jagged
rock spur, actual graded galleries, dispatch office, bunkrooms and hidden vault."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_quillstone_postal_exchange'
CHESTS={
 (-26,1,7):('Quillstone southern post register',[(4,'paper',5),(13,'bread',3),(22,'enchanted_book',1)]),
 (0,11,-7):('The courier dispatch satchel',[(4,'leather',4),(13,'string',3),(22,'spyglass',1)]),
 (24,23,-12):('The mountain master seal',[(4,'emerald',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (-6,-7,-13):('The concealed lost letters',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def quillstone_postal_exchange():
    v=Voxels(radius=61,low=-12,high=54)
    # Three locally supported crags of different heights. Narrow ledges
    # rather than a single artificial slab define the mountain architecture.
    for cx,cz,r,top in ((-26,3,14,0),(0,-5,13,10),(24,-11,15,22)):
        for y in range(-4,top+1):
            rr=max(6,round(r+(top-y)*.16))
            v.octagon(cx,cz,y,y,rr,ANDESITE if y%4 else STONE)
        v.octagon(cx,cz,top,top,r-1,CUT)
    # True rising road joins lower district to middle and upper level.
    supported_stair(v,-25,15,-5,15,0,10,5,CUT);v.box(-7,10,-1,-3,10,15,CUT);v.box(-7,11,-1,-3,14,15,AIR)
    supported_stair(v,3,7,23,7,10,22,5,CUT);v.box(21,22,-1,25,22,7,CUT);v.box(21,23,-1,25,26,7,AIR)
    # lower timber inn, steep asymmetric roof, real entrance and furnishings.
    v.box(-37,1,-7,-16,11,14,LOG);v.box(-36,1,-6,-17,10,13,AIR)
    v.box(-29,1,13,-23,6,16,AIR)
    for z in (-5,2,9):
        for x in (-37,-16):
            pillar(v,x,z,1,11,LOG,COPPER)
            v.box(x,4,z-1,x,7,z+1,GLASS)
            v.box(x-1,3,z-2,x+1,3,z+2,CUT)
    for y in range(12,25):
        r=max(1,round(12*(1-(y-12)/13)**.8))
        v.box(-26-r-1,y,-8,-26-r+1,y,15,WOOD)
        v.box(-26+r-1,y,-8,-26+r+1,y,15,WOOD)
        if y%3==0:v.box(-26-r,y,-8,-26+r,y,-7,COPPER)
    v.box(-29,25,-8,-23,25,15,LOG)
    for z in (-3,5,10):
        v.box(-34,1,z,-31,1,z+2,WOOD);v.set(-33,2,z,BOOK)
    # Middle octagonal postal rotunda, timber sorting counter, tall
    # pigeon aperture facade and dark slate canopy.
    v.octagon(0,-5,11,25,12,IVORY,10);v.octagon(0,-5,11,24,9,AIR)
    v.box(-4,11,5,4,16,10,AIR)
    for k in range(8):
        a=k*math.tau/8;x=round(11*math.cos(a));z=-5+round(11*math.sin(a))
        pillar(v,x,z,11,25,COLUMN,TEAL)
        v.box(x-1,17,z-1,x+1,22,z+1,ICE)
        v.box(x-2,16,z-2,x+2,16,z+2,GOLD)
    for y in range(26,38):
        r=max(1,round(13*(1-(y-26)/12)**.7))
        v.octagon(0,-5,y,y,r,SLATE,max(0,r-2))
        if y%3==0:v.octagon(0,-5,y,y,r+1,COPPER,r)
    v.column(0,-5,37,39,GOLD);finial(v,0,-5,40,LIGHT)
    for z in (-11,-6,0):
        v.box(-7,11,z-1,-5,11,z+1,WOOD);v.box(5,11,z-1,7,14,z+1,BOOK)
    # High signal guild: rectangular carved slate base with balcony and
    # steep lookout tower giving a distinct alpine profile.
    v.box(12,23,-23,36,34,2,SLATE);v.box(13,23,-22,35,33,1,AIR)
    v.box(20,23,1,27,28,5,AIR)
    for x in (14,24,34):
        pillar(v,x,2,23,34,COLUMN,COPPER)
        v.box(x-2,27,2,x+2,31,2,ICE)
        v.box(x-3,26,2,x+3,26,3,CUT)
    v.box(11,35,-24,37,35,3,CUT)
    v.box(18,35,-18,30,44,-6,LOG);v.box(19,36,-17,29,43,-7,AIR)
    for y in range(45,53):
        r=max(1,7-(y-45));v.box(24-r-1,y,-19,24-r+1,y,-5,SLATE);v.box(24+r-1,y,-19,24+r+1,y,-5,SLATE)
    v.box(23,53,-19,25,53,-5,COPPER)
    for x in (16,30):
        v.box(x,23,-18,x+3,23,-16,WOOD);v.set(x+1,24,-17,BOOK)
    # Road arches and retaining ribs anchored in the cliff.
    for x,z,y in ((-16,9,5),(12,4,15),(20,1,20)):
        v.box(x-2,y-2,z-2,x+2,y-1,z+2,CUT);v.column(x,z-2,y-3,y+3,COLUMN)
        v.set(x,y+4,z-2,LIGHT)
    # Hidden lower vault for lost letters, reached on a distinct stair.
    v.box(-13,-9,-21,5,-1,-5,STONE);v.box(-12,-7,-20,4,-2,-6,AIR)
    supported_stair(v,-10,5,-10,-12,0,-8,3,CUT)
    v.box(-11,-7,-18,-9,-4,-16,BOOK);v.box(-4,-7,-18,-2,-4,-16,BOOK)
    v.box(-5,-7,-10,-2,-7,-9,WOOD)
    # Irregular rock buttresses at the foot of the mountain spur: rough
    # vertical shards, mossy patches, mixed strata and actual stone roots.
    for cx,cz,top in ((-26,3,0),(0,-5,10),(24,-11,22)):
        for k in range(10):
            a=k*math.tau/10;rx=round((13+(k%3))*math.cos(a));rz=round((13+(k%3))*math.sin(a))
            x=cx+rx;z=cz+rz
            h=max(-1,top-(k%5)*3)
            for y in range(-4,h+1):
                r=max(1,3-((y+4+k)%7)//3)
                v.box(x-r,y,z-r,x+r,y,z+r,MOSS if (y+k)%7==0 else ANDESITE if k%2 else STONE)
    # Visible Alpine front balconies and timber braces on upper guild.
    for x in (14,24,34):
        v.box(x-2,30,3,x+2,30,4,COPPER)
        for z in (4,5):v.box(x-1,31,z,x+1,31,z,LOG)
    v.box(12,28,2,36,28,5,WOOD)
    for x in range(13,36,4):v.column(x,5,28,30,LOG);v.set(x,31,5,LANTERN)
    # Access is restored after the solid cliff volumes and architectural shells.
    supported_stair(v,-25,15,-5,15,0,10,5,CUT);v.box(-7,10,-1,-3,10,15,CUT);v.box(-7,11,-1,-3,14,15,AIR)
    supported_stair(v,3,7,23,7,10,22,5,CUT);v.box(21,22,-1,25,22,7,CUT);v.box(21,23,-1,25,26,7,AIR)
    v.box(-29,1,13,-23,6,16,AIR);v.box(-4,11,5,4,16,10,AIR)
    v.box(20,23,1,27,28,5,AIR)
    v.box(-32,0,3,-10,0,7,CUT);v.box(-32,1,3,-10,4,7,AIR)
    supported_stair(v,-10,5,-10,-12,0,-8,3,CUT)
    v.box(-2,15,4,2,16,5,CUT);v.box(-4,37,-9,4,37,-1,COPPER)
    v.box(20,30,3,22,30,5,COPPER)
    v.goal('lower courier inn',-25,1,12);v.goal('middle sorting rotunda',0,11,-2);v.goal('high dispatch guild',24,23,-4);v.goal('secret lost letters',-5,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
