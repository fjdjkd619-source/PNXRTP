from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_rocky_desert_camel_hospice'
CHESTS={(-14,3,-3):('Caravan Healer Chest',[]),(14,3,-3):('Saddlewright Supply Chest',[]),(0,14,-4):('High Caravan Register Chest',[]),(0,3,11):('Hidden Medicinal Cache',[])}
SPAWNERS={}
def rocky_desert_camel_hospice():
    v=Voxels(radius=48,low=-3,high=55)
    sand='red_sandstone';trim='cut_red_sandstone';cream='smooth_sandstone';blue='cyan_terracotta';red='red_terracotta'
    # Local pier supports directly under a courtyard, two distinct room wings and monumental camel.
    for x,z in ((-21,-7),(-10,-7),(10,-7),(21,-7),(-21,7),(-10,7),(10,7),(21,7),(0,0),(0,10),(0,-10)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE);v.box(x-2,2,z-2,x+2,2,z+2,sand)
    v.box(-23,2,-9,23,2,9,cream)
    # Opposed carved sandstone wings, contrasting roofs and deep niches on all faces.
    for side in (-1,1):
        cx=side*16
        v.box(cx-7,3,-8,cx+7,11,8,sand);v.box(cx-6,3,-7,cx+6,10,7,AIR)
        v.box(cx-2,3,8,cx+2,7,8,AIR)
        v.box(cx-2,3,-8,cx+2,7,-8,AIR)
        for z in (-6,0,6):
            x=cx+side*7
            pillar(v,x+side,z,3,11,COLUMN,trim)
            v.box(x+side,5,z-1,x+side,9,z+1,'cyan_stained_glass')
            v.box(x+side*2,4,z-2,x+side*2,4,z+2,cream)
            v.box(x+side*2,10,z-2,x+side*2,10,z+2,cream)
            v.set(x+side*2,11,z,GOLD)
        for x in (cx-5,cx+5):
            for z in (-8,8):
                pillar(v,x,z,3,11,trim,cream)
                v.box(x-1,11,z-1,x+1,12,z+1,cream)
                v.set(x,13,z,LIGHT)
        for z in (-9,9):
            arch(v,cx,3,z,3,7,1,cream,red)
            v.box(cx-7,11,z,cx+7,11,z,trim)
        if side<0:
            for k in range(6):v.octagon(cx,0,12+k,12+k,max(2,8-k),blue if k%2==0 else cream)
            v.column(cx,0,18,21,GOLD)
        else:
            for z in range(-9,10):
                yy=12+round(7*(1-abs(z)/9))
                v.box(cx-8,yy-1,z,cx+8,yy,z,red)
                v.set(cx-8,yy+1,z,cream);v.set(cx+8,yy+1,z,cream)
        for x in (cx-4,cx+4):
            v.box(x-2,3,-5,x+2,3,-3,WOOD);v.set(x,4,-4,LANTERN)
            v.box(x,3,4,x,6,6,BOOK)
    # Actual accessible central healer courtyard and upper caravan register gallery.
    v.box(-7,2,-9,7,2,10,cream);v.box(-6,13,-8,6,13,6,cream)
    for x in (-6,6):
        for z in (-7,5):pillar(v,x,z,3,13,trim,cream)
    v.box(-6,14,-8,6,20,6,sand);v.box(-5,14,-7,5,19,5,AIR)
    for x in (-4,0,4):
        v.box(x-1,16,-8,x+1,19,-8,'yellow_stained_glass')
        v.box(x-1,14,-6,x+1,14,-5,WOOD);v.set(x,15,-5,LIGHT)
    for k in range(4):v.box(-7+k,21+k,-9+k,7-k,21+k,7-k,cream)
    supported_stair(v,-6,9,-6,-2,2,13,1,cream)
    v.box(-6,13,-2,-5,13,1,cream);v.box(-6,14,-2,-5,16,1,AIR)
    # Sandstone camel emblem: four articulated sculptural legs, two humps, neck and head with gold harness.
    for x in (-12,12):
        for z in (-5,5):
            v.box(x-2,17,z-2,x+2,21,z+2,cream)
            v.line((x,21,z),(x+(-1 if x<0 else 1),27,z),sand,2)
            v.box(x-2,25,z-2,x+2,27,z+2,trim)
    # Rounded carved torso, scalloped side plates and broad saddle relief rather than a solid box.
    for y in range(26,35):
        rr=5+round(2*math.sin((y-26)*math.pi/8))
        xx=14+round(2*math.sin((y-26)*math.pi/8))
        v.box(-xx,y,-rr,xx,y,rr,cream)
        for side in (-1,1):
            z=side*rr
            if y in (28,33):v.box(-xx+2,y,z,xx-2,y,z,trim)
            if y in (29,30,31,32):
                for x in (-10,-7,-4,4,7,10):
                    v.set(x,y,z,blue if (x+y)%3 else GOLD)
            if y==31:
                v.box(-7,y,z-side,-2,y,z+side,red)
                v.box(2,y,z-side,7,y,z+side,blue)
    for x in (-12,12):
        for z in (-5,5):
            v.box(x-3,24,z-2,x+3,25,z+2,cream)
            v.box(x-2,27,z-2,x+2,28,z+2,trim)
    for x,h in ((-7,42),(7,40)):
        for y in range(34,h+1):
            rr=max(1,7-(y-34)//2)
            v.octagon(x,0,y,y,rr,cream)
            if y%3==0:v.octagon(x,0,y,y,rr,trim,max(1,rr-1))
    v.line((14,32,0),(19,39,0),cream,2);v.line((19,39,0),(20,47,0),cream,2)
    v.box(18,45,-3,25,48,3,cream);v.box(24,44,-2,28,46,2,sand)
    for z in (-2,2):
        v.set(22,47,z+(-1 if z<0 else 1),DARK);v.column(20,z,48,51,cream)
        v.box(22,45,z-1,24,45,z+1,GOLD)
    v.line((-15,31,0),(-20,25,0),sand,1)
    for z in (-6,6):
        v.box(-9,31,z,-1,35,z,blue);v.box(1,31,z,9,35,z,red)
        for x in range(-8,9,4):v.set(x,32,z,GOLD)
    v.box(-5,2,9,5,2,13,cream);v.box(-5,3,9,5,7,13,sand);v.box(-4,3,9,4,6,12,AIR);v.box(-2,3,8,2,6,9,AIR)
    v.box(-5,8,9,5,8,13,blue)
    supported_stair(v,0,15,0,13,0,2,3,cream)
    for side in (-1,1):v.box(side*7,3,-2,side*10,6,2,AIR)
    supported_stair(v,-6,8,-6,-3,2,13,1,cream)
    v.box(-6,14,-3,-5,16,1,AIR)
    v.goal('healer courtyard',0,3,5);v.goal('west caravan healer',-14,3,0);v.goal('east saddlewright',14,3,0);v.goal('upper caravan register',0,14,0);v.goal('medicinal store',0,3,10)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,cream);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
