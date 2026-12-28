"""Five independent original regional landmarks: sea, frost, desert and civic roads."""
from architecture import *
from architecture_study03 import supported_stair,study_tower
from architecture_study05 import gabled_hall


def supported_spiral(v,cx,cz,start_y,top_y,r):
    ex,ez=spiral(v,cx,cz,start_y,top_y,r,STONE)
    cells=[]
    cells.extend((x,-r) for x in range(-r,r+1));cells.extend((r,z) for z in range(-r+1,r+1));cells.extend((x,r) for x in range(r-1,-r-1,-1));cells.extend((-r,z) for z in range(r-1,-r,-1))
    for i,y in enumerate(range(start_y,top_y+1)):
        x,z=cells[i%len(cells)]
        if v.at(cx+x,y-1,cz+z)<=1:v.set(cx+x,y-1,cz+z,STONE)
    return ex,ez


def coastal_beacon():
    """The Azure Watch: seafaring lighthouse, raised pier, chart house and lantern gallery."""
    v=Voxels(radius=49,low=-9,high=87)
    # Broad weathered breakwater and three levels of stone footing; stair to dock.
    v.octagon(0,0,-6,0,24,DARK);v.octagon(0,0,1,1,25,ANDESITE);v.octagon(0,0,1,1,23,STONE)
    for z in range(-43,-20):v.box(-5,-2,z,5,0,z,STONE)
    v.box(-5,1,-43,5,1,-22,WOOD)
    for z in range(-42,-22,5):
        for x in (-5,5):v.column(x,z,-7,4,LOG);v.set(x,5,z,LIGHT)
    # Stepped round tower narrows visually through three bands; internal stair
    # follows its own continuous plan and connects to the actual lamp platform.
    tower(v,0,2,1,53,11,None,TEAL,'north')
    for y in (16,30,44):
        v.octagon(0,2,y,y,12,DARK,10);v.octagon(0,2,y+1,y+1,12,CUT,11)
    for x,z in circle_points(0,2,12)[::4]:v.column(x,z,54,57,IVORY)
    v.octagon(0,2,57,57,11,CUT);v.octagon(0,2,57,57,8,AIR)
    for x,z in circle_points(0,2,9)[::5]:pillar(v,x,z,58,66,COLUMN,CUT)
    for y in range(58,67):v.octagon(0,2,y,y,9,ICE,8)
    for x,z in ((0,-7),(9,2),(0,11),(-9,2)):v.box(x-1,59,z-1,x+1,64,z+1,GLASS)
    v.octagon(0,2,54,54,5,CUT);v.octagon(0,2,55,62,3,LIGHT);v.octagon(0,2,63,63,5,GOLD)
    for y in range(67,78):
        r=max(1,round(10*(1-(y-67)/11)**.70));v.octagon(0,2,y,y,r,TEAL if y%3 else CUT,max(0,r-2))
    finial(v,0,2,78,GOLD)
    # Connected chart house, flag mast and rescue equipment on the outer platform.
    gabled_hall(v,14,30,-12,7,1,11,18,STONE,TEAL)
    v.box(13,2,-3,15,7,2,AIR);v.box(17,2,-13,22,6,-11,AIR)
    for z in (-8,4):v.box(27,2,z,28,5,z+2,BOOK)
    v.column(-16,-9,2,19,LOG);v.box(-15,15,-9,-9,18,-9,CYAN)
    for x,z in ((-16,9),(16,15),(-14,-16)):lantern(v,x,z,2)
    # Elaborate wave-facing chart-house loggia and white/teal stone belt.
    for z in range(-10,7,5):
        pillar(v,32,z,2,11,IVORY,TEAL);v.box(30,11,z-1,33,12,z+1,CUT);v.set(33,13,z,LIGHT)
    v.box(30,12,-12,33,13,7,TEAL)
    for x,z in circle_points(0,2,12)[::6]:
        for y in (16,30,44):v.box(x-1,y,z-1,x+1,y+1,z+1,CUT);v.set(x,y+2,z,TEAL)
    for x in (-7,7):v.box(x-1,2,-23,x+1,3,-21,CUT);v.set(x,4,-22,LIGHT)
    # Tower upper gallery reached by the original real spiral, not merely a roof.
    ex,ez=supported_spiral(v,0,2,2,53,8)
    v.box(-8,2,-5,-5,4,-3,AIR);v.box(-8,1,-5,-5,1,-3,STONE)
    for label,x,y,z in [('dock entry',0,2,-40),('breakwater',0,2,-22),('lighthouse door',0,2,-9),('tower interior',0,2,-3),('chart hall',20,2,-3),('watch gallery',ex,54,ez)]:v.goal(label,x,y,z)
    return v


