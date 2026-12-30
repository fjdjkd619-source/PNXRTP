from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_bamboo_rainleaf_tea_academy'
CHESTS={(-14,3,-4):('Rainleaf Tea Keeper Chest',[]),(14,3,-4):('Bamboo Paper Artisan Chest',[]),(0,14,-4):('Upper Rain Ledger',[]),(0,3,11):('Hidden Rare Leaf Chest',[])}
SPAWNERS={}
def bamboo_rainleaf_tea_academy():
    v=Voxels(radius=42,low=-3,high=40)
    bamboo='bamboo_planks';mosaicblock='bamboo_mosaic';green='green_terracotta';jade='oxidized_copper';white='white_terracotta'
    # Sparse deliberate footing points at the housing frame and covered central veranda.
    for x,z in ((-19,-7),(-8,-7),(8,-7),(19,-7),(-19,7),(-8,7),(8,7),(19,7),(0,0),(0,10)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE);v.box(x-2,2,z-2,x+2,2,z+2,mosaicblock)
    v.box(-21,2,-9,21,2,9,bamboo)
    # Opposite light timber rooms with different curved leaf roof forms and intricate lattice screens.
    for side in (-1,1):
        cx=side*14
        v.box(cx-7,3,-8,cx+7,11,8,bamboo);v.box(cx-6,3,-7,cx+6,10,7,AIR)
        v.box(cx-2,3,8,cx+2,7,9,AIR)
        for z in (-6,0,6):
            x=cx+side*7
            pillar(v,x+side,z,3,11,LOG,mosaicblock)
            v.box(x+side,5,z-2,x+side,9,z+2,'lime_stained_glass')
            for zz in (z-2,z,z+2):v.column(x+side*2,zz,5,9,mosaicblock)
            v.box(x+side*2,4,z-3,x+side*2,4,z+3,white)
            v.box(x+side*2,10,z-3,x+side*2,10,z+3,green)
        for x in (cx-5,cx+5):
            for z in (-9,9):
                arch(v,x,3,z,2,7,1,mosaicblock,green);pillar(v,x,z,3,11,LOG,white)
        # Long asymmetric blade-shaped roofs mimic a curled leaf.
        if side<0:
            for z in range(-10,11):
                yy=12+round(5*(1-abs(z)/10))+max(0,(z-6)//2)
                for x in range(cx-8,cx+9):
                    y=yy+round(2*math.sin((x-cx+8)*math.pi/16))
                    v.box(x,y-1,z,x,y,z,jade if z%3 else green)
                    if x in (cx-8,cx+8):v.set(x,y+1,z,mosaicblock)
        else:
            for x in range(cx-8,cx+9):
                yy=12+round(6*(1-abs(x-cx)/8))+max(0,(x-cx-4)//2)
                v.box(x,yy-1,-10,x,yy,10,green if x%3 else jade);v.set(x,yy+1,-10,mosaicblock);v.set(x,yy+1,10,mosaicblock)
        for x in (cx-4,cx+4):
            v.box(x-2,3,-5,x+2,3,-3,bamboo);v.set(x,4,-4,LANTERN)
            v.box(x,3,4,x,6,6,BOOK)
    # Central elevated pavilion, taller rain-catching leaf finial and open lattice gallery.
    v.box(-6,13,-8,6,13,6,bamboo);v.box(-6,14,-8,6,20,6,mosaicblock);v.box(-5,14,-7,5,19,5,AIR)
    v.box(-2,14,6,2,18,6,AIR)
    for x in (-5,5):
        for z in (-8,6):pillar(v,x,z,3,20,LOG,white)
    for z in (-8,6):arch(v,0,3,z,4,9,2,white,green)
    for x in (-4,0,4):
        v.box(x-1,16,-8,x+1,19,-8,'lime_stained_glass')
        v.box(x-1,14,-6,x+1,14,-5,bamboo);v.set(x,15,-5,LIGHT)
    # Sculpted giant leaf roof: upward tilted split organic blade, central rib and radiating veins.
    for y in range(21,34):
        t=(y-21)/12;r=max(1,round(10*math.sin(math.pi*t)))
        z=-5+round((y-21)*.8)
        for x in range(-r,r+1):
            v.box(x,y,z-1,x,y,z+1,green if x%4 else jade)
            if x==0 or abs(x)==r or (x+y)%5==0:v.set(x,y,z+2,mosaicblock)
            if y>21:
                pz=-5+round((y-22)*.8)
                v.box(x,y-1,min(pz,z),x,y,max(pz,z),green)
    v.box(-3,20,-8,3,21,-4,LOG);v.column(0,5,31,36,LOG);v.set(0,37,5,LIGHT)
    # Distinct asymmetrical second-storey tea observatory suspended over the west wing.
    # This round pavilion has an independent attainable route and does not repeat the central archive.
    v.octagon(-14,0,19,19,6,mosaicblock)
    v.octagon(-14,0,20,27,6,bamboo,4);v.octagon(-14,0,20,26,4,AIR)
    v.box(-10,20,-2,-8,24,2,AIR)
    for t in (0,45,90,135,180,225,270,315):
        a=math.radians(t);x=-14+round(6*math.cos(a));z=round(6*math.sin(a))
        pillar(v,x,z,20,27,LOG,white)
        v.box(x-1,22,z-1,x+1,25,z+1,'lime_stained_glass')
    for k in range(6):
        rr=max(1,7-k)
        v.octagon(-14,0,28+k,28+k,rr,jade if k%2 else green,max(1,rr-2))
    v.octagon(-14,0,27,27,6,bamboo);v.column(-14,0,27,34,LOG);v.set(-14,35,0,LIGHT)
    for x,z in ((-17,-2),(-17,2)):
        v.box(x-1,20,z-1,x+1,20,z+1,WOOD);v.set(x,21,z,LANTERN)
    supported_stair(v,-6,0,-12,0,13,19,3,bamboo)
    v.box(-12,19,-1,-10,19,1,bamboo);v.box(-12,20,-1,-10,22,1,AIR)
    supported_stair(v,-6,0,-12,0,13,19,3,bamboo)
    v.box(-6,14,-1,-4,16,1,AIR)
    # Rear raised veranda and concealed drying locker. All routes have solid support.
    supported_stair(v,-6,8,-6,-3,2,13,1,bamboo)
    v.box(-6,13,-3,-5,13,1,bamboo);v.box(-6,14,-3,-5,16,1,AIR)
    for side in (-1,1):v.box(side*6,3,-2,side*9,6,2,AIR)
    v.box(-5,2,9,5,2,13,bamboo);v.box(-5,3,9,5,7,13,mosaicblock);v.box(-4,3,9,4,6,12,AIR);v.box(-2,3,8,2,6,9,AIR);v.box(-5,8,9,5,8,13,jade)
    supported_stair(v,0,15,0,13,0,2,3,STONE)
    v.box(-6,2,8,-2,2,9,bamboo);v.box(-6,3,8,-2,5,9,AIR);v.box(-6,2,5,-2,2,8,bamboo);v.box(-5,3,5,-2,5,8,AIR)
    supported_stair(v,-6,8,-6,-3,2,13,1,bamboo)
    # Rooted framed garden boxes on the raised deck, static sculptural bamboo-like lattice.
    for side in (-1,1):
        for z in (-7,7):
            x=-10 if side<0 else 4
            v.box(x-1,2,z-1,x+1,2,z+1,mosaicblock);v.set(x,3,z,GARDEN)
            v.column(x,z,4,6,LOG);v.disk(x,z,6,7,2,LEAF2);v.set(x,8,z,LANTERN)
    supported_stair(v,-6,8,-6,-3,2,13,1,bamboo)
    v.goal('rainleaf tea court',0,3,5);v.goal('west tea keeper',-14,3,0);v.goal('east bamboo paper artisan',14,3,0);v.goal('upper rain ledger',0,14,0);v.goal('hidden drying locker',0,3,10)
    v.goal('West elevated tea observatory',-13,20,1)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,bamboo);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
