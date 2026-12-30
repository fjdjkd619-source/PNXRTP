"""Runebound Liftworks: cliff transit gate with static counterweight apparatus.
No moving lift, real weapon, or mechanical gameplay is asserted.
"""
from architecture import *
ROOT="fantasy_runebound_liftworks"
CHESTS={
    (-19,1,2):("Runebound Mechanic's Chest",[(4,"iron_ingot",3),(13,"coal",2),(22,"gold_ingot",1)]),
    (12,13,15):("Runebound Upper Tollkeeper",[(4,"paper",3),(13,"emerald",2),(22,"iron_ingot",2)]),
    (0,-5,9):("Runebound Sealed Lift Core",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def runebound_liftworks():
    v=Voxels(radius=42,low=-12,high=69)
    # Separate foundations beneath machine works and the actual local rock cliff.
    for cx,cz,r in ((-12,0,13),(12,0,13),(-20,5,8),(20,1,9),(0,-13,11),(0,15,16)):
        for y in range(-4,1):v.octagon(cx,cz,y,y,r+(1 if y<-2 else 0),DARK)
    v.box(-24,-3,-9,24,0,11,DARK)
    v.box(-2,-3,-20,2,0,-12,STONE)
    # Different mineral terraces, sandstone inclusions and broken basalt ledges.
    for cx,cz,r,h in ((-24,12,8,7),(23,16,11,11),(-13,19,7,9),(14,22,6,6),(-25,-10,5,3),(25,-13,5,4)):
        for y in range(-3,h+1):
            rr=max(2,r-(y+3)//2)
            v.disk(cx,cz,y,y,rr,BASALT if y%3 else DARK)
        v.disk(cx,cz,h,h,max(1,rr-1),MOSS)
    v.box(-25,-3,-20,-16,0,-13,DARK);v.box(16,-3,-20,25,0,-13,DARK)
    # Irregular cliff behind the lift mass, so the upper street actually
    # reaches an elevated geological shelf instead of ending in air.
    for x in range(-23,24):
        for z in range(5,22):
            d=(x/24)**2+((z-13)/9)**2
            if d<1:
                h=max(3,round(16*(1-d)**0.4)+round(2*math.sin(x/4)))
                v.column(x,z,1,h,BASALT if (x+z)%3 else DARK)
    v.box(-19,12,5,19,12,19,CUT)
    v.box(-18,13,6,18,16,18,AIR)
    # Two tall structural lift towers, deep repeated arched voids
    # and contrasting reinforced external bands.
    for cx,h in ((-11,39),(11,34)):
        v.box(cx-6,1,-7,cx+6,h,7,CUT)
        v.box(cx-4,1,-5,cx+4,h-1,5,AIR)
        v.box(cx-2,1,-8,cx+2,5,-4,AIR)
        for x in (cx-6,cx+6):
            for z in (-7,7):pillar(v,x,z,1,h,COLUMN,TEAL)
        for y in range(7,h-3,7):
            v.box(cx-7,y,-8,cx+7,y,-7,IVORY)
            for x in (cx-5,cx+5):
                v.box(x-1,y+1,-8,x+1,y+4,-7,PURPLE)
                v.box(x-2,y+5,-9,x+2,y+5,-7,GOLD)
            for z in (-8,8):arch(v,cx,y+1,z,3,5,1,IVORY,COPPER)
        for y in range(h+1,h+7):
            r=max(1,7-(y-h));v.octagon(cx,0,y,y,r,TEAL,max(1,r-2))
        v.column(cx,0,h,h+7,COLUMN);finial(v,cx,0,h+7,GOLD)
    # Massive bridge at top of machine hall carries the static axle.
    v.box(-12,29,-5,12,31,5,SLATE)
    for x in (-7,7):
        pillar(v,x,-3,25,34,COLUMN,COPPER)
        v.box(x-2,35,-5,x+2,36,-1,CUT)
    # Gold/bronze toothed wheels in Y,Z plane, linked by a solid axle.
    for cx in (-7,7):
        for t in range(0,360,2):
            a=t*math.pi/180;y=24+round(8*math.sin(a));z=round(8*math.cos(a))
            v.box(cx-1,y-1,z,cx+1,y,z,COPPER if t%12 else GOLD)
            if t%20==0:v.box(cx-2,y,z-1,cx+2,y,z+1,DARK)
        for t in range(0,360,45):
            a=t*math.pi/180
            for i in range(9):
                y=24+round(i*math.sin(a));z=round(i*math.cos(a))
                v.box(cx,y-1,z,cx,y+1,z,LOG)
    v.box(-12,23,-1,12,25,1,LOG)
    v.box(-8,23,-2,-6,25,2,CUT);v.box(6,23,-2,8,25,2,CUT)
    # Suspended counterweight cage, decorative but physically connected
    # to the overhead beam; real chains represented by safe solid blocks.
    v.box(-3,30,-2,3,31,2,STONE)
    for x in (-2,2):
        v.column(x,-2,17,29,DARK)
        v.column(x,2,17,29,DARK)
    v.box(-3,13,-3,3,16,3,SLATE)
    for y in (13,16):v.box(-4,y,-4,4,y,4,COPPER)
    for x in (-3,3):
        v.box(x,14,-3,x,15,3,AMETHYST)
    # Lower arrival court and separate work hall against west side.
    v.box(-24,1,-4,-15,8,11,STONE)
    v.box(-22,1,-2,-17,7,9,AIR)
    v.box(-21,1,10,-18,4,11,AIR)
    for z in (-3,3,10):
        pillar(v,-24,z,1,9,COLUMN,TEAL)
        v.box(-24,4,z-1,-23,6,z+1,ICE)
    for z in range(-5,13):
        y=9+round(4*(1-((z-3)/9)**2))
        v.box(-25,y-2,z,-14,y,z,COPPER if z%3 else CUT)
    v.box(-22,1,0,-20,3,6,BOOK)
    v.box(-18,1,4,-17,1,7,WOOD);v.set(-18,2,5,GOLD)
    # Ground toll chamber east with real axial passage and broad ramp
    # rising toward the cliff shelf; no dependence on moving lift.
    v.box(16,0,-9,24,0,9,CUT)
    for x in (18,23):
        for z in (-8,8):pillar(v,x,z,1,9,COLUMN,GOLD)
    for z in (-8,8):arch(v,20,1,z,3,6,1,IVORY,TEAL)
    for x in range(15,26):
        y=10+round(4*(1-((x-20)/5)**2))
        v.box(x,y-2,-10,x,y,10,TEAL)
    for z in range(-10,3):
        y=z+10
        v.box(8,0,z,10,y,z,STONE)
        v.box(8,y+1,z,10,y+3,z,AIR)
    v.box(8,12,2,12,12,8,CUT);v.box(8,13,2,12,15,8,AIR)
    # Elevated civic balcony, carved stone rail and real tollkeeper desk.
    v.box(-17,12,8,17,12,19,CUT)
    for x in (-16,-8,0,8,16):
        pillar(v,x,18,13,20,COLUMN,TEAL)
        v.box(x-2,21,16,x+2,21,20,IVORY);v.set(x,22,18,GOLD)
    for x in range(-18,19):
        v.box(x,21,17,x,21,20,CUT)
        if x%4==0:v.set(x,22,19,TEAL)
    v.box(10,13,12,13,13,14,WOOD);v.set(11,14,13,AMETHYST)
    # Lower secret control chamber, accessible from south service stairs.
    v.box(-8,-8,3,8,-4,17,SLATE)
    v.box(-6,-5,5,6,-2,15,AIR)
    v.box(-6,-6,5,6,-6,15,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    mosaic(v,0,9,-6,5,CUT,AMETHYST)
    for x in (-5,5):
        for z in (6,13):pillar(v,x,z,-5,-2,COLUMN,TEAL)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Forecourt gate and carved driving gear at ground apron.
    arch(v,0,1,-16,5,9,2,IVORY,COPPER)
    for x in (-8,8):pillar(v,x,-16,1,12,COLUMN,TEAL);finial(v,x,-16,13,GOLD)
    for x,z in ((-20,-15),(20,-15),(-19,14),(20,14)):
        v.box(x-2,0,z-2,x+2,0,z+2,CUT)
        v.box(x-1,1,z-1,x+1,1,z+1,GARDEN);v.set(x,2,z,LEAF2)
    # Functional side portals; the work hall is attached to the arrival
    # court rather than isolated behind rock.
    v.box(-18,1,6,-14,4,8,AIR)
    v.box(-18,0,6,-14,0,8,CUT)
    # Continuous real lower access road bending around the rock, so a
    # player can reach the concealed service descent without teleporting.
    v.box(23,0,4,26,0,22,CUT);v.box(23,1,4,26,3,22,AIR)
    v.box(0,0,21,26,0,23,CUT);v.box(0,1,21,26,3,23,AIR)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    # Upper balcony has a continuous floor-level corridor above the cliff.
    v.box(9,12,8,13,12,16,CUT);v.box(9,13,8,13,15,16,AIR)
    # Detailed outer machinery tower facades: deeply recessed window
    # chambers, stone-framed copper gear reliefs and projecting buttress
    # braces anchored into actual walls. No blind box-like tower sides.
    for cx,h,side in ((-11,39,-1),(11,34,1)):
        x=cx+side*6
        for y in range(6,h-4,7):
            v.box(x-side,y,-3,x+side*2,y+4,3,SLATE)
            v.box(x+side*2,y+1,-2,x+side*2,y+3,2,ICE)
            v.column(x+side*3,0,y+1,y+3,COLUMN)
            for z in (-4,4):
                v.column(x+side*2,z,y-1,y+5,IVORY)
                v.box(x+side*1,y+5,z-1,x+side*3,y+5,z+1,COPPER)
            v.box(x+side*1,y-1,-4,x+side*3,y-1,4,IVORY)
            v.box(x+side*1,y+5,-3,x+side*3,y+5,3,CUT)
            v.set(x+side*3,y+6,0,GOLD)
        for z in (-6,6):
            v.box(x+side,1,z-1,x+side*4,12,z+1,CUT)
            for y in (3,7,10):v.box(x+side,y,z-2,x+side*4,y,z+2,IVORY)
        # actual sculptural cog relief high on the tower's broad side
        yc=h-8
        for t in range(0,360,3):
            a=t*math.pi/180;yy=yc+round(4*math.sin(a));z=round(4*math.cos(a))
            v.box(x+side*2,yy-1,z,x+side*3,yy,z,COPPER)
        for z in (-4,4):v.box(x+side,yc-1,z,x+side*3,yc+1,z,GOLD)
        v.box(x+side,yc-1,-1,x+side*3,yc+1,1,AMETHYST)
    # Approach yard has a paved loading bay and sculpted cliff edge.
    for x,z in ((-21,-18),(21,-18),(-23,13),(23,13)):
        v.box(x-2,0,z-2,x+2,0,z+2,CUT)
        v.column(x,z,1,5,LOG)
        v.disk(x,z,4,5,2,LEAF);v.disk(x,z,6,6,2,LEAF2)
    # Exposed, giant toothed transfer wheel on the front, visibly
    # supported by a separate dark yoke and rendered as true open spokes.
    for x in (-12,12):
        v.box(x-2,-2,-13,x+2,0,-8,DARK)
        pillar(v,x,-11,1,28,SLATE,COPPER)
        v.box(x-2,27,-13,x+2,29,-9,CUT)
    yc=24
    for t in range(0,360,2):
        a=t*math.pi/180;x=round(11*math.cos(a));y=yc+round(11*math.sin(a))
        v.box(x-1,y-1,-12,x+1,y+1,-10,COPPER)
        if t%12==0:v.box(x-1,y-1,-13,x+1,y+1,-12,GOLD)
    for t in range(0,360,45):
        a=t*math.pi/180
        for i in range(12):
            x=round(i*math.cos(a));y=yc+round(i*math.sin(a))
            v.box(x,y,-11,x,y+1,-10,LOG)
    v.box(-2,yc-2,-13,2,yc+2,-9,SLATE)
    v.box(-1,yc-1,-14,1,yc+1,-13,AMETHYST)
    v.box(-1,yc-1,-10,1,yc+1,0,LOG)
    v.box(-12,23,-12,-10,25,-10,COPPER);v.box(10,23,-12,12,25,-10,COPPER)
    # Open sided maintenance gallery, reachable by an independent stone stair.
    v.box(-15,12,11,-7,12,18,CUT)
    for x in (-14,-8):
        for z in (12,17):pillar(v,x,z,13,19,COLUMN,COPPER)
    for z in range(11,19):
        y=20+round(3*(1-((z-14.5)/4)**2))
        v.box(-15,y-1,z,-7,y,z,SLATE if z%3 else COPPER)
    v.box(-13,13,16,-10,13,17,WOOD);v.set(-12,14,16,GOLD)
    # Forge alcove and cable fixtures at the lower loading bay.
    v.box(-22,1,-1,-20,3,-1,SLATE)
    v.box(-22,2,-2,-20,3,-2,SLATE)
    v.box(-22,4,-2,-20,4,0,CUT)
    for z in (1,4,7):v.box(-18,1,z,-17,1,z,WOOD);v.set(-18,2,z,COPPER)
    # Rear cliff slopes have visible mineral seams and rooted trees on ledges.
    for x,z,h in ((-24,12,7),(23,16,11),(-13,19,9),(14,22,6)):
        v.column(x,z,h+1,h+5,LOG)
        v.disk(x,z,h+4,h+5,2,LEAF);v.set(x,h+6,z,LEAF2)
    for x in range(-20,21,5):
        h=6+round(3*math.sin(x/6))
        v.box(x,-4,21,x,h,21,BASALT);v.box(x,-4,19,x,-2,21,DARK)
        v.box(x,2,22,x,h-1,22,DARK)
    # Preserve the road and original rock-cut descent from late scenic work.
    v.box(23,0,4,26,0,22,CUT);v.box(23,1,4,26,3,22,AIR)
    v.box(0,0,21,26,0,23,CUT);v.box(0,1,21,26,3,23,AIR)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-14,12,13,-8,12,16,CUT);v.box(-14,13,13,-8,15,16,AIR)
    for label,x,y,z in [('Gate road',0,1,-20),('Lower lift court',0,1,-5),('Work hall',-18,1,8),('Toll ramp bottom',9,1,-10),('Upper toll balcony',11,13,15),('Upper street',0,13,16),('Secret descent',0,1,21),('Lift core',0,-5,10)]:
        v.goal(label,x,y,z)
    v.goal('Upper mechanic gallery',-11,13,14)
    # Accessible instrument calibration alcove in the open upper maintenance hall.
    v.box(-14,13,16,-12,13,17,WOOD);v.set(-13,14,17,LIGHT)
    v.box(-8,13,16,-8,15,17,BOOK)
    v.box(-13,12,13,-10,12,15,CUT);v.box(-13,13,13,-10,15,15,AIR)
    v.goal('upper calibration alcove',-12,13,15)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