def frost_throne():
    """Glacier's Heart: subterranean carved cathedral and raised blue-ice throne court."""
    v=Voxels(radius=45,low=-8,high=39)
    v.box(-36,-5,-34,36,0,34,DARK);v.box(-34,1,-32,34,1,32,WHITE)
    # Entire cathedral enclosure is explicitly carved, including branching vaults.
    v.box(-29,2,-26,29,25,26,'packed_ice');v.box(-26,2,-23,26,22,23,AIR)
    v.box(-5,2,-35,5,10,-22,AIR);v.box(-5,1,-39,5,1,-23,CUT)
    v.box(-5,2,-39,5,10,-35,AIR)
    # Side chambers behind a colonnade, central avenue accented with crystal veins.
    for x in (-21,-13,13,21):
        for z in range(-19,22,8):
            v.box(x-1,2,z-1,x+1,20,z+1,'blue_ice');v.box(x-2,2,z-2,x+2,3,z+2,CUT)
            v.box(x-2,19,z-2,x+2,21,z+2,WHITE);v.set(x,22,z,LIGHT)
    for z in (-19,-11,-3,5,13,21):
        arch(v,0,14,z,11,13,1,'blue_ice',ICE)
        v.box(-9,1,z-1,9,1,z+1,ICE)
        v.box(-3,1,z-1,3,1,z+1,CUT)
    # Layered icy vault, skylight-like crystal roof without claiming exposure to sky.
    for x in range(-29,30):
        y=25+round(10*(1-abs(x)/29));v.box(x,y,-26,x,y+1,26,'packed_ice' if x%4 else 'blue_ice')
        if abs(x)%9==0:v.box(x,26,-25,x,32,25,ICE)
    # Deep buttresses and recessed luminous runic niches (exterior remains
    # suitable for a cavern enclosure, not a featureless giant box if exposed).
    for z in range(-23,25,8):
        for x in (-29,29):
            v.box(x-1,2,z-2,x+1,25,z+2,'blue_ice');v.box(x-2,2,z-3,x+2,4,z+3,WHITE)
            v.box(x-2,24,z-3,x+2,25,z+3,CUT)
            v.box(x-1,11,z-1,x+1,17,z+1,ICE);v.set(x,14,z,LIGHT)
    for y in range(25,34):
        span=max(0,29-(y-25)*3)
        if span:v.box(-span,y,-27,span,y,-26,'blue_ice')
    for x in range(-24,25,6):
        v.box(x-1,2,-26,x+1,7,-24,AMETHYST);v.box(x-2,8,-26,x+2,8,-24,WHITE)
    v.box(-5,2,-35,5,10,-22,AIR);v.box(-5,2,-39,5,10,-35,AIR)
    # Three-tier dais with broad rise from the aisle and carved throne under an ice crown.
    v.box(-12,2,13,12,2,22,'blue_ice');v.box(-9,3,15,9,3,22,WHITE);v.box(-7,4,17,7,4,22,'packed_ice')
    supported_stair(v,0,9,0,17,1,4,5,WHITE);v.box(-3,5,19,3,5,21,'blue_ice');v.box(-3,6,21,3,11,21,ICE)
    for x in (-4,4):v.column(x,20,5,13,'blue_ice');v.set(x,14,20,LIGHT)
    for x in range(-4,5):v.column(x,21,14,14+4-abs(x),WHITE)
    for x,z in ((-24,-11),(24,-11),(-24,17),(24,17)):
        v.box(x-2,2,z-2,x+2,2,z+2,'blue_ice');v.column(x,z,3,10,AMETHYST);v.set(x,11,z,LIGHT)
    for g in [('ice passage',0,2,-37),('cathedral threshold',0,2,-25),('central court',0,2,0),('west crypt aisle',-18,2,-19),('east crypt aisle',18,2,-19),('throne dais',0,5,17)]:v.goal(*g)
    return v


