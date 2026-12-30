from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_mycelial_alchemy_undercity'
CHESTS={(-20,1,-2):('Spore Pharmacist Chest',[]),(20,1,-2):('Mycelium Merchant Chest',[]),(0,17,-6):('Lantern Canopy Treasury',[]),(-15,-11,6):('Subterranean Distillery Chest',[]),(15,-23,6):('Secret Mycelial Codex',[])}
SPAWNERS={}
def mycelial_alchemy_undercity():
    v=Voxels(radius=60,low=-35,high=55)
    bark='dark_oak_log';cap='red_mushroom_block';goldcap='brown_mushroom_block';stem='mushroom_stem'
    # irregular underground geological terraces and two independent community grottoes
    for cx,cz,r in ((-22,-7,14),(18,-5,17),(0,15,19)):
        v.disk(cx,cz,-3,-1,r,DARK);v.disk(cx,cz,0,0,r,MOSS)
        for k in range(5):v.disk(cx,cz,-6+k,-6+k,max(3,r-4+k),STONE)
    v.box(-28,0,-8,28,0,13,MOSS)
    # Vast mushrooms with curved stems and tiered parasols, hollow inhabited central cap.
    for cx,cz,h,r,pal in ((-22,-5,21,13,cap),(21,-6,26,15,goldcap),(0,11,37,19,cap)):
        v.disk(cx,cz,1,1,5,stem)
        for y in range(1,h):
            xx=cx+round(2*math.sin(y/h*math.pi));rr=3 if y<6 else 2
            v.disk(xx,cz,y,y,rr,stem)
        for k in range(8):
            rr=max(2,round(r*math.sqrt(max(.02,1-(k/8)**2))))
            v.disk(cx,cz,h+k,h+k,rr,pal)
            if k<=1:
                for x,z in circle_points(cx,cz,rr-1):v.set(x,h+k,z,LIGHT if (x+z)%4==0 else stem)
        for i in range(-r+3,r-2,5):
            for j in range(-r+3,r-2,5):
                if i*i+j*j<(r-2)**2:v.set(cx+i,h+7-round((i*i+j*j)/r**2*4),cz+j,stem)
        for x,z in circle_points(cx,cz,r-2):
            v.column(x,z,h-3,h-1,stem);v.set(x,h-4,z,LIGHT)
    # artisan halls, deep carved arches and timber shelves
    for side in (-1,1):
        cx=side*20
        v.box(cx-9,1,-8,cx+9,9,6,SLATE);v.box(cx-8,1,-7,cx+8,8,5,AIR)
        v.box(cx-4,1,6,cx+4,5,6,AIR)
        for x in range(cx-6,cx+7,6):
            pillar(v,x,-8,1,9,COLUMN,AMETHYST)
            v.box(x-1,4,-8,x+1,7,-8,'purple_stained_glass')
        for x in (cx-6,cx+6):
            v.box(x-2,1,-5,x+2,1,-3,WOOD);v.set(x,2,-4,LIGHT)
            v.box(x,1,2,x,4,4,BOOK)
        for k in range(4):v.box(cx-10+k,10+k,-9+k,cx+10-k,10+k,7-k,MOSS if k%2==0 else cap)
    # Secondary fungal homes: four distinct inhabited caps, staggered side niches and lighted stalls.
    for i,(cx,cz,r,h) in enumerate(((-13,15,7,9),(11,19,6,8),(-32,-2,5,7),(30,2,6,10))):
        v.disk(cx,cz,-1,0,r,STONE);v.disk(cx,cz,1,1,r-1,WOOD)
        v.disk(cx,cz,2,h-1,r-2,stem);v.disk(cx,cz,2,h-2,r-3,AIR)
        v.box(cx-1,2,cz+r-3,cx+1,4,cz+r-2,AIR)
        v.box(cx-1,1,cz+r-2,cx+1,1,cz+r,WOOD)
        v.box(cx-1,0,cz+r-1,cx+1,0,cz+r+1,MOSS)
        for k in range(4):v.disk(cx,cz,h+k,h+k,max(2,r-k),goldcap if i%2 else cap)
        for x,z in circle_points(cx,cz,r-1):v.set(x,h-1,z,LIGHT)
        v.box(cx-1,2,cz-1,cx+1,2,cz-1,WOOD)
        v.set(cx,3,cz-1,LANTERN)
    # textured root accents and hanging spore lamps along public routes
    for cx,cz in ((-22,-5),(21,-6),(0,11)):
        for dx,dz in ((4,4),(-4,3),(3,-4),(-3,-4)):
            v.line((cx,1,cz),(cx+dx,0,cz+dz),stem,1)
    for x in (-9,9):
        for z in (8,14,20):
            v.column(x,z,1,4,LOG);v.set(x,5,z,LIGHT)
    # elevated actual public apothecary lantern gallery at 16, connected by broad staircase
    v.box(-11,16,-11,11,16,5,WOOD);v.box(-11,17,-11,11,24,5,bark);v.box(-10,17,-10,10,23,4,AIR)
    v.box(-8,17,5,-4,20,5,AIR)
    for x in (-7,0,7):
        v.box(x-1,20,-11,x+1,23,-11,'magenta_stained_glass')
        v.box(x-2,17,-8,x+2,17,-7,WOOD);v.set(x,18,-7,LIGHT)
    for k in range(5):v.box(-12+k,25+k,-12+k,12-k,25+k,6-k,cap)
    supported_stair(v,-6,21,-6,5,0,16,3,WOOD)
    v.box(-7,16,4,-5,16,5,WOOD);v.box(-7,17,4,-5,20,5,AIR)
    # two subterranean guild levels: distillery, private codex shrine and crystal columns
    v.box(-27,-13,-10,27,-1,20,DARK);v.box(-25,-11,-8,25,-2,18,AIR);v.box(-25,-12,-8,25,-12,18,STONE)
    supported_stair(v,7,11,7,-1,0,-12,3,STONE)
    for x in (-22,-13,13,22):
        for z in (-4,5,14):
            pillar(v,x,z,-11,-2,COLUMN,AMETHYST);v.set(x,-6,z,LIGHT)
    for x in (-19,-11,11,19):
        v.box(x-2,-11,0,x+2,-10,3,COPPER);v.set(x,-9,2,LIGHT)
    v.box(-5,-11,10,5,-11,14,AMETHYST)
    v.box(-25,-25,0,25,-13,23,SLATE);v.box(-23,-23,2,23,-14,21,AIR);v.box(-23,-24,2,23,-24,21,STONE)
    supported_stair(v,-8,0,-8,12,-12,-24,3,STONE)
    for x in (-19,-10,10,19):
        for z in (5,16):
            pillar(v,x,z,-23,-14,COLUMN,AMETHYST)
            v.box(x-2,-23,z-1,x+2,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.box(9,-23,4,9,-15,13,SLATE);v.box(9,-23,8,9,-20,10,AIR)
    v.box(15,-23,11,19,-22,13,AMETHYST)
    v.goal('mycelial market',0,1,18);v.goal('west pharmacy',-20,1,1);v.goal('east merchant',20,1,1);v.goal('canopy library',0,17,0);v.goal('distillery guild',-15,-11,10);v.goal('lower hidden research',15,-23,10)
    for i,(cx,cz) in enumerate(((-13,15),(11,19),(-32,-2),(30,2))):v.goal('fungal artisan home '+str(i),cx,2,cz+1)
    # Dense fungal settlements occupy the lower stems rather than
    # a handful of repeated circular huts. West has a woven infusion
    # loft; east has an open cap-shaped communal market and storage bay.
    v.box(-30,7,-4,-15,8,7,WOOD)
    for x in (-29,-16):
        for z in (-3,6):
            v.line((x,1,z),(x,7,z),stem,1);pillar(v,x,z,9,16,LOG,AMETHYST)
    v.box(-29,9,-3,-16,16,6,bark);v.box(-28,9,-2,-17,15,5,AIR)
    v.box(-16,9,1,-15,12,4,AIR)
    for x in (-27,-23,-19):
        v.box(x-1,12,-3,x+1,14,-3,'magenta_stained_glass')
        v.box(x-2,11,-4,x+2,11,-3,WOOD)
        v.box(x-2,15,-4,x+2,16,-3,stem)
    for x in range(-31,-14):
        y=17+round(5*(1-abs(x+23)/8));v.box(x,y-2,-4,x,y,7,cap)
        if x%4==0:v.box(x,y+1,-4,x,y+1,-3,stem)
    v.box(-28,9,-2,-25,9,-1,WOOD);v.set(-26,10,-2,BOOK)
    v.box(-20,9,4,-18,9,5,WOOD);v.set(-19,10,5,LANTERN)
    supported_stair(v,-15,15,-15,7,0,8,1,WOOD)
    v.box(-16,8,5,-14,8,7,WOOD);v.box(-16,9,5,-14,11,7,AIR)
    supported_stair(v,-15,15,-15,7,0,8,1,WOOD)
    # East open mycelial pavilion, staggered narrow supporting stems,
    # open stained petal arches and functional shelves, unlike west.
    v.box(15,9,-1,31,10,11,WOOD)
    for x in (16,30):
        for z in (0,10):
            v.line((x,0,z),(x,9,z),stem,1);pillar(v,x,z,11,18,stem,AMETHYST)
    for z in (0,10):arch(v,23,11,z,7,7,2,stem,AMETHYST)
    v.box(15,19,-1,31,19,11,stem)
    for y in range(20,29):
        r=max(1,8-(y-20));v.octagon(23,5,y-1,y,r,goldcap,max(0,r-2))
    finial(v,23,5,29,LIGHT)
    for x in (18,28):
        v.box(x-1,11,7,x+1,11,9,WOOD);v.set(x,12,8,AMETHYST if x<23 else BOOK)
    supported_stair(v,15,20,15,10,0,10,1,WOOD)
    v.box(15,10,9,17,10,10,WOOD);v.box(15,11,9,17,13,10,AIR)
    supported_stair(v,15,20,15,10,0,10,1,WOOD)
    # Deep vertical laboratory shaft opens between the two buried guilds,
    # with a real upper crossing and lower specimen shelf. Surface
    # market floor stays intact, no artificial cave openings.
    v.box(-4,-23,3,4,-2,9,AIR)
    v.box(-5,-24,2,5,-24,10,CUT)
    for x in (-5,5):
        for z in (2,10):
            pillar(v,x,z,-23,-2,COLUMN,AMETHYST)
            for y in (-19,-13,-7):v.box(x-1,y,z-1,x+1,y+1,z+1,stem)
    v.box(-5,-12,5,5,-12,7,CUT);v.box(-5,-11,6,5,-9,6,AIR)
    for x in (-4,-1,2,4):v.set(x,-11,5,AMETHYST)
    v.box(-2,-23,3,2,-23,4,WOOD);v.set(0,-22,4,LANTERN)
    v.box(-4,-24,8,4,-24,11,STONE);v.box(-4,-23,8,4,-21,11,AIR)
    v.goal('West raised infusion loft',-23,9,2)
    v.box(17,10,5,23,10,10,WOOD);v.box(17,11,5,23,13,10,AIR)
    v.goal('East upper fungal market',23,11,5)
    v.goal('Distillery shaft bridge',0,-11,6)
    v.goal('Lower spore specimen chamber',0,-23,8)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,STONE);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
