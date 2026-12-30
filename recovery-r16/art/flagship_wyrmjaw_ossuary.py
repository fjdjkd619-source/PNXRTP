"""Wyrmjaw ossuary: multi-level dungeon shaped around an ancient fossil jaw.
Spawner fixtures are authored holders only; no native boss or custom combat claim.
"""
from architecture import *
ROOT="fantasy_wyrmjaw_ossuary"
CHESTS={
    (-12,-3,8):("Wyrmjaw First Bone Cache",[(4,"bone",4),(13,"coal",3),(22,"iron_ingot",1)]),
    (13,-11,11):("Wyrmjaw Sentinel's Reserve",[(4,"iron_sword",1),(13,"gold_ingot",2),(22,"emerald",1)]),
    (0,-21,20):("Wyrmjaw Heart of the Fossil",[(4,"diamond_sword",1),(13,"echo_shard",3),(22,"diamond",1)]),
}
SPAWNERS={(-10,-3,14):"minecraft:skeleton",(10,-11,17):"minecraft:stray"}

def wyrmjaw_ossuary():
    v=Voxels(radius=56,low=-32,high=62)
    # fossil eroded out of an irregular ancient blackstone ravine, not a regular podium
    for cx,cz,rx,rz,h in ((-15,7,17,19,0),(15,12,17,20,0),(0,-10,17,15,0)):
        for y in range(-13,h+1):
            fac=((y+14)/(h+14))**.64
            for x in range(cx-rx,cx+rx+1):
                for z in range(cz-rz,cz+rz+1):
                    d=(x-cx)**2/(rx*rx)+(z-cz)**2/(rz*rz)
                    if d<.94 and d<fac+.08*math.sin(x*.71+z*.43)+.05*math.cos(z*1.1-x*.4):
                        v.set(x,y,z,BASALT if (x+y+z)%4 else SLATE)
    v.octagon(0,0,-3,0,27,SLATE)
    # Layered fossil arch, not an actual creature. Two curved ivory
    # cheekbones and angled deep ribs frame the dark mouth.
    for side in (-1,1):
        for i in range(13):
            x=side*(15-i//2);z=-8+i;y=1+i
            v.box(x-2,1,z-1,x+2,y,z+1,BASALT)
            v.box(x-3,y,z-2,x+3,y+1,z+2,IVORY)
            v.box(x-2,y+2,z-1,x+2,y+2,z+1,WHITE)
        for k,z in enumerate((-4,3,10)):
            x=side*(11-k)
            for y in range(8,19-k):
                xx=x-side*round((y-8)/3)
                v.box(xx-1,y,z-1,xx+1,y,z+1,IVORY)
            v.box(x-2,1,z-2,x+2,8,z+2,SLATE)
            v.box(x-2,8,z-2,x+2,8,z+2,CUT)
    for z,half,height in ((-10,11,15),(-7,9,13),(-4,7,11)):
        arch(v,0,1,z,half,height,2,WHITE,AMETHYST)
    v.box(-12,0,-19,12,0,-9,CUT)
    # Teeth form a decorative rib crown outside the traversable mouth.
    for x in (-8,-5,5,8):
        v.box(x-1,12,-11,x+1,14,-10,WHITE)
        v.set(x,11,-11,IVORY)
    for x in (-19,19):
        pillar(v,x,-9,1,16,COLUMN,SLATE);finial(v,x,-9,17,AMETHYST)
    # Main ossuary: broad first hall with ribbed columns and side caches.
    v.box(-22,-7,-5,22,-1,22,DARK)
    v.box(-20,-3,-3,20,0,20,AIR)
    v.box(-20,-4,-3,20,-4,20,CUT)
    for x in (-16,-7,7,16):
        for z in (2,9,17):
            pillar(v,x,z,-3,0,COLUMN,DARK)
    for x,z in ((-14,4),(14,4),(-14,12),(14,12)):
        v.box(x-2,-3,z-1,x+2,-2,z+1,SLATE)
        v.set(x,-2,z,WHITE)
    # Real entrance stair (first floor -4) with support below and open headroom.
    for z in range(-13,-3):
        y=round(-4*(z+13)/9)
        v.box(-2,-7,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    # Second floor maze of distinct alcoves and crossing galleries.
    v.box(-20,-15,2,20,-8,26,SLATE)
    v.box(-18,-11,4,18,-8,24,AIR)
    v.box(-18,-12,4,18,-12,24,CUT)
    # Narrow walls produce three distinct approach lanes and genuine turns.
    for x,z0,z1 in ((-10,5,14),(-3,12,23),(5,5,14),(12,15,23)):
        v.box(x,-11,z0,x,-8,z1,DARK)
        for z in range(z0+1,z1,4):v.set(x,-10,z,WHITE)
    for x,z in ((-15,9),(-5,17),(8,20),(15,8)):
        v.box(x-2,-11,z-1,x+2,-10,z+1,SLATE)
        v.set(x,-10,z,AMETHYST)
    # First to second level down the east stair; route connects east wing
    # to central maze without teleportation or an invented ladder.
    for z in range(2,15):
        y=-4-round(8*(z-2)/12)
        v.box(17,-15,z,19,y,z,CUT)
        v.box(17,y+1,z,19,y+3,z,AIR)
    v.box(14,-12,14,18,-12,16,STONE)
    v.box(14,-11,14,18,-9,16,AIR)
    # Third level heart chamber: broad radial shrine and two sealed pools.
    v.box(-15,-25,11,15,-18,32,DARK)
    v.box(-13,-21,13,13,-17,30,AIR)
    v.box(-13,-22,13,13,-22,30,CUT)
    for z in range(10,21):
        y=-12-round(10*(z-10)/10)
        v.box(-16,-25,z,-14,y,z,STONE)
        v.box(-16,y+1,z,-14,y+3,z,AIR)
    v.box(-15,-22,19,-9,-22,21,STONE)
    v.box(-15,-21,19,-9,-19,21,AIR)
    for cx in (-9,9):
        v.box(cx-2,-22,24,cx+2,-22,28,PRISM)
        v.box(cx-1,-21,25,cx+1,-21,27,WATER)
        for xx in (cx-2,cx+2):v.box(xx,-21,24,xx,-21,28,CUT)
        for zz in (24,28):v.box(cx-2,-21,zz,cx+2,-21,zz,CUT)
        for z in (15,23,29):pillar(v,cx,z,-21,-17,COLUMN,AMETHYST)
    mosaic(v,0,22,-22,8,CUT,AMETHYST)
    for x in (-4,4):
        pillar(v,x,27,-21,-17,COLUMN,DARK)
    v.box(-3,-21,27,3,-20,29,SLATE)
    v.box(-2,-19,28,2,-18,28,AMETHYST)
    # Surface shattered memorial needles and rocky exposed bone reliefs.
    for cx,cz,h in ((-22,7,16),(21,11,19),(-19,18,12),(17,19,14)):
        v.column(cx,cz,-4,h,BASALT)
        for y in range(3,h,3):v.box(cx-1,y,cz-1,cx+1,y,cz+1,SLATE)
        v.box(cx-1,h,cz-1,cx+1,h,cz+1,CUT);v.set(cx,h+1,cz,AMETHYST)
    # Sculpted stylised fossil forehead and paired horns, bonded to the
    # cheekbone mass. A series of jagged teeth gives the entrance its own
    # silhouette without obstructing the walkable jaw.
    for side in (-1,1):
        for i in range(10):
            x=side*(11+i//2);z=-4+i//2;y=15+i
            v.box(x-1,y-1,z-1,x+1,y,z+1,WHITE)
            v.box(x-1,y-1,z-2,x+1,y-1,z,IVORY)
        cx=side*9
        v.box(cx-3,13,-8,cx+3,17,-5,WHITE)
        v.box(cx-2,14,-9,cx+2,16,-8,SLATE)
        v.box(cx-1,15,-9,cx+1,15,-9,AMETHYST)
        for z in (-5,0,5):
            x=side*12
            v.box(x-1,9,z-1,x+1,12,z+1,WHITE)
            v.set(x,8,z,CUT)
    for x in range(-7,8):
        y=18+round(4*(1-(x/7)**2))
        v.box(x,y-1,-5,x,y,-2,WHITE)
        v.box(x,y-2,-4,x,y-2,-2,CUT)
    # First chamber carved sarcophagus caps and distinct floor inlays.
    for x,z in ((-13,5),(13,5),(-13,15),(13,15)):
        v.box(x-2,-3,z-1,x+2,-3,z+1,SLATE)
        v.box(x-1,-2,z-1,x+1,-2,z+1,WHITE)
        v.set(x,-1,z,AMETHYST)
    for x in (-5,5):
        for z in (5,8,11,14,17):
            v.set(x,-4,z,CUT)
    # colossal aged skull: organic overlapping bone volumes, recessed eyes and ragged muzzle
    bone='bone_block'
    for cx,cy,cz,rx,ry,rz in ((0,20,0,16,11,14),(0,17,-14,11,7,13),(0,23,6,12,10,9)):
        for x in range(cx-rx,cx+rx+1):
            for y in range(cy-ry,cy+ry+1):
                for z in range(cz-rz,cz+rz+1):
                    d=((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2
                    if .55<=d<=1+.04*math.sin(x*.8+z*.6):
                        v.set(x,y,z,bone if (x+y+z)%7 else WHITE)
    # exact mouth remains open, sculpted incisors frame but never block the aisle
    v.box(-4,1,-27,4,8,-9,AIR)
    for side in (-1,1):
        for i in range(18):
            z=-24+i;y=7+round(3*math.sin(math.pi*i/18));x=side*(8+round(i*.30))
            v.box(x-2,y-2,z,x+2,y,z,bone)
            if i%3==0:
                v.box(x-1,y+1,z-1,x+1,y+3,z+1,WHITE)
        for i in range(6):
            z=-23+i*3;x=side*(7+i//2)
            v.column(x,z,10,15-i//2,WHITE)
            v.set(x,9,z,bone)
        # expressive carved eye socket as dark, deep recess with uneven crystal pupil
        cx=side*10
        for y in range(19,27):
            for x in range(cx-4,cx+5):
                if ((x-cx)/4)**2+((y-23)/4)**2<=1:
                    v.box(x,y,-14,x,y,-10,AIR)
                    v.set(x,y,-9,DARK)
        v.box(cx-1,22,-11,cx+1,24,-10,AMETHYST)
        v.set(cx,23,-12,LIGHT)
        # swept broken horns, physically tied to an angled cheekbone
        prev=(side*13,26,4)
        for i in range(1,15):
            q=(side*(13+i//2),26+i,4+i//3)
            v.line(prev,(q[0],prev[1],prev[2]),bone,1);v.line((q[0],prev[1],prev[2]),(q[0],q[1],prev[2]),WHITE,1);v.line((q[0],q[1],prev[2]),q,bone,1)
            prev=q
        v.set(*prev,WHITE)
    # massive exposed vertebral spine and open ribs on the rear ravine
    for z in range(7,28):
        y=25-round((z-7)*.4)
        v.box(-2,y-1,z,2,y+2,z,bone)
        if z%5==0:
            v.box(-3,y-2,z-1,3,y+3,z+1,WHITE)
            for side in (-1,1):
                prev=(side*2,y,z)
                for k in range(3,14):
                    q=(side*k,y+round(5*math.sin(math.pi*k/14))-round(k/5),z)
                    v.line(prev,(q[0],prev[1],z),bone,1);v.line((q[0],prev[1],z),q,WHITE,1);prev=q
                for yy in range(6,prev[1]+1):v.box(side*13-1,yy,z-1,side*13+1,yy,z+1,bone)
                v.box(side*13-2,0,z-2,side*13+2,6,z+2,SLATE)
    # distinct surface memorial shrines sculpted into the rocky side
    for side in (-1,1):
        cx=side*24
        for z,h in ((-9,6),(8,9),(22,7)):
            for y in range(-5,h+1):
                rr=max(2,round(8*((y+6)/(h+6))**.64))
                v.octagon(cx,z,y,y,rr,SLATE if y<h else MOSS)
            v.column(cx,z,h+1,h+5,WHITE);v.box(cx-2,h+5,z-2,cx+2,h+5,z+2,AMETHYST)
        for z in (-15,-7):
            pillar(v,side*17,z,1,13,COLUMN,DARK)
            v.box(side*17-2,13,z-2,side*17+2,14,z+2,WHITE)
            v.column(side*17,z,15,18,SLATE)
    # new independent western descent joins the second maze floor
    stair(v,-18,4,-18,16,-4,-12,width=3,m=CUT)
    for z in range(4,17):
        y=-4-round((z-4)*8/12)
        v.box(-19,-15,z,-17,y,z,STONE);v.box(-19,y+1,z,-17,y+3,z,AIR)
    v.box(-18,-12,15,-14,-12,18,CUT);v.box(-18,-11,15,-14,-8,18,AIR)
    # richly furnished crypt niches, layered reliefs and distinct side chambers
    for x in (-17,17):
        for z in (4,10,17):
            side=1 if x>0 else -1
            v.box(x,-3,z-1,x+side*2,-2,z+1,WHITE)
            v.box(x+side*2,-3,z-2,x+side*2,-1,z+2,SLATE)
            v.set(x+side*2,-2,z,AMETHYST)
    for x in (-13,13):
        for z in (6,20):
            v.box(x-1,-11,z-2,x+1,-10,z,SLATE)
            v.set(x,-10,z-1,WHITE)
            v.set(x,-9,z-1,AMETHYST)
    # lower heart room inset radial paneling, intact approach and water lining
    for x in (-12,12):
        for z in (15,21,28):
            v.box(x,-21,z-1,x,-18,z+1,WHITE)
            v.box(x,-20,z,x,-19,z,PURPLE)
    for x in (-4,4):
        v.box(x-1,-21,16,x+1,-21,17,WOOD);v.set(x,-20,17,LIGHT)
    # weathered fossil plate seams and sculpted brow arches with broken tooth crowns
    for side in (-1,1):
        cx=side*10
        for t in range(13):
            x=cx-6+t;y=24+round(5*math.sin(math.pi*t/12))
            v.box(x,y,-14,x,y+1,-12,WHITE)
            v.line((x,y,-12),(x,y-4,-12),WHITE)
            v.line((x,y-4,-12),(x,y-4,-6),WHITE)
            if t%3==0:v.set(x,y+2,-13,AMETHYST)
        for i in range(6):
            z=-24+i*3;x=side*(8+i//2)
            v.box(x-1,12,z-1,x+1,14+i//2,z+1,WHITE)
            v.box(x,11,z,x,11,z,bone)
        # each horn is a tapering curved sculptural mass, not a featureless rod
        prev=(side*13,26,4)
        for i in range(1,13):
            x=side*(13+round(i*.62));y=26+i;z=4+round(5*math.sin(math.pi*i/14));r=2 if i<6 else 1
            q=(x,y,z)
            v.box(x-r,y-1,z-r,x+r,y,z+r,bone)
            v.line(prev,(x,prev[1],prev[2]),WHITE,r)
            v.line((x,prev[1],prev[2]),(x,y,prev[2]),bone,r)
            v.line((x,y,prev[2]),q,WHITE,r)
            prev=q
        v.set(*prev,WHITE)
    # deepen skeletal silhouette by opening the inter-rib spaces on rear
    # surface. Front skull and central spine remain intact.
    for z in range(10,27):
        if z%5 in (1,2,3):
            for x in range(-12,13):
                if abs(x)<=3:continue
                for y in range(12,21):
                    if v.at(x,y,z)>1 and v.names[v.at(x,y,z)] in (bone,WHITE):
                        v.set(x,y,z,AIR)
    # mottled external bone palette follows the actual geometry, never changes air/actors
    for x,y,z,m in list(v.entries()):
        if m not in (bone,WHITE) or y<8:continue
        if not any(v.at(x+dx,y+dy,z+dz)<=1 for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))):continue
        if (x*7+y*13+z*17)%19==0:v.set(x,y,z,SAND)
        elif (x*3+y*11+z*5)%23==0:v.set(x,y,z,'tuff')
    for label,x,y,z in [('Ossuary road',0,1,-19),('Mouth descent',0,1,-13),('First chamber',0,-3,8),('East stair entrance',18,-3,2),('Maze east gallery',16,-11,15),('Maze central crossing',0,-11,9),('Lower west stair',-15,-11,10),('Heart chamber',-9,-21,20),('Heart altar approach',0,-21,23)]:
        v.goal(label,x,y,z)
    v.goal('western maze descent',-18,-11,16)
    # Accessible memorial archive in the rear fossil ridge, under the vertebrae.
    v.box(-8,1,16,8,7,24,DARK);v.box(-7,2,17,7,6,23,AIR)
    v.box(-7,1,17,7,1,23,CUT)
    v.box(-2,2,16,2,5,16,AIR)
    v.box(-2,0,10,2,0,15,CUT);v.box(-2,1,10,2,4,15,AIR)
    v.box(-2,1,15,2,1,16,CUT)
    for x in (-7,7):
        for z in (18,21):
            v.box(x,2,z-1,x,4,z+1,BOOK);v.set(x,5,z,LIGHT)
    for x in (-5,5):
        v.box(x-1,2,20,x+1,2,21,WOOD);v.set(x,3,21,WHITE)
    v.box(-26,0,-19,-24,0,25,CUT);v.box(-26,1,-19,-24,3,25,AIR)
    v.box(-26,0,-19,-3,0,-17,CUT);v.box(-26,1,-19,-3,3,-17,AIR)
    v.box(-24,0,24,-2,0,26,CUT);v.box(-24,1,24,-2,3,26,AIR)
    v.box(-2,1,24,2,1,26,CUT);v.box(-2,2,23,2,4,26,AIR)
    v.goal('rear memorial archive',0,2,20)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    for (x,y,z),mob in SPAWNERS.items():
        v.set(x,y-1,z,SLATE);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'mob_spawner');v.goal('Spawner approach '+mob,x,y,z-1)
    return v