def glasswind_wayhouse():
    """Sunward Caravanserai: shaded sandstone guest court, stables, water and spice stalls."""
    v=Voxels(radius=47,low=-6,high=47)
    v.box(-39,-4,-34,39,0,34,SAND);v.box(-37,1,-32,37,1,32,'cut_sandstone')
    # Raised patterned main road, pools and covered trading esplanades.
    v.box(-4,1,-40,4,1,31,WHITE)
    for x in (-17,17):
        v.octagon(x,-3,1,2,7,'chiseled_sandstone');v.octagon(x,-3,2,2,5,WATER)
        v.octagon(x,-3,3,3,7,'red_sandstone',6)
        for z in (-19,12,23):v.box(x-3,1,z-3,x+3,1,z+3,'chiseled_sandstone')
    # Long guest wing with separate doors and layered red clay roof.
    gabled_hall(v,-33,-9,10,28,1,14,23,SAND,'red_sandstone')
    gabled_hall(v,9,33,10,28,1,14,23,SAND,'red_sandstone')
    for sign in (-1,1):
        x=sign*21;v.box(x-3,2,9,x+3,8,11,AIR)
        for z in (16,22):
            v.box(x-10,2,z,x-8,6,z+3,WOOD);v.box(x+8,2,z,x+10,6,z+3,WOOD)
            v.set(x,2,z,BOOK)
        for xx in (sign*11,sign*31):pillar(v,xx,9,2,14,'chiseled_sandstone','red_sandstone')
    # The east guild hall has a higher octagonal lantern roof; west wing
    # retains its long gable and adds a shaded arcade with patterned pillars.
    v.octagon(21,19,23,24,8,'red_sandstone');v.octagon(21,19,25,25,7,'cut_sandstone')
    for y in range(26,35):
        r=max(1,round(7*(1-(y-26)/9)**.75));v.octagon(21,19,y,y,r,TEAL if y%3 else WHITE,max(0,r-2))
    finial(v,21,19,35,COPPER)
    for x in range(-32,-8,5):pillar(v,x,8,2,10,'chiseled_sandstone','red_sandstone')
    v.box(-34,10,7,-7,11,10,SAND)
    for x in range(-33,-7):v.set(x,12,7,'red_sandstone' if x%4<2 else WHITE)
    for sign in (-1,1):
        for z in range(-32,8,13):
            x=sign*36;v.box(x-1,2,z-1,x+1,3,z+1,GARDEN);v.set(x,4,z,LEAF);v.set(x,5,z,LEAF2)
    # Southern stable galleries and separate courtyard, patterned cloth awnings.
    for sign in (-1,1):
        x=sign*24
        for z in (-27,-20,-13):
            v.box(x-6,1,z-2,x+6,1,z+4,WOOD)
            v.box(x-6,2,z-2,x-6,8,z+4,LOG);v.box(x+6,2,z-2,x+6,8,z+4,LOG)
            v.box(x-6,9,z-2,x+6,9,z+4,SAND)
            for i in range(-6,7):v.box(x+i,10,z-3,x+i,10,z+5,'red_sandstone' if i%4<2 else WHITE)
        for z in (-30,-7):lantern(v,sign*11,z,2)
    for x in (-8,8):pillar(v,x,-33,2,16,'chiseled_sandstone','red_sandstone');finial(v,x,-33,17,GOLD)
    arch(v,0,2,-33,7,13,2,'cut_sandstone','red_sandstone')
    for g in [('desert road',0,2,-38),('gate',0,2,-33),('courtyard',0,2,-4),('west caravan stable',-24,2,-21),('east caravan stable',24,2,-21),('west guest hall',-21,2,13),('east guest hall',21,2,13),('rear market court',0,2,27)]:v.goal(*g)
    return v


