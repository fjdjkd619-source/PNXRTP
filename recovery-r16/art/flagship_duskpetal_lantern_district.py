"""Duskpetal Lantern District: two-tier lantern-making district with night market,
workshops, hanging illuminated rotundas, upper residential rooms and secret vault."""
from architecture import *
ROOT="fantasy_duskpetal_lantern_district"
CHESTS={
    (-22,1,-11):("Duskpetal Lanternwright",[]),
    (24,1,6):("Duskpetal Silk Merchant",[]),
    (-17,10,8):("Duskpetal Rooftop Residents",[]),
    (0,10,-10):("Duskpetal Festival Keeper",[]),
    (1,-5,18):("Duskpetal Hidden Reserve",[]),
}
SPAWNERS={}
DARKWOOD="crimson_planks"; RED="red_terracotta"; GOLDGLASS="orange_stained_glass"; PURPLEWALL="purple_terracotta"
def duskpetal_lantern_district():
    v=Voxels(radius=65,low=-12,high=55)
    for cx,cz,r in ((-27,-17,20),(26,-17,19),(-24,17,18),(26,16,19),(0,0,20)):
        for y in range(-5,1):v.octagon(cx,cz,y,y,r-(y+5)//2,STONE)
        v.octagon(cx,cz,0,0,r-3,CUT)
    v.box(-37,0,-22,37,0,23,CUT)
    # Different attached workshop footprints; deep plaster facades,
    # projecting timber bays and upper room terraces.
    shops=[(-25,-13,10,9,13,RED),(-25,10,9,8,16,PURPLEWALL),(25,-13,10,9,10,RED),(25,10,10,8,15,PURPLEWALL)]
    for i,(cx,cz,w,d,h,colour) in enumerate(shops):
        v.box(cx-w,0,cz-d,cx+w,0,cz+d,STONE)
        v.box(cx-w,1,cz-d,cx+w,h,cz+d,colour)
        v.box(cx-w+2,1,cz-d+2,cx+w-2,h-1,cz+d-2,AIR)
        side=1 if cx<0 else -1
        fx=cx+side*w
        v.box(min(fx,fx-2*side),1,cz-2,max(fx,fx-2*side),4,cz+2,AIR)
        # Exposed wall timbers and inset stained glass with deep sill.
        for z in range(cz-d+2,cz+d,4):
            for x in (cx-w,cx+w):
                pillar(v,x,z,1,h+1,LOG,IVORY)
                if z!=cz:
                    ss=1 if x>cx else -1
                    v.box(x,3,z-1,x,5,z+1,GOLDGLASS)
                    v.box(x+ss,2,z-2,x+ss,2,z+2,WOOD)
                    v.box(x+ss,6,z-2,x+ss,6,z+2,DARKWOOD)
        for x in range(cx-w+2,cx+w,5):
            for z in (cz-d,cz+d):
                pillar(v,x,z,1,h+1,LOG,IVORY)
                v.box(x-1,3,z,x+1,6,z,GOLDGLASS)
        # Individual roof family: one stepped sawtooth, one hipped,
        # one asymmetric gable and one tall lantern-making ridge.
        if i in (0,2):
            for z in range(cz-d-2,cz+d+3):
                y=h+2+round((5 if i==0 else 8)*(1-abs(z-cz)/(d+2)))
                v.box(cx-w-2,y,z,cx+w+2,y,z,DARKWOOD)
                v.box(cx-w,h+1,z,cx-w,y-1,z,colour);v.box(cx+w,h+1,z,cx+w,y-1,z,colour)
                if z%3==0:v.box(cx-w-2,y+1,z,cx+w+2,y+1,z,BRICK)
        else:
            for t in range(7):
                x0=cx-w-2+t;z0=cz-d-2+t
                v.box(x0,h+1+t,z0,cx+w+2-t,h+1+t,cz+d+2-t,WOOD)
            finial(v,cx,cz,h+8,GOLD)
        # Stair-side wooden beams and workbenches.
        for z in (cz-d+3,cz+d-3):
            v.box(cx-4,1,z,cx-1,1,z+2,WOOD);v.set(cx-3,2,z+1,LANTERN)
            if i%2==0:v.box(cx+3,1,z,cx+5,3,z+1,BOOK)
            else:v.box(cx+2,1,z,cx+5,1,z+2,'cherry_planks')
    # Upper residential floor inside southwest workshop with balcony
    # access. Separate wooden floor and furnished niche.
    v.box(-32,9,4,-18,9,16,WOOD);v.box(-31,10,5,-19,13,15,AIR)
    v.box(-20,10,6,-15,13,12,AIR);v.box(-20,9,6,-15,9,12,WOOD)
    v.box(-28,10,5,-25,11,7,BOOK);v.box(-23,10,13,-21,10,14,WOOD);v.set(-22,11,14,LANTERN)
    # Central market street with stalls, canopies and hand-crafted
    # festival lantern towers rather than repeated boxes.
    for cx,cz,h,col in ((-9,-12,5,RED),(10,-13,6,PURPLEWALL),(-10,6,5,'pink_terracotta'),(11,7,6,RED),(-10,18,4,PURPLEWALL),(11,18,4,'pink_terracotta')):
        v.box(cx-3,0,cz-2,cx+3,0,cz+2,WOOD)
        for x in (cx-3,cx+3):
            for z in (cz-2,cz+2):pillar(v,x,z,1,h,LOG,IVORY)
        v.box(cx-4,h,cz-3,cx+4,h,cz+3,col)
        v.box(cx-2,h+1,cz-2,cx+2,h+1,cz+2,IVORY)
        v.box(cx-2,1,cz-1,cx+2,1,cz+1,WOOD)
        v.set(cx,h-1,cz,LANTERN)
    # Cross-street upper covered bridge and central grand lantern tower.
    v.box(-17,9,-12,17,9,-7,CUT)
    for x in range(-17,18,6):
        for z in (-12,-7):pillar(v,x,z,0,8,COLUMN,SLATE)
        if x<17:arch(v,x+3,1,-7,3,7,1,IVORY,RED)
    for x in (-17,-11,-5,5,11,17):
        for z in (-12,-7):pillar(v,x,z,10,14,LOG,IVORY)
    v.box(-18,15,-13,18,15,-6,DARKWOOD)
    for x in range(-18,19,3):v.box(x,16,-13,x,16,-6,RED)
    # Grand suspended lantern volume (hollow, lit, decorative).
    for y,r in ((17,4),(18,6),(19,7),(20,7),(21,7),(22,7),(23,6),(24,5),(25,4)):
        v.octagon(0,-10,y,y,r,GOLDGLASS,max(0,r-1))
        if y in (17,24):v.octagon(0,-10,y,y,r+1,DARKWOOD,max(0,r-1))
    for y,r in ((18,6),(23,6),(24,5)):
        v.octagon(0,-10,y,y,r,WOOD)
    for z in (-17,-3):v.box(-3,18,z,3,23,z,DARKWOOD)
    for x in (-7,7):v.box(x,18,-13,x,23,-7,DARKWOOD)
    for side in (-1,1):
        for dx,dz in ((4,-6),(5,-5),(6,-4),(6,4),(5,5),(4,6)):
            v.box(side*dx,18,-10+dz,side*dx,23,-10+dz,DARKWOOD)
    v.column(0,-10,16,26,LIGHT);v.octagon(0,-10,26,26,5,RED);finial(v,0,-10,27,GOLD)
    # Four corner supports lift an exuberant second lantern above roofline;
    # working tiers below differ from the ceremonial lantern sculpture.
    for x in (-5,5):
        for z in (-14,-6):
            pillar(v,x,z,15,28,LOG,CUT)
            v.box(x-1,27,z-1,x+1,28,z+1,RED)
    v.box(-7,28,-15,7,28,-5,DARKWOOD)
    for y,r in ((29,4),(30,6),(31,8),(32,8),(33,8),(34,8),(35,6),(36,4)):
        v.octagon(0,-10,y,y,r,GOLDGLASS,max(0,r-2))
        if y in (30,32,34,36):v.octagon(0,-10,y,y,r+1,RED,max(0,r-1))
    v.octagon(0,-10,30,30,6,DARKWOOD);v.octagon(0,-10,35,35,6,DARKWOOD)
    v.column(0,-10,28,37,LIGHT);v.octagon(0,-10,37,37,5,RED);finial(v,0,-10,38,GOLD)
    # Side facade gallery rails and lanterns define the district's night street.
    for cx in (-25,25):
        side=1 if cx<0 else -1
        fx=cx+side*10
        for cz in (-13,10):
            v.box(min(fx,fx+side*3),7,cz-5,max(fx,fx+side*3),7,cz+5,WOOD)
            for z in (cz-5,cz,cz+5):
                pillar(v,fx+side*3,z,3,7,LOG,CUT)
                v.box(fx+side*3,8,z-1,fx+side*3,9,z+1,DARKWOOD)
                v.set(fx+side*3,6,z,LANTERN)
    # Street stair to upper bridge with continuous tread, then corner
    # bridge to residential deck at the same height.
    for z in range(4,-6,-1):
        y=round((4-z)*9/9)
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,9,-8,2,9,-5,WOOD);v.box(-2,10,-8,2,12,-5,AIR)
    v.box(-17,9,-9,-14,9,9,WOOD)
    v.box(-17,10,-9,-14,12,9,AIR)
    for z in range(-6,9,5):
        pillar(v,-16,z,0,9,COLUMN,SLATE)
        v.set(-17,10,z,LANTERN)
    # Lower secret guild reserve; open stairs and concealed chamber.
    v.box(-8,-8,13,8,-1,23,SLATE);v.box(-6,-5,15,6,-2,21,AIR)
    v.box(-6,-6,15,6,-6,21,CUT)
    for z in range(28,22,-1):
        y=z-28
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,20,2,-6,23,STONE);v.box(-2,-5,20,2,-2,23,AIR)
    for x in (-5,5):v.box(x,-5,16,x,-3,20,BOOK)
    # Continuous accessible street branches and reserve approach.
    v.box(-23,0,-14,-4,0,-12,CUT);v.box(-23,1,-14,-4,3,-12,AIR)
    v.box(-24,0,-13,-20,0,-9,CUT);v.box(-24,1,-13,-20,3,-9,AIR)
    v.box(13,0,4,24,0,7,CUT);v.box(13,1,4,24,3,7,AIR)
    v.box(22,0,5,25,0,9,CUT);v.box(22,1,5,25,3,9,AIR)
    v.box(-2,0,24,5,0,28,CUT);v.box(-2,1,24,5,3,28,AIR)
    for z in range(28,22,-1):
        y=z-28
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    # Garden skirts around street ends.
    for x,z in ((-35,24),(35,24),(-35,-23),(35,-25),(-12,27),(13,27)):
        v.column(x,z,0,6,LOG);v.disk(x,z,6,7,3,LEAF);v.disk(x,z,8,8,2,LEAF2)
    for label,x,y,z in [('Festival entry',5,1,23),('Lantern workshop',-21,1,-13),('Eastern shop',24,1,8),('Western market',-8,1,0),('Central stair',0,1,4),('Festival bridge',0,10,-8),('Residential gallery',-17,10,9),('Secret descent',0,1,28),('Hidden reserve',0,-5,20)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
