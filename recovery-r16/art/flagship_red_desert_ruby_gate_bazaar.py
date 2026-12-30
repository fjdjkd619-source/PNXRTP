from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_red_desert_ruby_gate_bazaar'
CHESTS={(-14,3,-4):('Ruby Spice Merchant Chest',[]),(14,3,-4):('Crimson Textile Merchant Chest',[]),(0,17,-4):('Ruby Gatekeeper Archive',[]),(0,3,13):('Hidden Caravan Currency Chest',[])}
SPAWNERS={}
def red_desert_ruby_gate_bazaar():
    v=Voxels(radius=42,low=-3,high=69)
    red='red_sandstone';cut='cut_red_sandstone';cream='smooth_sandstone';clay='red_terracotta';ruby='red_stained_glass'
    # Sparse ground bearings at structural piers, no continuous below-grade slab.
    for x,z in ((-21,-9),(-10,-9),(10,-9),(21,-9),(-21,9),(-10,9),(10,9),(21,9),(0,-10),(0,10),(0,15)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE);v.box(x-2,2,z-2,x+2,2,z+2,cut)
    v.box(-23,2,-11,23,2,11,cream)
    # Twin gate towers with distinct crowns, deep niche frames and facade depth.
    for side in (-1,1):
        cx=side*16;h=37 if side<0 else 31
        v.octagon(cx,-5,3,h,8,red,6);v.octagon(cx,-5,3,h-1,6,AIR)
        v.box(cx-3,3,2,cx+3,8,4,AIR);v.box(cx-2,3,-13,cx+2,8,-11,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(8*math.cos(a));z=-5+round(8*math.sin(a))
            pillar(v,x,z,3,h,COLUMN,cut)
            for y in range(8,h-4,9):
                v.box(x-1,y-1,z-1,x+1,y,z+1,cream)
                v.box(x-1,y+1,z-1,x+1,y+5,z+1,ruby)
                v.box(x-2,y+6,z-2,x+2,y+6,z+2,cut)
                v.set(x,y+7,z,GOLD)
        for y in (12,23,h):
            v.octagon(cx,-5,y,y,9,cream,7)
            v.octagon(cx,-5,y+1,y+1,9,clay,8)
        v.octagon(cx,-5,h+1,h+1,8,cream)
        if side<0:
            for k in range(12):
                r=max(1,8-k//2)
                v.octagon(cx,-5,h+2+k,h+2+k,r,clay if k%3 else cream,max(1,r-2))
            v.column(cx,-5,h+1,h+16,cut);finial(v,cx,-5,h+15,GOLD)
        else:
            for k in range(7):
                r=max(2,8-k)
                v.octagon(cx,-5,h+k+2,h+k+2,r,cream if k%2 else red,max(1,r-2))
            v.column(cx,-5,h+1,h+11,cut);finial(v,cx,-5,h+10,GOLD)
        # actual market hall beside gate pier, independent angled roof and open arcade.
        v.box(cx-7,2,4,cx+7,2,11,cream)
        for x in (cx-6,cx,cx+6):
            for z in (4,11):pillar(v,x,z,3,10,cut,cream)
        for x in range(cx-8,cx+9):
            y=11+round(5*(1-abs(x-cx)/8))
            v.box(x,y-1,3,x,y,12,clay if side<0 else cut)
            v.set(x,y+1,12,cream)
        for z in (5,9):
            v.box(cx-4,3,z-1,cx-2,3,z+1,WOOD);v.set(cx-3,4,z,LANTERN)
            v.box(cx+3,3,z-1,cx+4,3,z+1,BOOK)
    # Vertical niche carving on front and rear faces, coupled slender stair-turret-like buttresses.
    for cx,h in ((-16,37),(16,31)):
        for side in (-1,1):
            z=-5+side*8
            for y in range(7,h-8,9):
                for x in (cx-3,cx+3):
                    v.column(x,z+side, y-1,y+6,COLUMN)
                    v.box(x-1,y+6,z+side,x+1,y+6,z+side*2,cream)
                v.box(cx-2,y,z+side,cx+2,y+4,z+side,ruby)
                for k in range(3):v.box(cx-2+k,y+4+k,z+side,cx+2-k,y+4+k,z+side,cut)
                v.box(cx-4,y-2,z,cx+4,y-2,z+side*2,cream)
            for x in (cx-5,cx+5):
                v.column(x,z+side,3,min(h-2,24),cut)
                v.box(x-1,24,z,x+1,25,z+side*2,cream)
                v.column(x,z+side,26,29,clay);v.set(x,30,z+side,GOLD)
    # Monumental nested pointed portal and bridge gallery; central dark-red glass tracery.
    for z in (-12,-9,-6):
        arch(v,0,3,z,8,15,2,cream,clay)
        arch(v,0,3,z+1,6,12,1,cut,red)
    for x in (-9,9):
        v.box(x-2,3,-13,x+2,19,-6,red)
        pillar(v,x,-14,3,19,COLUMN,cream)
        v.box(x-2,16,-14,x+2,16,-12,GOLD)
        v.box(x-2,20,-14,x+2,21,-12,cut)
        v.column(x,-13,22,26,clay);v.set(x,27,-13,LIGHT)
    v.box(-12,16,-8,12,16,5,cut);v.box(-12,17,-8,12,23,5,red);v.box(-11,17,-7,11,22,4,AIR)
    v.box(-3,17,5,3,20,5,AIR)
    for x in (-8,-4,0,4,8):
        v.box(x-1,19,-8,x+1,22,-8,ruby)
        v.box(x-2,18,-9,x+2,18,-9,cream)
        v.box(x-2,23,-9,x+2,23,-9,cream)
        v.box(x-1,17,0,x+1,17,2,WOOD);v.set(x,18,1,LANTERN)
    # Layered vaulted bridge roof with angled rib arches, crenellated parapets.
    for z in range(-10,7):
        y=24+round(8*(1-abs(z+2)/8))
        v.box(-13,y-1,z,13,y,z,clay)
        if z%3==0:v.box(-14,y,z,14,y+1,z,cream)
    for x in (-12,-6,0,6,12):
        for z in (-9,6):v.box(x-1,24,z-1,x+1,26,z+1,cream);v.set(x,27,z,GOLD)
    supported_stair(v,0,20,0,6,2,16,3,cream)
    v.box(-1,16,4,1,16,6,cream);v.box(-1,17,4,1,20,6,AIR)
    # Merchant doors through gate tower walls and the courtyard passage into hidden currency room.
    for side in (-1,1):
        cx=side*16
        v.box(cx-2,3,0,cx+2,6,4,AIR)
    v.box(-6,2,11,6,2,15,cream);v.box(-6,3,11,6,7,15,red);v.box(-5,3,11,5,6,14,AIR);v.box(-2,3,10,2,6,11,AIR)
    v.box(-6,8,11,6,8,15,clay)
    v.box(2,2,6,4,2,20,cream);v.box(2,3,6,4,5,20,AIR);v.box(0,2,19,4,2,20,cream);v.box(1,3,19,4,5,20,AIR)
    supported_stair(v,0,20,0,6,2,16,3,cream)
    v.box(-1,16,4,1,16,6,cream);v.box(-1,17,4,1,20,6,AIR)
    v.goal('ruby gate approach',0,3,20);v.goal('west spice hall',-14,3,0);v.goal('east textile hall',14,3,0);v.goal('upper ruby gatekeeper gallery',0,17,-1);v.goal('hidden currency exchange',0,3,12)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,cream);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
