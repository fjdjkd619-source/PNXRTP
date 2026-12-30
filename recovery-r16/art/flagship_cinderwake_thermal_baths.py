"""Cinderwake thermal baths: terraced public sanctuary with concealed spring archive.
Authored voxel geometry, not an installed feature. No custom gameplay claim.
"""
from architecture import *
ROOT="fantasy_cinderwake_thermal_baths"
CHESTS={
    (-17,2,1):("Cinderwake Attendant's Cabinet",[(4,"honey_bottle",2),(13,"paper",3),(22,"gold_ingot",1)]),
    (16,5,8):("Cinderwake Pilgrim's Offering",[(4,"amethyst_shard",3),(13,"bread",2),(22,"emerald",1)]),
    (0,-5,9):("Cinderwake Sealed Spring Archive",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def thermal_baths():
    v=Voxels(radius=55,low=-15,high=58)
    # stepped terrain plinth and wall-recessed lower archive
    # irregular geothermal rock terraces, broken old masonry and mineral colour seams
    for yy,r in ((-12,20),(-9,25),(-6,30),(-3,33)):
        v.octagon(0,0,yy,yy+2,r,BASALT if yy<-3 else DARK)
    v.box(-29,-3,-23,29,0,23,DARK)
    v.box(-28,0,-22,28,0,22,ANDESITE)
    for x in range(-27,28):
        for z in range(-21,22):
            if (x*7+z*13)%17==0:v.set(x,0,z,MOSS)
            elif (abs(x)%6 in (0,1) and abs(z)%6 in (0,1)):v.set(x,0,z,IVORY)
    for cx,cz,h in ((-31,-17,4),(-32,5,3),(30,-10,5),(29,19,4)):
        for y in range(-7,h+1):
            v.octagon(cx,cz,y,y,max(2,8-(y+7)//2),BASALT if y<h else MOSS)
        v.column(cx,cz,h+1,h+5,LOG);v.disk(cx,cz,h+5,h+6,3,LEAF2)
    v.box(-10,-8,-8,10,-4,15,SLATE)
    v.box(-8,-5,-6,8,-2,13,AIR)
    v.box(-8,-6,-6,8,-6,13,CUT)
    for x in (-7,7):
        for z in (-4,2,8,12):
            pillar(v,x,z,-5,-2,COLUMN,COPPER)
            v.set(x,-2,z,LIGHT)
    for z in (4,7,10):
        v.box(-6,-5,z,-4,-4,z,BOOK)
        v.box(4,-5,z,6,-5,z,WOOD);v.set(5,-4,z,GOLD)
    mosaic(v,0,8,-6,5,CUT,PRISM)
    for z in range(-22,-14):v.box(-1,-8,z,1,round(-6*(z+22)/7),z,STONE)
    stair(v,0,-22,0,-15,0,-6,3,STONE)
    v.box(-2,-6,-15,2,-6,-6,STONE)
    v.box(-2,-5,-15,2,-3,-6,AIR)
    # east hill terrace and covered ramp
    v.box(7,1,-17,27,4,20,STONE)
    v.box(8,4,-16,26,4,19,CUT)
    stair(v,3,-18,11,-18,0,4,3,CUT)
    v.box(10,4,-18,15,4,-16,CUT)
    # central domed hot bath ring, deep masonry and filigree
    v.disk(0,0,1,10,11,CUT,9)
    v.disk(0,0,11,11,12,IVORY,9)
    # high elliptical copper lantern vault with alternating translucent amber panes and carved ribs
    last=12
    for y in range(12,31):
        r=max(2,round(11*math.sqrt(max(.035,1-((y-14)/17)**2))))
        v.disk(0,0,y,y,r,'orange_stained_glass',max(1,r-2))
        if r<last:v.disk(0,0,y,y,last,'orange_stained_glass',r)
        for x,z in circle_points(0,0,r):
            a=math.atan2(z,x)
            if abs(math.sin(a*6))<.32:v.set(x,y,z,COPPER)
            elif (y+round(a*7))%6==0:v.set(x,y,z,IVORY)
        if y in (12,19,25):v.disk(0,0,y,y,r+1,CUT,r)
        last=r
    v.disk(0,0,29,31,4,COPPER);v.column(0,0,32,36,GOLD)
    for i,(dx,dz) in enumerate(((0,-10),(10,0),(0,10),(-10,0),(7,-7),(7,7),(-7,7),(-7,-7))):
        pillar(v,dx,dz,1,11,COLUMN,DARK)
        prev=(dx,11,dz)
        for y in range(12,31):
            rr=math.sqrt(max(.05,1-((y-14)/17)**2))
            x=round(dx*rr);z=round(dz*rr)
            q=(x,y,z);v.line(prev,(prev[0],y,prev[2]),IVORY);v.line((prev[0],y,prev[2]),(x,y,prev[2]),IVORY);v.line((x,y,prev[2]),q,IVORY)
            prev=q
        v.line(prev,(prev[0],31,prev[2]),IVORY);v.line((prev[0],31,prev[2]),(0,31,prev[2]),IVORY);v.line((0,31,prev[2]),(0,31,0),IVORY)
    for z in (-10,10):
        arch(v,0,1,z,3,7,2,IVORY,COPPER)
    for x in (-9,9):
        v.box(x-1,4,-3,x+1,8,3,AMETHYST)
        for z in (-3,0,3):v.box(x-1,4,z,x+1,8,z,COLUMN)
        v.box(x-2,3,-4,x+2,3,4,IVORY)
        v.box(x-2,9,-4,x+2,9,4,COPPER)
    # recessed pool, stone base beneath each water cell
    v.disk(0,0,-1,-1,6,PRISM)
    v.disk(0,0,0,0,5,WATER)
    v.disk(0,0,0,0,7,IVORY,6)
    for x,z in ((-7,-3),(-7,3),(7,-3),(7,3)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD)
        v.set(x,2,z,LANTERN)
    # west reception hall: articulated roof, double bay, shelves, counter
    v.box(-26,1,-11,-13,1,10,CUT)
    v.box(-26,2,-11,-13,9,10,STONE)
    v.box(-24,2,-9,-15,8,8,AIR)
    v.box(-18,1,-12,-15,4,-9,AIR)
    for x in (-26,-20,-13):
        for z in (-11,10):pillar(v,x,z,1,10,COLUMN,COPPER)
    for z in range(-8,9,5):
        v.box(-26,4,z-1,-25,7,z+1,ICE)
        v.box(-27,3,z-2,-25,3,z+2,IVORY)
        v.box(-27,8,z-2,-25,8,z+2,COPPER)
    # distinct long timbered reception roof; loft and dormers are functional
    for y in range(10,22):
        rx=max(1,round(8*math.sqrt(max(.03,1-((y-10)/12)**2))))
        v.box(-20-rx,y,-12,-20+rx,y,11,'spruce_planks')
        if rx>2:v.box(-19-rx,y,-11,-21+rx,y,10,AIR)
        v.box(-20-rx,y,-12,-20+rx,y,-12,COPPER)
    v.box(-22,21,-12,-18,22,11,COPPER)
    v.box(-24,10,-8,-16,10,8,WOOD)
    stair(v,-24,8,-24,-4,1,10,width=2,m=WOOD)
    v.box(-25,11,-6,-23,14,-2,AIR)
    v.box(-25,11,-5,-16,13,7,AIR)
    for z in (-5,4):
        v.box(-17,11,z-2,-15,14,z+2,COPPER)
        v.box(-16,12,z-1,-15,13,z+1,ICE)
        v.box(-18,15,z-3,-14,15,z+3,DARK)
    v.goal('reception loft',-21,11,6)
    v.box(-22,2,5,-18,2,7,WOOD)
    v.box(-24,2,-7,-24,5,5,BOOK)
    for z in (-4,3):v.set(-23,2,z,LIGHT)
    # east open cooling pool in the hill terrace, raised pavilion
    v.box(12,4,-5,24,4,6,PRISM)
    v.box(13,5,-4,23,5,5,WATER)
    for x in (12,24):v.box(x,5,-5,x,5,6,IVORY)
    for z in (-5,6):v.box(12,5,z,24,5,z,IVORY)
    for x in (12,18,24):
        for z in (-7,8):pillar(v,x,z,5,13,COLUMN,COPPER)
    for x in range(11,26):
        crown=14+round(5*(1-((x-18)/7)**2))
        v.box(x,crown-1,-8,x,crown,9,CUT if x%3==0 else COPPER)
        v.box(x,crown,-8,x,crown,-7,GOLD)
        v.box(x,crown,8,x,crown,9,GOLD)
    for z in (-7,8):
        for x in (15,21):
            v.box(x,13,z,x,17,z,CUT);v.set(x,12,z,LIGHT)
    # paired small steam chimneys at west, differing heights
    for cx,cz,h in ((-26,15,22),(-19,15,16)):
        v.disk(cx,cz,1,3,3,SLATE)
        v.disk(cx,cz,4,h,2,BRICK,1)
        for y in range(5,h,4):v.disk(cx,cz,y,y,3,COPPER,1)
        v.disk(cx,cz,h+1,h+1,3,CUT,1)
        v.disk(cx,cz,h+2,h+2,2,DARK,1)
    # entry promenade and low garden arcades, distinct furnishing
    for x in (-25,-19,-13,13,19,25):
        if x>0:continue
        pillar(v,x,-18,1,7,COLUMN,COPPER)
    for x in (-22,-16):arch(v,x,1,-18,2,5,1,CUT,GOLD)
    for x in (-24,-18,-12):
        v.box(x-2,1,-15,x+2,1,-13,GARDEN)
        for q in (-1,1):v.set(x+q,2,-14,LEAF2)
    # Recessed plinth panels and projecting stepped cornice, with actual
    # sculptural spring emblems instead of a bare rectangular foundation.
    for z in (-23,23):
        v.box(-29,-2,z,29,-2,z,CUT)
        for cx in (-23,-14,14,23):
            v.box(cx-3,-3,z,cx+3,-1,z,SLATE)
            v.set(cx,-2,z,AMETHYST)
            for x in (cx-2,cx+2):v.set(x,-2,z,COPPER)
    # Distinct resting pavilions and low flowering planters off route.
    for cx in (-11,8):
        v.box(cx-2,0,17,cx+2,0,21,CUT)
        for x in (cx-2,cx+2):
            pillar(v,x,19,1,6,COLUMN,COPPER)
        v.box(cx-3,6,17,cx+3,6,21,COPPER)
        v.box(cx-2,7,18,cx+2,7,20,CUT)
        v.box(cx-1,8,19,cx+1,8,19,GOLD)
        v.box(cx-1,1,20,cx+1,1,20,WOOD)
        v.set(cx,2,20,LANTERN)
    for x,z in ((-24,20),(-15,20),(25,17),(25,-13),(-6,21),(3,21)):
        y=5 if x>8 and -17<=z<=20 else 1
        v.box(x-1,y,z-1,x+1,y,z+1,IVORY)
        v.set(x,y+1,z,GARDEN);v.set(x,y+2,z,LEAF2)
    # elaborate carved east terrace: open side bays, relief columns, garden and accessible spring shrine
    for z in (-14,-9,12,17):
        for x in (11,25):
            pillar(v,x,z,5,12,COLUMN,COPPER)
        v.box(10,12,z-2,26,12,z+2,CUT)
        v.box(11,13,z-1,25,13,z+1,COPPER)
    for x in (10,26):
        for z in range(-14,18,5):
            v.box(x-1,5,z-2,x+1,5,z+2,CUT)
            v.box(x-1,6,z-1,x+1,6,z+1,WOOD);v.set(x,7,z,LANTERN)
    # additional small contained mineral water pools on lower terraced rocks
    for cx,cz in ((-31,10),(29,-22)):
        v.box(cx-4,-3,cz-4,cx+4,-3,cz+4,PRISM)
        v.box(cx-4,-2,cz-4,cx+4,-2,cz+4,STONE)
        v.box(cx-3,-2,cz-3,cx+3,-2,cz+3,WATER)
        v.box(cx-4,-1,cz-4,cx+4,-1,cz-4,CUT);v.box(cx-4,-1,cz+4,cx+4,-1,cz+4,CUT)
        for x in (cx-4,cx+4):v.box(x,-1,cz-4,x,-1,cz+4,CUT)
    stair(v,-31,20,-31,14,0,-2,width=3,m=STONE)
    for z in range(14,21):
        y=round((20-z)*-2/6);v.box(-32,-7,z,-30,y-1,z,STONE)
    v.goal('mineral pool overlook',-31,-1,14)
    # soaring facade on the hot bath and ornate external ribs
    for dx,dz in ((11,0),(-11,0),(0,11),(0,-11)):
        for q in (-2,2):
            x=dx+(q if not dx else 0);z=dz+(q if not dz else 0)
            pillar(v,x,z,1,11,IVORY,COPPER)
            v.box(x-1,8,z-1,x+1,9,z+1,AMETHYST)
    for x in (-5,5):
        for z in (14,21):
            v.box(x-2,0,z-2,x+2,0,z+2,GARDEN)
            v.column(x,z,1,5,LOG);v.disk(x,z,5,6,3,LEAF2)
    # layered bath-house portico with carved reliefs and changing-room benches
    for z in (-8,-1,6):
        x=-26
        v.box(x-1,3,z-2,x-1,8,z+2,BRICK)
        v.box(x-2,4,z-1,x-2,7,z+1,'orange_stained_glass')
        v.box(x-3,3,z-2,x-1,3,z+2,IVORY)
        v.box(x-3,8,z-2,x-1,8,z+2,COPPER)
    for x in (-25,-19,-13):
        for z in (10,13):pillar(v,x,z,1,7,LOG,CUT)
        v.box(x-2,7,9,x+2,8,14,WOOD);v.box(x-1,9,10,x+1,9,13,COPPER)
        v.box(x-1,1,12,x+1,1,13,WOOD)
    # outdoor mineral bath awnings with planted borders and short stair descent
    for cx,cz in ((-31,10),(29,-22)):
        for x in (cx-4,cx+4):
            for z in (cz-4,cz+4):pillar(v,x,z,-1,5,LOG,IVORY)
        for z in range(cz-5,cz+6):
            rr=5;yy=6+round(3*(1-((z-cz)/rr)**2))
            v.box(cx-5,yy-1,z,cx+5,yy,z,COPPER if z%3 else CUT)
        v.box(cx-5,-1,cz-5,cx+5,-1,cz-5,GARDEN)
    # reception gable composition: recessed tall multi-light tracery, diagonal exposed beams and two dormers
    for z in (-12,11):
        for x in (-24,-20,-16):
            ymax=17 if x==-20 else 14
            v.box(x-1,12,z,x+1,ymax,z,ICE)
            v.box(x,12,z,x,ymax,z,LOG)
            v.box(x-2,11,z-1,x+2,11,z+1,IVORY)
        v.line((-27,10,z),(-20,21,z),IVORY)
        v.line((-13,10,z),(-20,21,z),IVORY)
        v.box(-23,18,z,-17,18,z,COPPER)
    for z in (-5,5):
        cx=-26
        v.box(cx-2,13,z-2,cx+2,17,z+2,WOOD)
        v.box(cx-2,14,z-1,cx+1,16,z+1,ICE)
        for j in range(3):v.box(cx-3+j,18+j,z-3+j,cx+3-j,18+j,z+3-j,COPPER if j%2==0 else DARK)
        v.box(cx-3,13,z-3,cx-2,13,z+3,IVORY)
    # naturalised outer cliff edge: variable, irregular mineral spurs rather than another uniform podium
    for cx,cz,rx,rz,h in ((-24,-24,8,7,-1),(20,-24,9,6,0),(-29,20,6,8,0),(26,21,7,7,-1)):
        for y in range(-13,h+1):
            fac=((y+14)/(h+14))**.64
            for x in range(cx-rx,cx+rx+1):
                for z in range(cz-rz,cz+rz+1):
                    edge=(x-cx)**2/(rx*rx)+(z-cz)**2/(rz*rz)
                    uneven=.16*math.sin(x*.71+z*.43)+.11*math.cos(z*1.23-x*.23)
                    if edge<fac+uneven and not v.at(x,y,z):
                        v.set(x,y,z,MOSS if y==h and (x+z)%4==0 else BASALT if (x+y+z)%5 else DARK)
    # deep masonry niches in old terrace facade; clear only outer wall, retain internal support
    for cx in (-23,-14,14,21):
        v.box(cx-2,-3,-23,cx+2,-1,-23,AIR)
        v.box(cx-1,-2,-22,cx+1,-1,-22,AMETHYST)
        for x in (cx-3,cx+3):v.column(x,-24,-4,-1,CUT)
        v.box(cx-3,-1,-24,cx+3,-1,-24,COPPER)
    stair(v,-11,-33,-11,-23,-5,0,width=3,m=STONE)
    for z in range(-33,-22):
        y=round((z+33)*5/10)-5
        v.box(-12,-10,z,-10,y-1,z,STONE)
    v.goal('outer cliff stair',-11,-4,-33)
    for name,x,y,z in [('Spring steps',0,1,-22),('Central hot bath approach',0,1,-8),('West reception',-17,2,-8),('East cooling terrace',15,5,-10),('Pilgrim resting court',16,5,9),('Sealed spring archive',0,-5,6)]:
        v.goal(name,x,y,z)
    # Functional upper reception apothecary: mineral samples, seating and ledgers.
    v.box(-22,11,-6,-17,14,-3,AIR)
    v.box(-22,10,-6,-17,10,-3,WOOD)
    v.box(-17,11,-6,-17,13,-4,BOOK)
    v.box(-20,11,-6,-19,11,-6,WOOD);v.set(-19,12,-6,AMETHYST)
    v.box(-17,11,-2,-17,11,1,WOOD);v.set(-17,12,0,LIGHT)
    v.goal('reception mineral study',-20,11,-4)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest')
        v.goal(name+' approach',x,y,z-1)
    return v
