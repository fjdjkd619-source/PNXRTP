"""Fivefold Hand sanctuary: sculptural palm shelters an inhabited ritual court."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_fivefold_hand_sanctuary"
CHESTS={
(-19,1,7):("Fivefold mason's commission",[(4,"iron_ingot",3),(13,"quartz",4),(22,"emerald",1)]),
(19,1,7):("Fivefold ritual offerings",[(4,"gold_ingot",2),(13,"amethyst_shard",3),(22,"enchanted_book",1)]),
(0,19,-9):("Fivefold palm relic",[(4,"amethyst_shard",4),(13,"gold_ingot",2),(22,"end_crystal",1)]),
(0,-7,-13):("Fivefold forgotten finger vault",[(4,"echo_shard",2),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def fivefold_hand_sanctuary():
    v=Voxels(radius=65,low=-18,high=87)
    for x in range(-43,44):
        for z in range(-37,39):
            d=(x/43)**2+(z/39)**2
            if d<1+.09*math.sin(x*.45+z*.3):
                y=-1-round(max(0,d-.78)*7)
                v.box(x,-5,z,x,y,z,SLATE);v.set(x,y,z,MOSS if (x*z)%5==0 else STONE)
    # central wrist rising to a concave carved palm
    for y in range(0,19):
        r=12+round(y*.27)
        v.octagon(0,-7,y,y,r,IVORY)
    for y in range(19,42):
        r=18-round((y-28)**2/55)
        for x in range(-r,r+1):
            z=-12+round((x/r)**2*6)
            v.box(x,y,z-4,x,y,z+3,IVORY if (x+y)%8 else WHITE)
    # monumental thumb and four independently sloping, jointed fingers.
    for i,(x,h,lean) in enumerate(((-16,47,-12),(-8,66,-7),(0,72,0),(9,64,8),(16,53,13))):
        y0=31 if i==0 else 38
        p=(x,y0,-8)
        for y in range(y0,h+1):
            t=(y-y0)/max(1,h-y0);q=(x+round(lean*t),y,-9+round(9*t*t))
            r=3 if t<.7 else 2 if t<.92 else 1
            v.line(p,q,IVORY,r);v.box(q[0]-r,y,q[2]-r,q[0]+r,y,q[2]+r,WHITE if y%7==0 else IVORY)
            if y%7==0:v.box(q[0]-r-1,y,q[2]-r,q[0]+r+1,y,q[2]+r,CUT)
            p=q
        v.box(p[0]-2,p[1],p[2]-2,p[0]+2,p[1]+1,p[2]+2,GOLD)
    # carved palm ridges, articulated knuckle bands and layered wrist ornament
    for side in (-1,1):
        for i in range(13):
            x=side*(4+i);y=23+round(i*.65);z=-5+round((x/17)**2*6)
            v.box(x,y,z-5,x,y+1,z+2,CUT)
            if i%3==0:v.set(x,y+1,z+3,GOLD)
        for y in (5,9,13,16):
            for x in range(9,15):
                if v.at(side*x,y,-7)>1:v.set(side*x,y,-6,CUT)
    # jewel embedded in the palm rather than suspended unattached
    for y in range(25,41):
        r=round(8*math.sqrt(max(0,1-((y-33)/8)**2)))
        v.disk(0,-1,y,y,r,AMETHYST)
        for x in (-r,r):v.set(x,y,-1,GOLD)
    v.box(-2,30,-5,2,36,-1,COPPER)
    # genuine inhabited wrist and upper gallery access
    v.box(-10,1,-17,10,5,3,AIR);v.box(-10,0,-17,10,0,3,CUT)
    v.box(-4,1,3,4,5,18,AIR);v.box(-4,0,3,4,0,18,CUT)
    for x in (-9,9):
        for z in (-14,-8,-2):pillar(v,x,z,1,5,COLUMN,GOLD)
    for side in (-1,1):
        cx=side*20
        v.box(cx-8,0,-2,cx+8,0,15,CUT);v.box(cx-8,1,-2,cx+8,7,15,STONE)
        v.box(cx-7,1,-1,cx+7,6,14,AIR);v.box(cx-4,1,14,cx+4,4,15,AIR)
        for dx in (-8,-4,4,8):pillar(v,cx+dx,15,1,8,COLUMN,GOLD)
        for z in range(-2,16):
            yy=8+round(4*(1-abs(z-6.5)/9))
            v.box(cx-9,yy,z,cx+9,yy,z,BRICK);v.box(cx-9,yy-1,z,cx+9,yy-1,z,CUT)
        for dx in (-6,6):
            v.box(cx+dx,1,1,cx+dx,3,4,BOOK)
            v.box(cx+dx-1,1,9,cx+dx+1,1,11,WOOD);v.set(cx+dx,2,10,LIGHT)
        v.box(min(cx,0),0,17,max(cx,0),0,20,CUT)
    v.box(-7,18,-16,7,22,-2,AIR);v.box(-7,18,-16,7,18,-2,CUT)
    v.box(-5,19,-2,5,21,0,AIR)
    v.box(-8,18,0,8,18,8,CUT)
    for x in (-8,8):
        v.column(x,8,1,18,COLUMN)
        v.box(x-1,18,7,x+1,19,9,GOLD)
    # outside switchback stair connected to wrist, clear headroom afterward
    supported_stair(v,-6,16,-6,-2,0,18,3,CUT)
    v.box(-7,18,-3,-5,18,-2,CUT);v.box(-7,19,-3,-5,21,-2,AIR)
    v.box(-7,1,17,-5,3,17,AIR)
    # carved promenade and flanking gardens with coves and stone benches
    for side in (-1,1):
        cx=side*33
        for z in (4,16):
            v.octagon(cx,z,0,0,5,CUT);v.octagon(cx,z,1,1,4,GARDEN)
            v.column(cx,z,2,7,LOG);v.disk(cx,z,6,8,3,LEAF);v.set(cx,9,z,LEAF2)
            v.box(cx-side*3,2,z-2,cx-side*3,2,z+2,WOOD)
        for z in range(-2,17,4):
            pillar(v,side*28,z,1,6,COLUMN,GOLD)
            v.box(side*28-1,6,z-1,side*28+1,7,z+1,CUT)
    # old ritual archive below court
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR)
    v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,6,1,6,-10,0,-8,3,CUT)
    for x in (-8,8):
        v.box(x,-7,-16,x,-4,-10,BOOK);v.set(x,-3,-13,LIGHT)
    for x,z in ((-4,-15),(4,-15)):
        v.box(x-1,-7,z,x+1,-7,z+1,WOOD);v.set(x,-6,z,LANTERN)
    v.goal('hand ritual avenue',0,1,18);v.goal('mason workshop',-20,1,11);v.goal('offering hall',20,1,11);v.goal('wrist aisle',0,1,-4);v.goal('palm gallery',0,19,5);v.goal('forgotten archive',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