def gatehouse():
    """Twin Rampart: horizontal fortified road gateway, two guardhouses and covered watch gallery."""
    v=Voxels(radius=52,low=-8,high=57)
    v.box(-43,-5,-18,43,0,18,DARK);v.box(-42,1,-17,42,1,17,STONE);v.box(-7,1,-44,7,1,44,ANDESITE)
    # Fortified gate flanked by independently accessible broad ribbed guard wings.
    for sign in (-1,1):
        x=sign*24;v.box(x-13,2,-14,x+13,26,14,STONE);v.box(x-10,2,-11,x+10,24,11,AIR)
        v.box(x-4,2,-16,x+4,9,-11,AIR)
        for z in (-14,14):
            for xx in (x-12,x-4,x+4,x+12):
                v.box(xx-1,2,z-1,xx+1,24,z+1,DARK);v.box(xx-2,2,z-2,xx+2,4,z+2,CUT)
            for yy in (9,18):
                for xx in (x-8,x+0,x+8):v.box(xx-1,yy,z-1,xx+1,yy+4,z+1,ICE)
        v.box(x-14,25,-15,x+14,27,15,CUT)
        for xx in range(x-12,x+13,6):
            for z in (-15,15):v.box(xx-1,28,z-1,xx+1,32,z+1,DARK)
        for z in range(-12,13,7):v.box(x-14,28,z-1,x-13,32,z+1,STONE);v.box(x+13,28,z-1,x+14,32,z+1,STONE)
        # Lower guard room and accessible loft through a full 12-step corridor.
        v.box(x-10,14,-11,x+10,14,11,WOOD);v.box(x-8,14,-10,x-3,14,5,AIR)
        supported_stair(v,x-6,-10,x-6,5,1,14,3,STONE)
        v.box(x-8,14,5,x-3,14,7,WOOD);v.box(x-7,15,5,x-4,17,7,AIR)
        v.box(x+6,2,7,x+9,4,10,WOOD)
    # Small corner watch cupolas and layered decorative door surrounds.
    for sign in (-1,1):
        for z in (-10,10):
            x=sign*35;v.octagon(x,z,28,29,5,CUT)
            for xx,zz in ((x-3,z-3),(x+3,z-3),(x-3,z+3),(x+3,z+3)):pillar(v,xx,zz,30,37,IVORY,DARK)
            v.octagon(x,z,38,38,5,SLATE);v.octagon(x,z,39,39,4,CUT);finial(v,x,z,40,TEAL)
        x=sign*24
        for z in (-15,15):
            for yy in (9,18):
                for xx in (x-8,x,x+8):v.box(xx-2,yy-1,z,xx+2,yy-1,z,CUT);v.set(xx,yy+5,z,LIGHT)
    # Massive pointed gate, side bands, roofed walkway joining two towers.
    for z in (-10,10):arch(v,0,2,z,10,19,3,STONE,CUT)
    v.box(-14,21,-12,14,23,12,DARK);v.box(-13,24,-11,13,24,11,CUT)
    for x in range(-12,13,4):
        for z in (-12,12):pillar(v,x,z,25,34,IVORY,STONE)
    for x in range(-15,16):
        y=35+round(9*(1-abs(x)/15));v.box(x,y-1,-14,x,y,14,SLATE if x%4 else STONE)
    # Central crest with two dark banners and an illuminated stepped heraldic pattern.
    for z in (-15,15):
        v.box(-7,23,z-1,7,33,z+1,DARK);v.box(-7,23,(-14 if z<0 else 12),7,24,(-12 if z<0 else 14),CUT)
        for x in range(-7,8):
            for y in range(25,34):
                if abs(x)+abs(y-29)==6:v.set(x,y,z,GOLD)
                if abs(x)+abs(y-29)<6:v.set(x,y,z,TEAL)
        v.set(0,29,z,LIGHT)
    for x,z in ((-13,-20),(13,-20),(-13,20),(13,20)):
        v.box(x-2,0,min(z,-17) if z<0 else 17,x+2,1,-17 if z<0 else z,STONE);lantern(v,x,z,2)
    for g in [('south road',0,2,-30),('outer arch',0,2,-10),('inner arch',0,2,10),('north road',0,2,30),('west guardroom',-24,2,-3),('east guardroom',24,2,-3),('west upper loft',-29,15,6),('east upper loft',19,15,6)]:v.goal(*g)
    return v


