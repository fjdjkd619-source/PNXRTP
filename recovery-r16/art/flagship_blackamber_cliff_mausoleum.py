"""Blackamber Cliff Mausoleum: ancient funerary architecture carved into a
jagged rock face, actual three deep ceremonial levels, terraces and secret tomb."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_blackamber_cliff_mausoleum'
CHESTS={
 (-26,1,-7):('The west memorial offering',[(4,'gold_ingot',4),(13,'bone',5),(22,'enchanted_book',1)]),
 (26,1,-7):('The mason of black amber',[(4,'iron_ingot',4),(13,'coal',3),(22,'spyglass',1)]),
 (0,15,-8):('The high ancestor register',[(4,'paper',5),(13,'emerald',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The buried amber oath',[(4,'bone',4),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def blackamber_cliff_mausoleum():
    v=Voxels(radius=61,low=-12,high=69)
    # Asymmetric natural-looking rocky volumes with varied ridges and
    # local buttress roots, explicitly carved interior halls through cliff.
    for cx,cz,r,high,phase in ((-27,-9,20,36,.4),(1,-14,24,51,2.1),(26,-6,19,30,4.2)):
        for y in range(-4,high+1):
            t=(y+4)/(high+4)
            rr=max(5,round(r*(1-.5*t)))
            xx=cx+round(3*math.sin(phase+t*4));zz=cz+round(3*math.cos(phase+t*5))
            v.octagon(xx,zz,y,y,rr,BASALT if y%5 else ANDESITE)
            for k in range(7):
                a=k*math.tau/7+phase;x=xx+round((rr-1)*math.cos(a));z=zz+round((rr-1)*math.sin(a))
                v.set(x,y,z,SLATE if k%2 else MOSS)
    # Jagged spires and mineral striations interrupt the basic rock masses.
    # Each projection has a physical root into the original cliff.
    for cx,cz,h,r in ((-38,-13,28,5),(-15,-22,43,5),(11,-21,48,6),(34,-12,28,5),(-7,-27,37,4)):
        for y in range(-4,h+1):
            rr=max(1,r-(y+4)*r//(h+5));x=cx+round(2*math.sin(y*.19));z=cz
            v.octagon(x,z,y,y,rr,ANDESITE if y%4==0 else BASALT)
            if y%7==0:v.set(x+rr,y,z,SLATE)
    # Grand front cliff terrace and three actual rooms carved into rock.
    v.box(-43,0,-13,43,0,20,CUT)
    v.box(-34,1,-17,-17,13,9,AIR);v.box(17,1,-17,34,13,9,AIR)
    v.box(-14,1,-25,14,20,7,AIR)
    # Central rock-cut colossal mask of a funerary guardian, visible
    # crystalline eyes, deep sculptural nose and layered amber collar.
    v.box(-14,21,5,14,40,9,SLATE)
    v.box(-11,24,9,11,35,12,DARK)
    for side in (-1,1):
        x=side*6
        v.box(x-3,33,12,x+3,35,14,GOLD)
        v.box(x-2,34,14,x+2,35,15,AMETHYST)
        v.set(x,35,16,LIGHT)
        v.box(x-3,36,13,x+3,38,14,COPPER)
        v.line((side*12,24,10),(side*15,41,7),COPPER,2)
    v.box(-2,28,12,2,34,15,BASALT);v.box(-1,27,15,1,29,17,GOLD)
    v.box(-5,25,11,5,26,15,COPPER)
    for dx in range(-12,13,3):
        v.box(dx,22,10,dx+1,23,12,GOLD)
    # Tall black-amber mineral veins and layered collar reliefs support
    # the giant guardian face and articulate its rocky background.
    for side in (-1,1):
        for k in range(8):
            x=side*(11+k);y=25+k*2
            v.box(x-1,y,9,x+1,y+1,11,SLATE)
            if k%2==0:v.set(x,y+1,12,AMETHYST)
        for z in (5,8):
            v.box(side*14-2,21,z,side*14+2,22,z+3,COPPER)
    # Carved porch with deep pylons, three contrasting tomb porticos.
    for cx in (-26,0,26):
        for x in (cx-8,cx+8):
            pillar(v,x,10,1,15,COLUMN,COPPER)
            v.box(x-2,15,8,x+2,16,12,GOLD)
        arch(v,cx,1,11,6,12,3,SLATE,GOLD)
        v.box(cx-4,1,8,cx+4,7,17,AIR)
        v.box(cx-10,17,9,cx+10,18,14,CUT)
        for x in range(cx-8,cx+9,4):v.set(x,19,13,AMETHYST)
    for x in (-34,-19,19,34):
        for z in (-14,-4,5):pillar(v,x,z,1,13,COLUMN,TEAL)
    # Middle carved gallery with stair on the west wall, open high
    # ancestor archive and separate carved balustrade facing the terrace.
    v.box(-14,14,-25,14,14,8,CUT);v.box(-14,15,-25,14,25,6,AIR)
    supported_stair(v,-12,6,-12,-12,0,14,3,CUT)
    for x in (-10,10):
        for z in (-20,-11,-3):
            v.box(x-1,15,z-1,x+1,19,z+1,BOOK);v.set(x,20,z,GOLD)
    v.box(-4,15,-20,4,15,-17,WOOD);v.set(0,16,-19,AMETHYST)
    v.box(-9,14,7,9,14,12,CUT)
    for x in range(-8,9,4):v.set(x,15,12,GOLD)
    # Distinct ritual halls and shelves of carved stone sarcophagi.
    for side in (-1,1):
        cx=side*26
        for z in (-13,-4,5):
            v.box(cx-4,1,z-2,cx+4,1,z+2,SLATE)
            v.box(cx-3,2,z-1,cx+3,3,z+1,COPPER if side<0 else DARK)
            v.set(cx,4,z,AMETHYST)
        v.box(cx-6,1,-16,cx+6,1,-14,WOOD);v.set(cx,2,-15,BOOK)
    # Lower secret tomb connected by a genuine stair from the terrace.
    v.box(-12,-10,-22,12,-1,-5,DARK);v.box(-11,-7,-21,11,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-8,8):
        v.box(x-1,-7,-19,x+1,-4,-17,BOOK)
        v.box(x-1,-7,-11,x+1,-7,-9,CUT);v.set(x,-6,-10,AMETHYST)
    v.box(-3,-7,-19,3,-7,-15,SLATE);v.box(-2,-6,-18,2,-6,-16,GOLD)
    # Paved winding terrace with dry lamp stations and small gardens.
    v.box(-5,0,17,5,0,30,CUT)
    for x in (-31,-15,15,31):
        v.octagon(x,18,0,0,4,GARDEN);v.column(x,18,1,5,LOG)
        v.disk(x,18,5,6,3,LEAF2);v.set(x,7,18,FLOWER)
    v.goal('mausoleum approach',0,1,28);v.goal('west memorial room',-20,1,-9);v.goal('east mason hall',20,1,-9);v.goal('middle archive',0,15,-6);v.goal('hidden tomb',0,-7,-12)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
