"""Rookscar Bastion: a mountain checkpoint carved along a knife-edge ridge.

Fortified switchback ascent, actual defended terraces, exposed bridge,
signal platform, command chamber and concealed escape corridor.
Unregistered original authoring model.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_rookscar_bastion'
CHESTS={
 (-21,1,7):('Rookscar gate provisions',[(4,'iron_ingot',4),(13,'bread',3),(22,'emerald',3)]),
 (26,19,-9):('The ridge marshal',[(4,'crossbow',1),(13,'arrow',12),(22,'gold_ingot',3)]),
 (6,-9,-18):('The sealed escape cache',[(4,'enchanted_book',1),(13,'echo_shard',2),(22,'diamond',2)])
}
def rookscar_bastion():
    v=Voxels(radius=61,low=-13,high=69)
    # Irregular rocky spur rising toward the main fortress. Layered
    # asymmetric tectonic shapes and channels form supporting ridges.
    for y in range(-10,19):
        t=(y+10)/28
        for cx,cz,r,phase in ((-21,6,16,.5),(26,-8,17,2.1),(8,-15,14,4.4)):
            if cx<0 and y>0:continue
            if cx==8 and y>10:continue
            rr=max(5,round(r*(.8+.2*t)))
            xx=cx+round(2*math.sin(phase+t*2));zz=cz+round(2*math.cos(phase+t*4))
            v.octagon(xx,zz,y,y,rr,STONE if y%5 else ANDESITE)
            for k in range(5):
                a=k*math.tau/5+phase;x=xx+round((rr-1)*math.cos(a));z=zz+round((rr-1)*math.sin(a))
                v.set(x,y,z,SLATE if k%2 else MOSS)
    v.box(-20,-8,-10,20,0,10,STONE)
    # Low gate courtyard and bastioned gatehouse with two deep arches.
    v.box(-36,0,-13,-6,0,25,CUT)
    v.box(-8,0,15,8,0,33,CUT);v.box(-4,1,16,4,5,33,AIR)
    v.box(-35,1,17,-8,15,20,SLATE)
    for x in (-30,-13):
        v.octagon(x,18,0,15,7,SLATE,5)
        v.box(x-5,1,13,x+5,13,22,AIR)
        v.octagon(x,18,15,15,8,IVORY)
        for k in range(8):
            a=k*math.tau/8;xx=x+round(7*math.cos(a));z=18+round(7*math.sin(a))
            v.box(xx-1,16,z-1,xx+1,19,z+1,CUT)
        for y in range(20,29):
            r=max(1,round(6*(1-(y-20)/9)**.7));v.octagon(x,18,y,y,r,TEAL,max(0,r-2))
        finial(v,x,18,29,GOLD)
    for z in (18,21):
        arch(v,-21,1,z,6,10,2,CUT,GOLD)
        v.box(-25,1,z-2,-17,7,z+2,AIR)
    # Gatehouse service barracks: sheltered bunk hall and distinct
    # quartermaster alcove rather than a plain empty defense wall.
    v.box(-32,1,-9,-12,10,9,SLATE);v.box(-31,1,-8,-13,9,8,AIR)
    v.box(-24,1,8,-18,6,10,AIR)
    for x in (-29,-15):
        for z in (-6,0,6):
            v.box(x-1,1,z-1,x+1,1,z+1,WOOD)
            v.box(x-1,2,z-1,x-1,2,z+1,IVORY)
    v.box(-22,1,-7,-18,1,-6,WOOD);v.set(-20,2,-7,GOLD)
    v.box(-30,11,-10,-14,11,10,CUT)
    for y in range(12,19):
        r=max(1,10-(y-12))
        v.box(-22-r-1,y,-11,-22-r+1,y,11,COPPER);v.box(-22+r-1,y,-11,-22+r+1,y,11,COPPER)
    v.box(-26,19,-11,-18,19,11,IVORY)
    # Exposed rising ridge causeway supported by deep masonry arches.
    supported_stair(v,-10,6,26,6,0,18,7,CUT)
    for x in range(-10,27):
        h=round((x+10)*18/36)
        v.box(x,h-2,2,x,h,10,SLATE)
        v.box(x,h,4,x,h,8,IVORY)
        for z in (2,10):
            v.set(x,h+1,z,TEAL)
            if x%5==0:v.column(x,z,h+2,h+4,COLUMN);v.set(x,h+5,z,LIGHT)
        if x%5==0:v.box(x-1,max(-4,h-11),5,x+1,h-2,7,STONE)
    # Upper marshal's fortress: deep projecting buttresses, arrow-slit
    # galleries, two storeys and sculpted stepped parapets.
    v.box(9,18,-23,44,18,16,CUT)
    v.box(10,19,-22,43,38,14,SLATE);v.box(12,19,-20,41,37,12,AIR)
    v.box(23,19,13,29,25,17,AIR)
    for z in (-20,-11,-2,7):
        for x in (10,43):
            pillar(v,x,z,19,38,COLUMN,CUT)
            v.box(x-1,25,z-1,x+1,29,z+1,ICE)
            v.box(x-2,30,z-2,x+2,31,z+2,GOLD)
    v.box(12,28,-20,41,28,12,IVORY)
    v.box(10,38,-22,43,38,14,CUT)
    for x in range(10,44,4):
        for z in (-22,14):v.box(x,39,z,x+1,41,z+1,SLATE)
    for z in range(-21,14,4):
        for x in (10,43):v.box(x,39,z,x+1,41,z+1,SLATE)
    # Command room, banner niches, war map table and high sentry terrace.
    v.box(20,19,-15,31,19,-12,WOOD)
    v.box(23,20,-14,28,20,-13,GOLD);v.set(26,21,-14,AMETHYST)
    for z in (-18,-9,0):
        v.box(39,19,z,40,23,z+1,BOOK);v.set(40,24,z,LIGHT)
    for x in (14,39):
        v.box(x-1,29,-18,x+1,30,-15,WOOD)
        v.set(x,31,-16,GOLD)
    supported_stair(v,15,11,15,-6,18,28,3,IVORY)
    v.box(14,28,-8,16,28,-6,CUT);v.box(14,29,-8,16,31,-6,AIR)
    supported_stair(v,15,-6,15,-20,28,38,3,IVORY)
    # Tall asymmetric signal mast set in the roof; no weapon or machinery.
    v.box(24,38,-13,32,38,-5,CUT)
    for x,z in ((25,-12),(31,-12),(25,-6),(31,-6)):pillar(v,x,z,39,47,COLUMN,TEAL)
    v.box(24,48,-13,32,48,-5,CUT);v.disk(28,-9,49,50,3,GOLD);finial(v,28,-9,51,LIGHT)
    # Concealed lower escape stair and actual cache in a carved chamber
    # beneath the ridge. The staircase starts behind quartermaster hall.
    v.box(-12,-10,-23,16,-10,2,CUT)
    v.box(-12,-9,-23,16,-3,2,SLATE)
    v.box(-10,-9,-21,14,-4,0,AIR)
    v.box(2,-9,-21,10,-4,-15,DARK);v.box(3,-9,-20,9,-5,-16,AIR)
    v.box(8,-9,-16,10,-5,-14,AIR);v.box(4,-10,-20,8,-10,-16,GOLD)
    for x in (-8,12):
        for z in (-18,-9,-1):pillar(v,x,z,-9,-4,COLUMN,TEAL)
    supported_stair(v,-8,3,-8,-10,0,-10,3,CUT)
    # Final deliberate headroom, route seams and a connecting approach.
    v.box(-4,0,15,4,0,25,IVORY);v.box(-4,1,15,4,5,25,AIR)
    v.box(-24,1,8,-18,6,10,AIR)
    supported_stair(v,-10,6,26,6,0,18,7,CUT)
    supported_stair(v,15,11,15,-6,18,28,3,IVORY)
    supported_stair(v,15,-6,15,-20,28,38,3,IVORY)
    supported_stair(v,-8,3,-8,-10,0,-10,3,CUT)
    # Protected approach: continuous authored ground from the ridge entry
    # across the gate forecourt to the actual central gate and barracks.
    v.box(-22,0,23,3,0,25,CUT);v.box(-22,1,23,3,4,25,AIR)
    v.box(-23,0,9,-19,0,25,IVORY);v.box(-23,1,9,-19,5,25,AIR)
    v.goal('ridge approach',0,1,31)
    v.goal('gate provisions',-21,1,6)
    v.goal('quartermaster',-21,1,-5)
    v.goal('causeway upper exit',26,19,6)
    v.goal('marshal room',26,19,-8)
    v.goal('upper sentry stair',15,29,-6)
    v.goal('roof signal mast',28,39,-4)
    v.goal('escape stair foot',-8,-9,-10)
    v.goal('escape hidden cache',6,-9,-17)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
