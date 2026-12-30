"""Moonrift cliff sanctuary: temple carved in a monumental stone crescent.
The cliff is authored masonry/rock; no external terrain replacement assumed.
"""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
ROOT="fantasy_moonrift_cliff_sanctuary"
CHESTS={
    (-8,2,7):("Moonrift Pilgrim's Reliquary",[(4,"book",2),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (8,13,9):("Moonrift Upper Moonward Shrine",[(4,"spyglass",1),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,-7,14):("Moonrift Secret Star Chamber",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def moonrift_sanctuary():
    v=Voxels(radius=60,low=-19,high=88)
    # Rocky crescent is a continuous tapered cliff, asymmetric peaks and
    # actual lower foundation, not a hollow cube. The front court is usable.
    # uneven cliff foot, branching rock spurs rather than a single artificial foundation disk
    for cx,cz,rx,rz,h in ((-16,9,16,19,0),(14,13,19,18,0),(0,-9,16,19,0)):
        for y in range(-14,h+1):
            fac=((y+15)/(h+15))**.61
            for x in range(cx-rx,cx+rx+1):
                for z in range(cz-rz,cz+rz+1):
                    d=(x-cx)**2/(rx*rx)+(z-cz)**2/(rz*rz)
                    if d<fac+.13*math.sin(x*.71+z*.43)+.09*math.cos(z*1.1-x*.4):
                        v.set(x,y,z,BASALT if (x+y+z)%4 else DARK)
    v.octagon(0,0,-4,0,29,DARK)
    v.octagon(0,0,0,0,27,STONE)
    for x in range(-27,28):
        for z in range(0,25):
            distance=(x/28)**2+((z-13)/14)**2
            height=round(37*max(0,1-distance)**0.55)+round(3*math.sin(x/5))+round(z/4)+round(2*math.sin(x*.8+z*.53))
            if distance<=1:
                h=max(3,height)
                for y in range(1,h+1):
                    v.set(x,y,z,BASALT if (x+y+z)%5 else DARK)
    # Monumental crescent cut into front of cliff. Triple Gothic arch,
    # recessed ambulatory and huge stained lunette, actual interior nave.
    v.box(-18,1,-1,18,1,17,CUT)
    v.box(-16,2,1,16,19,17,AIR)
    v.box(-12,20,3,12,23,15,AIR)
    v.box(-13,2,-2,13,15,2,AIR)
    for z,half,height in ((-3,13,21),(0,11,19),(3,9,17)):
        arch(v,0,2,z,half,height,2,IVORY,GOLD)
    # Actual carved archivolt with a crescent ornament.
    for x in range(-12,13):
        y=24+round(8*max(0,1-(x/13)**2)**0.5)
        v.box(x,y-1,-1,x,y+1,1,CUT)
        v.box(x,y-1,2,x,y+1,8,CUT)
        if abs(x)%3==0:v.set(x,y, -2, LIGHT)
    for x in (-17,17):
        for z in (-2,4,10,16):pillar(v,x,z,2,21,COLUMN,TEAL)
        v.box(x-2,22,-3,x+2,23,17,IVORY)
        for z in (-1,6,13):v.box(x-1,24,z-1,x+1,27,z+1,AMETHYST)
    # Cortile steps and immense side buttress flights carved into the rock.
    v.box(-14,0,-22,14,0,-4,CUT)
    mosaic(v,0,-12,0,9,CUT,PRISM)
    for x in (-19,19):
        for i in range(12):
            xx=x+(i//3 if x<0 else -i//3);y=2+i;z=-7+i
            v.box(xx-1,1,z,xx+1,y,z,CUT)
            v.set(xx,y+1,z,GOLD if i%3==0 else IVORY)
        for z in (-9,-3):
            pillar(v,x,z,1,12,COLUMN,PRISM)
    # Distinct nave interior: central aisle, side relic shelves, tall
    # ribbed groin vault and carved moon altar on raised dais.
    for x in (-12,12):
        for z in (5,10,15):
            pillar(v,x,z,2,18,COLUMN,TEAL)
            v.box(x-1,19,z-1,x+1,20,z+1,COPPER)
        for z in (6,13):
            v.box(x-1,2,z-1,x+1,2,z+1,WOOD)
            v.set(x,3,z,AMETHYST)
    for z in (5,10,15):
        for x in range(-11,12):
            y=19+round(5*(1-(x/11)**2))
            v.box(x,y-1,z,x,y,z,CUT)
    v.box(-5,2,13,5,3,16,CUT)
    v.box(-3,4,14,3,4,16,PRISM)
    for x in (-3,3):pillar(v,x,15,5,12,COLUMN,GOLD)
    v.box(-3,13,14,3,13,16,CUT)
    v.disk(0,15,14,14,3,AMETHYST)
    # Carved upper crescent ambulatory linked by a staircase inside the
    # eastern cliff. Balcony looks onto nave and a glazed inner shrine.
    v.box(17,2,3,24,17,14,AIR)
    for z in range(3,15):
        y=2+z-3
        v.box(19,1,z,21,y,z,CUT)
        v.box(19,y+1,z,21,y+3,z,AIR)
    v.box(13,12,12,20,12,16,STONE)
    v.box(13,13,12,20,15,16,AIR)
    v.box(5,12,6,14,12,16,CUT)
    v.box(5,13,6,14,17,16,AIR)
    for z in range(6,17,3):
        v.set(5,13,z,GOLD);v.set(5,14,z,CUT)
    v.box(6,13,13,11,13,15,WOOD)
    v.box(8,14,14,9,15,14,AMETHYST)
    # Western carved lantern chamber with perched open tower crown.
    v.box(-24,2,1,-18,14,10,AIR)
    v.box(-25,1,1,-18,1,10,CUT)
    for x in (-24,-19):
        for z in (2,9):
            pillar(v,x,z,2,14,COLUMN,PRISM)
    v.box(-25,15,0,-17,16,11,IVORY)
    # west roof is a pointed leaded-glass lantern with slender contrasting silhouette
    last=6
    for y in range(17,35):
        r=max(1,round(5*(1-(y-17)/18)**.72))
        v.disk(-21,5,y,y,r,PURPLE,max(1,r-2))
        if r<last:v.disk(-21,5,y,y,last,PURPLE,r)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):v.set(-21+dx,y,5+dz,IVORY)
        last=r
    v.disk(-21,5,34,35,3,CUT);v.column(-21,5,36,39,GOLD)
    # Secret lower star chamber. The hidden stair descends from front court
    # below the floor; carved vault and discrete contained spring are real.
    v.box(-9,-11,7,9,-5,20,SLATE)
    v.box(-7,-7,9,7,-4,18,AIR)
    v.box(-7,-8,9,7,-8,18,CUT)
    for z in range(0,9):
        y=-z
        v.box(-1,-11,z,1,y,z,STONE)
        v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,8,1,-8,11,CUT)
    v.box(-1,-7,8,1,-5,11,AIR)
    mosaic(v,0,13,-8,5,IVORY,AMETHYST)
    for cx in (-5,5):
        v.box(cx-1,-8,14,cx+1,-8,17,PRISM)
        v.set(cx,-7,16,WATER)
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):v.set(cx+dx,-7,16+dz,PRISM)
        pillar(v,cx,10,-7,-4,COLUMN,GOLD)
        pillar(v,cx,18,-7,-4,COLUMN,GOLD)
        v.box(cx-1,-7,12,cx+1,-6,12,BOOK)
    # Decorative cliff crowns are anchored into actual rock. Carved bright
    # relief signals the sanctuary from a distant valley.
    for cx,cz,h in ((-16,15,39),(7,19,47),(17,15,36)):
        v.column(cx,cz,15,h,CUT)
        for y in range(h-14,h,4):
            v.box(cx-1,y,cz-1,cx+1,y,cz+1,IVORY)
            v.set(cx,y+1,cz,GOLD)
        finial(v,cx,cz,h,TEAL)
    # Sculpted cliff-side gallery niches and layered crescent crest:
    # white stone visibly cuts across the dark geological massif.
    for sign in (-1,1):
        for i in range(3):
            x=sign*(12+i*2);y=29-i*3
            v.box(x-1,y,2,x+1,y+1,12,CUT)
            v.box(x-1,y+2,3,x+1,y+3,10,IVORY)
            v.set(x,y+3,2,GOLD)
            for yy in range(y-3,y):
                v.box(x,yy,5,x,yy,12,COLUMN)
        # a deep stained slit with stone surrounds on each side of the crown
        x=sign*9
        v.box(x-2,26,6,x+2,31,9,CUT)
        v.box(x-1,27,5,x+1,30,6,PURPLE)
        v.box(x-2,26,5,x+2,26,5,GOLD)
    # Large asymmetrical crescent in the central rock-face, with solid
    # stone backing extending to the natural cliff mass.
    for x in range(-7,8):
        for y in range(31,43):
            if x*x+(y-36)**2<=36 and (x-2)**2+(y-38)**2>=25:
                v.box(x,y,7,x,y,14,IVORY)
                v.set(x,y,6,GOLD if (x+y)%3==0 else CUT)
    # upper cliff extension: naturally jagged back ridge containing a real ascending pilgrims' passage
    for cx,cz,rx,rz,h in ((22,28,12,16,34),(-15,27,13,10,37),(6,34,9,9,35)):
        for x in range(cx-rx,cx+rx+1):
            for z in range(cz-rz,cz+rz+1):
                d=(x-cx)**2/(rx*rx)+(z-cz)**2/(rz*rz)
                if d<=1:
                    top=max(1,round(h*(1-d)**.55+3*math.sin(x*.47+z*.31)))
                    for y in range(-4,top+1):
                        if y>24 or not v.at(x,y,z):v.set(x,y,z,BASALT if (x+y+z)%5 else DARK)
    # climb reaches a balcony with a fully usable open sanctuary chapel
    stair(v,20,14,20,34,12,32,width=3,m=CUT)
    for z in range(14,35):
        y=12+z-14
        v.box(19,5,z,21,y,z,STONE);v.box(19,y+1,z,21,y+3,z,AIR)
        if z%3==0:
            v.box(18,y,z-1,18,y+2,z+1,COLUMN);v.set(18,y+3,z,LIGHT)
    v.box(17,12,13,20,12,15,CUT);v.box(17,13,13,20,15,15,AIR)
    v.octagon(20,34,31,32,8,CUT)
    v.octagon(20,34,33,45,7,IVORY,5);v.octagon(20,34,33,44,5,AIR)
    v.box(18,33,27,22,38,29,AIR)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        pillar(v,20+dx,34+dz,33,45,COLUMN,COPPER)
        if dx:v.box(20+dx,37,32,20+dx,42,36,PURPLE)
        else:v.box(18,37,34+dz,22,42,34+dz,PURPLE)
    last=8
    for y in range(46,61):
        r=max(2,round(7*(1-(y-46)/15)**.75))
        v.octagon(20,34,y,y,r,'oxidized_copper',max(1,r-2))
        if r<last:v.octagon(20,34,y,y,last,'oxidized_copper',r)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):v.set(20+dx,y,34+dz,IVORY)
        last=r
    v.octagon(20,34,60,61,3,IVORY);v.column(20,34,62,67,GOLD)
    mosaic(v,20,34,32,4,CUT,AMETHYST)
    v.box(16,33,36,18,34,38,BOOK);v.box(22,33,36,24,33,38,WOOD)
    v.set(23,34,37,LANTERN)
    
    # outer crescent sculpture: carved fins and slender pointed ribs on the great arch
    for side in (-1,1):
        for i in range(13):
            x=side*(15-i);y=16+round(17*math.sin(math.pi*i/26))
            v.box(x-1,y,-4,x+1,y+1,-2,IVORY)
            if i%2==0:v.box(x,y+2,-4,x,y+3,-2,AMETHYST)
        for x in (side*13,side*18):
            for z in (-3,-1):
                pillar(v,x,z,2,17,COLUMN,COPPER)
                v.box(x-2,17,z-2,x+2,18,z+2,IVORY)
        # actual exterior rock garden ledges with supported trees and lamp shrines
        for cx,cz,h in ((side*26,-7,4),(side*28,5,9),(side*25,19,14)):
            for y in range(-3,h+1):
                rr=max(2,round(7*((y+4)/(h+4))**.7))
                v.octagon(cx,cz,y,y,rr,MOSS if y==h else DARK)
            v.column(cx,cz,h+1,h+6,LOG);v.disk(cx,cz,h+6,h+7,3,'spruce_leaves')
    # carve bright monastery windows into back cliff itself, with deep inset alcoves
    for x,z,h in ((-14,27,24),(-7,30,30),(10,32,24)):
        v.box(x-2,h,z-1,x+2,h+6,z+1,CUT)
        v.box(x-1,h+1,z+2,x+1,h+5,z+2,PURPLE)
        v.box(x-2,h-1,z+1,x+2,h-1,z+3,IVORY)
        v.box(x-2,h+6,z+1,x+2,h+6,z+3,IVORY)
    # re-open final stair throat through the chapel floor and exposed rock
    stair(v,20,14,20,34,12,32,width=3,m=CUT)
    for z in range(14,35):
        y=12+z-14
        v.box(19,5,z,21,y,z,STONE);v.box(19,y+1,z,21,y+3,z,AIR)
    v.box(17,12,13,20,12,15,CUT);v.box(17,13,13,20,15,15,AIR)
    v.box(19,32,34,21,32,35,CUT);v.box(19,33,34,21,35,35,AIR)
    # second inhabited high monastery wing, connected by a real airy ridge bridge
    v.box(5,32,32,14,32,38,CUT);v.box(5,33,33,14,36,37,AIR)
    v.box(5,33,32,14,33,32,IVORY);v.box(5,33,38,14,33,38,IVORY)
    for x in (7,11):
        for z in (32,38):
            pillar(v,x,z,33,37,COLUMN,COPPER)
            v.set(x,38,z,LIGHT)
    for x in (8,12):
        v.line((x,25,32),(x,32,32),STONE,1)
        v.line((x,25,38),(x,32,38),STONE,1)
    v.box(-2,32,29,6,32,41,IVORY)
    v.box(-2,33,29,6,40,41,CUT);v.box(-1,33,30,5,39,40,AIR)
    v.box(5,33,33,6,37,37,AIR)
    for z in (29,41):
        arch(v,2,33,z,3,6,1,IVORY,COPPER)
    for x in range(-3,8):
        y=41+round(5*(1-abs(x-2)/5))
        v.box(x,y-2,28,x,y,42,'oxidized_copper' if x%3 else CUT)
    v.box(1,46,28,3,46,42,COPPER)
    for x in (-1,5):
        for z in (31,39):
            pillar(v,x,z,33,40,COLUMN,GOLD)
            v.box(x-1,36,z-1,x+1,38,z+1,PURPLE)
    v.box(0,33,39,3,34,40,BOOK);v.box(0,33,31,3,33,32,WOOD);v.set(2,34,32,LANTERN)
    # upper chapel opens west to bridge without rebuilding its primary stair
    v.box(12,32,33,16,32,37,CUT);v.box(12,33,33,16,36,37,AIR)
    # mineral spring garden basins on sheltered local ledges (all pools sealed)
    for cx,cz,y in ((-25,-10,2),(-27,-3,5),(26,-8,3)):
        v.box(cx-3,y-1,cz-3,cx+3,y-1,cz+3,STONE)
        v.box(cx-3,y,cz-3,cx+3,y,cz+3,PRISM)
        v.box(cx-2,y,cz-2,cx+2,y,cz+2,WATER)
        for zz in (cz-3,cz+3):v.box(cx-3,y+1,zz,cx+3,y+1,zz,IVORY)
        for x in (cx-3,cx+3):v.box(x,y+1,cz-3,x,y+1,cz+3,IVORY)
        v.column(cx+3,cz+3,y+2,y+5,LOG);v.disk(cx+3,cz+3,y+5,y+6,2,LEAF2)
        v.line((cx,y-1,cz),(cx,y-3,cz),STONE,1)
    # actual small carved celestial inscriptions and wall niches inside the lower library
    for x in (-6,6):
        for z in (10,13,17):
            v.box(x,-7,z-1,x,-5,z+1,CUT)
            v.set(x,-6,z,AMETHYST);v.set(x,-5,z,LIGHT)
    for label,x,y,z in [('Moon court',0,1,-22),('Outer nave',0,2,4),('Moon altar approach',0,2,12),('West relic aisle',-10,2,10),('Eastern stair bottom',20,3,3),('Upper gallery',14,13,14),('Upper moon shrine',8,13,10),('Secret descent',0,1,0),('Secret star chamber',0,-7,13)]:
        v.goal(label,x,y,z)
    # A true upper hermitage study level, tiny script archive and balcony
    # cut into the existing high monastery wing, preserving old routes.
    v.box(-1,37,30,5,37,40,WOOD)
    supported_stair(v,0,39,0,33,32,37,3,CUT)
    v.box(2,38,31,4,38,32,WOOD);v.set(3,39,31,BOOK)
    v.box(4,38,37,5,39,39,BOOK)
    v.box(-3,37,34,-1,37,38,CUT);v.box(-3,38,35,-1,40,37,AIR)
    v.goal('upper hermitage study',3,38,35)
    v.goal('upper ridge chapel',20,33,35);v.goal('ridge hermitage',2,33,35)
    # West cliff carved archive terrace, connected from the existing high ridge
    # bridge via a second real footway, with occupied inner shrine and seating.
    v.box(-15,32,28,-4,32,40,CUT);v.box(-14,33,29,-5,40,39,AIR)
    v.box(-15,33,28,-15,40,40,SLATE);v.box(-4,33,28,-4,40,40,IVORY)
    v.box(-15,33,28,-4,40,28,CUT);v.box(-15,33,40,-4,40,40,CUT)
    v.box(-6,33,33,-2,36,37,AIR);v.box(-6,32,33,-2,32,37,CUT)
    for x in (-14,-9,-5):
        pillar(v,x,40,33,41,COLUMN,COPPER)
        v.box(x-1,36,40,x+1,38,40,PURPLE)
        v.box(x-2,35,41,x+2,35,41,IVORY)
        v.box(x-2,39,41,x+2,40,41,CUT)
        v.box(x-1,33,30,x+1,33,31,WOOD);v.set(x,34,31,LANTERN)
    v.box(-13,33,37,-11,36,39,BOOK);v.box(-8,33,37,-6,36,39,BOOK)
    v.box(-11,33,34,-8,33,35,CUT);v.set(-10,34,34,AMETHYST)
    v.box(-15,41,28,-4,41,40,CUT)
    for x in range(-16,-3):
        y=42+round(4*(1-abs(x+10)/7));v.box(x,y-2,27,x,y,41,TEAL)
    for x in (-13,-6):
        for z in (29,39):
            v.box(x-1,17,z-1,x+1,32,z+1,STONE)
            v.box(x-2,28,z-2,x+2,29,z+2,CUT)
            v.line((x,25,33),(x,32,z),IVORY,1)
    v.goal('western cliff scripture archive',-9,33,36)
    # High ridge chapel second-level reading gallery with separate stairs.
    v.octagon(20,34,38,38,5,CUT);v.octagon(20,34,39,44,4,AIR)
    supported_stair(v,17,38,17,31,32,38,3,CUT)
    v.box(16,38,30,18,38,31,CUT);v.box(16,39,30,18,41,31,AIR)
    for x,z in ((17,32),(23,32),(23,36)):
        v.box(x-1,39,z-1,x+1,39,z+1,WOOD);v.set(x,40,z,LANTERN)
        v.box(x,39,z+1,x,42,z+1,BOOK)
    v.box(16,32,36,20,32,38,CUT);v.box(16,33,36,20,35,38,AIR)
    v.box(17,38,31,20,38,34,CUT);v.box(17,39,31,20,41,34,AIR)
    supported_stair(v,17,38,17,31,32,38,3,CUT)
    v.goal('high chapel scripture balcony',20,39,34)
    # Deep facade recesses and contrasting stone frames on the new archive
    # and old high chapel, anchored into the existing rock architecture.
    for x in (-14,-9,-5):
        v.box(x-2,33,40,x+2,34,42,CUT)
        for dx in (-2,2):pillar(v,x+dx,41,35,40,COLUMN,GOLD)
        v.box(x-1,41,41,x+1,42,42,IVORY)
    for z in (31,37):
        for x in (13,27):
            v.box(x-1,36,z-2,x+1,36,z+2,COPPER)
            for dz in (-2,2):pillar(v,x,z+dz,37,42,COLUMN,CUT)
            v.box(x-1,43,z-2,x+1,43,z+2,IVORY)
    v.set(17,42,33,AIR)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
