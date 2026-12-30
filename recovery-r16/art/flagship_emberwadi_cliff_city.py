"""Emberwadi cliff city: inhabited sandstone canyon face and oasis courtyard.
A single coherent city, not a counted collection of houses. Natural placement open.
"""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT="fantasy_emberwadi_cliff_city"
RED='red_sandstone'; AMBER='orange_stained_glass'; YELLOW='yellow_stained_glass'
CHESTS={
    (-28,1,7):("Emberwadi Spice Merchant",[(4,"wheat",4),(13,"gold_ingot",2),(22,"emerald",1)]),
    (28,1,10):("Emberwadi Stonecarver's Cabinet",[(4,"iron_ingot",3),(13,"coal",2),(22,"gold_ingot",1)]),
    (-25,13,16):("Emberwadi Upper Inn",[(4,"bread",3),(13,"honey_bottle",2),(22,"emerald",1)]),
    (24,13,14):("Emberwadi Astral Shrine",[(4,"spyglass",1),(13,"amethyst_shard",3),(22,"gold_ingot",2)]),
    (0,-7,15):("Emberwadi Hidden Founder's Chamber",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def emberwadi_cliff_city():
    v=Voxels(radius=80,low=-13,high=69)
    # Highly irregular semicrescent of red sandstone geology behind the
    # city. Broad supporting base, layered strata, the upper skyline rises
    # unevenly from west to east. No uniform square wall.
    # Curved canyon foundations with stepped coastal-like sandstone shelves.
    # Architecture and approach avenues retain explicit supports.
    for cx,cz,r in ((-38,10,26),(-14,15,28),(14,15,28),(38,10,25),(-39,-17,13),(39,-17,12),(0,-16,16)):
        for y in range(-4,1):
            v.octagon(cx,cz,y,y,r+(2 if y<-2 else 0),RED)
    v.box(-46,-3,-14,46,-1,20,RED)
    v.box(-3,-3,-27,3,0,-12,SAND)
    v.box(0,-3,31,48,0,34,RED)
    for x in range(-55,56):
        for z in range(0,37):
            q=(x/57)**2+((z-19)/22)**2
            if q<1:
                h=max(3,round(33*max(0,1-q)**0.55)+round(5*math.sin(x/11))+round(2*math.cos(z/3)))
                for y in range(1,h+1):
                    v.set(x,y,z,RED if y%7 else SAND)
    # Terraced sandstone stair courses and irregular projecting cliff feet.
    for cx,cz,r in ((-48,-2,8),(-34,4,7),(47,5,8),(32,5,6),(-52,19,6),(52,24,7)):
        for y in range(1,8):
            rr=max(2,r-y//2)
            v.disk(cx,cz,y,y,rr,RED if y%3 else SAND)
    # Three streets: shaded lower market, open raised inn gallery and
    # upper shrine terrace. Hollow rock-carved frontage supports upper rock.
    v.box(-46,0,-13,46,0,13,SAND)
    v.box(-44,1,4,44,10,19,AIR)
    v.box(-44,0,4,44,0,19,CUT)
    v.box(-42,12,10,42,12,29,SAND)
    v.box(-40,13,11,40,22,28,AIR)
    # Solid cliff terrace crossbeams and deep continuous arched facade
    # with a genuinely walkable lower market.
    for x in range(-42,43,12):
        pillar(v,x,4,1,11,COLUMN,COPPER)
        v.box(x-2,12,2,x+2,12,6,SAND)
        for z in (8,16):pillar(v,x,z,1,10,SAND,RED)
    for cx in range(-36,37,12):
        arch(v,cx,1,3,5,8,2,SAND,COPPER)
        v.box(cx-2,1,4,cx+2,5,7,AIR)
        # Each market bay has different actual fixtures (fabric, stone,
        # food and manuscript shops).
        decor=[WOOD,BOOK,AMBER,RED][((cx+36)//12)%4]
        v.box(cx-4,1,12,cx-2,2,16,decor)
        v.box(cx+2,1,15,cx+4,1,17,WOOD)
        v.set(cx+3,2,16,GOLD if cx%2 else AMETHYST)
    # Upper gallery: raised room groups and individual carved balconies.
    for x in range(-40,41,10):
        for z in (12,25):
            pillar(v,x,z,13,22,COLUMN,RED)
        v.box(x-2,23,10,x+2,23,27,SAND)
        v.box(x-3,24,10,x+3,24,12,COPPER)
    for cx in (-35,-23,-10,10,23,35):
        arch(v,cx,13,10,4,7,1,SAND,RED)
        v.box(cx-3,13,12,cx+3,16,14,AIR)
        for z in (16,22):
            v.box(cx-3,13,z-1,cx-1,13,z+1,WOOD)
            v.set(cx-2,14,z,BOOK if cx<0 else AMBER)
        v.box(cx-3,12,8,cx+3,12,11,CUT)
        for x in (cx-3,cx+3):v.set(x,13,8,GOLD)
    # Real external double-flight staircase linking the lower city and
    # upper galleries through a broad western and eastern switchback.
    for side in (-1,1):
        cx=side*33
        for z in range(-3,10):
            y=z+3
            v.box(cx-2,0,z,cx+2,y,z,STONE)
            v.box(cx-2,y+1,z,cx+2,y+3,z,AIR)
        v.box(cx-2,12,9,cx+2,12,15,CUT)
        v.box(cx-2,13,9,cx+2,15,15,AIR)
    # Monumental rock-cut palace facade rising through the two gallery
    # levels; giant carved triple iwan, secondary sandstone pinnacles.
    v.box(-13,1,1,13,28,5,RED)
    v.box(-9,1,2,9,21,5,AIR)
    for z,half,height in ((-1,10,20),(1,8,18),(3,6,16)):
        arch(v,0,1,z,half,height,2,SAND,COPPER)
    for x in (-12,12):
        for z in (0,5):pillar(v,x,z,1,28,COLUMN,RED)
        v.box(x-3,29,-1,x+3,30,6,SAND)
        for y in range(31,39):
            r=max(1,3-(y-31)//3);v.octagon(x,2,y,y,r,RED)
        finial(v,x,2,39,GOLD)
    for x in range(-10,11,4):
        v.box(x-1,24,0,x+1,26,4,AMBER)
        v.box(x-2,23,-1,x+2,23,4,SAND)
        v.set(x,27,1,GOLD)
    v.box(-14,28,0,14,30,6,SAND)
    for x in range(-12,13,4):
        v.box(x-1,31,0,x+1,32,5,RED)
        v.set(x,33,2,GOLD)
    # Actual civic oasis square and shaded cloth-like market awnings.
    v.disk(0,-12,-1,-1,9,PRISM)
    v.disk(0,-12,0,0,7,WATER)
    v.disk(0,-12,0,0,9,SAND,8)
    for cx,cz in ((-20,-12),(20,-12),(-40,-10),(40,-10)):
        v.box(cx-6,0,cz-4,cx+6,0,cz+4,CUT)
        for x in (cx-5,cx+5):
            for z in (cz-3,cz+3):pillar(v,x,z,1,8,COLUMN,COPPER)
        for x in range(cx-6,cx+7):
            y=9+round(4*(1-((x-cx)/6)**2))
            v.box(x,y-2,cz-5,x,y,cz+5,RED if (x+cx)%3 else SAND)
        for x in (cx-2,cx+2):
            v.box(x-1,1,cz-1,x+1,1,cz+1,WOOD);v.set(x,2,cz,AMETHYST if cx>0 else GLASS)
    # Actual upper plaza shrine with distinct stepped rectangular
    # sanctuary rather than another dome; high glazed lantern tower.
    v.box(17,12,16,33,12,29,CUT)
    for x in (18,32):
        for z in (17,28):pillar(v,x,z,13,23,COLUMN,RED)
    for z in (17,28):arch(v,25,13,z,6,8,1,SAND,COPPER)
    v.box(17,24,16,33,24,29,SAND)
    for y,r in ((25,7),(26,6),(27,5),(28,4),(29,3)):
        v.octagon(25,22,y,y,r,REDSAND if False else RED,max(1,r-2))
    v.column(25,22,24,30,COLUMN)
    v.box(23,30,20,27,35,24,SAND)
    v.box(24,31,21,26,34,23,AMBER)
    v.box(22,36,19,28,36,25,CUT);finial(v,25,22,37,GOLD)
    # West upper inn: individually sheltered lounge and reading balcony.
    v.box(-35,12,15,-18,12,29,CUT)
    for x in (-34,-19):
        for z in (16,28):pillar(v,x,z,13,20,COLUMN,COPPER)
    for z in (16,28):arch(v,-26,13,z,5,6,1,SAND,RED)
    for x in range(-36,-17):
        y=21+round(5*(1-((x+26)/9)**2))
        v.box(x,y-2,14,x,y,30,RED if x%3 else SAND)
    v.box(-31,13,18,-29,13,22,WOOD);v.set(-30,14,20,BOOK)
    # Secret founder chamber behind accessible oasis street descent.
    v.box(-10,-11,8,10,-5,25,SLATE)
    v.box(-8,-7,10,8,-4,23,AIR)
    v.box(-8,-8,10,8,-8,23,CUT)
    for z in range(32,23,-1):
        y=round(-8*(32-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,22,1,-8,24,CUT);v.box(-1,-7,22,1,-5,24,AIR)
    mosaic(v,0,15,-8,6,SAND,COPPER)
    for x in (-6,6):
        for z in (12,18,22):pillar(v,x,z,-7,-4,COLUMN,RED)
        v.box(x-1,-7,15,x+1,-6,18,BOOK)
    # Actual lower rear service lane to hidden founder descent.
    v.box(44,0,-5,48,0,33,SAND);v.box(44,1,-5,48,3,33,AIR)
    v.box(0,0,32,48,0,34,SAND);v.box(0,1,32,48,3,34,AIR)
    # Dune gardens with palm-like trees, wadi rocks and asymmetric edges.
    for cx,cz,r in ((-48,-17,8),(-27,-24,7),(26,-24,6),(49,-13,7),(-54,15,6),(54,22,7)):
        for y in range(-3,1):v.disk(cx,cz,y,y,max(2,r-(y+3)//2),RED if y<0 else SAND)
        v.set(cx,1,cz,GARDEN);v.column(cx,cz,2,8,LOG)
        for dx,dz in ((3,0),(-3,0),(0,3),(0,-3),(2,2),(-2,-2)):
            for i in range(4):
                xx=cx+round(dx*i/3);zz=cz+round(dz*i/3)
                v.box(xx-1,7,zz-1,xx+1,8,zz+1,LEAF)
            v.disk(cx+dx,cz+dz,7,7,1,LEAF)
        v.disk(cx,cz,9,9,2,LEAF2)
    # Reinforce decorative arch fragments left above functional ramp
    # clearance with stone backing to the actual cliff.
    for x in (-34,-31,31):v.box(x,7,0,x,7,4,SAND)
    for x,y in ((-5,7),(5,7),(-3,8),(3,8),(-2,9),(2,9)):
        v.box(x,y,5,x,y+1,6,SAND)
    # Second large visual pass: expose actual occupied rock-cut galleries
    # to the outer canyon instead of letting the decorative cliff hide all
    # urban architecture. The original stair and upper routes are retained.
    for side in (-1,1):
        a,b=sorted((side*16,side*43))
        v.box(a,13,0,b,21,10,AIR)
        v.box(a,12,0,b,12,10,SAND)
        for cx in (side*19,side*29,side*39):
            # Individually recessed iwan bays and stepped sandstone frames.
            for x in (cx-4,cx+4):
                pillar(v,x,0,13,24,COLUMN,RED)
                v.box(x-2,25,-2,x+2,25,2,SAND)
                v.set(x,26,0,GOLD)
            for z in (0,3):
                arch(v,cx,13,z,3,8,1,SAND,COPPER if abs(cx)==29 else RED)
            v.box(cx-2,13,-1,cx+2,17,5,AIR)
            v.box(cx-3,12,-2,cx+3,12,5,CUT)
            for x in (cx-3,cx+3):
                v.set(x,13,-2,RED);v.set(x,14,-2,GOLD)
            # Unequal roof shrines carved into the skyline, not domes.
            v.box(cx-3,22,0,cx+3,22,5,SAND)
            for y in range(23,28+(abs(cx)%4)):
                rr=max(1,3-(y-23)//2)
                v.box(cx-rr,y,0,cx+rr,y,4,RED)
            v.set(cx,28+(abs(cx)%4),2,GOLD)
        for x in range(a,b+1):
            v.box(x,23,0,x,23,2,CUT)
            if x%4==0:v.set(x,24,1,GOLD)
    # Layered cliff facade relief on the lower market, with actual street
    # thresholds and thick bronze-shadowed porticoes.
    for cx in (-36,-24,24,36):
        for x in (cx-4,cx+4):
            pillar(v,x,-1,1,10,COLUMN,RED)
            v.box(x-2,11,-3,x+2,11,1,SAND)
            v.set(x,12,-1,GOLD)
        arch(v,cx,1,-1,4,8,2,SAND,RED)
        v.box(cx-2,1,-3,cx+2,4,5,AIR)
    # Along the irregular stone edge, add rough stepped terraces and
    # asymmetrical vegetation to disguise the large rectangular plinth.
    for cx,cz,r in ((-55,-5,7),(-53,30,7),(54,-5,7),(56,29,6),(-39,-28,6),(37,-28,7)):
        for y in range(-4,1):
            rr=max(2,r-(y+4)//2)
            v.disk(cx,cz,y,y,rr,RED if y<0 else SAND)
        for dx,dz in ((0,0),(-2,1),(2,-1)):
            v.set(cx+dx,1,cz+dz,GARDEN)
            v.set(cx+dx,2,cz+dz,LEAF)
    # Preserve real access stair widths after new exposed galleries.
    for side in (-1,1):
        cx=side*33
        for z in range(-3,10):
            y=z+3
            v.box(cx-2,0,z,cx+2,y,z,STONE)
            v.box(cx-2,y+1,z,cx+2,y+3,z,AIR)
    for x in (-35,-23,35):v.box(x,22,10,x,24,12,SAND)
    # The formerly uninhabited crest gains its own urban neighbourhood:
    # cut sandstone terraces, independent high civic tower, occupied sky
    # houses and actual winding rock-cut route from the upper market.
    v.box(-17,30,15,17,32,31,RED)
    v.box(-16,32,16,16,32,30,CUT)
    # A straight stair from the upper gallery through the rock, exits on
    # the crest; local cut is explicit and every tread is supported.
    for x in range(-20,1):
        y=12+(x+20)
        v.box(x,y-2,18,x,y,20,SAND)
        v.box(x,y+1,18,x,y+3,20,AIR)
    v.box(-21,12,16,-19,12,20,SAND);v.box(-21,13,16,-19,15,20,AIR)
    v.box(0,32,18,8,32,20,CUT);v.box(0,33,18,8,35,20,AIR)
    # Central high watch/civic tower, four-sided pointed balconies and
    # stepped cupola, different from the low rock-cut temples.
    v.box(4,32,22,12,32,30,CUT)
    v.octagon(8,26,33,46,5,SAND,3)
    v.octagon(8,26,33,45,3,AIR)
    v.box(6,33,20,10,36,23,AIR)
    for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
        x=8+dx;z=26+dz
        pillar(v,x,z,33,46,COLUMN,COPPER)
        for y in (37,42):
            v.box(x-1,y,z-1,x+1,y+2,z+1,RED)
            v.set(x,y+1,z,AMBER)
            v.box(x-2,y+3,z-2,x+2,y+3,z+2,CUT)
    for y,r in ((47,6),(48,5),(49,4),(50,3),(51,2)):
        v.octagon(8,26,y,y,r,RED,max(1,r-2))
    v.column(8,26,46,52,COLUMN);finial(v,8,26,52,GOLD)
    # Twin irregular housing groups -- one vaulted home, one open
    # planted rooftop terrace, and a distinct sheltered trade pavilion.
    for cx,cz,rx,rz in ((-10,23,5,4),(-4,28,4,3)):
        v.box(cx-rx,32,cz-rz,cx+rx,32,cz+rz,SAND)
        v.box(cx-rx,33,cz-rz,cx+rx,39,cz+rz,RED)
        v.box(cx-rx+1,33,cz-rz+1,cx+rx-1,38,cz+rz-1,AIR)
        v.box(cx-1,33,cz-rz-1,cx+1,36,cz-rz+1,AIR)
        for x in (cx-rx,cx+rx):pillar(v,x,cz-rz,33,40,COLUMN,COPPER)
        for x in (-2,2):
            v.box(cx+x,35,cz+rz,cx+x,37,cz+rz+1,AMBER)
            v.box(cx+x-1,34,cz+rz,cx+x+1,34,cz+rz+1,SAND)
        for x in range(cx-rx-1,cx+rx+2):
            y=40+round(4*(1-((x-cx)/(rx+1))**2))
            v.box(x,y-1,cz-rz-1,x,y,cz+rz+1,RED if cx< -5 else CUT)
        v.box(cx-rx+2,33,cz+1,cx-rx+3,33,cz+2,WOOD)
        v.set(cx-rx+2,34,cz+1,LIGHT)
    v.box(12,32,15,19,32,22,CUT)
    for x in (13,18):
        for z in (16,21):pillar(v,x,z,33,40,COLUMN,COPPER)
    for x in range(12,20):
        y=41+round(3*(1-((x-15.5)/4)**2))
        v.box(x,y-1,15,x,y,22,COPPER if x%3 else SAND)
    v.box(15,33,19,17,33,20,WOOD);v.set(16,34,19,BOOK)
    v.box(8,32,17,15,32,20,SAND);v.box(8,33,17,15,35,20,AIR)
    # Rear canyon facade no longer reads as monotonous layered rock.
    # A narrow, real procession balcony along a series of sculpted niches.
    for cx in (-31,-18,18,31):
        yy=20 if abs(cx)==31 else 24
        v.box(cx-5,yy,27,cx+5,yy,35,SAND)
        v.box(cx-4,yy+1,29,cx+4,yy+7,34,AIR)
        for x in (cx-4,cx+4):pillar(v,x,35,yy+1,yy+8,COLUMN,RED)
        arch(v,cx,yy+1,35,3,6,2,SAND,COPPER)
        v.box(cx-1,yy+1,31,cx+1,yy+1,32,WOOD)
        v.box(cx-5,yy-3,33,cx+5,yy-1,35,RED)
        v.box(cx-4,yy+9,33,cx+4,yy+9,35,SAND)
    # Carved approach stairs to the upper dwellings. Keep the crest path
    # clear despite older ornamental pillars and the new city fixtures.
    for x in range(-20,1):
        y=12+(x+20)
        v.box(x,y-2,18,x,y,20,SAND)
        v.box(x,y+1,18,x,y+3,20,AIR)
    v.box(0,32,18,8,32,20,CUT);v.box(0,33,18,8,35,20,AIR)
    v.box(-11,32,18,-8,32,21,CUT);v.box(-11,33,18,-8,35,21,AIR)
    for label,x,y,z in [('Dune entrance',0,1,-27),('Oasis approach',0,1,-22),('Central iwan',0,1,-2),('West market',-27,1,7),('East stone market',27,1,10),('West stair',-33,1,-3),('East stair',33,1,-3),('West upper inn',-25,13,17),('East upper shrine',24,13,15),('Upper gallery',0,13,19),('Rear founder descent',0,1,32),('Founder chamber',0,-7,16)]:
        v.goal(label,x,y,z)
    v.goal('Crest stair approach',-20,13,19)
    v.goal('Crest public street',2,33,19)
    v.goal('High civic tower',8,33,25)
    v.goal('Crest merchant pavilion',15,33,18)
    # Civic tower acquires an independently usable high survey level.
    v.octagon(8,26,41,41,3,CUT)
    ex,ez=supported_spiral(v,8,26,32,41,2)
    v.box(ex,42,ez,ex,44,ez,AIR)
    v.box(7,42,25,9,44,27,AIR);v.box(7,41,25,9,41,27,CUT)
    v.box(9,41,26,9,41,27,CUT);v.box(9,42,26,9,43,27,BOOK);v.set(9,44,27,LIGHT)
    cells=[(x,-2) for x in range(-2,3)]+[(2,z) for z in range(-1,3)]+[(x,2) for x in range(1,-3,-1)]+[(-2,z) for z in range(1,-2,-1)]
    for i,y in enumerate(range(32,42)):
        dx,dz=cells[i%len(cells)];v.box(8+dx,y+1,26+dz,8+dx,y+3,26+dz,AIR)
    v.box(8,33,25,8,35,25,AIR)
    v.goal('High civic survey archive',8,42,26)
    # The rear canyon galleries become actual occupied residential streets.
    # Western route rises through rock from upper market to two rear
    # chambers. The eastern crest gains a distinct terraced observatory.
    supported_stair(v,-32,25,-32,33,12,20,3,SAND)
    v.box(-36,20,32,-27,20,35,CUT);v.box(-36,21,32,-27,23,35,AIR)
    v.box(-36,20,33,-26,20,40,SAND);v.box(-36,19,33,-26,19,40,RED)
    v.box(-36,21,33,-30,29,39,RED);v.box(-35,21,34,-31,28,38,AIR)
    v.box(-30,21,35,-29,25,37,AIR)
    for x in (-36,-33,-30):
        pillar(v,x,39,21,30,COLUMN,COPPER)
        v.box(x-1,24,40,x+1,27,40,AMBER)
        v.box(x-2,23,40,x+2,23,41,SAND)
    for x in range(-37,-28):
        y=31+round(5*(1-abs(x+33)/4));v.box(x,y-2,32,x,y,40,RED if x%3 else SAND)
    v.box(-35,21,37,-32,21,38,WOOD);v.set(-34,22,37,LIGHT)
    v.box(-29,20,32,-26,20,40,CUT);v.box(-29,21,32,-26,23,40,AIR)
    supported_stair(v,-32,25,-32,33,12,20,3,SAND)
    # Real narrow street continues onto the higher inner balcony,
    # with a covered scholar chamber cut directly into the canyon.
    supported_stair(v,-26,35,-18,35,20,24,3,CUT)
    v.box(-19,24,33,-15,24,36,CUT);v.box(-19,25,33,-15,27,36,AIR)
    v.box(-22,24,29,-14,24,36,SAND);v.box(-21,25,30,-15,31,34,AIR)
    for x in (-21,-16):
        pillar(v,x,36,25,32,COLUMN,RED);v.box(x-1,29,36,x+1,30,37,AMBER)
    arch(v,-18,25,36,3,7,2,SAND,COPPER)
    v.box(-20,25,31,-16,25,32,WOOD);v.set(-18,26,31,BOOK)
    supported_stair(v,-26,35,-18,35,20,24,3,CUT)
    # Irregular eastern crest extensions carry an inhabited observation
    # pavilion on strong cut-stone corbels rather than another tiny box.
    v.box(17,26,19,30,28,31,RED);v.box(17,28,19,30,28,31,CUT)
    v.octagon(26,26,29,40,6,SAND,4);v.octagon(26,26,29,39,4,AIR)
    v.box(20,29,24,22,33,28,AIR)
    for x,z in circle_points(26,26,6)[::3]:
        pillar(v,x,z,29,41,COLUMN,COPPER)
        v.box(x,33,z,x,37,z,AMBER)
    for y in range(41,49):
        rr=max(1,6-(y-41)//2);v.octagon(26,26,y-1,y,rr,COPPER,max(0,rr-2))
    finial(v,26,26,49,GOLD)
    v.box(25,29,28,28,29,29,WOOD);v.set(26,30,28,AMETHYST)
    v.box(15,32,18,19,32,20,CUT);v.box(15,33,18,19,35,20,AIR)
    supported_stair(v,18,20,22,20,32,28,3,SAND)
    v.box(21,28,20,22,28,26,CUT);v.box(21,29,20,22,31,26,AIR)
    supported_stair(v,18,20,22,20,32,28,3,SAND)
    # More natural sandstone shelves, tied to the cliff rather than a
    # broad universal base, vegetation in locally held rock pockets.
    for cx,z,h in ((-45,32,14),(-41,35,10),(44,31,13),(36,38,8)):
        for y in range(h-5,h+1):
            rr=max(2,5-(h-y)//2);v.disk(cx,z,y,y,rr,RED if y<h else SAND)
        v.line((cx,h-5,z),(cx,h-5,z-5),RED,2)
        v.column(cx,z,h+1,h+4,LOG);v.disk(cx,z,h+4,h+5,2,LEAF)
    v.set(-31,17,26,AIR)
    v.goal('West rear sandstone house',-33,21,36)
    v.goal('Higher rear scholar chamber',-18,25,33)
    v.goal('East crest observatory',26,29,26)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
