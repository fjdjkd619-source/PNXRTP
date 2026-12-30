from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_golden_phoenix_ascension_citadel'
CHESTS={(-30,1,7):('West Ember Guard Chest',[]),(30,1,7):('East Sunrise Scribe Chest',[]),(0,17,-4):('Phoenix Council Treasury',[]),(0,33,-6):('High Flame Reliquary',[]),(0,-11,6):('Secret Censer Vault',[]),(0,-23,14):('Immortal Ash Treasury',[])}
SPAWNERS={}
def golden_phoenix_ascension_citadel():
    v=Voxels(radius=82,low=-35,high=105)
    gold='yellow_terracotta';red='red_terracotta';orange='orange_terracotta';dark='polished_deepslate';glass='orange_stained_glass'
    # Broken ring of separate crags, ornamental gardens, and a processional street.
    for cx,cz,r in ((-31,0,20),(31,0,20),(0,-12,24),(0,15,24),(-15,26,12),(16,25,11)):
        v.disk(cx,cz,-4,0,r,DARK);v.disk(cx,cz,0,0,r,CUT)
        for k in range(3):v.disk(cx,cz,-6+k,-6+k,max(2,r-5+k),STONE)
    v.box(-46,0,-8,46,0,10,CUT);v.box(-6,0,-36,6,0,38,CUT)
    # Colossal firebird: body carved from layered bronze and amber, not a featureless box.
    for y in range(28,66):
        r=max(3,round(10*math.sqrt(max(.05,1-((y-45)/20)**2))))
        v.disk(0,-12,y,y,r,orange)
        for z in range(-12-r,-12+r+1):
            if (z+y)%4==0:v.set(0,y,z,gold)
        if y%5==0:v.disk(0,-12,y,y,r+1,red,r)
    v.line((0,59,-12),(0,75,-10),gold,3)
    v.box(-5,73,-15,5,80,-5,orange);v.box(-4,75,-5,4,77,2,gold)
    v.box(-2,73,1,2,75,5,GOLD)
    for x in (-5,5):
        v.box(x,76,-9,x,78,-7,DARK);v.set(x,77,-6,LIGHT)
    for i in range(5):v.line((0,79,-14),(i-2,85+i%2,-16-i),gold,1)
    # Each wing is a genuine scalloped fan of articulated feathers, layered radial ribs and contrasting red/gold barbs.
    for side in (-1,1):
        for i in range(11):
            root=(side*5,42+i//3,-12+i//2)
            mid=(side*(23+i),43+i*3,-15-i//2)
            tip=(side*(53+round(8*math.sin(math.pi*i/10))),40+i*4,-21-i//2)
            v.line(root,mid,red,3);v.line(mid,tip,orange,2)
            v.line((root[0],root[1]+1,root[2]+1),(mid[0],mid[1]+1,mid[2]+1),gold,1)
            v.line((mid[0],mid[1]+1,mid[2]+1),(tip[0],tip[1]+1,tip[2]+1),gold,1)
            v.box(tip[0]-1,tip[1],tip[2]-1,tip[0]+1,tip[1]+2,tip[2]+1,GOLD)
        # Wing shoulders are supported by independently carved tower flanks.
        for x in (side*14,side*27,side*40):
            v.line((x,19,-9),(x,42,-14),DARK,2)
            for y in (22,30,38):v.box(x-3,y,-13,x+3,y+1,-9,CUT)
    # Tail fans spread down behind body, anchored to monumental stepped back facade.
    for i in range(-4,5):
        v.line((0,37,-19),(i*4,24,-29),red,2)
        v.line((i*4,24,-29),(i*6,14,-34),orange,2)
        v.line((i*4,25,-28),(i*6,15,-33),gold,1)
    # Distinct large accessible wing galleries with contrasting pointed and curved roofs.
    for side in (-1,1):
        cx=side*30
        v.box(cx-12,1,-10,cx+12,16,16,dark);v.box(cx-11,1,-9,cx+11,15,15,AIR)
        v.box(cx-4,1,16,cx+4,8,17,AIR)
        for s in (-1,1):
            x=cx+s*12
            for z in (-7,0,7,13):
                pillar(v,x+s,z,1,16,COLUMN,red)
                v.box(x+s,5,z-1,x+s,12,z+1,glass)
                v.box(x+s*2,4,z-2,x+s*2,5,z+2,CUT)
                v.box(x+s*2,13,z-2,x+s*2,14,z+2,gold)
                v.line((x+s*4,3,z),(x+s*4,8,z),dark,1);v.line((x+s*4,8,z),(x,15,z),IVORY,1)
        for z in (-11,17):
            for x in (cx-8,cx,cx+8):
                arch(v,x,1,z,3,11,2,IVORY,red)
                v.box(x-1,12,z,x+1,14,z,glass)
        if side<0:
            for z in range(-12,19):
                yy=17+round(10*(1-abs(z-3)/16))
                v.box(cx-13,yy-1,z,cx+13,yy,z,SLATE if z%3 else red)
                if z%4==0:v.box(cx-14,yy,z,cx+14,yy+1,z,gold)
        else:
            for x in range(cx-13,cx+14):
                yy=17+round(11*(1-abs(x-cx)/13))
                v.box(x,yy-1,-12,x,yy,18,SLATE if x%3 else red)
                if x%4==0:v.box(x,yy,-13,x,yy+1,19,gold)
        for x in (cx-8,cx+8):
            v.box(x-3,1,-6,x+3,1,-3,WOOD);v.set(x,2,-4,LIGHT)
            v.box(x,1,7,x,6,10,BOOK)
        # Local projected corner guard turrets, each tied into the actual wing shell.
        for x in (cx-11,cx+11):
            for z in (-10,16):
                v.column(x,z,1,21,dark);v.box(x-1,20,z-1,x+1,21,z+1,IVORY)
                v.column(x,z,22,25,red);v.set(x,26,z,GOLD)
    # Monumental civic hall with carved deep triple portal and actual two upper stories.
    v.box(-14,1,-15,14,32,14,dark);v.box(-12,1,-13,12,31,12,AIR)
    v.box(-4,1,14,4,11,16,AIR);v.box(-4,1,-17,4,11,-15,AIR)
    for z in (-17,-14,14,17):
        arch(v,0,1,z,6,15,2,IVORY,red)
        arch(v,0,1,z+1,4,11,1,CUT,orange)
    for side in (-1,1):
        for z in (-10,-3,4,11):
            x=side*14
            pillar(v,x+side,z,1,30,COLUMN,red)
            v.box(x+side,6,z-1,x+side,24,z+1,glass)
            v.box(x+side*2,4,z-2,x+side*2,5,z+2,IVORY)
            v.box(x+side*2,25,z-2,x+side*2,26,z+2,gold)
    v.box(-12,16,-11,12,16,11,CUT);v.box(-11,17,-10,11,23,10,AIR)
    v.box(-12,32,-10,12,32,8,CUT);v.box(-11,33,-9,11,40,7,AIR)
    for x in (-7,7):
        for y in (17,33):
            v.box(x-2,y,-5,x+2,y,-3,WOOD);v.set(x,y+1,-4,LIGHT)
            v.box(x,y,3,x,y+3,5,BOOK)
    supported_stair(v,0,31,0,15,0,16,3,CUT)
    v.box(-1,16,11,1,16,15,CUT);v.box(-1,17,11,1,20,15,AIR)
    supported_stair(v,-8,10,-8,-6,16,32,3,CUT)
    v.box(-9,32,-7,-7,32,-5,CUT);v.box(-9,33,-7,-7,36,-5,AIR)
    supported_stair(v,-8,10,-8,-6,16,32,3,CUT)
    # Monumental central foreface receives sculpted arch surrounds and deep vertical amber relief.
    for side in (-1,1):
        for x in (side*5,side*10):
            pillar(v,x,15,1,29,COLUMN,red)
            v.box(x-1,5,16,x+1,6,17,IVORY)
            v.box(x-1,8,16,x+1,21,16,glass)
            v.box(x-2,22,15,x+2,23,17,gold)
            v.column(x,16,24,29,SLATE);v.set(x,30,16,GOLD)
        for z in (-13,13):
            x=side*14
            v.line((x+side*4,4,z),(x+side*4,12,z),dark,1)
            v.line((x+side*4,12,z),(x,24,z),IVORY,1)
    for x in range(-7,8):
        for y in range(19,34):
            d=x*x+(y-26)**2
            if d<=49:
                v.box(x,y,15,x,y,16,glass if d<36 else IVORY)
                if d>=36 or x==0 or y==26 or abs(x)==abs(y-26):v.set(x,y,17,gold)
    # Subtle processional pool and garden wings, each water basin remains contained.
    for x,z in ((-20,25),(20,25),(-17,-25),(17,-25)):
        v.disk(x,z,-1,-1,5,PRISM);v.disk(x,z,0,0,5,CUT);v.disk(x,z,0,0,4,WATER)
        for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):v.column(x+dx,z+dz,1,4,COLUMN);v.set(x+dx,5,z+dz,LIGHT)
    for x in (-10,10):
        for z in (22,29):
            v.box(x-2,0,z-2,x+2,0,z+2,GARDEN);v.column(x,z,1,6,LOG);v.disk(x,z,6,7,3,LEAF2);v.set(x,8,z,LANTERN)
    # Two real connected burial strata beneath the firebird, private reliquary and treasury.
    v.box(-28,-13,-10,28,-1,27,DARK);v.box(-26,-11,-8,26,-2,25,AIR);v.box(-26,-12,-8,26,-12,25,CUT)
    supported_stair(v,8,20,8,8,0,-12,3,CUT)
    for x in (-22,-13,13,22):
        for z in (-4,6,17):pillar(v,x,z,-11,-2,COLUMN,red);v.box(x-1,-11,z-1,x+1,-10,z+1,BOOK);v.set(x,-9,z,LIGHT)
    v.box(-22,-25,-2,22,-13,24,SLATE);v.box(-20,-23,0,20,-14,22,AIR);v.box(-20,-24,0,20,-24,22,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    for x in (-16,-10,10,16):
        for z in (4,16):pillar(v,x,z,-23,-14,COLUMN,AMETHYST);v.box(x-1,-23,z-1,x+1,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.box(-3,-23,18,3,-22,20,AMETHYST);v.set(0,-21,19,GOLD)
    # Clear connected side walkways, routes remain independent of large statue.
    v.box(2,0,13,4,0,31,CUT);v.box(2,1,13,4,3,31,AIR);v.box(0,0,31,4,0,32,CUT);v.box(1,1,31,4,3,32,AIR)
    v.box(-30,0,18,30,0,20,CUT);v.box(-30,1,18,30,3,20,AIR)
    for x in (-30,30):v.box(x-2,0,15,x+2,0,20,CUT);v.box(x-2,1,15,x+2,3,20,AIR)
    supported_stair(v,0,31,0,15,0,16,3,CUT)
    v.box(-1,16,13,1,16,15,CUT);v.box(-1,17,13,1,20,15,AIR)
    supported_stair(v,0,31,0,15,0,16,3,CUT)
    for x in (-20,20):v.column(x,20,1,4,COLUMN)
    v.set(0,18,17,AIR);v.set(-7,34,-4,AIR);v.set(-5,34,-4,LIGHT)
    v.box(4,0,20,9,0,22,CUT);v.box(4,1,20,9,3,22,AIR)
    supported_stair(v,8,20,8,8,0,-12,3,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    v.box(-9,-24,12,-7,-24,14,CUT);v.box(-9,-23,12,-7,-20,14,AIR)
    # Inhabited wing halls become true two-level guilds. The western
    # armory gallery is a defensive loggia; eastern scriptorium has
    # shelving bays and a carved cloister. Keep the existing ground chests.
    for side in (-1,1):
        cx=side*30
        v.box(cx-9,9,-7,cx+9,9,10,CUT)
        v.box(cx-8,10,-6,cx+8,15,9,AIR)
        for x in (cx-8,cx+8):
            for z in (-6,3,9):
                pillar(v,x,z,1,8,COLUMN,red)
                v.box(x-1,8,z-1,x+1,9,z+1,IVORY)
        for z in (-6,9):
            arch(v,cx,10,z,7,5,1,IVORY,gold)
        if side<0:
            for x in (cx-6,cx+6):
                v.box(x-1,10,-5,x+1,10,-2,SLATE);v.set(x,11,-4,GOLD)
                v.box(x-1,10,6,x+1,12,8,dark);v.set(x,13,7,AMETHYST)
        else:
            for x in (cx-7,cx+7):
                v.box(x,10,-4,x,13,7,BOOK)
                v.box(x-1,14,-4,x+1,14,7,IVORY)
            v.box(cx-3,10,5,cx+3,10,7,WOOD);v.set(cx,11,6,LANTERN)
        # Real staircase traverses one flank of each ground hall, then
        # reaches a clear gallery lane; no overlap with chest positions.
        x=cx+side*7
        supported_stair(v,x,13,x,4,0,9,1,CUT)
        v.box(x-1,9,3,x+1,9,4,CUT);v.box(x-1,10,3,x+1,12,4,AIR)
        supported_stair(v,x,13,x,4,0,9,1,CUT)
    # Projecting west barracks wing, strong contrasting battlement and
    # arrow-slit recesses; east has a stained-glass civic chapel instead.
    v.box(-49,0,15,-38,0,27,CUT);v.box(-49,-2,16,-38,-1,26,SLATE)
    v.box(-49,1,16,-38,14,26,dark);v.box(-48,1,17,-39,13,25,AIR)
    v.box(-38,1,20,-38,5,23,AIR)
    for z in (16,21,26):
        pillar(v,-49,z,1,15,COLUMN,red)
        v.box(-50,5,z-1,-49,8,z+1,glass)
        v.box(-51,4,z-2,-49,4,z+2,IVORY)
    v.box(-50,14,15,-37,15,27,IVORY)
    for x in range(-49,-37,3):
        v.box(x,16,15,x+1,18,16,SLATE);v.set(x,19,15,gold)
        v.box(x,16,26,x+1,18,27,SLATE)
    for z in (18,24):v.box(-47,1,z,-44,1,z+1,WOOD);v.set(-46,2,z,LANTERN)
    v.box(-40,0,20,-30,0,23,CUT);v.box(-40,1,20,-30,3,23,AIR)
    v.box(38,0,16,49,0,26,CUT);v.box(38,-2,17,49,-1,26,SLATE)
    v.octagon(44,23,1,12,6,dark,4);v.octagon(44,23,1,11,4,AIR)
    v.box(38,1,21,40,5,25,AIR)
    for x,z in circle_points(44,23,6)[::3]:
        pillar(v,x,z,1,13,COLUMN,gold)
        v.box(x,4,z,x,9,z,glass)
    for y in range(13,24):
        r=max(1,6-(y-13)//2);v.octagon(44,23,y-1,y,r,red,max(0,r-2))
    finial(v,44,23,24,GOLD)
    v.box(42,1,25,46,1,25,CUT);v.set(44,2,25,AMETHYST)
    v.box(30,0,21,39,0,24,CUT);v.box(30,1,21,39,3,24,AIR)
    v.box(37,0,21,44,0,24,CUT);v.box(37,1,21,44,3,24,AIR)
    v.goal('phoenix processional court',0,1,31);v.goal('west ember guard hall',-30,1,5);v.goal('east sunrise scribe',30,1,5);v.goal('high phoenix council',0,17,0);v.goal('upper flame reliquary',0,33,0);v.goal('secret censer vault',0,-11,9);v.goal('immortal ash treasury',0,-23,13)
    v.goal('West armory balcony',-30,10,1)
    v.goal('East upper scriptorium',30,10,1)
    v.goal('West ember barracks',-44,1,22)
    v.goal('East flame chapel',44,1,22)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
