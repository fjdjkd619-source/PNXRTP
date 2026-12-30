"""Sablefire Caldera Fortress: basalt citadel with irregular volcanic ridges,
massive gatehouse, layered keep, barracks and dry hidden vault.
Magma-coloured masonry is static; no hostile actor or lava simulation claim."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT="fantasy_sablefire_caldera_fortress"
CHESTS={
    (-31,1,7):("Sablefire Quartermaster",[]),
    (31,1,6):("Sablefire Watch Captain",[]),
    (0,15,-12):("Sablefire Ember Throne",[]),
    (0,-5,18):("Sablefire Hidden Relic",[]),
    (22,1,-17):("Sablefire Outer Treasury",[]),
}
SPAWNERS={}
BLACK="blackstone"; MAGMA="magma"; REDSTONE="red_nether_brick"; ORANGE="orange_stained_glass"; BRONZE="cut_copper"
def sablefire_caldera_fortress():
    v=Voxels(radius=72,low=-13,high=87)
    # Jagged caldera shoulders, uneven basalt spurs and three disparate
    # towers integrated into the rocky perimeter, not a continuous podium.
    for cx,cz,r,h in ((-40,-25,19,21),(-20,-40,21,30),(8,-43,20,34),(37,-28,20,24),(-41,20,16,10),(41,19,15,12)):
        for y in range(-8,h+1):
            rr=max(2,r-max(0,y)//4-(y+8)//9)
            x=cx+round(2*math.sin(y*.19+cx));z=cz+round(2*math.cos(y*.17+cz))
            v.octagon(x,z,y,y,rr,BASALT if y%5 else BLACK)
            if y%6==0:v.box(x-rr,y,z-1,x+rr,y,z+1,SLATE)
    v.box(-43,-3,-28,43,0,29,BLACK)
    # Main monumental gate, heavy stepped buttresses and broken arch.
    for cx,h in ((-13,25),(13,31)):
        v.octagon(cx,26,0,h,8,BLACK,6);v.octagon(cx,26,1,h-1,5,AIR)
        v.box(cx-2,1,19,cx+2,5,21,AIR)
        for x,z in circle_points(cx,26,7)[::4]:pillar(v,x,z,1,h,SLATE,REDSTONE)
        for y in (5,13,20,h):v.octagon(cx,26,y,y,9,SLATE,7)
        for x,z in circle_points(cx,26,8)[::3]:v.column(x,z,h+1,h+3,BLACK)
        for y in range(h+4,h+13):
            r=max(1,7-(y-(h+4))//2)
            v.octagon(cx,26,y,y,r,REDSTONE,max(0,r-2))
        v.box(cx-2,h+11,24,cx+2,h+12,28,REDSTONE);v.column(cx,26,h+12,h+15,BLACK);v.set(cx,h+16,26,BRONZE)
    for z in (24,30):
        arch(v,0,1,z,7,17,2,SLATE,REDSTONE)
        v.box(-3,1,z-2,3,7,z+2,AIR)
    v.box(-14,17,23,14,18,31,BLACK)
    for x in range(-12,13,4):
        v.column(x,31,19,22,SLATE);v.set(x,23,31,BRONZE)
    v.box(-14,22,30,14,23,32,BLACK)
    v.box(-5,0,29,5,0,40,SLATE)
    # Two flanks of curtain wall with different crenels and red-lit slits.
    for side in (-1,1):
        x=side*43
        v.box(x-2,0,-25,x+2,12,25,BLACK)
        for z in range(-25,26,6):
            pillar(v,x+side*2,z,1,14,SLATE,REDSTONE)
            v.box(x,5,z-1,x,8,z+1,ORANGE)
            v.box(x-3,10,z-2,x+3,10,z+2,SLATE)
            v.box(x-2,13,z-2,x+2,14,z+2,BLACK)
        v.box(min(x,side*15),0,26,max(x,side*15),12,28,BLACK)
    # Jagged scarlet mineral veins and carved ember-lit gate insignia.
    for cx,cz,h in ((-40,-25,21),(-20,-40,30),(8,-43,34),(37,-28,24),(-41,20,10),(41,19,12)):
        for yy in range(1,h+1):
            rr=max(2,17-max(0,yy)//4-(yy+8)//9)
            x=cx+round(2*math.sin(yy*.19+cx));z=cz+round(2*math.cos(yy*.17+cz))
            off=round(2*math.sin(yy*.5))
            v.box(x+off-1,yy,z+rr-2,x+off+1,yy,z+rr,REDSTONE)
            if yy%3==0:v.set(x+off,yy,z+rr,BRONZE)
    for x in (-13,13):
        for z in (18,34):
            v.box(x-4,9,z,x+4,10,z,SLATE)
            v.box(x-3,11,z,x+3,15,z,ORANGE)
            for xx in (x-4,x+4):pillar(v,xx,z,5,20,BRONZE,SLATE)
    # Courtyard roads and barracks wings, individual interiors and distinct roofs.
    v.box(-8,0,-16,8,0,36,SLATE)
    for cx,cz,h in ((-31,7,12),(31,7,10)):
        v.box(cx-9,0,cz-10,cx+9,h,cz+8,BLACK)
        v.box(cx-7,1,cz-8,cx+7,h-1,cz+6,AIR)
        side=1 if cx<0 else -1
        fx=cx+side*9
        v.box(min(fx,fx-2*side),1,cz-2,max(fx,fx-2*side),5,cz+2,AIR)
        for z in range(cz-8,cz+8,5):
            for x in (cx-9,cx+9):pillar(v,x,z,1,h+1,SLATE,BRONZE)
        for x in range(cx-7,cx+8,5):
            for z in (cz-10,cz+8):
                v.box(x-1,4,z,x+1,8,z,ORANGE)
                v.box(x-2,3,z,x+2,3,z,REDSTONE)
        for x in range(cx-11,cx+12):
            y=h+2+round((7 if cx<0 else 6)*(1-abs(x-cx)/11))
            v.box(x,y,cz-12,x,y+1,cz+10,REDSTONE if cx<0 else SLATE)
            v.box(x,h+1,cz-10,x,y-1,cz-10,BLACK)
        for x in (cx-5,cx+5):
            v.box(x-2,1,cz-6,x+2,1,cz-4,WOOD)
            v.box(x-2,2,cz-6,x-1,2,cz-4,IVORY)
            v.box(x-2,1,cz+3,x+2,1,cz+5,WOOD);v.set(x,2,cz+4,LANTERN)
    # Main imposing dark keep, asymmetrical tall side towers, deep vertical
    # ribs and crimson arches. Ground and raised hall are physically real.
    v.box(-17,0,-30,17,0,-8,SLATE)
    v.box(-17,1,-30,17,29,-8,BLACK)
    v.box(-15,1,-28,15,28,-10,AIR)
    v.box(-4,1,-10,4,8,-6,AIR)
    for x in (-16,-10,0,10,16):
        for z in (-31,-7):pillar(v,x,z,1,30,SLATE,REDSTONE)
    for x in (-10,0,10):arch(v,x,2,-7,4,13,1,SLATE,REDSTONE)
    v.box(-4,1,-9,4,7,-6,AIR)
    for side in (-1,1):
        x=side*17
        for z in (-27,-20,-13):
            v.box(x,7,z-1,x,15,z+1,ORANGE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,29,SLATE,REDSTONE)
            v.box(min(x,x+2*side),16,z-2,max(x,x+2*side),17,z+2,REDSTONE)
    # Tower roofs and articulated stepped gable on main keep.
    for cx,cz,h in ((-19,-26,45),(19,-14,51)):
        v.octagon(cx,cz,0,h,6,BLACK,4)
        for y in range(6,h,8):v.octagon(cx,cz,y,y,7,SLATE,5)
        for x,z in circle_points(cx,cz,5)[::4]:pillar(v,x,z,1,h,SLATE,REDSTONE)
        for y in range(h+1,h+15):
            r=max(1,7-(y-h-1)//2)
            v.octagon(cx,cz,y,y,r,REDSTONE,max(0,r-2))
        v.column(cx,cz,h+14,h+17,BLACK);v.set(cx,h+18,cz,BRONZE)
    for x in range(-19,20):
        y=31+round(14*(1-abs(x)/19))
        v.box(x,y,-32,x,y+1,-6,SLATE)
        if x%4==0:v.box(x,y+2,-32,x,y+2,-6,REDSTONE)
        v.box(x,30,-30,x,y-1,-30,BLACK);v.box(x,30,-8,x,y-1,-8,BLACK)
    # Front reliefs, iron-like architectural blades and orange-glass
    # clerestories emphasize a Gothic volcanic palace rather than a dark box.
    for x in (-15,-10,10,15):
        pillar(v,x,-6,1,29,SLATE,BRONZE)
        for y in (9,18,26):v.box(x-1,y,-6,x+1,y+1,-5,BRONZE)
        v.box(x,11,-7,x,16,-7,ORANGE)
    for x in (-19,19):
        for z in (-26,-14):
            for y in range(25,40):
                v.box(x-2,y,z-5,x+2,y,z-5,SLATE)
                if y%3==0:v.set(x,y,z-4,BRONZE)
    # Real raised throne gallery: long stair from courtyard into upper hall.
    v.box(-15,14,-28,15,14,-10,SLATE)
    v.box(-15,15,-28,15,22,-10,AIR)
    for z in range(8,-7,-1):
        y=8-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,14,-11,2,14,-6,SLATE);v.box(-2,15,-11,2,17,-6,AIR)
    for x in (-9,9):
        for z in (-25,-18):pillar(v,x,z,15,22,SLATE,BRONZE)
        v.box(x-2,15,-14,x+2,15,-12,WOOD);v.set(x,16,-13,LANTERN)
    v.box(-4,14,-25,4,14,-22,REDSTONE);v.box(-3,15,-25,3,15,-24,BRONZE)
    # Outer treasury nook behind east flank, carved portal and interior.
    v.box(17,0,-24,29,0,-12,SLATE)
    v.box(17,1,-24,29,8,-12,BLACK)
    v.box(19,1,-22,27,7,-14,AIR);v.box(20,1,-14,24,4,-11,AIR)
    v.box(25,1,-21,27,3,-16,BOOK)
    # Secret lower chamber directly below gate courtyard. Physical stairs.
    v.box(-8,-8,10,8,-1,25,BLACK);v.box(-6,-5,12,6,-2,23,AIR)
    v.box(-6,-6,12,6,-6,23,SLATE)
    for z in range(30,24,-1):
        y=z-30
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,22,2,-6,25,CUT);v.box(-2,-5,22,2,-2,25,AIR)
    for x in (-5,5):v.box(x,-5,14,x,-3,20,BOOK)
    # Magma-coloured stone inlays replace decorative water or open lava.
    for cx,cz in ((-19,18),(20,18),(-18,-5),(18,-5)):
        v.octagon(cx,cz,0,0,4,BLACK)
        v.octagon(cx,cz,0,0,2,MAGMA)
        v.column(cx,cz,1,4,SLATE);v.set(cx,5,cz,BRONZE)
    # Preserve the stair clearances after all nearby wall construction.
    for z in range(8,-7,-1):
        y=8-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,14,-11,2,14,-6,SLATE);v.box(-2,15,-11,2,17,-6,AIR)
    v.box(8,0,-13,23,0,-10,SLATE);v.box(8,1,-13,23,4,-10,AIR)
    v.box(20,0,-17,24,0,-11,CUT);v.box(20,1,-17,24,3,-11,AIR)
    for z in range(30,24,-1):
        y=z-30
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for label,x,y,z in [('Gate road',5,1,37),('Caldera court',5,1,18),('Western barracks',-31,1,8),('Eastern barracks',31,1,8),('Throne stair',0,1,8),('Upper throne',0,15,-14),('Outer treasury',22,1,-16),('Secret descent',0,1,30),('Hidden vault',0,-5,20)]:
        v.goal(label,x,y,z)
    # Carved west caldera ridge becomes an inhabited fortified
    # neighbourhood. Rock chambers, high armory and cliff walk are
    # physically cut into existing geology rather than a flat facade.
    v.box(-46,7,-29,-29,10,-10,BLACK)
    v.box(-45,10,-28,-29,10,-11,SLATE)
    v.box(-44,11,-27,-34,22,-14,BLACK)
    v.box(-43,11,-26,-35,21,-15,AIR)
    v.box(-34,11,-20,-32,15,-16,AIR)
    for z in (-26,-20,-14):
        pillar(v,-44,z,11,23,SLATE,BRONZE)
        v.box(-45,15,z-1,-44,19,z+1,ORANGE)
        v.box(-46,14,z-2,-44,14,z+2,REDSTONE)
        v.box(-45,20,z-2,-44,21,z+2,SLATE)
    for x in range(-46,-32):
        y=24+round(8*(1-abs(x+39.5)/7));v.box(x,y-2,-28,x,y,-13,SLATE)
        if x%3==0:v.box(x,y+1,-28,x,y+1,-27,BRONZE)
    v.box(-42,11,-25,-38,11,-23,WOOD);v.set(-40,12,-24,LANTERN)
    v.box(-42,11,-17,-39,14,-16,BOOK)
    v.box(-39,11,-21,-37,12,-19,SLATE);v.set(-38,13,-20,BRONZE)
    supported_stair(v,-28,0,-28,-10,0,10,3,CUT)
    v.box(-29,10,-16,-27,10,-10,CUT);v.box(-29,11,-16,-27,13,-10,AIR)
    v.box(-34,10,-20,-28,10,-16,SLATE);v.box(-34,11,-20,-28,13,-16,AIR)
    supported_stair(v,-28,0,-28,-10,0,10,3,CUT)
    # The east ridge is an asymmetrical open watch garden, surrounded by
    # carved basalt rib balconies and a crenellated observation turret.
    v.box(31,6,-27,47,9,-11,BLACK);v.box(31,9,-27,47,9,-11,CUT)
    for x in (34,44):
        for z in (-26,-17):pillar(v,x,z,10,20,SLATE,BRONZE)
    for z in (-26,-17):arch(v,39,10,z,5,10,2,SLATE,REDSTONE)
    v.box(33,21,-27,45,21,-16,CUT)
    for y in range(22,32):
        r=max(1,6-(y-22)//2);v.octagon(39,-21,y-1,y,r,REDSTONE,max(0,r-2))
    finial(v,39,-21,32,BRONZE)
    v.box(37,10,-24,41,10,-22,WOOD);v.set(39,11,-23,AMETHYST)
    for z in (-26,-18):
        v.box(46,10,z,46,16,z,SLATE);v.box(45,17,z-1,47,17,z+1,BRONZE)
    v.box(46,9,-26,47,9,-16,CUT)
    for z in range(-25,-16,3):v.set(47,10,z,REDSTONE)
    supported_stair(v,34,0,34,-9,0,9,3,CUT)
    v.box(33,9,-17,35,9,-9,CUT);v.box(33,10,-17,35,12,-9,AIR)
    v.box(35,9,-20,39,9,-17,CUT);v.box(35,10,-20,39,12,-17,AIR)
    supported_stair(v,34,0,34,-9,0,9,3,CUT)
    # Staggered extruded basalt ledges on the rear rocky flanks;
    # contrast deep cracks and exposed copper-like mineral veneers.
    for cx,cz,h in ((-48,-26,12),(-33,-45,15),(9,-50,20),(47,-32,13)):
        for y in range(h-5,h+1):
            rr=max(2,5-(h-y)//2)
            v.disk(cx,cz,y,y,rr,BASALT if y<h else BLACK)
        v.line((cx,h-5,cz),(round(cx*.8),h-5,round(cz*.8)),BLACK,2)
        v.column(cx,cz,h+1,h+3,BRONZE)
    v.box(-39,10,-20,-34,10,-18,CUT);v.box(-39,11,-20,-34,13,-18,AIR)
    v.goal('West carved ridge armory',-39,11,-19)
    v.goal('East upper volcanic watch pavilion',39,10,-18)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
