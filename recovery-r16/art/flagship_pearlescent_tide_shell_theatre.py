"""Pearlescent Tide-Shell Theatre: open monumental shell stage, arcaded seating and upper rehearsal loft.
Dry natural candidate: local sparse feet and graded narrow approaches, no ground slab."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_pearlescent_tide_shell_theatre"
CHESTS={
(-19,3,7):("Shell Theatre western prop guild",[(4,"string",4),(13,"emerald",2),(22,"enchanted_book",1)]),
(19,3,7):("Shell Theatre eastern patrons",[(4,"gold_ingot",3),(13,"lapis_lazuli",3),(22,"enchanted_book",1)]),
(0,15,-9):("Shell Theatre high rehearsal scores",[(4,"paper",3),(13,"book",2),(22,"enchanted_book",1)]),
(0,3,-13):("Shell Theatre hidden stage archive",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def pearlescent_tide_shell_theatre():
    v=Voxels(radius=65,low=-3,high=87)
    # central narrow approach and discrete shell support feet
    v.box(-1,0,15,1,0,22,CUT)
    for x,z in ((-9,-9),(9,-9),(-9,3),(9,3)):
        v.box(x-1,0,z-1,x+1,1,z+1,STONE);pillar(v,x,z,2,14,COLUMN,TEAL)
    # elevated open shell floor and twelve irregular radial ribs, actual roof not a solid mass
    v.box(-11,2,-14,11,2,7,CUT)
    for x in range(-23,24):
        for y in range(7,38):
            d=(x/23)**2+((y-9)/29)**2
            if .78<=d<=1.05 and y>=8:
                z=-13+round(abs(x/23)*4)+round((y-9)/28*4)
                v.box(x,y,z-1,x,y,z+1,IVORY if (x+y)%5 else CUT)
    # pearl-enamel fluted shell surface, stepped wavering edges and gold ribs
    for i in range(-6,7):
        a=(i/6)*math.pi/2
        prev=(round(19*math.sin(a)),8+round(4*(1-abs(i)/6)),-12)
        for t in range(1,21):
            y=8+round(29*t/20);r=23*math.sqrt(max(.035,1-((y-9)/29)**2))
            x=round(r*math.sin(a));z=-13+round(abs(x)/23*4)+round((y-9)/28*4)
            q=(x,y,z);v.line(prev,q,CUT,1)
            if t%3==0:v.set(x,y,z+1,GOLD)
            prev=q
    # Recessed pearlescent shell veins, scalloped gold edge and sea-glass inlays.
    for i in range(-5,6):
        a=(i/5)*math.pi/2
        prev=None
        for t in range(1,19):
            y=9+round(28*t/18);r=23*math.sqrt(max(.035,1-((y-9)/29)**2))
            x=round(r*math.sin(a));z=-13+round(abs(x)/23*4)+round((y-9)/28*4)
            q=(x,y,z+1)
            if prev:v.line(prev,q,CUT,1)
            v.box(x-1,y,z+1,x+1,y,z+1,TEAL if t%5==0 else IVORY)
            if t%5==0:v.set(x,y+1,z+2,GOLD)
            prev=q
    # shell cheek pillars physically brace the broad roof
    for side in (-1,1):
        cx=side*20
        v.box(cx-1,0,-12,cx+1,1,-10,STONE);pillar(v,cx,-11,2,17,COLUMN,TEAL)
        v.line((cx,14,-11),(side*13,28,-10),IVORY,1)
        v.box(cx-2,17,-12,cx+2,18,-10,CUT)
        for y in (5,10,14):v.box(cx-2,y,-12,cx+2,y,-10,GOLD)
    # separate flank prop & patron halls with deep arcades on narrow stone footings
    for side in (-1,1):
        cx=side*20
        for z in (2,11):
            v.box(cx-1,0,z-1,cx+1,1,z+1,STONE);pillar(v,cx,z,2,13,COLUMN,COPPER)
        v.box(cx-7,2,0,cx+7,2,13,CUT);v.box(cx-7,3,0,cx+7,11,13,STONE)
        v.box(cx-6,3,1,cx+6,10,12,AIR);v.box(cx-4,3,13,cx+4,8,14,AIR)
        for x in (cx-6,cx-2,cx+2,cx+6):pillar(v,x,13,3,12,COLUMN,GOLD)
        for y in range(12,21):
            r=max(0,7-(y-12))
            v.box(cx-r,y,-1,cx+r,y,14,TEAL if side>0 else COPPER)
            if r>2:v.box(cx-r+1,y,0,cx+r-1,y,13,AIR)
        for z in (3,10):
            v.box(cx-5,3,z,cx-3,3,z+2,WOOD);v.set(cx-4,4,z+1,LIGHT)
            v.box(cx+5,3,z,cx+6,6,z+2,BOOK)
        for z in (2,7,12):
            x=cx+side*7
            v.box(x,5,z-1,x,8,z+1,ICE);v.box(x+side,4,z-2,x+side,4,z+2,CUT)
            v.box(x+side,9,z-2,x+side,9,z+2,CUT)
            for dz in (-2,2):pillar(v,x+side,z+dz,3,11,COLUMN,GOLD)
        v.box(min(cx,0),2,7,max(cx,0),2,9,CUT);v.box(min(cx,0),3,7,max(cx,0),5,9,AIR)
    # curved audience terraces, open to air and not a giant artificial foundation
    for i in range(5):
        y=2+i;r=12+2*i
        for x in range(-r,r+1):
            for z in range(2,r+3):
                d=math.sqrt(x*x+(z-2)**2)
                if r-1<=d<=r+1 and z>=4:v.set(x,y,z,CUT if i%2 else IVORY)
        for x in (-r+2,r-2):
            z=4+i*2
            if i in (0,2,4):v.box(x-1,0,z-1,x+1,1,z+1,STONE);v.column(x,z,2,y,COLUMN)
    # narrow central stone stair climbs between seating tiers
    supported_stair(v,0,18,0,11,0,2,3,CUT)
    v.box(-1,2,7,1,2,11,CUT);v.box(-1,3,7,1,5,11,AIR)
    # rear raised rehearsal loft and genuine stairs confined to the shell
    v.box(-7,14,-13,7,14,-3,CUT);v.box(-7,15,-13,7,19,-3,AIR)
    for x in (-6,6):
        v.box(x-1,15,-12,x+1,15,-9,WOOD);v.set(x,16,-10,LIGHT)
        v.box(x,15,-6,x,18,-4,BOOK)
    supported_stair(v,-6,6,-6,-6,2,14,3,CUT)
    v.box(-7,14,-7,-5,14,-6,CUT);v.box(-7,15,-7,-5,17,-6,AIR)
    # hidden archive within rear stage wall, actual secret side alcove
    v.box(-6,2,-15,6,2,-9,CUT);v.box(-6,3,-15,6,7,-9,AIR)
    v.box(-4,3,-14,4,8,-14,STONE);v.box(-2,3,-14,2,6,-14,AIR)
    for x in (-5,5):v.box(x,3,-13,x,6,-10,BOOK);v.set(x,7,-12,LIGHT)
    v.box(-20,2,7,20,2,9,CUT);v.box(-20,3,7,20,5,9,AIR)
    for x in (-18,18):v.column(x,5,2,5,COLUMN)
    v.box(-6,16,-6,-6,18,-4,AIR)
    v.box(-5,15,-9,-5,18,-7,BOOK);v.set(-5,19,-8,LIGHT)
    v.goal('theatre arrival',0,1,21);v.goal('west prop guild',-20,3,10);v.goal('east patron room',20,3,10);v.goal('central stage',0,3,0);v.goal('upper rehearsal loft',0,15,-6);v.goal('hidden stage archive',0,3,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
