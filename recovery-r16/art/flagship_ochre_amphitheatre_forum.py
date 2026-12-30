"""Ochre Amphitheatre Trading Forum: cliff-cut market with inhabitable curved arcades."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_ochre_amphitheatre_forum"
CHESTS={
(-24,1,6):("Forum spice traders",[(4,"emerald",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(24,1,6):("Forum potters guild",[(4,"clay_ball",4),(13,"copper_ingot",3),(22,"emerald",1)]),
(0,12,-21):("Forum council balcony",[(4,"gold_ingot",3),(13,"paper",3),(22,"enchanted_book",1)]),
(0,-7,-13):("Forum buried legal archive",[(4,"echo_shard",2),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def ochre_amphitheatre_forum():
    v=Voxels(radius=65,low=-18,high=87)
    # eroded asymmetric red sandstone amphitheatre cliff, local ground around the arena
    for x in range(-47,48):
        for z in range(-36,39):
            d=(x/47)**2+(z/39)**2
            if d<1+.09*math.sin(x*.72+z*.51):
                v.box(x,-5,z,x,0,z,SAND if (x+z)%6 else 'red_sandstone')
    # stepped semicircle of different terraces, ancient stratum and colonnaded galleries
    for y in range(1,24):
        r=20+round(y*.70)
        for x in range(-r-3,r+4):
            for z in range(-r-4,9):
                d=math.sqrt(x*x+(z+2)**2)
                if z<=-2 and r-3<=d<=r+2:
                    v.set(x,y,z,'red_sandstone' if y%5 else SAND)
    # lower market hall curved seating/steps and central arena floor
    v.disk(0,1,0,0,20,CUT)
    for y in range(1,12):
        r=20+round(y*.8)
        for x in range(-r,r+1):
            for z in range(-r-2,0):
                d=math.sqrt(x*x+(z+2)**2)
                if r-1<=d<=r+1:
                    v.set(x,y,z,SAND)
    # upper grand council balcony, three levels arch-vaulted structure along cliff
    v.box(-11,11,-29,11,11,-16,CUT)
    v.box(-10,12,-27,10,20,-17,AIR)
    for x in (-10,-5,5,10):
        pillar(v,x,-16,12,22,COLUMN,BRICK);pillar(v,x,-28,12,22,COLUMN,BRICK)
    for y in range(23,37):
        r=max(1,round(10*math.cos((y-23)*math.pi/28)))
        v.octagon(0,-22,y,y,r,BRICK if y%3 else CUT,max(0,r-2))
    v.octagon(0,-22,22,22,10,CUT);v.octagon(0,-22,34,36,3,CUT);finial(v,0,-22,37,GOLD)
    for x in (-7,7):
        v.box(x-1,12,-24,x+1,12,-20,WOOD);v.set(x,13,-23,LIGHT)
        v.box(x,12,-26,x,15,-26,BOOK)
    # four unique tall cliff gates connect rear terraces, arches and relief medallions
    for cx,cz,h in ((-31,-13,36),(31,-13,41),(-20,-29,32),(20,-29,35)):
        v.box(cx-5,0,cz-5,cx+5,h-10,cz+5,'red_sandstone')
        v.box(cx-4,1,cz-4,cx+4,h-11,cz+4,AIR)
        v.box(cx-2,1,cz+4,cx+2,5,cz+5,AIR)
        for x in (cx-5,cx+5):
            for z in (cz-5,cz+5):pillar(v,x,z,1,h-10,COLUMN,BRICK)
        for y in range(7,h-10,7):
            v.box(cx-2,y,cz+5,cx+2,y+4,cz+5,PURPLE)
            v.box(cx-3,y-1,cz+5,cx+3,y-1,cz+5,CUT)
        for y in range(h-9,h+1):
            r=max(0,5-(y-(h-9))//2);v.octagon(cx,cz,y,y,r,BRICK if y%3 else CUT)
        finial(v,cx,cz,h+1,GOLD)
    # arcaded front wings with different trade counters, tiled awnings and colonnades
    for side in (-1,1):
        cx=side*26
        v.box(cx-9,0,-3,cx+9,9,16,SAND);v.box(cx-8,1,-2,cx+8,8,15,AIR)
        for x in (cx-6,cx,cx+6):arch(v,x,1,16,2,6,1,CUT,BRICK)
        for x in (cx-9,cx-3,cx+3,cx+9):pillar(v,x,16,1,10,COLUMN,GOLD)
        v.box(cx-10,10,-4,cx+10,10,17,BRICK)
        for y in range(11,19):
            r=max(1,9-(y-11))
            v.box(cx-r,y,-3,cx+r,y,16,BRICK if y%4 else CUT)
        for z in (1,9):
            v.box(cx-6,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,3,z+2,BOOK)
        v.box(min(cx,0),0,17,max(cx,0),0,20,CUT)
    # monumental stepped amphitheatre-stage wing, double depth facades on radial piers
    for x in range(-18,19,6):
        cz=-18-round(4*(1-abs(x)/18))
        pillar(v,x,cz,1,20,COLUMN,BRICK)
        v.box(x-1,8,cz-1,x+1,9,cz+1,TEAL)
        v.box(x-2,20,cz-2,x+2,21,cz+2,CUT)
        v.column(x,cz,22,25,COLUMN);v.set(x,26,cz,GOLD)
        v.box(x-1,0,cz,x+1,0,cz+4,CUT)
    v.box(-10,0,-16,10,0,-9,BRICK)
    for x in (-8,8):
        v.box(x-2,1,-14,x+2,1,-12,WOOD);v.set(x,2,-13,GOLD)
    # Actual public plaza with painted tesserae and three independent open market stalls.
    for x in range(-16,17):
        for z in range(-7,8):
            if (x/16)**2+(z/8)**2<1:
                if abs(x)%5==0 or abs(z)%4==0:v.set(x,0,z,BRICK)
                elif (x+2*z)%7==0:v.set(x,0,z,TEAL)
    for cx,cz,h,mat in ((-12,9,6,COPPER),(12,9,7,'red_terracotta'),(0,14,5,TEAL)):
        v.box(cx-3,0,cz-2,cx+3,0,cz+2,CUT)
        for x in (cx-3,cx+3):
            for z in (cz-2,cz+2):pillar(v,x,z,1,h,LOG,IVORY)
        for dx in range(-4,5):
            y=h+round(2*(1-abs(dx)/4))
            v.box(cx+dx,y-1,cz-3,cx+dx,y,cz+3,mat if dx%2 else IVORY)
        v.box(cx-2,1,cz+1,cx+2,1,cz+1,WOOD);v.set(cx,2,cz+1,LIGHT)
    # varied carved curved gallery piers and recessed stone bands
    for side in (-1,1):
        for k in range(5):
            x=side*(15+3*k);z=-round(25*math.sqrt(max(.05,1-(abs(x)/33)**2)))
            v.column(x,z,2,16,COLUMN)
            for y in (4,10,15):v.box(x-1,y,z-1,x+1,y,z+1,CUT)
            v.box(x,17,z,x,20,z,BRICK);v.set(x,21,z,GOLD)
            v.box(x-1,0,z-1,x+1,0,z+1,CUT)
    # graded stair to elevated council, not assumed terrain
    supported_stair(v,-6,-2,-6,-17,0,11,3,CUT)
    v.box(-7,11,-18,-5,11,-17,CUT);v.box(-7,12,-18,-5,14,-17,AIR)
    # ancient archive beneath arena floor
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR);v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,7,3,7,-10,0,-8,3,CUT)
    for x in (-8,8):v.box(x,-7,-16,x,-4,-10,BOOK);v.set(x,-3,-13,LIGHT)
    for x,z in ((-15,11),(15,11),(-34,22),(34,22)):
        v.octagon(x,z,0,0,4,CUT);v.octagon(x,z,1,1,3,GARDEN)
        v.column(x,z,2,6,LOG);v.disk(x,z,5,7,3,LEAF);v.set(x,8,z,LEAF2)
    v.box(-4,0,17,4,0,29,CUT)
    v.goal('forum approach',0,1,25);v.goal('west spice hall',-26,1,11);v.goal('east potters hall',26,1,11);v.goal('arena',0,1,0);v.goal('upper council balcony',0,12,-19);v.goal('buried archive',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
