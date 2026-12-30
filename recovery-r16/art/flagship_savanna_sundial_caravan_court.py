from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_savanna_sundial_caravan_court'
CHESTS={(-14,3,-4):('Dawn Merchant Cache',[]),(14,3,-4):('Dusk Merchant Cache',[]),(0,3,-12):('Sun Dialkeeper Chest',[]),(0,11,-12):('Hidden Gnomon Survey Vault',[])}
SPAWNERS={}
def savanna_sundial_caravan_court():
    v=Voxels(radius=42,low=-3,high=40)
    ochre='yellow_terracotta';red='red_sandstone';cloth='orange_wool';timber='acacia_planks'
    # Pedestal points follow dial spokes, no continuous floor at grade.
    for x,z in ((-17,-5),(17,-5),(-12,-12),(12,-12),(-8,7),(8,7),(0,-16),(0,11),(0,-2)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE);v.box(x-2,2,z-2,x+2,2,z+2,red)
    v.disk(0,-2,2,2,12,SAND)
    v.disk(0,-2,2,2,10,ochre,8)
    for i in range(12):
        a=i*math.pi/6;x=round(11*math.cos(a));z=-2+round(11*math.sin(a))
        v.line((0,2,-2),(x,2,z),red)
        v.box(x-1,3,z-1,x+1,3,z+1,GOLD if i%3==0 else SAND)
        if i%3==0:v.set(x,4,z,LIGHT)
    # Freestanding bronze gnomon, broad stepped sculptural diagonal, occupied underneath.
    v.box(-3,2,-13,3,2,-4,SAND);v.box(-3,3,-13,3,7,-4,red);v.box(-2,3,-12,2,6,-5,AIR)
    v.box(-1,3,-4,1,6,-4,AIR)
    for y in range(8,28):
        z=-13+round((y-8)*.72)
        v.box(-3,y,z-2,3,y,z+2,COPPER)
        if y%3==0:v.box(-4,y,z-2,4,y,z+2,GOLD)
    v.box(-2,28,0,2,30,3,GOLD);v.set(0,31,1,LIGHT)
    # Two distinct shaded wings, angular patterned awnings and open merchant stalls.
    for side in (-1,1):
        cx=side*16
        v.box(cx-6,2,-10,cx+6,2,3,timber)
        for x in (cx-6,cx,cx+6):
            for z in (-10,3):pillar(v,x,z,3,10,LOG,red)
        for x in range(cx-7,cx+8):
            for z in range(-11,5):
                y=10+round(4*(1-abs(x-cx)/7))+(1 if side>0 else 0)
                v.set(x,y,z,cloth if (x-cx)%4<2 else 'white_wool')
                if z%4==0:v.set(x,y-1,z,LOG)
                if z in (-11,4):v.set(x,y-1,z,ochre)
        for z in (-7,-2,2):
            v.box(cx-4,3,z-1,cx-2,3,z+1,timber);v.set(cx-3,4,z,LANTERN)
            v.box(cx+3,3,z-1,cx+4,3,z+1,BOOK)
        v.box(min(cx,0),2,-5,max(cx,0),2,-3,SAND)
        v.box(cx-1,3,-4,cx+1,5,-4,AIR)
    # rear clockkeeping lodge and accessible keeper's dry upper archive.
    v.box(-7,2,-19,7,2,-11,SAND);v.box(-7,3,-19,7,10,-11,red);v.box(-6,3,-18,6,9,-12,AIR)
    v.box(-2,3,-11,2,6,-11,AIR)
    v.box(-7,10,-19,7,10,-11,timber);v.box(-7,11,-19,7,16,-11,red);v.box(-6,11,-18,6,15,-12,AIR)
    for x in (-5,0,5):
        v.box(x-1,13,-19,x+1,15,-19,'yellow_stained_glass')
        v.box(x-1,11,-17,x+1,11,-16,WOOD);v.set(x,12,-16,LIGHT)
    for k in range(5):v.box(-8+k,17+k,-20+k,8-k,17+k,-10-k,red if k%2 else ochre)
    supported_stair(v,-6,-10,-6,-18,2,10,1,timber)
    v.box(-6,10,-18,-5,10,-12,timber);v.box(-6,11,-18,-5,13,-12,AIR)
    supported_stair(v,-6,-10,-6,-18,2,10,1,timber)
    v.box(-6,11,-18,-5,13,-18,AIR)
    v.box(-3,2,-13,3,2,-3,SAND);v.box(-1,3,-12,1,5,-12,AIR)
    supported_stair(v,0,14,0,11,0,2,3,SAND)
    v.goal('dial approach',0,3,7);v.goal('dawn market',-14,3,0);v.goal('dusk market',14,3,0);v.goal('dialkeeper lodge',0,3,-14);v.goal('upper gnomon survey',0,11,-15)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,timber);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
