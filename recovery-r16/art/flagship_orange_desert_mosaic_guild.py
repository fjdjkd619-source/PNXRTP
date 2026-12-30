from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_orange_desert_mosaic_guild'
CHESTS={(-13,3,-4):('Ochre Mosaic Artisan Chest',[]),(13,3,-4):('Ceramic Color Merchant Chest',[]),(0,14,-4):('Upper Pattern Archive',[]),(0,3,11):('Hidden Glass Tessera Chest',[])}
SPAWNERS={}
def orange_desert_mosaic_guild():
    v=Voxels(radius=42,low=-3,high=40)
    ochre='orange_terracotta';red='red_sandstone';cream='smooth_sandstone';blue='blue_terracotta';green='green_terracotta';white='white_terracotta'
    # Sparse pad bearings deliberately matched to the four arcade pillars and vault supports.
    for x,z in ((-19,-7),(-8,-7),(8,-7),(19,-7),(-19,7),(-8,7),(8,7),(19,7),(0,0),(0,10)):
        v.box(x-1,0,z-1,x+1,2,z+1,STONE);v.box(x-2,2,z-2,x+2,2,z+2,red)
    v.box(-21,2,-9,21,2,9,cream)
    # Opposite distinct workshop arcade wings, deep inset color panels and staggered roof levels.
    for side in (-1,1):
        cx=side*14
        v.box(cx-7,3,-8,cx+7,11,8,cream);v.box(cx-6,3,-7,cx+6,10,7,AIR)
        v.box(cx-2,3,8,cx+2,7,9,AIR)
        for z in (-6,0,6):
            x=cx+side*7
            pillar(v,x+side,z,3,11,COLUMN,red)
            v.box(x+side,5,z-1,x+side,9,z+1,'orange_stained_glass')
            v.box(x+side*2,4,z-2,x+side*2,4,z+2,ochre)
            v.box(x+side*2,10,z-2,x+side*2,10,z+2,blue)
            v.set(x+side*2,11,z,GOLD)
        for x in (cx-5,cx+5):
            for z in (-9,9):
                arch(v,x,3,z,2,7,1,cream,ochre);pillar(v,x,z,3,11,COLUMN,red)
        if side<0:
            # Jagged sawtooth terracotta studio roof with actual clerestory window strips.
            for x in range(cx-8,cx+9):
                yy=12+(x-cx+8)%6
                v.box(x,yy-1,-9,x,yy,9,ochre)
                if (x-cx+8)%6==5:
                    v.box(x+1,12,-9,x+1,yy,9,'yellow_stained_glass')
                    v.box(x+1,yy,-10,x+1,yy,-9,cream)
                    v.box(x+1,yy,9,x+1,yy,10,cream)
                if x%3==0:v.box(x,yy,-9,x,yy+1,9,blue)
                v.set(x,yy+1,-9,cream);v.set(x,yy+1,9,cream)
        else:
            for z in range(-9,10):
                yy=12+round(6*(1-abs(z)/9))
                v.box(cx-8,yy-1,z,cx+8,yy,z,blue if z%3 else ochre)
                v.set(cx-8,yy+1,z,cream);v.set(cx+8,yy+1,z,cream)
        for x in (cx-4,cx+4):
            v.box(x-2,3,-5,x+2,3,-3,WOOD);v.set(x,4,-4,LANTERN)
            v.box(x,3,4,x,6,6,BOOK)
    # Main pattern hall, open triple arch with carved tympanum and deliberately tiled façade.
    v.box(-6,13,-8,6,13,6,cream);v.box(-6,14,-8,6,20,6,red);v.box(-5,14,-7,5,19,5,AIR)
    v.box(-2,14,6,2,18,6,AIR)
    for x in (-5,5):
        for z in (-8,6):pillar(v,x,z,3,20,COLUMN,red)
    for z in (-8,6):arch(v,0,3,z,4,9,2,cream,ochre)
    for x in (-4,0,4):
        v.box(x-1,16,-8,x+1,19,-8,'cyan_stained_glass')
        v.box(x-1,14,-6,x+1,14,-5,WOOD);v.set(x,15,-5,LIGHT)
    # Massive tilted fan of mosaic panels over the entrance, concentric geometric inlaid ribs.
    for y in range(21,34):
        r=max(2,round(10*math.sqrt(max(.04,1-((y-24)/11)**2))))
        for x in range(-r,r+1):
            z=-3+round((y-21)*.45)
            q=max(abs(x),abs(y-26))
            mat=cream if abs(x)==r or q%4==0 else blue if (x+y)%5<2 else green if (x-y)%5<2 else ochre
            v.box(x,y,z-1,x,y,z+1,mat)
            if (x+y)%7==0:v.set(x,y,z+2,GOLD)
            if y>21:
                pz=-3+round((y-22)*.45)
                v.box(x,y-1,min(pz,z),x,y,max(pz,z),mat)
    v.box(-3,20,-4,3,21,0,red);v.column(0,2,32,36,GOLD);v.set(0,37,2,LIGHT)
    for x in (-7,7):
        v.line((x,12,6),(x,20,-1),cream,1)
        v.line((x,20,-1),(x,24,0),ochre,1)
    # Three projecting patterned panels on actual rear and side walls, each backed by carved veneer.
    for x in (-5,0,5):
        v.box(x-2,15,-9,x+2,19,-9,cream)
        for yy in range(16,19):
            for xx in range(x-1,x+2):v.set(xx,yy,-10,blue if (xx+yy)%2 else ochre)
        v.box(x-2,19,-10,x+2,19,-9,cream);v.set(x,20,-10,GOLD)
    # Raised chambers and hidden materials locker with a real upper staircase.
    supported_stair(v,-6,9,-6,-2,2,13,1,cream)
    v.box(-6,13,-2,-5,13,1,cream);v.box(-6,14,-2,-5,16,1,AIR)
    for side in (-1,1):v.box(side*6,3,-2,side*9,6,2,AIR)
    v.box(-5,2,9,5,2,13,cream);v.box(-5,3,9,5,7,13,red);v.box(-4,3,9,4,6,12,AIR);v.box(-2,3,8,2,6,9,AIR);v.box(-5,8,9,5,8,13,ochre)
    supported_stair(v,0,15,0,13,0,2,3,cream)
    supported_stair(v,-6,8,-6,-3,2,13,1,cream)
    v.box(-6,14,-3,-5,16,1,AIR)
    v.box(-6,2,8,-2,2,9,cream);v.box(-6,3,8,-2,5,9,AIR)
    v.box(-6,2,5,-2,2,8,cream);v.box(-5,3,5,-2,5,8,AIR)
    supported_stair(v,-6,8,-6,-3,2,13,1,cream)
    v.goal('guild entrance',0,3,5);v.goal('west mosaic artisan',-13,3,0);v.goal('east ceramic merchant',13,3,0);v.goal('upper pattern archive',0,14,0);v.goal('hidden tessera locker',0,3,10)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,cream);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
