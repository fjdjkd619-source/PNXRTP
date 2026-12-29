"""Silver Crescent Moon Palace: a large crescent-shaped inhabited palace
with curved galleries, moon-shaped gardens, distinct wings and a hidden crypt."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_silver_crescent_moon_palace'
CHESTS={
 (-29,1,7):('The west crescent ambassador',[(4,'emerald',4),(13,'paper',5),(22,'enchanted_book',1)]),
 (29,1,7):('The east moon musician',[(4,'gold_ingot',4),(13,'bread',3),(22,'spyglass',1)]),
 (0,15,-26):('The moon court seal',[(4,'amethyst_shard',4),(13,'emerald',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The hidden moon archive',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def silver_crescent_moon_palace():
    v=Voxels(radius=61,low=-10,high=69)
    # Crescent plan is an outer circle carved by an offset inner circle.
    # Three-tier walkable crescent arc and local stone underpinning.
    for x in range(-39,40):
        for z in range(-38,32):
            d=math.hypot(x,z+3);inner=math.hypot(x,z-12)
            if d<=38 and inner>=26:
                v.column(x,z,-2,0,CUT)
                for y in range(1,21):
                    if d>=35 or inner<=28:v.set(x,y,z,IVORY)
                    else:v.set(x,y,z,AIR)
    # Crescent tips terminate in inhabited tall turret volumes. They
    # follow the curved geometry, not an isolated decorative moon.
    for side in (-1,1):
        cx=side*29;cz=7
        v.octagon(cx,cz,0,0,12,CUT)
        v.octagon(cx,cz,1,25,11,IVORY,9);v.octagon(cx,cz,1,24,8,AIR)
        v.box(cx-3,1,cz+8,cx+3,7,cz+12,AIR)
        v.box(cx-5,0,cz+10,cx+5,0,cz+18,CUT)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(10*math.cos(a));z=cz+round(10*math.sin(a))
            pillar(v,x,z,1,25,COLUMN,TEAL)
            v.box(x-1,8,z-1,x+1,17,z+1,ICE)
            v.box(x-2,7,z-2,x+2,7,z+2,GOLD)
        for y in range(26,41):
            r=max(1,round(12*(1-(y-26)/15)**.8))
            v.octagon(cx,cz,y,y,r,BLUE,max(0,r-2))
            if y%3==0:v.octagon(cx,cz,y,y,r+1,IVORY,r)
        v.column(cx,cz,40,44,COLUMN);finial(v,cx,cz,45,AMETHYST)
    # Curved walkable roofs and inner colonnades with grand arch bays.
    for k in range(19):
        a=math.pi+math.pi*k/18
        x=round(34*math.cos(a));z=-3+round(34*math.sin(a))
        pillar(v,x,z,1,20,COLUMN,TEAL)
        v.box(x-1,7,z-1,x+1,13,z+1,ICE)
        v.box(x-2,14,z-2,x+2,15,z+2,GOLD)
    for x in range(-39,40):
        for z in range(-38,32):
            d=math.hypot(x,z+3);inner=math.hypot(x,z-12)
            if d<=38 and inner>=26:
                v.set(x,14,z,CUT)
                v.set(x,21,z,BLUE if (x+z)%4 else IVORY)
    # Curved exterior relief arcade, narrow projecting balconies and
    # contrasting layered stone bands. Outer arc is not a blank cylinder.
    for k in range(16):
        a=math.pi+math.pi*k/15;x=round(37*math.cos(a));z=-3+round(37*math.sin(a))
        pillar(v,x,z,1,20,COLUMN,TEAL)
        v.box(x-1,4,z-1,x+1,6,z+1,BLUE)
        v.box(x-1,9,z-1,x+1,12,z+1,ICE)
        v.box(x-2,8,z-2,x+2,8,z+2,GOLD)
        v.box(x-2,17,z-2,x+2,17,z+2,CUT)
        v.set(x,18,z,AMETHYST)
    # Central moon throne palace, physically connected to curved wing.
    v.box(-16,0,-29,16,0,-9,CUT)
    v.box(-16,1,-29,16,22,-9,IVORY);v.box(-14,1,-27,14,21,-11,AIR)
    v.box(-5,1,-11,5,8,-8,AIR)
    v.box(-15,14,-28,15,14,-10,CUT)
    supported_stair(v,-12,-12,-12,-28,0,14,3,IVORY)
    for x in (-12,12):
        for z in (-25,-19,-13):pillar(v,x,z,1,14,COLUMN,TEAL)
    v.box(-6,15,-25,6,15,-22,WOOD);v.set(0,16,-24,AMETHYST)
    for x in (-8,8):v.box(x-2,15,-20,x+2,15,-18,WOOD);v.set(x,16,-19,BOOK)
    # Grand moon relief over central entrance; open crescent carved from
    # paired offset discs, luminous rims and radial pointed columns.
    for x in range(-10,11):
        for dy in range(-12,13):
            d=math.hypot(x,dy);cut=math.hypot(x-5,dy+1)
            if d<=11 and cut>=8:v.box(x,36+dy,-9,x,36+dy,-6,IVORY if d>9 else AMETHYST)
    v.box(-2,21,-9,2,26,-6,CUT);v.column(0,-8,22,25,GOLD)
    for y in range(23,35):
        r=max(1,round(17*(1-(y-23)/12)**.7))
        v.disk(0,-19,y,y,r,BLUE,max(0,r-3))
        if y%3==0:v.disk(0,-19,y,y,r+1,IVORY,r)
    v.disk(0,-19,35,35,5,CUT);finial(v,0,-19,36,GOLD)
    # Actual public crescent garden and paved crescent-shaped walk.
    v.octagon(0,7,0,0,18,CUT)
    v.box(-6,0,-12,6,0,24,CUT)
    for cx in (-12,12):
        for z in (1,13):
            v.octagon(cx,z,0,0,6,IVORY);v.disk(cx,z,1,1,4,GARDEN)
            v.column(cx,z,2,6,LOG);v.disk(cx,z,6,7,3,LEAF2);v.set(cx,8,z,FLOWER)
    for side in (-1,1):
        v.box(min(side*15,side*29),0,3,max(side*15,side*29),0,11,CUT)
        v.box(min(side*15,side*29),1,3,max(side*15,side*29),6,11,AIR)
        for z in (2,12):
            cx=side*29;v.box(cx-6,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,BOOK if side<0 else GOLD)
    # Quiet lower archive below the palace garden, real sealed dry cellar.
    v.box(-11,-9,-20,11,-1,-5,DARK);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    for side in (-1,1):v.box(side*21-1,-1,22,side*21+1,0,29,CUT);v.box(min(side*21,side*29),-1,22,max(side*21,side*29),0,24,CUT)
    v.box(8,41,-9,10,42,-6,IVORY)
    v.box(-11,14,-28,3,14,-26,CUT);v.box(-11,15,-28,3,18,-26,AIR)
    supported_stair(v,-12,-12,-12,-28,0,14,3,IVORY)
    v.goal('crescent gate',0,1,23);v.goal('west delegation room',-29,1,5);v.goal('east music room',29,1,5);v.goal('upper moon throne',2,15,-26);v.goal('lower archive',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
