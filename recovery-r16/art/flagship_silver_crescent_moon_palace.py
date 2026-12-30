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
    # True upper crescent promenades: each wing is occupied by a
    # different purpose, reached from the existing royal floor via
    # high attached colonnades. No artificial flying platform.
    for side in (-1,1):
        cx=side*26
        v.box(min(side*13,cx),13,-23,max(side*13,cx),14,-17,CUT)
        for x in range(min(side*14,cx),max(side*14,cx)+1,4):
            for z in (-22,-18):
                v.line((x,7,z),(x,13,z),COLUMN,1)
                pillar(v,x,z,15,20,COLUMN,TEAL)
                v.box(x-1,20,z-1,x+1,21,z+1,IVORY)
        v.box(min(side*13,cx),14,-21,max(side*13,cx),14,-19,CUT)
        v.box(min(side*13,cx),15,-21,max(side*13,cx),18,-19,AIR)
        v.box(cx-7,14,-23,cx+7,14,-9,CUT)
        v.box(cx-7,15,-23,cx+7,23,-9,IVORY)
        v.box(cx-6,15,-22,cx+6,22,-10,AIR)
        v.box(cx-side*7-1,15,-22,cx-side*7+1,19,-18,AIR)
        for z in (-21,-16,-11):
            x=cx+side*7
            pillar(v,x,z,15,24,COLUMN,TEAL)
            v.box(x,18,z-1,x,22,z+1,ICE)
            v.box(x+side,17,z-2,x+side,17,z+2,GOLD)
            v.box(x+side,23,z-2,x+side,24,z+2,CUT)
        if side<0:
            for x in range(cx-8,cx+9):
                yy=25+round(8*(1-abs(x-cx)/8));v.box(x,yy-2,-24,x,yy,-8,BLUE)
                if x%4==0:v.box(x,yy+1,-24,x,yy+1,-23,GOLD)
            v.box(cx-5,15,-21,cx-3,18,-20,BOOK);v.box(cx+3,15,-12,cx+5,15,-11,WOOD);v.set(cx+4,16,-12,LANTERN)
        else:
            for y in range(25,36):
                rr=max(1,8-(y-25)//2);v.octagon(cx,-16,y-1,y,rr,TEAL,max(0,rr-2))
            finial(v,cx,-16,36,AMETHYST)
            v.box(cx-5,15,-21,cx-3,15,-17,WOOD);v.set(cx-4,16,-19,LIGHT)
            v.box(cx+3,15,-12,cx+5,15,-11,WOOD)
    # Crescent garden pavilions frame the front moon road. West is a
    # square diplomatic loggia, east a delicate curved music kiosk.
    for cx,m in ((-16,BLUE),(16,COPPER)):
        v.box(cx-6,-1,18,cx+6,0,29,CUT)
        for x in (cx-5,cx+5):
            for z in (19,28):pillar(v,x,z,1,7,COLUMN,GOLD)
        for z in (19,28):arch(v,cx,1,z,5,6,2,IVORY,m)
        v.box(cx-6,8,18,cx+6,8,29,CUT)
        if cx<0:
            for x in range(cx-7,cx+8):
                yy=9+round(5*(1-abs(x-cx)/7));v.box(x,yy-1,17,x,yy,30,BLUE)
        else:
            for y in range(9,18):
                rr=max(1,6-(y-9)//2);v.octagon(cx,24,y-1,y,rr,COPPER,max(0,rr-2))
            finial(v,cx,24,18,GOLD)
        v.box(cx-3,1,26,cx+3,1,27,WOOD);v.set(cx,2,26,LANTERN)
        v.box(min(cx,0),0,22,max(cx,0),0,24,CUT);v.box(min(cx,0),1,22,max(cx,0),3,24,AIR)
    # The upper arc is visually articulated in depth with alternating
    # radial supports, recessed pier caps, gilded cornice and finials.
    for k in range(14):
        a=math.pi+math.pi*k/13;x=round(37*math.cos(a));z=-3+round(37*math.sin(a))
        xx=round(39*math.cos(a));zz=-3+round(39*math.sin(a))
        v.line((xx,0,zz),(x,14,z),CUT,1)
        v.box(xx-1,15,zz-1,xx+1,17,zz+1,IVORY)
        v.box(x-2,20,z-2,x+2,21,z+2,GOLD)
        v.set(x,22,z,AMETHYST)
    supported_stair(v,-12,-12,-12,-28,0,14,3,IVORY)
    v.goal('West upper diplomatic archives',-26,15,-16)
    v.goal('East upper chamber musicians',26,15,-16)
    v.goal('West moon garden reception',-16,1,23)
    v.goal('East moon garden music kiosk',16,1,23)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
