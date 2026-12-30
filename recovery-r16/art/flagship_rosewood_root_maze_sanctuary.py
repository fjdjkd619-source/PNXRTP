"""Rosewood Root-Maze Sanctuary: ancient inhabited rosewood trunk and immense
root labyrinth, curved living arches, raised temple and concealed root vault."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_rosewood_root_maze_sanctuary'
CHESTS={
 (-26,1,-7):('Rosewood herbalists reserve',[(4,'apple',4),(13,'bread',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The root keeper equipment',[(4,'stick',5),(13,'iron_ingot',3),(22,'spyglass',1)]),
 (0,15,4):('The high rosewood offering',[(4,'emerald',4),(13,'amethyst_shard',4),(22,'enchanted_book',1)]),
 (5,-7,-13):('The concealed root spirit',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def rosewood_root_maze_sanctuary():
    v=Voxels(radius=65,low=-12,high=87)
    # Irregular organic root mass and carved living trunk sanctuary.
    v.octagon(0,0,-2,0,28,MOSS);v.box(-6,0,24,6,0,43,CUT)
    for y in range(1,63):
        r=max(7,round(16-8*y/63));cx=round(2*math.sin(y*.08));cz=round(2*math.cos(y*.11))
        v.octagon(cx,cz,y,y,r,LOG,max(0,r-3))
        v.octagon(cx,cz,y,y,r-4,AIR)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.box(x-1,y,z-1,x+1,y,z+1,WOOD if k%2 else LOG)
    # Eight distinct living roots rise around the site and create
    # walkable roofed root galleries rather than identical rectangular halls.
    for k in range(8):
        a=k*math.tau/8
        for t in range(31):
            d=10+t;cx=round(d*math.cos(a));cz=round(d*math.sin(a));y=max(0,round(17*(1-t/31)**1.5))
            w=max(2,5-t//9)
            v.disk(cx,cz,0,0,w,MOSS);v.disk(cx,cz,1,max(1,y),w,LOG)
            if t%6==0:v.disk(cx,cz,y,y,w+1,GARDEN)
    # Actual hollow side root huts carved and furnished in different
    # functional rooms; their timber frames support the branching trunk.
    for side in (-1,1):
        cx=side*26
        v.octagon(cx,-7,0,0,13,CUT)
        v.octagon(cx,-7,1,13,12,LOG,10);v.octagon(cx,-7,1,12,9,AIR)
        v.box(min(side*12,cx),1,-10,max(side*12,cx),6,-3,AIR)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(11*math.cos(a));z=-7+round(11*math.sin(a))
            pillar(v,x,z,1,13,LOG,COPPER)
            v.box(x-1,4,z-1,x+1,9,z+1,GLASS)
            v.box(x-2,3,z-2,x+2,3,z+2,CUT)
        for y in range(14,26):
            r=max(1,round(13*(1-(y-14)/12)**.7))
            v.octagon(cx,-7,y,y,r,WOOD,max(0,r-2))
            if y%3==0:v.octagon(cx,-7,y,y,r+1,LOG,r)
        v.disk(cx,-7,24,24,5,WOOD);v.column(cx,-7,24,27,LOG);v.disk(cx,-7,27,29,4,LEAF2)
        for z in (-12,-4,2):
            v.box(cx-6,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,LEAF2 if side<0 else BOOK)
    # Huge irregular branching crown: several non-identical organic
    # canopies, supporting sculpted root arch and hanging floral details.
    for cx,cz,y,r in ((-21,-4,52,15),(16,-14,57,17),(5,18,55,14),(-12,19,45,11),(0,-5,65,16)):
        v.line((0,35,0),(cx,y,cz),LOG,2)
        for yy in range(y-5,y+7):
            rr=max(2,round(r*math.sqrt(max(.03,1-((yy-y)/7)**2))))
            v.disk(cx,cz,yy,yy,rr,LEAF2 if yy%3 else LEAF)
            if yy%3==0:
                for j in range(5):
                    a=j*math.tau/5;xx=cx+round(rr*.7*math.cos(a));zz=cz+round(rr*.7*math.sin(a));v.disk(xx,zz,yy-1,yy+1,max(2,rr//3),LEAF2)
        for dx,dz in ((r//2,0),(-r//2,0),(0,r//2),(0,-r//2)):
            v.column(cx+dx,cz+dz,y-7,y-3,LOG);v.set(cx+dx,y-8,cz+dz,FLOWER)
    # Smaller asymmetrical twig crowns and raised carved bark-window bays
    # interrupt the plain trunk front and connect rooted boughs visibly.
    for cx,cz,y,r in ((-29,3,44,7),(28,8,47,9),(-7,29,44,8),(20,-24,49,6)):
        v.line((0,35,0),(cx,y,cz),LOG,1);v.disk(cx,cz,y-2,y+2,r,LEAF2);v.disk(cx,cz,y+3,y+4,r-2,LEAF)
    for x in (-7,7):
        pillar(v,x,15,1,25,LOG,COPPER)
        v.box(x-2,16,14,x+2,20,16,AMETHYST);v.box(x-2,15,15,x+2,15,17,WOOD)
        v.box(x-2,21,15,x+2,22,17,WOOD)
    # Root temple loft and entry arch; carved sanctuary paths.
    v.box(-10,14,-10,10,14,10,CUT)
    supported_stair(v,-9,12,-9,-5,0,14,3,IVORY)
    v.box(-4,15,-8,4,15,-6,WOOD);v.set(0,16,-7,AMETHYST)
    v.box(-7,15,4,-5,15,6,WOOD);v.set(-6,16,5,BOOK)
    v.box(-5,1,10,5,7,28,AIR)
    arch(v,0,1,14,6,11,2,LOG,GOLD);v.box(-4,1,12,4,8,43,AIR)
    # Secret root archive below the ancient trunk.
    v.box(-11,-9,-20,11,-1,-5,DARK);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.box(-5,7,21,-5,8,23,LOG);v.box(5,7,21,5,8,23,LOG)
    v.box(-6,0,-12,6,0,43,CUT);v.box(-6,1,-12,6,7,43,AIR)
    for side in (-1,1):v.box(min(side*3,side*27),0,-10,max(side*3,side*27),0,-3,CUT);v.box(min(side*3,side*27),1,-10,max(side*3,side*27),6,-3,AIR)
    v.box(-12,0,9,-3,0,14,CUT);v.box(-12,1,9,-3,6,14,AIR)
    supported_stair(v,-9,12,-9,-5,0,14,3,IVORY)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for side in (-1,1):v.box(side*7-1,0,21,side*7+1,0,23,CUT);v.column(side*7,22,1,8,LOG);v.box(min(side*5,side*7),8,21,max(side*5,side*7),8,23,LOG)
    v.box(-10,14,-10,10,14,10,CUT);v.box(-10,15,-10,10,18,10,AIR)
    v.box(-4,15,-8,4,15,-6,WOOD);v.set(0,16,-7,AMETHYST)
    supported_stair(v,-9,12,-9,-5,0,14,3,IVORY)
    v.box(-8,14,-7,-5,14,-3,CUT);v.box(-8,15,-7,-5,18,-3,AIR)
    v.goal('rosewood gate',0,1,40);v.goal('west herbal chamber',-26,1,-4);v.goal('east rootkeeper room',26,1,-4);v.goal('elevated root temple',0,15,2);v.goal('concealed root archive',0,-7,-11)
    # Two distinct inhabited bough sanctuaries turn the colossal tree
    # into a genuinely layered living complex. The western herbal
    # home rests on spreading roots, east is an elevated open shrine.
    v.line((-8,7,9),(-30,11,16),LOG,3)
    v.octagon(-29,17,11,14,10,LOG);v.octagon(-29,17,14,14,10,WOOD)
    v.box(-36,15,13,-24,23,22,LOG);v.box(-35,15,14,-25,22,21,AIR)
    v.box(-24,15,15,-23,19,19,AIR)
    for x in (-36,-30,-24):
        pillar(v,x,22,15,24,LOG,COPPER)
        v.box(x-1,18,23,x+1,21,23,GLASS)
        v.box(x-2,17,23,x+2,17,24,WOOD)
        v.box(x-2,22,23,x+2,23,23,IVORY)
    for x in range(-38,-22):
        y=25+round(7*(1-abs(x+30)/8));v.box(x,y-2,12,x,y,23,WOOD)
        if x%4==0:v.box(x,y+1,12,x,y+1,23,LEAF2)
    v.box(-33,15,20,-28,15,21,WOOD);v.set(-31,16,20,BOOK)
    v.box(-35,15,14,-33,15,16,GARDEN);v.set(-34,16,15,LEAF2)
    # Continuous supported diagonal branch promenade from the old temple.
    for i in range(0,20):
        x=-10-i;z=7+round(i*10/19)
        v.box(x-1,13,z-2,x+1,14,z+2,LOG)
        v.box(x-1,14,z-1,x+1,14,z+1,WOOD)
        v.box(x-1,15,z-1,x+1,17,z+1,AIR)
    v.box(-29,14,15,-23,14,19,CUT);v.box(-29,15,15,-23,17,19,AIR)
    # Raised eastern arboreal shrine: deep relief petal arches,
    # open ritual altar and independent staggered canopy.
    v.line((12,12,5),(26,18,18),LOG,3)
    v.octagon(27,18,18,21,9,LOG);v.octagon(27,18,21,21,9,WOOD)
    for x in (21,33):
        for z in (12,24):pillar(v,x,z,22,31,LOG,COPPER)
    for z in (12,24):arch(v,27,22,z,6,9,2,IVORY,COPPER)
    v.box(20,32,11,34,32,25,WOOD)
    for y in range(33,43):
        r=max(1,7-(y-33)//2);v.octagon(27,18,y-1,y,r,LEAF2,max(0,r-2))
    finial(v,27,18,43,GOLD)
    v.box(25,22,22,29,22,23,CUT);v.set(27,23,22,AMETHYST)
    for x,z in ((22,15),(32,15)):
        v.box(x-1,22,z-1,x+1,22,z+1,GARDEN);v.set(x,23,z,FLOWER)
    v.box(8,14,7,10,14,9,CUT);v.box(8,15,7,10,17,9,AIR)
    supported_stair(v,10,8,17,8,14,21,3,WOOD)
    v.box(16,21,8,18,21,18,WOOD);v.box(16,22,8,18,24,18,AIR)
    v.box(17,21,17,23,21,20,WOOD);v.box(17,22,17,23,24,20,AIR)
    supported_stair(v,10,8,17,8,14,21,3,WOOD)
    # Additional organic bark ribs and hanging foliage at varying
    # heights, structurally attached to the existing crown and new boughs.
    for x,z,h in ((-26,15,34),(28,19,45),(-17,-18,42),(19,-14,49)):
        v.line((round(x*.5),h-10,round(z*.5)),(x,h,z),LOG,2)
        for yy in range(h-2,h+4):
            r=max(2,7-abs(yy-h));v.disk(x,z,yy,yy,r,LEAF2 if yy%2 else LEAF)
        v.column(x,z,h-7,h-2,LOG);v.set(x,h-8,z,FLOWER)
    supported_stair(v,-9,12,-9,-5,0,14,3,IVORY)
    v.box(-8,14,-7,-5,14,-3,CUT);v.box(-8,15,-7,-5,18,-3,AIR)
    supported_stair(v,-9,12,-9,-5,0,14,3,IVORY)
    v.goal('West elevated herbal dwelling',-30,15,18)
    v.goal('East upper living ritual bough',27,22,18)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
