"""Ivory Elephant Processional Palace: sculptural sandstone elephant over an inhabited sanctuary."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_ivory_elephant_palace"
CHESTS={
(-23,1,5):("Elephant western artisan",[(4,"copper_ingot",3),(13,"gold_ingot",2),(22,"emerald",1)]),
(23,1,5):("Elephant eastern offerings",[(4,"amethyst_shard",3),(13,"bread",2),(22,"enchanted_book",1)]),
(0,20,2):("Elephant ceremonial howdah",[(4,"gold_ingot",3),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,-7,-13):("Elephant royal burial",[(4,"echo_shard",2),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def ivory_elephant_palace():
    v=Voxels(radius=65,low=-18,high=87)
    for x in range(-43,44):
        for z in range(-40,40):
            if (x/43)**2+(z/40)**2<1+.08*math.sin(x*.71+z*.43):
                v.box(x,-5,z,x,0,z,SAND if (x+z)%6 else STONE)
    # four colossal carved legs support the hollow belly
    for cx in (-12,12):
        for cz in (-11,13):
            for y in range(1,21):
                rr=5 if y<5 else 4 if y<15 else 5
                v.octagon(cx,cz,y,y,rr,SAND)
                if y in (3,7,15,19):v.octagon(cx,cz,y,y,rr+1,CUT)
            for x in range(cx-3,cx+4,3):v.box(x,1,cz-5,x+1,3,cz-5,IVORY)
    for y in range(16,44):
        rx=max(3,round(19*math.sqrt(max(.05,1-((y-28)/15)**2))))
        rz=max(4,round(23*math.sqrt(max(.05,1-((y-28)/15)**2))))
        for x in range(-rx,rx+1):
            for z in range(-rz,rz+1):
                d=(x/rx)**2+(z/rz)**2
                if .72<d<=1.05 or y in (16,43):v.set(x,y,z,SAND if (x+y+z)%6 else IVORY)
    # head and broad carved flaring ears, trunk follows a curved S
    for x in range(-15,16):
        for y in range(24,44):
            for z in range(-33,-13):
                if (x/14)**2+((y-34)/10)**2+((z+23)/12)**2<=1.05:v.set(x,y,z,SAND)
    for side in (-1,1):
        for y in range(23,42):
            for x in range(10,25):
                if ((x-15)/10)**2+((y-32)/10)**2<=1:
                    v.box(side*x,y,-21+round((x-10)/3),side*x,y,-19+round((x-10)/3),CUT if (x+y)%5 else IVORY)
        v.box(side*10,34,-32,side*12,36,-30,DARK);v.set(side*11,35,-33,GOLD)
        p=(side*9,27,-29)
        for t in range(1,13):
            q=(side*(9+t//3),27-t//2+round(t*t/45),-29-t);v.line(p,q,IVORY,1);p=q
    p=(0,30,-32)
    for i in range(1,22):
        q=(0,30-i,-32-round(7*math.sin(i*math.pi/25)))
        r=4 if i<9 else 3 if i<16 else 2
        v.line(p,q,SAND,r);v.box(-r,q[1],q[2]-r,r,q[1],q[2]+r,CUT if i%5==0 else SAND);p=q
    v.box(-3,8,-39,3,10,-30,IVORY);v.box(-3,1,-33,3,8,-31,SAND)
    # great patterned saddle blanket and gold rail of a ceremonial howdah
    for side in (-1,1):
        for y in range(26,41):
            x=side*max(9,round(19*math.sqrt(max(.05,1-((y-28)/15)**2))))
            v.box(x,y,-14,x,y,15,'red_terracotta' if y%5 else GOLD)
            for z in range(-13,15,5):v.set(x+side,y,z,TEAL if (z+y)%3 else IVORY);v.set(x,y,z,GOLD)
    v.box(-9,38,-11,9,43,11,SAND);v.box(-14,43,-12,14,44,12,BRICK)
    for x in (-12,12):
        for z in (-10,10):pillar(v,x,z,45,58,COLUMN,GOLD)
    v.box(-13,58,-11,13,58,11,CUT)
    for y in range(59,73):
        r=max(1,round(13*math.cos((y-59)*math.pi/29)))
        v.octagon(0,0,y,y,r,TEAL if y%4 else CUT,max(0,r-3))
    v.octagon(0,0,69,73,3,CUT);finial(v,0,0,73,GOLD)
    # accessible belly gallery, processional lower hall, flank workshops
    v.box(-10,19,-13,10,25,15,AIR);v.box(-10,19,-13,10,19,15,CUT)
    for x in (-10,10):
        for z in (-9,-2,7,13):
            pillar(v,x,z,20,25,COLUMN,GOLD)
            v.box(x+(-1 if x>0 else 0),20,z,x+(0 if x>0 else 1),20,z+2,WOOD)
    v.box(-5,0,-13,5,0,28,CUT);v.box(-5,1,-13,5,5,28,AIR)
    for side in (-1,1):
        cx=side*25
        v.box(cx-8,0,-5,cx+8,8,14,SAND);v.box(cx-7,1,-4,cx+7,7,13,AIR)
        v.box(cx-4,1,14,cx+4,5,14,AIR);v.box(cx-8,9,-6,cx+8,9,15,CUT)
        for dx in (-7,-3,3,7):pillar(v,cx+dx,14,1,9,COLUMN,BRICK)
        for y in range(10,16):v.box(cx-(8-y+10),y,-5,cx+(8-y+10),y,14,BRICK if y%3 else CUT)
        v.box(cx-2,16,-6,cx+2,16,15,GOLD)
        for z in (-2,7):
            v.box(cx-6,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,3,z+2,BOOK)
        v.box(min(cx,0),0,17,max(cx,0),0,20,CUT)
    supported_stair(v,-6,28,-6,9,0,19,3,CUT)
    v.box(-7,1,29,-5,3,30,AIR);v.box(-7,19,8,-5,19,9,CUT);v.box(-7,20,8,-5,22,9,AIR)
    # graded interior ascent leads from the belly gallery to the royal saddle canopy
    supported_stair(v,-3,13,-3,-12,19,44,3,CUT)
    v.box(-4,44,-13,-2,44,-12,CUT);v.box(-4,45,-13,-2,47,-12,AIR)
    v.box(-4,45,-3,4,45,2,WOOD);v.set(0,46,-1,GOLD)
    for x in (-9,9):
        v.box(x-1,45,-6,x+1,45,-4,WOOD);v.set(x,46,-5,LIGHT)
    v.box(-10,-9,-18,10,-1,-5,DARK);v.box(-9,-7,-17,9,-2,-6,AIR);v.box(-9,-8,-17,9,-8,-6,CUT)
    supported_stair(v,7,1,7,-10,0,-8,3,CUT)
    for x in (-8,8):v.box(x,-7,-16,x,-4,-10,BOOK);v.set(x,-3,-13,LIGHT)
    v.goal('processional avenue',0,1,23);v.goal('west artisan workshop',-25,1,10);v.goal('east offering room',25,1,10);v.goal('belly gallery',0,20,7);v.goal('burial archive',0,-7,-11);v.goal('royal howdah canopy',0,45,6)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
