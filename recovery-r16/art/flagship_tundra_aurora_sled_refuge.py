from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_tundra_aurora_sled_refuge'
CHESTS={(-14,4,3):('Winter Courier Stores',[]),(14,4,3):('Snow Cartographer Cache',[]),(0,14,-4):('Aurora Signal Cabinet',[]),(0,4,11):('Hidden Sled Repair Locker',[])}
SPAWNERS={}
def tundra_aurora_sled_refuge():
    v=Voxels(radius=42,low=-3,high=40)
    timber='spruce_planks';ice='packed_ice';red='red_terracotta';snow='snow_block'
    # Two curled runner beams on sparse individual feet, elevated sled-shaped shelter.
    for side in (-1,1):
        for x in (-19,-8,8,19):
            v.box(x-1,0,side*7-1,x+1,2,side*7+1,STONE)
            v.box(x-2,2,side*7-2,x+2,2,side*7+2,LOG)
        for x in range(-23,24):
            y=2+max(0,(abs(x)-19))
            v.box(x,y,side*7-1,x,y+1,side*7+1,LOG)
            if abs(x)>=19:v.box(x,2,side*7,x,y,side*7,LOG)
        v.box(-20,3,side*7-1,20,3,side*7+1,COPPER)
    # Sculpted runner tips curl upwards independently; gold terminal scrolls.
    for side in (-1,1):
        for sign in (-1,1):
            z=side*7
            v.line((sign*22,5,z),(sign*26,8,z),LOG,1)
            v.line((sign*26,8,z),(sign*27,11,z),LOG,1)
            v.line((sign*27,11,z),(sign*24,13,z),LOG,1)
            v.box(sign*24-1,12,z-1,sign*24+1,14,z+1,GOLD)
            v.set(sign*24,15,z,LIGHT)
    v.box(-20,3,-8,20,3,8,timber)
    v.box(-20,4,-8,20,11,8,timber);v.box(-19,4,-7,19,10,7,AIR)
    for x in (-18,-12,-6,0,6,12,18):
        for z in (-8,8):
            pillar(v,x,z,4,11,LOG,red)
            v.box(x-1,7,z,x+1,9,z,'light_blue_stained_glass')
    for x in range(-20,21):
        # sleigh canopy scalloped cornice and tall curved ridge, taller at prow.
        for z in range(-10,11):
            yy=11+round(7*math.sqrt(max(0,1-(z/10)**2)))+max(0,(8-abs(x-15))//3)
            v.set(x,yy,z,snow)
            if z in (-10,10) or x%6==0:v.set(x,yy-1,z,LOG)
            if x%6==0:v.box(x,yy,z,x,yy+1,z,red)
        v.set(x,11,-9,red);v.set(x,11,9,red)
    for side in (-1,1):
        x=side*20
        arch(v,x-3,4,-8,2,6,1,WHITE,red)
        v.box(x,4,-3,x,7,3,AIR)
        # ornate curled prow posts and bronze finials
        v.column(x,0,11,21,LOG);v.box(x-1,20,-1,x+1,21,1,GOLD)
        for z in (-5,5):v.box(x-1,11,z-1,x+1,12,z+1,ice)
    v.box(-3,4,8,3,6,8,AIR)
    supported_stair(v,0,13,0,8,0,3,3,STONE)
    # roof observation cabin, separate upper functional floor and rear service balcony.
    v.box(-8,13,-5,8,13,5,timber);v.box(-8,14,-5,8,21,5,LOG);v.box(-7,14,-4,7,20,4,AIR)
    for x in (-6,0,6):
        v.box(x-1,16,-5,x+1,19,-5,'cyan_stained_glass');v.box(x-1,16,5,x+1,19,5,'lime_stained_glass')
    for k in range(5):v.box(-9+k,22+k,-6+k,9-k,22+k,6-k,red if k%2==0 else snow)
    v.column(0,0,27,34,LOG);v.set(0,35,0,LIGHT)
    for side in (-1,1):
        v.line((0,31,0),(side*10,33,0),'cyan_stained_glass',1)
        v.line((0,34,0),(side*10,36,0),'lime_stained_glass',1)
        v.line((side*10,33,0),(side*10,36,0),ice)
    supported_stair(v,-8,0,-8,-10,3,13,1,timber)
    v.box(-8,13,-10,-6,13,-3,timber);v.box(-8,14,-10,-6,16,-3,AIR)
    v.box(-8,14,-10,-6,16,-1,AIR);v.box(-8,13,-10,-6,13,-1,timber)
    v.box(-8,4,0,-8,6,1,AIR)
    supported_stair(v,-8,0,-8,-10,3,13,1,timber)
    v.box(-8,14,-10,-6,16,-10,AIR)
    for x in (-14,14):
        v.box(x-3,4,-5,x+3,4,-3,timber)
        v.box(x-2,4,5,x+2,5,6,BOOK);v.set(x,5,-4,LANTERN)
    v.box(-4,3,8,4,3,12,timber);v.box(-4,4,9,4,7,12,LOG);v.box(-3,4,9,3,6,11,AIR);v.box(-2,4,8,2,6,9,AIR)
    v.box(-3,8,9,3,8,12,red)
    v.box(-3,4,10,-2,4,11,COPPER)
    v.goal('sled entry',0,4,5);v.goal('west courier lodging',-14,4,0);v.goal('east map room',14,4,0);v.goal('high aurora signal',0,14,0);v.goal('repair compartment',2,4,10)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,timber);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.box(0,4,5,0,6,9,AIR)
    v.box(0,3,5,0,3,9,timber)
    v.a[:0-v.low,:,:]=0
    return v
