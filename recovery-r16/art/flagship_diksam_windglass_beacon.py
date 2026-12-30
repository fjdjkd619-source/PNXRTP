"""Diksam Windglass Beacon: two suspended library wings and two central decks and a carved astrolabe tower.
Dry natural candidate with sparse clustered direct bearing feet; no invented terrain."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_diksam_windglass_beacon"
CHESTS={
(-19,13,1):("Windglass western chart library",[(4,"paper",4),(13,"copper_ingot",3),(22,"enchanted_book",1)]),
(19,13,1):("Windglass eastern travel archive",[(4,"emerald",2),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(0,29,-5):("Windglass upper observatory",[(4,"amethyst_shard",3),(13,"quartz",3),(22,"spyglass",1)]),
(0,13,-9):("Windglass concealed navigation shelf",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def diksam_windglass_beacon():
    v=Voxels(radius=65,low=-3,high=87)
    # central clustered shaft and four local stone feet, no ground slab
    for x,z in ((-4,-4),(4,-4),(-4,4),(4,4)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE)
        pillar(v,x,z,3,28,COLUMN,COPPER)
        for y in (8,16,24):
            v.box(x-2,y,z-2,x+2,y,z+2,CUT)
    v.box(-2,0,9,2,0,13,CUT)
    # trussed shaft and elevated crossing decks
    for y in (5,12,20,28):
        v.box(-5,y,-5,5,y,-4,CUT);v.box(-5,y,4,5,y,5,CUT)
        v.box(-5,y,-4,-4,y,4,CUT);v.box(4,y,-4,5,y,4,CUT)
    v.box(-6,12,-11,6,12,7,CUT)
    v.box(-6,13,-11,6,16,7,AIR)
    v.box(-6,28,-7,6,28,7,CUT);v.box(-6,29,-7,6,32,7,AIR)
    # two accessible cantilever wings, each weighing on two small individual stone piers
    for side in (-1,1):
        cx=side*20
        for z in (-3,5):
            x=side*18
            v.box(x-1,0,z-1,x+1,2,z+1,STONE)
            pillar(v,x,z,3,12,COLUMN,COPPER)
            for y in (5,9):v.box(x-1,y,z-1,x+1,y,z+1,CUT)
            v.line((x,8,z),(side*25,12,z),STONE,1)
            v.line((x,8,z),(side*11,12,z),STONE,1)
        v.box(cx-7,12,-6,cx+7,12,8,CUT)
        v.box(cx-7,13,-6,cx+7,22,8,STONE)
        v.box(cx-6,13,-5,cx+6,21,7,AIR)
        v.box(min(cx,0),12,-2,max(cx,0),12,2,CUT)
        v.box(min(cx,0),13,-2,max(cx,0),16,2,AIR)
        for z in (-6,8):
            for x in (cx-6,cx-2,cx+2,cx+6):
                pillar(v,x,z,13,22,COLUMN,COPPER)
                if x!=cx+2:v.box(x,17,z,x,20,z,ICE if side<0 else CYAN)
            v.box(cx-7,22,z,cx+7,22,z,CUT)
        # Distinct side faces with projecting oriel windows, carved sills and suspended rail.
        x=cx+side*7
        for z in (-4,1,6):
            v.box(x,16,z-1,x,19,z+1,ICE)
            for dz in (-2,2):pillar(v,x+side,z+dz,13,22,COLUMN,COPPER)
            v.box(x+side,15,z-2,x+side,15,z+2,CUT)
            v.box(x+side,21,z-2,x+side,21,z+2,CUT)
            v.set(x+side,22,z,GOLD)
        v.box(x+side,12,-5,x+side*2,12,7,CUT)
        for z in range(-5,8,3):v.box(x+side*2,13,z,x+side*2,14,z,COLUMN)
        v.box(x+side*2,15,-5,x+side*2,15,7,CUT)
        for y in range(23,34):
            r=max(0,7-(y-23)//2 if side<0 else 7-(y-23))
            v.box(cx-r,y,-7,cx+r,y,9,COPPER if side<0 else TEAL)
            if r>2:v.box(cx-r+1,y,-6,cx+r-1,y,8,AIR)
        v.box(cx-2,34,-7,cx+2,34,9,GOLD)
        for z in (-4,5):
            v.box(cx-5,13,z,cx-3,13,z+2,WOOD);v.set(cx-4,14,z+1,LIGHT)
            v.box(cx+5,13,z,cx+6,16,z+2,BOOK)
        for x in range(min(cx,0),max(cx,0)+1,4):
            for z in (-3,3):
                v.box(x,12,z,x,13,z,CUT)
                v.box(x,14,z,x,14,z,GOLD)
    for z in (-5,5):
        for x in (-5,5):v.box(x-1,20,z-1,x+1,21,z+1,COPPER);v.set(x,22,z,GOLD)
    # four slender pinnacles and projecting open astrolabe with actual sculptural geometry
    for dx,dz,h in ((-5,-5,46),(5,-5,49),(-5,5,43),(5,5,47)):
        pillar(v,dx,dz,28,h,COLUMN,COPPER)
        for y in range(31,h,6):v.box(dx-1,y,dz-1,dx+1,y+1,dz+1,CUT)
        finial(v,dx,dz,h+1,GOLD)
    for y in range(36,61):
        r=max(1,round(10*math.sqrt(max(.035,1-((y-39)/22)**2))))
        v.octagon(0,0,y,y,r,TEAL if y%4 else CUT,max(0,r-2))
    v.octagon(0,0,59,61,3,COPPER);finial(v,0,0,62,GOLD)
    for z in (-9,9):
        for t in range(0,360,3):
            a=math.radians(t);x=round(8*math.cos(a));y=43+round(8*math.sin(a))
            v.box(x-1,y-1,z,x+1,y+1,z,COPPER)
            if t%15==0:v.set(x,y,z+(-1 if z<0 else 1),GOLD)
        v.line((0,35,z),(0,51,z),LOG);v.line((-8,43,z),(8,43,z),LOG)
        v.box(-2,41,z,2,45,z,AMETHYST)
        v.line((0,43,z),(0,43,0),COPPER)
    # graded entry stair supported on local surface steps and upper suspended treads
    supported_stair(v,-2,13,-2,1,0,12,3,CUT)
    v.box(-3,12,0,-1,12,1,CUT);v.box(-3,13,0,-1,15,1,AIR)
    supported_stair(v,3,6,3,-10,12,28,3,CUT)
    # top stair extends to a local landing and an accessible upper observatory
    v.box(2,28,-10,5,28,-10,CUT);v.box(2,29,-10,5,31,-10,AIR)
    v.box(5,28,-10,6,28,-7,CUT);v.box(5,29,-10,6,31,-7,AIR)
    for x in (-5,5):
        v.box(x-1,29,-5,x+1,29,-3,WOOD);v.set(x,30,-4,LIGHT)
    v.box(-5,13,-10,-4,16,-7,BOOK);v.box(4,13,-10,5,13,-8,WOOD);v.set(5,14,-9,LIGHT)
    v.goal('beacon entry step',0,1,12);v.goal('middle navigation deck',0,13,5);v.goal('west chart library',-20,13,4);v.goal('east travel archive',20,13,4);v.goal('upper observatory',0,29,-3);v.goal('concealed navigation shelf',0,13,-7)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
