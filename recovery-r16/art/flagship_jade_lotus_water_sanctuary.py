from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_jade_lotus_water_sanctuary'
CHESTS={(-20,1,-2):('Lotus Gardener Chest',[]),(20,1,-2):('Canal Keeper Chest',[]),(0,14,-4):('Bloom Shrine Chest',[]),(0,-11,6):('Secret Seed Vault',[]),(0,-23,10):('Pearl Root Treasury',[])}
SPAWNERS={}
def jade_lotus_water_sanctuary():
    v=Voxels(radius=54,low=-35,high=59)
    green='green_terracotta';jade='oxidized_copper';pink='pink_terracotta';petal='pink_stained_glass';white='white_terracotta'
    # Eight radial, independently rimmed lily pools at different distances from central bloom.
    v.disk(0,0,-4,0,13,STONE)
    for i in range(8):
        a=i*math.pi/4;x=round(24*math.cos(a));z=round(24*math.sin(a))
        v.disk(x,z,-4,-1,8,PRISM);v.disk(x,z,0,0,8,green);v.disk(x,z,0,0,6,WATER)
        v.line((round(10*math.cos(a)),0,round(10*math.sin(a))),(x,0,z),CUT,1)
        for t in range(0,360,90):
            aa=math.radians(t);xx=x+round(7*math.cos(aa));zz=z+round(7*math.sin(aa))
            v.column(xx,zz,1,3,COLUMN);v.set(xx,4,zz,LIGHT)
    # Each pool gains a distinct scalloped parapet and gilded side gallery with supported piers.
    for i in range(8):
        a=i*math.pi/4;x=round(24*math.cos(a));z=round(24*math.sin(a))
        for t in range(0,360,45):
            aa=math.radians(t);xx=x+round(7*math.cos(aa));zz=z+round(7*math.sin(aa))
            v.set(xx,0,zz,CUT)
            if t%90!=0:
                v.column(xx,zz,1,2,jade);v.set(xx,3,zz,GOLD)
        if i%2:
            xx=round(20*math.cos(a));zz=round(20*math.sin(a))
            v.box(xx-1,1,zz-1,xx+1,2,zz+1,GARDEN)
            v.column(xx,zz,3,6,LOG);v.disk(xx,zz,6,7,3,LEAF2);v.set(xx,8,zz,LIGHT)
    # Large petals stand as actual connected curving ribs, individually shaped by alternating heights.
    for i in range(8):
        a=i*math.pi/4;h=37+(i%2)*8
        prev=None
        for y in range(3,h):
            t=(y-3)/(h-3);r=8+round(15*math.sin(t*math.pi/1.5))
            w=max(1,round(5*math.sin(t*math.pi)))
            for q in range(-w,w+1):
                x=round(r*math.cos(a)-q*math.sin(a));z=round(r*math.sin(a)+q*math.cos(a))
                v.box(x-1,y,z-1,x+1,y,z+1,white if abs(q)==w else petal)
                if (y%6==0 or q==0) and abs(q)<w:v.set(x,y,z,pink)
            x=round(r*math.cos(a));z=round(r*math.sin(a))
            cur=(x,y,z)
            if prev is not None:v.line(prev,cur,jade,1)
            else:v.line((round(6*math.cos(a)),0,round(6*math.sin(a))),cur,jade,1)
            prev=cur
        v.set(prev[0],prev[1]+1,prev[2],LIGHT)
    # Two accessible garden lodges project from opposing lily pads; distinct layered roofs.
    for side in (-1,1):
        cx=side*20
        v.box(cx-7,0,-8,cx+7,0,8,CUT);v.box(cx-6,1,-7,cx+6,10,7,white);v.box(cx-5,1,-6,cx+5,9,6,AIR)
        v.box(cx-2,1,7,cx+2,5,7,AIR)
        for x in (cx-4,cx,cx+4):
            pillar(v,x,-7,1,10,COLUMN,jade);v.box(x-1,4,7,x+1,8,7,'cyan_stained_glass')
        # Layered facade depth and carved side niches under the tiered pavilion roof.
        for z in (-5,0,5):
            x=cx+side*6
            pillar(v,x+side,z,1,10,COLUMN,jade)
            v.box(x+side,4,z-1,x+side,8,z+1,petal)
            v.box(x+side*2,3,z-2,x+side*2,3,z+2,white)
            v.box(x+side*2,9,z-2,x+side*2,9,z+2,white)
            v.box(x+side,10,z-1,x+side*2,10,z+1,GOLD)
        for k in range(6):
            rr=max(2,7-k)
            v.octagon(cx,0,11+k,11+k,rr,jade)
            if k%2==0:v.octagon(cx,0,11+k,11+k,rr+1,pink,rr)
        for x in (cx-3,cx+3):
            v.box(x-1,1,-4,x+1,1,-2,WOOD);v.set(x,2,-3,LIGHT)
            v.box(x,1,3,x,4,4,BOOK)
        v.box(min(cx,0),0,3,max(cx,0),0,5,CUT);v.box(cx-2,1,4,cx+2,4,7,AIR)
    # central sacred column and upper open inner bloom: independent floor, chambers and terrace.
    v.disk(0,0,1,12,6,PRISM);v.disk(0,0,1,11,4,AIR);v.box(-2,1,5,2,5,6,AIR)
    v.disk(0,0,13,13,9,CUT);v.disk(0,0,14,22,8,white,6);v.disk(0,0,14,21,6,AIR)
    for i in range(8):
        a=i*math.pi/4;x=round(8*math.cos(a));z=round(8*math.sin(a))
        pillar(v,x,z,14,22,COLUMN,jade)
        v.box(x-1,17,z-1,x+1,20,z+1,'cyan_stained_glass')
    for k in range(6):v.disk(0,0,23+k,23+k,max(2,8-k),pink if k%2==0 else jade)
    v.box(-2,14,6,2,18,8,AIR)
    supported_stair(v,0,21,0,8,0,13,3,CUT)
    v.box(-1,13,7,1,13,8,CUT);v.box(-1,14,7,1,16,8,AIR)
    for x in (-4,4):v.box(x-1,14,-2,x+1,14,0,WOOD);v.set(x,15,0,LIGHT)
    # Underground root chambers, separated dry interior and two true levels.
    v.box(-22,-13,-10,22,-1,18,PRISM);v.box(-20,-11,-8,20,-2,16,AIR);v.box(-20,-12,-8,20,-12,16,CUT)
    supported_stair(v,6,12,6,0,0,-12,3,CUT)
    for x in (-16,-10,10,16):
        for z in (-4,6,12):
            pillar(v,x,z,-11,-2,COLUMN,jade);v.box(x-1,-11,z-1,x+1,-10,z+1,GARDEN);v.set(x,-9,z,LIGHT)
    v.box(-20,-25,-2,20,-13,22,PRISM);v.box(-18,-23,0,18,-14,20,AIR);v.box(-18,-24,0,18,-24,20,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    for x in (-14,-8,8,14):
        for z in (4,16):
            pillar(v,x,z,-23,-14,COLUMN,AMETHYST);v.box(x-1,-23,z-1,x+1,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.box(-3,-23,15,3,-22,18,PRISM);v.set(0,-21,16,WHITE)
    # Solid walkway across water and open thresholds; no water-side breaches.
    v.box(-21,0,3,21,0,5,CUT)
    for side in (-1,1):
        v.box(side*14,1,3,side*19,4,5,AIR)
    v.box(2,0,5,4,0,21,CUT);v.box(2,1,5,4,3,21,AIR)
    v.box(0,0,21,4,0,22,CUT);v.box(1,1,21,4,3,22,AIR)
    supported_stair(v,6,12,6,0,0,-12,3,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    v.box(-9,-24,12,-7,-24,14,CUT);v.box(-9,-23,12,-7,-20,14,AIR)
    v.goal('garden approach',0,1,21);v.goal('west garden keeper',-20,1,1);v.goal('east canal keeper',20,1,1);v.goal('open bloom shrine',0,14,0);v.goal('hidden seed archive',0,-11,10);v.goal('pearl root chamber',0,-23,9)
    # Third inhabited bloom chamber above the shrine, inside the existing radial petals.
    v.disk(0,0,22,22,7,CUT);v.disk(0,0,23,27,6,AIR)
    supported_stair(v,-4,4,-4,-5,13,22,3,CUT)
    v.box(-5,22,-6,-3,22,-5,CUT);v.box(-5,23,-6,-3,25,-5,AIR)
    for x,z in ((-4,-3),(4,-3),(-4,3),(4,3)):
        v.box(x-1,23,z-1,x+1,23,z+1,WOOD);v.set(x,24,z,LIGHT)
        v.box(x,23,z+1,x,25,z+2,BOOK)
    mosaic(v,0,0,22,3,white,jade)
    v.goal('upper bloom contemplation library',0,23,2)
    # Distinct underground seed study and lower botanical archive are
    # carved into existing strata, preserving every contained surface pool.
    v.box(-32,-13,-6,-20,-1,12,PRISM)
    v.box(-30,-11,-4,-21,-2,10,AIR);v.box(-30,-12,-4,-21,-12,10,CUT)
    v.box(-22,-11,2,-19,-8,5,AIR);v.box(-22,-12,2,-19,-12,5,CUT)
    for z in (-2,4,8):
        pillar(v,-29,z,-11,-2,COLUMN,jade)
        v.box(-29,-11,z-1,-27,-10,z+1,BOOK);v.set(-28,-9,z,LIGHT)
        v.box(-24,-11,z-1,-23,-10,z+1,GARDEN)
    v.box(-27,-11,6,-25,-11,8,WOOD);v.set(-26,-10,7,LANTERN)
    v.goal('west subterranean seed study',-26,-11,3)
    v.box(18,-25,4,30,-13,19,PRISM)
    v.box(19,-23,6,28,-14,17,AIR);v.box(19,-24,6,28,-24,17,CUT)
    v.box(17,-23,10,21,-20,13,AIR);v.box(17,-24,10,21,-24,13,CUT)
    for z in (7,12,16):
        pillar(v,27,z,-23,-14,COLUMN,AMETHYST)
        v.box(25,-23,z-1,26,-21,z+1,BOOK);v.set(26,-20,z,LIGHT)
    v.box(22,-23,7,23,-23,9,WOOD);v.set(23,-22,8,LANTERN)
    v.goal('deep pearl botanical archive',23,-23,12)
    # Petal-edge sculpting: supported stone ribs and distinct gilded floral
    # markings, visible between the existing curved translucent petals.
    for i in range(8):
        a=i*math.pi/4;h=37+(i%2)*8
        for y in range(9,h-3,6):
            t=(y-3)/(h-3);r=8+round(15*math.sin(t*math.pi/1.5))
            x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.box(x-1,y,z-1,x+1,y+1,z+1,white)
            v.set(x,y+2,z,GOLD)
    # Retain exact original bloom stair after the outer petal ornaments.
    supported_stair(v,0,21,0,8,0,13,3,CUT)
    v.box(-1,13,7,1,13,8,CUT);v.box(-1,14,7,1,16,8,AIR)
    v.box(-5,13,3,-2,13,5,CUT);v.box(-5,14,3,-2,16,5,AIR)
    supported_stair(v,-4,4,-4,-5,13,22,3,CUT)
    v.column(2,1,22,28,COLUMN)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
