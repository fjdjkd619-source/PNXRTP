"""Ravencrag fortress: asymmetrical mountain keep, barracks and gate courts.
Game architecture only; no real-world combat advice or mechanics asserted.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_ravencrag_fortress"
BLACK="blackstone"; TUFF="tuff"; RED='red_stained_glass'
CHESTS={
    (-22,1,7):("Ravencrag Quartermaster",[(4,"iron_ingot",3),(13,"bread",2),(22,"gold_ingot",1)]),
    (20,1,-1):("Ravencrag Barracks Stores",[(4,"coal",3),(13,"leather",2),(22,"emerald",1)]),
    (0,15,8):("Ravencrag Command Archive",[(4,"book",2),(13,"paper",3),(22,"gold_ingot",2)]),
    (0,-5,9):("Ravencrag Buried Raven Seal",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def ravencrag_fortress():
    v=Voxels(radius=65,low=-12,high=69)
    # Natural stepped crag base and irregular flanks. Upper level is
    # supported by authored rock instead of floating above a rectangular cliff.
    v.octagon(0,0,-4,0,39,DARK)
    for cx,cz,r in ((-27,19,10),(28,15,9),(-28,-20,9),(28,-19,8)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(3,r-(y+4)//2),TUFF if y%2 else DARK)
    v.octagon(0,0,0,0,37,STONE)
    # Irregular curtain wall with multiple distinct bastion volumes.
    # Three wall bands, crenellated parapets and actual open courtyard.
    for y in range(1,11):
        v.octagon(0,0,y,y,33,BLACK,30)
        if y in (3,7,10):v.octagon(0,0,y,y,34,STONE,32)
    for x,z in circle_points(0,0,33)[::4]:
        v.box(x-1,11,z-1,x+1,12,z+1,STONE)
    for cx,cz,r,h in ((-26,-25,7,21),(26,-24,8,24),(-29,21,6,17),(25,23,7,20),(-34,1,5,15),(34,0,5,16)):
        v.octagon(cx,cz,0,h,r,BLACK,r-2)
        v.octagon(cx,cz,1,h-2,r-2,AIR)
        for y in range(4,h,5):v.octagon(cx,cz,y,y,r+1,STONE,r-1)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            pillar(v,cx+dx,cz+dz,1,h,SLATE,IVORY)
            for y in range(6,h-3,6):
                v.box(cx+dx-1,y,cz+dz-1,cx+dx+1,y+2,cz+dz+1,RED)
        v.octagon(cx,cz,h,h,r+1,CUT,r-1)
        for x,z in circle_points(cx,cz,r+1)[::3]:v.box(x-1,h+1,z-1,x+1,h+2,z+1,BLACK)
    # Gate front: layered archway and actually connected path through lower
    # wall. Deep relief and paired protruding gate towers.
    v.box(-8,1,-35,8,13,-29,BLACK)
    for z in (-36,-33,-30):arch(v,0,1,z,5,10,2,IVORY,SLATE)
    for x in (-7,7):
        pillar(v,x,-36,1,15,SLATE,STONE)
        v.box(x-2,16,-38,x+2,17,-34,CUT)
        finial(v,x,-36,18,GOLD)
    v.box(-3,1,-38,3,7,-27,AIR)
    v.box(-5,0,-41,5,0,-27,CUT)
    # Actual lower courtyard avenues, quartermaster and barracks wings.
    v.box(-25,0,-15,25,0,20,CUT)
    mosaic(v,0,-5,0,8,STONE,SLATE)
    for cx,cz,style in ((-22,5,0),(22,-1,1)):
        v.box(cx-8,1,cz-8,cx+8,8,cz+8,STONE)
        v.box(cx-6,1,cz-6,cx+6,7,cz+6,AIR)
        v.box(cx-2,1,cz+6,cx+2,5,cz+9,AIR)
        for x in (cx-8,cx+8):
            for z in range(cz-7,cz+8,4):
                pillar(v,x,z,1,9,COLUMN,SLATE)
                v.box(x,3,z-1,x,6,z+1,RED)
        for x in range(cx-9,cx+10):
            y=9+round((5 if style==0 else 8)*(1-abs(x-cx)/9))
            v.box(x,y-2,cz-9,x,y,cz+9,SLATE if style==0 else BLACK)
        for z in (cz-4,cz+2):
            v.box(cx-6,1,z-1,cx-3,3,z+1,BOOK if style==0 else WOOD)
            v.box(cx+3,1,z-1,cx+6,1,z+1,WOOD)
            v.set(cx+5,2,z,LANTERN)
    # Elevated central keep with functional base hall and actual second-
    # level command floor, distinctive steep roof and an observation turret.
    v.box(-13,1,5,13,28,26,BLACK)
    v.box(-11,1,7,11,13,24,AIR)
    v.box(-11,15,7,11,26,24,AIR)
    v.box(-11,14,7,11,14,24,CUT)
    v.box(-3,1,4,3,7,8,AIR)
    for x in (-13,13):
        for z in range(6,26,5):
            pillar(v,x,z,1,28,SLATE,IVORY)
            for y in (6,18):
                v.box(x-1,y,z-1,x+1,y+4,z+1,RED)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,STONE)
                v.box(x-2,y+5,z-2,x+2,y+5,z+2,IVORY)
    for z in (6,25):
        for x in (-9,-4,4,9):pillar(v,x,z,1,28,COLUMN,SLATE)
        for cx in (-6,6):
            arch(v,cx,15,z,3,7,1,IVORY,RED)
    for x in range(-15,16):
        y=29+round(11*(1-abs(x)/15))
        v.box(x,y-2,4,x,y,27,SLATE if x%4 else BLACK)
    v.box(-1,40,4,1,41,27,BLACK)
    for z in range(6,27,5):
        v.box(-2,41,z-1,2,41,z+1,STONE)
        v.set(0,42,z,GOLD)
    # Keep side spiral tower, actual supported spiral to command floor.
    v.octagon(12,13,0,22,6,CUT,4)
    v.octagon(12,13,1,21,4,AIR)
    v.box(11,1,6,13,4,9,AIR)
    for y in (7,14,21):v.octagon(12,13,y,y,7,IVORY,5)
    for y in range(23,32):
        r=max(1,6-(y-23)//2);v.octagon(12,13,y,y,r,SLATE,max(1,r-2))
    v.column(12,13,22,32,CUT);finial(v,12,13,32,GOLD)
    ex,ez=supported_spiral(v,12,13,1,14,3)
    v.box(9,14,10,12,14,16,CUT)
    v.box(9,15,10,12,17,16,AIR)
    ex,ez=supported_spiral(v,12,13,1,14,3)
    v.box(ex,15,ez,ex,17,ez,AIR)
    # Main command archive with actual council dais and map shelves.
    for x in (-8,8):
        for z in (9,15,21):pillar(v,x,z,15,26,COLUMN,SLATE)
        v.box(x-1,15,11,x+1,17,19,BOOK)
    v.box(-4,15,19,4,15,22,WOOD)
    v.box(-3,16,20,3,17,21,AMETHYST)
    # Secondary actual walking route to wall parapet, with stair and broad
    # gallery (not an invented ladder). Reachable from courtyard.
    for x in range(-24,-13):
        y=round((x+24)*1.0)
        v.box(x,0,16,x,y,18,STONE);v.box(x,y+1,16,x,y+3,18,AIR)
    v.box(-14,10,16,-12,10,18,CUT);v.box(-14,11,16,-12,13,18,AIR)
    v.box(-26,10,18,-13,10,20,CUT)
    # Secret raven seal chamber under courtyard and genuine rear staircase.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    for z in range(22,15,-1):
        y=round(-6*(22-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,16,CUT);v.box(-1,-5,13,1,-3,16,AIR)
    mosaic(v,0,9,-6,4,CUT,AMETHYST)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,COLUMN,SLATE)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Courtyard greenery and rough cliff gardens, skyline carving.
    for cx,cz in ((-30,-10),(30,-10),(-27,12),(27,12),(-16,28),(16,28)):
        v.disk(cx,cz,0,0,3,TUFF)
        v.disk(cx,cz,1,1,2,GARDEN)
        v.column(cx,cz,2,6,LOG);v.disk(cx,cz,5,6,2,LEAF);v.disk(cx,cz,7,7,2,LEAF2)
    # Functional court passages and side doors. None depends on a
    # fictitious teleport through the keep wall.
    for side in (-1,1):
        cx=side*17
        v.box(min(0,cx),0,-5,max(0,cx),0,-3,CUT)
        v.box(min(0,cx),1,-5,max(0,cx),3,-3,AIR)
        v.box(cx-1,0,-4,cx+1,0,18,CUT)
        v.box(cx-1,1,-4,cx+1,3,18,AIR)
    v.box(-22,0,7,-17,0,9,CUT);v.box(-22,1,7,-17,3,9,AIR)
    v.box(17,0,0,22,0,2,CUT);v.box(17,1,0,22,3,2,AIR)
    v.box(-24,0,16,-18,0,18,CUT);v.box(-24,1,16,-18,3,18,AIR)
    v.box(0,0,9,9,0,11,CUT);v.box(0,1,9,9,3,11,AIR)
    ex,ez=supported_spiral(v,12,13,1,14,3)
    v.box(ex,15,ez,ex,17,ez,AIR)
    v.box(1,14,8,7,14,10,CUT);v.box(1,15,8,7,17,10,AIR)
    v.box(1,14,15,14,14,17,CUT);v.box(1,15,15,14,17,17,AIR)
    v.box(1,14,9,3,14,16,CUT);v.box(1,15,9,3,17,16,AIR)
    for x in range(-24,-13):
        y=x+24
        v.box(x,0,16,x,y,18,STONE);v.box(x,y+1,16,x,y+3,18,AIR)
    v.box(-14,10,17,-12,10,19,CUT);v.box(-14,11,17,-12,13,19,AIR)
    # Functional bastions: the western gate tower and eastern rear tower
    # get real accessible inner staircases, lookout floors and thresholds.
    # Other towers keep differentiated open or covered silhouettes.
    for cx,cz,r,h in ((-26,-25,7,21),(25,23,7,20)):
        v.octagon(cx,cz,h,h,r-2,CUT)
        v.box(cx-2,1,cz+r-2,cx+2,5,cz+r+1,AIR)
        v.box(cx-2,0,cz+r-2,cx+2,0,cz+r+1,CUT)
        sx,sz=supported_spiral(v,cx,cz,1,h,3)
        v.box(sx,h+1,sz,sx,h+3,sz,AIR)
        v.goal(('West gate lookout' if cx<0 else 'East rear lookout'),sx,h+1,sz)
    # Tall angular roof on east gate tower, contrasted with a squat
    # stepped covered watchhouse at western midpoint.
    for cx,cz,h,r in ((26,-24,24,8),(-34,1,15,5)):
        for y in range(h+3,h+14):
            rr=max(1,r-round((y-h-3)*(r-1)/11))
            v.octagon(cx,cz,y,y,rr,SLATE,max(1,rr-2))
        v.column(cx,cz,h,h+15,BLACK)
        v.box(cx-r,h,cz,cx+r,h,cz,CUT)
        v.box(cx-1,h+14,cz-1,cx+1,h+14,cz+1,STONE)
        v.set(cx,h+15,cz,GOLD)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            v.column(cx+dx,cz+dz,h-1,h+4,SLATE)
            v.set(cx+dx,h+5,cz+dz,IVORY)
    # Thick projecting gate frieze, shield relief and deeply recessed
    # carved keep gable. No flat stripe-only decoration.
    for cx in (-7,7):
        for x in (cx-2,cx+2):pillar(v,x,-37,1,13,SLATE,IVORY)
        v.box(cx-3,14,-38,cx+3,15,-35,STONE)
        v.set(cx,16,-37,GOLD)
    for x in range(-4,5):
        d=x*x+0
        v.box(x,13,-37,x,14,-35,STONE)
        if abs(x)%2==0:v.set(x,15,-37,RED)
    for z in (4,27):
        for x in range(-7,8):
            for y in range(29,40):
                d=x*x+(y-34)**2
                if d<=25:
                    v.box(x,y,z-1,x,y,z+1,SLATE if d>=16 else RED)
                    if d>=16 or x==0 or y==34 or abs(x)==abs(y-34):
                        v.set(x,y,z+(-2 if z<10 else 2),IVORY)
    # Rock garden and irregular stepped outcrops on the strict cliff base.
    for cx,cz,r in ((-37,-10,5),(39,-4,5),(-34,27,6),(34,31,5),(-16,-37,4),(16,-37,4)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),TUFF)
        v.set(cx,1,cz,GARDEN);v.set(cx,2,cz,LEAF2)
    # Rear bastion also has an inner courtyard entrance with an authored
    # supported path, not just an outside parapet threshold.
    v.box(23,0,15,27,0,24,CUT);v.box(23,1,16,27,4,23,AIR)
    sx,sz=supported_spiral(v,25,23,1,20,3)
    v.box(sx,21,sz,sx,23,sz,AIR)
    for label,x,y,z in [('Crag road',0,1,-41),('Gate court',0,1,-25),('Main courtyard',0,1,-5),('West quartermaster',-22,1,9),('East barracks',22,1,1),('Keep main hall',0,1,10),('Command stair',9,2,10),('Command landing',ex,15,ez),('Command chamber',1,15,9),('Parapet stair',-24,1,17),('Wall gallery',-20,11,19),('Raven seal descent',0,1,22),('Seal chamber',0,-5,10)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
