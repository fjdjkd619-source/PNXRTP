from architecture import *
from architecture_study08 import supported_spiral
ROOT='fantasy_orichalcum_orrery'
CHESTS={(-45,1,16):('Orichalcum Cartographer Chest',[(0,'paper',4)]),(45,1,16):('Orichalcum Dialmaker Chest',[(0,'copper_ingot',4)]),(0,15,0):('Astronomer Meridian Chest',[(0,'lapis_lazuli',4)]),(0,-9,4):('Ancient Gear Vault',[(0,'gold_ingot',4)]),(15,15,-9):('High Meridian Reliquary',[(0,'diamond',1)])}
SPAWNERS={(0,-9,-5):'minecraft:skeleton'}
def orichalcum_orrery():
    v=Voxels(radius=83,low=-18,high=110)
    bronze='cut_copper';patina='oxidized_copper';terr='orange_terracotta';black=SLATE;iv=WHITE
    # stepped octagonal mountain foundation with terraced approaches
    for y,r in ((-15,44),(-12,48),(-9,55),(-6,63)):
        v.octagon(0,0,y,y+2,r,BASALT)
    v.octagon(0,0,-3,0,66,STONE)
    v.box(-11,-3,58,11,0,69,black);v.box(-6,0,59,6,0,69,iv)
    mosaic(v,0,25,0,22,black,bronze)
    # arcaded astronomers' courtyards, two unlike pavilion footprints
    for side in (-1,1):
        cx=side*45
        v.octagon(cx,16,0,0,13,iv)
        v.octagon(cx,16,1,11,12,black,10);v.octagon(cx,16,1,10,10,AIR)
        v.box(cx-3,1,27,cx+3,6,29,AIR)
        for z in (8,16,24):
            for x in (cx-12,cx+12):
                pillar(v,x,z,1,11,iv,bronze)
                v.box(x-1,4,z-2,x+1,7,z-1,'orange_stained_glass')
        for r,y in ((13,11),(12,12),(11,13),(9,14),(7,15),(5,16),(3,17)):
            v.octagon(cx,16,y,y,r,bronze if y%2 else black)
        v.column(cx,16,18,22,GOLD)
        for z in (10,22):
            v.box(cx-7,1,z,cx-3,1,z+1,WOOD);v.box(cx+3,1,z,cx+7,2,z+1,BOOK)
        for x in (cx-8,cx+8):v.set(x,1,15,LANTERN)
        v.goal('guild '+str(side),cx,1,20)
    # massive buttressed vertical orrery in x/y plane, supported by three mountain towers
    for cx in (-31,0,31):
        for z in (-12,12):
            v.box(cx-8,0,z-8,cx+8,3,z+8,black)
            v.box(cx-6,4,z-6,cx+6,30,z+6,DARK)
            v.box(cx-5,4,z-5,cx+5,29,z+5,AIR)
            for x in (cx-6,cx+6):
                pillar(v,x,z,4,30,iv,bronze)
                for yy in (9,17,25):v.box(x,yy,z-3,x,yy+3,z+3,'orange_stained_glass')
            for yy in (12,22,30):v.box(cx-7,yy,z-7,cx+7,yy,z+7,bronze)
            v.box(cx-4,31,z-4,cx+4,33,z+4,black)
            v.box(cx-2,4,z+5,cx+2,8,z+7,AIR)
    # high transverse meridian hall, walkable balcony and arch colonnade
    v.box(-38,13,-17,38,14,17,iv)
    for x in range(-34,35,8):
        for z in (-16,16):pillar(v,x,z,15,23,iv,bronze)
    for z in (-17,17):
        v.box(-38,23,z-1,38,24,z+1,black)
        for x in range(-36,37,4):v.set(x,25,z,bronze)
    v.box(-38,15,-18,38,15,-18,bronze);v.box(-38,15,18,38,15,18,bronze)
    # central giant interlocking rings, sculptural only. Each is a full 3D 6-connected band.
    for ri,(r,width,cz,col) in enumerate(((45,3,0,bronze),(35,2,-5,iv),(24,2,6,patina))):
        for dy in range(-r-width,r+width+1):
            for dx in range(-r-width,r+width+1):
                d=dx*dx+dy*dy
                if (r-width)**2<=d<=(r+width)**2:
                    v.box(dx,52+dy,cz-2,dx,52+dy,cz+2,col)
                    if abs(d-r*r)<r and (dx+dy)%7==0:v.set(dx,52+dy,cz+3,LIGHT)
        # gear teeth at differing angles
        for t in range(0,360,15):
            a=math.radians(t);x=round(r*math.cos(a));y=52+round(r*math.sin(a))
            v.box(x-1,y-1,cz-3,x+1,y+1,cz+3,black)
            end=(round((r+4)*math.cos(a)),52+round((r+4)*math.sin(a)),cz)
            v.line((x,y,cz),end,bronze,1)
    # radial supports connect rings to piers and star-shaped central chamber
    for x in (-31,31):
        for z in (-5,5):
            v.line((x,30,z),(x,52,z),black,2)
            v.line((x,52,z),(0,52,z),bronze,1)
    for z in range(-11,12):
        rr=round(math.sqrt(11*11-z*z))
        for x in range(-rr,rr+1):
            for y in range(-rr,rr+1):
                d=x*x+y*y+z*z
                if 8*8<=d<=11*11:v.set(x,52+y,z,AMETHYST if (x+y+z)%4 else GOLD)
    v.box(-3,30,-3,3,45,3,black)
    # stair starts at plaza centre, rises to meridian hall with support columns
    stair(v,0,40,0,13,0,14,width=5,m=iv)
    for z in range(13,41):
        y=round((40-z)*14/27)
        if z%3==0:v.box(-2,0,z,2,y,z,black)
        v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-3,15,-3,3,18,13,AIR)
    # below courtyard ancient maintenance maze with a second low crypt corridor
    v.box(-18,-10,-14,18,-10,14,black);v.box(-17,-9,-13,17,-4,13,AIR)
    for x in (-13,13):
        for z in (-10,0,10):pillar(v,x,z,-9,-4,iv,bronze)
    v.box(-3,-10,-8,3,-10,8,bronze)
    stair(v,-22,35,-22,10,0,-10,width=3,m=black)
    for z in range(10,36):
        y=round((35-z)*-10/25);v.box(-23,y+1,z,-21,3,z,AIR)
    v.box(-22,-10,8,-17,-10,12,black);v.box(-22,-9,8,-17,-6,12,AIR)
    for x in (-10,10):v.box(x-2,-9,-3,x+2,-8,0,BOOK)
    v.set(0,-9,-5,'mob_spawner');v.goal('guardian approach',0,-9,-6)
    # carved garden beds around observing terrace
    for x in (-24,24):
        for z in (37,47):
            v.box(x-5,0,z-4,x+5,0,z+4,GARDEN)
            for dx in (-3,3):v.column(x+dx,z,1,5,LOG);v.disk(x+dx,z,5,7,3,LEAF);v.set(x+dx,8,z,LEAF2)
    # courtyard edge: terraced observatory garden, roofed open galleries and mosaic stair gates
    for side in (-1,1):
        for z in (29,42,51):
            x=side*43
            v.box(x-6,0,z-4,x+6,0,z+4,GARDEN)
            for dx in (-4,4):
                v.column(x+dx,z,1,6,LOG);v.disk(x+dx,z,6,8,3,LEAF);v.set(x+dx,9,z,LEAF2)
        for z in range(-39,1,8):
            x=side*51
            pillar(v,x,z,1,10,iv,bronze)
            v.box(x-2,10,z-3,x+2,10,z+3,black)
        v.box(side*51-3,11,-42,side*51+3,12,2,bronze)
        for z in range(-39,1,8):v.set(side*51,13,z,LIGHT)
    for x in (-18,18):
        pillar(v,x,54,1,12,iv,bronze)
        v.box(x-4,12,50,x+4,13,57,black);v.box(x-3,14,51,x+3,14,56,bronze)
        v.set(x,15,54,GOLD)
    for x in (-35,35):
        for z in (-25,-35):
            v.box(x-4,0,z-4,x+4,0,z+4,GARDEN);v.column(x,z,1,7,LOG);v.disk(x,z,7,9,4,LEAF)
    # Secondary upper observatory platform inside the right-hand support,
    # reachable with a genuine spiral rather than inaccessible tower mass.
    v.box(23,30,4,39,30,20,iv)
    v.box(26,31,7,36,35,17,AIR)
    v.box(26,15,7,36,29,17,AIR)
    v.box(26,15,5,30,18,8,AIR)
    supported_spiral(v,31,12,14,30,3)
    spiral_cells=[(x,-3) for x in range(-3,4)]+[(3,z) for z in range(-2,4)]+[(x,3) for x in range(2,-4,-1)]+[(-3,z) for z in range(2,-3,-1)]
    for i,y in enumerate(range(14,31)):
        dx,dz=spiral_cells[i%len(spiral_cells)]
        v.box(31+dx,y+1,12+dz,31+dx,y+3,12+dz,AIR)
    v.box(26,30,15,34,30,18,iv);v.box(26,31,15,34,33,18,AIR)
    for i,y in enumerate(range(14,31)):
        dx,dz=spiral_cells[i%len(spiral_cells)]
        v.box(31+dx,y+1,12+dz,31+dx,y+3,12+dz,AIR)
    v.box(26,14,4,30,14,9,iv);v.box(26,15,4,30,17,9,AIR)
    v.set(29,15,9,STONE);v.set(30,16,9,STONE)
    for x,z in ((25,18),(37,18),(25,6),(37,6)):
        pillar(v,x,z,31,36,iv,bronze)
    v.box(24,37,5,38,37,19,black)
    for x in range(25,38,4):v.box(x,38,5,x,38,19,bronze)
    for x in (24,38):
        v.box(x,30,6,x,30,18,iv)
        for z in range(6,19,3):v.column(x,z,31,32,'iron_bars')
    # Layered monumental arch surrounds and carved radial instruments
    # on the lower tower faces, each drawn into existing supported piers.
    for cx in (-31,0,31):
        for z in (-20,20):
            for x in (cx-6,cx+6):pillar(v,x,z,3,29,iv,black)
            for y in (8,16,24):
                v.box(cx-6,y,z,cx+6,y,z,bronze)
                v.box(cx-5,y+1,z,cx+5,y+1,z,black)
            v.box(cx-1,8,z-1,cx+1,25,z+1,iv)
    # Distinct station furnishings: cartographer tables, dial racks and
    # a real side crypt study with its own traversable entrance.
    for x in (-30,-15,10,30):
        v.box(x-2,15,-12,x+2,15,-10,WOOD)
        v.set(x,16,-11,LANTERN)
    v.box(17,-10,-11,28,-10,-2,black)
    v.box(17,-9,-11,28,-5,-2,AIR)
    v.box(17,-4,-11,28,-4,-2,black)
    v.box(28,-9,-11,28,-5,-2,iv)
    v.box(17,-9,-11,28,-5,-11,iv);v.box(17,-9,-2,28,-5,-2,iv)
    v.box(16,-9,-8,20,-5,-5,AIR)
    for x in (23,26):
        v.box(x,-9,-10,x,-7,-7,BOOK)
        v.set(x,-6,-8,LANTERN)
    # Two accessible differentiated upper guild lofts and new rear colonnade.
    from architecture_study03 import supported_stair
    for side in (-1,1):
        cx=side*45
        v.octagon(cx,16,6,6,10,iv)
        v.octagon(cx,16,7,10,9,AIR)
        for z in (10,16,22):
            x=cx+side*12
            v.box(x,7,z-1,x,9,z+1,'orange_stained_glass')
            v.box(x+side,6,z-2,x+side*2,6,z+2,bronze)
            for dz in (-2,2):pillar(v,x+side,z+dz,6,11,iv,bronze)
        v.box(cx-6,7,11,cx-4,7,14,WOOD);v.set(cx-5,8,12,LANTERN)
        v.box(cx+4,7,19,cx+6,9,21,BOOK)
        supported_stair(v,cx-5,22,cx-5,13,0,6,3,iv)
        v.goal('cartographers mapmaking loft' if side<0 else 'dialmakers calibration loft',cx,7,13)
    # A rear stargazer cloister set behind the ring apparatus, accessible at meridian level.
    v.box(-19,13,-28,19,14,-16,iv);v.box(-18,15,-27,18,21,-18,AIR)
    v.box(-19,22,-28,19,22,-17,black)
    for x in range(-16,17,8):
        pillar(v,x,-28,15,21,iv,bronze)
        v.box(x-1,14,-29,x+1,14,-27,bronze)
        v.box(x-2,21,-29,x+2,21,-27,bronze)
        v.box(x-2,15,-25,x+2,15,-23,WOOD);v.set(x,16,-24,LIGHT)
    for z in (-27,-18):
        for x in range(-16,17,8):
            arch(v,x,15,z,3,6,1,iv,bronze)
    v.box(-3,14,-18,3,14,-12,iv);v.box(-3,15,-18,3,18,-12,AIR)
    for x in (-19,19):
        for z in (-26,-19):v.box(x-2,0,z-2,x+2,14,z+2,black)
    v.goal('rear stellar chart cloister',0,15,-22)
    v.goal('southern entry',0,1,67);v.goal('upper observatory',29,31,17);v.goal('side crypt study',23,-9,-5);v.goal('observing plaza',0,1,26);v.goal('meridian balcony',20,15,12);v.goal('lower archive',-10,-9,10)
    for (x,y,z),(name,_) in CHESTS.items():
        v.set(x,y-1,z,iv);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
