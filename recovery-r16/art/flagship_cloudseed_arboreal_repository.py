"""Cloudseed Arboreal Repository: gigantic seed-pod archive, woven ribs and branching reading wings.
Dry natural candidate: local foundations, no negative writes or artificial terrain."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_cloudseed_arboreal_repository"
CHESTS={
(-22,1,7):("Cloudseed western propagation ledger",[(4,"wheat_seeds",4),(13,"emerald",2),(22,"enchanted_book",1)]),
(22,1,7):("Cloudseed eastern herbarium",[(4,"paper",3),(13,"book",2),(22,"enchanted_book",1)]),
(0,20,-7):("Cloudseed upper germination atlas",[(4,"amethyst_shard",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(-22,9,-3):("Cloudseed hidden heirloom cabinet",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def cloudseed_arboreal_repository():
    v=Voxels(radius=65,low=-3,high=87)
    # minimal local root foundations and branching paths
    v.box(-4,0,-28,4,0,28,CUT);v.box(-31,0,-2,31,0,2,WOOD)
    v.disk(0,0,0,0,14,CUT)
    # monumental hollow seed pod with eight continuous spiral ribs and alternating leaf-like scales
    for y in range(1,56):
        t=y/55
        r=max(3,round(16*(math.sin(math.pi*t)**.72)+5*(1-t)))
        v.disk(0,0,y,y,r,WOOD,max(1,r-2))
        if y%5==0:v.disk(0,0,y,y,r+1,COPPER,r)
        for x,z in circle_points(0,0,r):
            ang=math.atan2(z,x)+y*.09
            if abs(math.sin(4*ang))<.32:v.set(x,y,z,IVORY)
            elif (x+y+z)%6==0:v.set(x,y,z,LEAF)
    # gigantic carved leaf plates, staggered layered weathered wood scales anchored in shell
    for tier,y in enumerate((12,19,26,33,40,47)):
        t=y/55;r=max(3,round(16*(math.sin(math.pi*t)**.72)+5*(1-t)))
        for k in range(8):
            a=2*math.pi*k/8+tier*.28
            x0=round(r*math.cos(a));z0=round(r*math.sin(a))
            prev=(x0,y,z0)
            for i in range(1,7):
                rr=r+round(4*math.sin(i*math.pi/7));yy=y+i
                a2=a+.13*i;q=(round(rr*math.cos(a2)),yy,round(rr*math.sin(a2)))
                v.line(prev,q,LOG,1);v.box(q[0]-1,q[1],q[2]-1,q[0]+1,q[1]+1,q[2]+1,LEAF2 if i%3==0 else WOOD);prev=q
            v.set(*prev,COPPER)
    v.disk(0,0,54,56,4,LOG);finial(v,0,0,57,GOLD)
    # root buttresses and real central entry path
    for i in range(6):
        a=2*math.pi*i/6
        x=round(14*math.cos(a));z=round(14*math.sin(a))
        xx=round(20*math.cos(a));zz=round(20*math.sin(a))
        v.box(xx-2,0,zz-2,xx+2,0,zz+2,CUT)
        prev=(xx,0,zz)
        for j in range(1,14):
            q=(round(xx+(x-xx)*j/13),j,round(zz+(z-zz)*j/13))
            v.line(prev,q,LOG,1);prev=q
    v.box(-5,1,11,5,8,19,AIR);v.box(-4,0,11,4,0,28,CUT)
    arch(v,0,1,16,5,9,2,LOG,IVORY);v.box(-4,1,14,4,7,19,AIR)
    for x in (-8,8):
        for z in (-8,0,8):pillar(v,x,z,1,14,LOG,IVORY)
        v.box(x-1,1,-7,x+1,1,-4,WOOD);v.set(x,2,-5,LIGHT)
    # two inhabited vaulted leaf galleries with different greenhouse and archive facades
    for side in (-1,1):
        cx=side*22
        v.box(cx-8,0,-10,cx+8,0,15,CUT);v.box(cx-8,1,-10,cx+8,14,15,WOOD)
        v.box(cx-7,1,-9,cx+7,13,14,AIR);v.box(cx-4,1,15,cx+4,6,16,AIR)
        v.box(cx-7,8,-9,cx+7,8,14,WOOD);supported_stair(v,cx-3,12,cx-3,3,0,8,3,CUT)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,15,1,15,LOG,IVORY)
        for z in range(-8,14,5):
            x=cx+side*8
            v.box(x,3,z-1,x,6,z+1,GLASS if side<0 else ICE);v.box(x,10,z-1,x,12,z+1,GLASS)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,13,LOG,IVORY)
            v.box(x+side,7,z-2,x+side,7,z+2,CUT)
        for y in range(15,27):
            r=max(0,round(8*math.sqrt(max(.035,1-((y-15)/12)**2))))
            v.box(cx-r,y,-11,cx+r,y,16,GLASS if side<0 else 'spruce_planks')
            if r>2:v.box(cx-r+1,y,-10,cx+r-1,y,15,AIR)
            if y%3==0:v.box(cx-r,y,-11,cx+r,y,-11,LOG);v.box(cx-r,y,16,cx+r,y,16,LOG)
        v.box(cx-2,27,-11,cx+2,27,16,COPPER)
        for z in (-5,3):
            v.box(cx+3,1,z,cx+5,1,z+2,WOOD);v.set(cx+4,2,z+1,LIGHT)
            v.box(cx-6,1,z,cx-5,4,z+2,BOOK)
            v.box(cx+3,9,z,cx+5,9,z+2,WOOD);v.set(cx+4,10,z+1,LIGHT)
            v.box(cx-6,9,z,cx-5,12,z+2,BOOK)
        v.box(min(cx,0),0,17,max(cx,0),0,20,CUT);v.box(cx-3,0,15,cx+3,0,20,CUT);v.box(cx-3,1,15,cx+3,4,20,AIR)
    # four independent propagation shade houses, distinct leaf canopies on four local supports.
    for cx,cz,r,accent in ((-14,24,5,LEAF), (14,24,6,LEAF2),(-17,-18,5,LEAF2),(17,-18,6,LEAF)):
        v.octagon(cx,cz,0,0,r+1,CUT);v.octagon(cx,cz,1,1,r-1,GARDEN)
        for dx in (-r+1,r-1):
            for dz in (-r+1,r-1):pillar(v,cx+dx,cz+dz,1,7,LOG,IVORY)
        for y in range(8,14):
            rr=max(1,r-(y-8)//2)
            v.disk(cx,cz,y,y,rr,accent)
            if y==8:v.disk(cx,cz,y,y,rr+1,LOG,rr)
        v.box(cx-2,0,cz-r-2,cx+2,0,cz+r+2,CUT)
        v.box(min(cx,0),0,cz,max(cx,0),0,cz+2,WOOD)
        v.box(cx-1,2,cz+1,cx+1,2,cz+2,WOOD);v.set(cx,3,cz+2,LIGHT)
        v.box(cx-3,2,cz-2,cx-2,2,cz-1,LEAF2)
    # actual elevated germination atlas within seed core
    v.box(-10,19,-12,10,19,8,CUT);v.box(-10,20,-12,10,24,8,AIR)
    for x in (-9,9):
        v.box(x-1,20,-9,x+1,20,-6,WOOD);v.set(x,21,-7,LIGHT)
        v.box(x,20,1,x,23,4,BOOK)
    supported_stair(v,-6,27,-6,8,0,19,3,CUT);v.box(-7,19,7,-5,19,8,CUT);v.box(-7,20,7,-5,22,8,AIR)
    v.box(-7,0,26,-5,0,29,CUT);v.box(-7,1,28,-5,3,29,AIR)
    v.box(-3,0,-6,3,0,20,CUT);v.box(-3,1,-6,3,4,20,AIR)
    # Second accessible elevated seed library and carved wall apothecary,
    # not a vacant giant sculpture: a long interior stair connects both levels.
    v.box(-11,34,-10,11,34,10,CUT);v.box(-11,35,-10,11,39,10,AIR)
    supported_stair(v,-2,7,-2,-8,19,34,3,CUT)
    v.box(-3,34,-9,-1,34,-8,CUT);v.box(-3,35,-9,-1,37,-8,AIR)
    for x in (-10,10):
        for z in (-8,-1,6):
            v.box(x,35,z-1,x,38,z+1,BOOK);v.set(x,39,z,LIGHT)
            v.box(x-1,35,z-1,x+1,35,z+1,WOOD)
    v.box(-4,35,-5,4,35,-3,WOOD);v.set(0,36,-4,AMETHYST)
    v.goal('seed trail',0,1,27);v.goal('propagation ledger room',-22,1,12);v.goal('herbarium room',22,1,12);v.goal('seed nave',0,1,-4);v.goal('upper germination atlas',0,20,-3);v.goal('west heirloom loft',-22,9,1);v.goal('east observation loft',22,9,1)
    v.goal('high seed library',0,35,3)
    for i,(cx,cz) in enumerate(((-14,24),(14,24),(-17,-18),(17,-18))):v.goal('propagation shade house '+str(i),cx,2,cz)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