def bell_tower():
    """Seven Chimes: Gothic town belfry with actual bell, copper spire and accessible choir loft."""
    v=Voxels(radius=31,low=-5,high=77)
    v.box(-23,-3,-23,23,0,23,STONE);v.box(-21,1,-21,21,1,21,ANDESITE)
    # Square rather than round shaft, pronounced stone buttresses and square clock faces.
    v.box(-10,2,-10,10,45,10,STONE);v.box(-8,2,-8,8,44,8,AIR)
    v.box(-3,2,-12,3,8,-8,AIR)
    for x,z in ((-11,-11),(-11,11),(11,-11),(11,11)):
        v.box(x-1,2,z-1,x+1,43,z+1,DARK);v.box(x-2,2,z-2,x+2,4,z+2,CUT)
        for y in (11,23,35,43):v.box(x-2,y,z-2,x+2,y+1,z+2,ANDESITE)
    for y in (12,24,36,44):
        v.box(-11,y,-11,11,y,11,CUT);v.box(-8,y,-8,8,y,8,AIR)
    for y in (10,18,28,37):
        for z in (-10,10):v.box(-1,y,z-1,1,y+4,z+1,ICE)
        for x in (-10,10):v.box(x-1,y,-1,x+1,y+4,1,ICE)
    for z in (-11,11):
        for x in range(-5,6):
            for y in range(28,39):
                d=x*x+(y-33)*(y-33)
                if 16<=d<=27:v.set(x,y,z,GOLD if d>22 else DARK)
                if x==0 and 33<=y<=36 or y==33 and 0<=x<=3:v.set(x,y,z,TEAL)
    # Secondary ribs: deep lancet frames and copper accents, not flat colored squares.
    for z in (-11,11):
        for y in (10,18,37):
            v.box(-3,y-1,z,-2,y+5,z,IVORY);v.box(2,y-1,z,3,y+5,z,IVORY)
            v.box(-3,y+5,z,3,y+5,z,CUT);v.set(0,y+6,z,LIGHT)
        for x in (-7,7):v.column(x,z,5,43,CUT)
    for x in (-11,11):
        for z in (-7,7):v.column(x,z,5,43,CUT)
    # Open belfry with actual bell, supported by a timber truss and ornate arcades.
    v.box(-11,45,-11,11,45,11,CUT)
    for x,z in ((-9,-9),(-9,9),(9,-9),(9,9)):
        pillar(v,x,z,46,57,IVORY,STONE)
    for z in (-9,9):arch(v,0,46,z,7,10,1,STONE,GOLD)
    v.box(-8,57,-8,8,57,8,WOOD);v.column(0,0,54,56,LOG);v.set(0,53,0,'bell')
    for y in range(58,72):
        r=max(1,round(10*(1-(y-58)/14)**0.8));v.octagon(0,0,y,y,r,COPPER if y%3 else ANDESITE,max(0,r-2))
    v.column(0,0,72,74,CUT);v.set(0,75,0,'lightning_rod')
    # Ground processional hall and narrow spiral stair; upper gallery is traversable.
    ex,ez=supported_spiral(v,0,0,2,45,6)
    v.box(ex,46,ez,ex,48,ez,AIR)
    for x,z in ((-15,-16),(15,-16),(-15,15),(15,15)):lantern(v,x,z,2)
    for x in (-6,6):v.box(x-2,2,-16,x+2,2,-13,WOOD)
    # Retain native directional stair block states as actual three-side entry
    # trim, rather than silently dropping the previous functional state set.
    v.box(-3,1,-17,3,1,-17,'stone_brick_stairs[facing=south]')
    v.box(-17,1,-3,-17,1,3,'stone_brick_stairs[facing=east]')
    v.box(17,1,-3,17,1,3,'stone_brick_stairs[facing=west]')
    for g in [('processional entry',0,2,-19),('tower door',0,2,-10),('bell tower interior',0,2,0),('belfry stair exit',ex,46,ez),('belfry east',6,46,0),('belfry west',-4,46,0)]:v.goal(*g)
    return v

STUDY08={'fantasy_coastal_beacon':coastal_beacon,'fantasy_frost_throne':frost_throne,'fantasy_glasswind_wayhouse':glasswind_wayhouse,'fantasy_gatehouse':gatehouse,'fantasy_bell_tower':bell_tower}
