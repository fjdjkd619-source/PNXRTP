from architecture import *
ROOT='fantasy_blueglass_icehouse'
CHESTS={(-11,1,7):('Blueglass Icekeeper Chest',[(0,'snowball',4)]),(11,1,7):('Blueglass Merchant Chest',[(0,'emerald',3)]),(0,-7,-13):('Blueglass Cold Vault',[(0,'gold_ingot',2)]),(14,-14,0):('Lost Glacier Cache',[(0,'diamond',1)])}
SPAWNERS={(0,-14,12):'minecraft:stray'}
def blueglass_icehouse():
    v=Voxels(radius=42,low=-18,high=40)
    frost='packed_ice';blue='blue_ice';wood='spruce_planks';log='stripped_spruce_log';white=WHITE
    # natural ice escarpment, layered chipped rock terraces
    for y,r in ((-17,25),(-14,28),(-10,30),(-6,32)):
        v.octagon(0,0,y,y+3,r,STONE if y<-10 else frost)
    v.octagon(0,0,-2,0,33,SNOW)
    for x,z,h in ((-25,-18,13),(-22,-24,18),(22,-24,16),(26,-13,10),(0,-28,20)):
        for y in range(1,h+1):
            rr=max(1,5-y//4);v.octagon(x,z,y,y,rr,blue if y%3 else frost)
    # long northern icehouse: thick walls, curved timber roof, carved ice facade
    v.box(-20,0,-20,20,1,-7,DARK)
    v.box(-19,2,-19,19,10,-8,white);v.box(-18,2,-18,18,9,-9,AIR)
    for x in range(-16,17,8):
        arch(v,x,2,-8,2,6,1,white,blue)
        v.box(x-1,5,-19,x+1,8,-19,ICE)
        pillar(v,x-3,-8,2,10,log,wood)
    for y in range(10,21):
        dz=round(7*math.sqrt(max(0,1-((y-10)/11)**2)))
        v.box(-21,y,-13-dz,21,y,-13+dz,wood)
        if dz>2:v.box(-19,y,-12-dz,19,y,-14+dz,AIR)
        for x in (-21,21):v.set(x,y,-13-dz,SNOW);v.set(x,y,-13+dz,SNOW)
    v.box(-22,20,-14,22,20,-12,white)
    for x in range(-20,21,5):v.set(x,21,-13,blue)
    stair(v,0,-3,0,-10,0,1,width=5,m=white)
    v.goal('icehouse hall',0,2,-13)
    for x in (-12,12):
        v.box(x-3,2,-17,x+3,3,-16,wood);v.box(x-3,4,-17,x+3,5,-17,BOOK)
    # paired market workrooms with mismatched gables and snow trim
    for side in (-1,1):
        cx=side*12
        v.box(cx-7,1,3,cx+7,7,13,log);v.box(cx-6,1,4,cx+6,6,12,AIR)
        v.box(cx-2,1,13,cx+2,4,13,AIR)
        for x in (cx-5,cx+5):v.box(x-1,3,13,x+1,4,13,ICE)
        for y in range(7,14):
            r=14-y
            v.box(cx-r-1,y,2,cx+r+1,y,14,wood)
            v.box(cx-r,y,2,cx+r,y,2,SNOW)
        v.box(cx-5,1,4,cx-3,2,5,BOOK);v.box(cx+3,1,4,cx+5,1,5,wood)
        v.goal('market workshop '+str(side),cx,1,9)
    # upper entrance ramp into refrigeration vault; actual underground passages
    v.box(-22,-8,-22,22,-8,20,white);v.box(-21,-7,-21,21,-3,19,AIR)
    for x in (-16,16):
        for z in (-16,-6,4,14):pillar(v,x,z,-7,-2,blue,white)
    stair(v,-27,20,-27,0,0,-8,width=3,m=frost)
    for z in range(0,21):
        y=round((20-z)*-8/20);v.box(-28,y+1,z,-26,3,z,AIR)
    v.box(-27,-8,-2,-21,-8,2,white);v.box(-27,-7,-2,-21,-4,2,AIR)
    # sealed ice pools and storage racks, contrasting warm lantern niches
    for x in (-10,10):
        v.box(x-5,-9,-18,x+5,-9,-7,white)
        v.box(x-4,-8,-17,x+4,-8,-8,WATER)
        v.box(x-5,-8,-18,x-5,-8,-7,blue);v.box(x+5,-8,-18,x+5,-8,-7,blue)
        v.box(x-5,-8,-18,x+5,-8,-18,blue);v.box(x-5,-8,-7,x+5,-8,-7,blue)
        for z in (-16,-10):v.column(x+4,z,-7,-5,blue);v.set(x+4,-4,z,LIGHT)
    for x in (-12,12):
        v.box(x-3,-7,7,x+3,-5,8,BOOK)
        v.box(x-4,-7,12,x+4,-6,13,wood)
    # second lower level broken glacial vault with hidden separated guardian aisle
    v.box(-18,-15,-15,18,-15,17,blue);v.box(-17,-14,-14,17,-10,16,AIR)
    stair(v,20,16,20,0,-8,-15,width=3,m=blue)
    for z in range(0,17):
        y=round(-8+(16-z)*-7/16);v.box(19,y+1,z,21,y+3,z,AIR)
    v.box(17,-15,-2,21,-15,2,blue);v.box(17,-14,-2,21,-11,2,AIR)
    for x,z in ((-11,-9),(11,-9),(-11,9),(11,9)):
        v.column(x,z,-14,-10,blue);v.box(x-1,-14,z-1,x+1,-13,z+1,AMETHYST);v.set(x,-9,z,LIGHT)
    v.set(0,-14,12,'mob_spawner');v.goal('guardian approach',0,-14,11)
    for x,z in ((-24,18),(24,18),(-21,-3),(21,-3)):
        v.column(x,z,1,6,log);v.disk(x,z,6,7,3,'spruce_leaves');v.disk(x,z,8,8,2,'spruce_leaves');v.set(x,9,z,SNOW)
    # carved timber cross-braces, decorative eaves, glazed side windows and porches
    for side in (-1,1):
        for z in (-17,-13,-9):
            x=side*19
            v.column(x,z,2,9,log);v.box(x-1,9,z-2,x+1,10,z+2,white)
            v.box(x,4,z-1,x,7,z+1,ICE)
        for x in range(-17,18,8):
            z=-19
            v.line((x-2,3,z),(x+2,7,z),log)
            v.line((x+2,3,z),(x-2,7,z),log)
        cx=side*12
        v.box(cx-6,0,14,cx+6,0,18,wood)
        for x in (cx-5,cx+5):
            pillar(v,x,18,1,5,log,white)
            v.set(x,6,18,LANTERN)
        v.box(cx-6,5,14,cx+6,5,18,wood)
        v.box(cx-5,6,15,cx+5,6,17,SNOW)
        for x in range(cx-6,cx+7,3):v.set(x,4,18,white)
    for x,z,h in ((-15,23,3),(15,23,4),(-23,23,4),(26,12,3)):
        for y in range(1,h+1):v.octagon(x,z,y,y,max(1,5-y),frost if y<h else SNOW)
    for z in range(16,28,3):
        v.box(-2,0,z,2,0,z,white);v.set(0,0,z,blue)
    # Central north-facing ice-gate tower, two unequal vent turrets and
    # sculpted snow cornices. The arch is a real portal, not facade paint.
    for cx,h in ((-13,25),(13,28)):
        v.box(cx-4,9,-18,cx+4,h-6,-8,log)
        v.box(cx-2,11,-16,cx+2,h-7,-10,AIR)
        for z in (-19,-7):
            for x in (cx-4,cx+4):pillar(v,x,z,9,h-5,blue,white)
            v.box(cx-2,h-12,z,cx+2,h-8,z,ICE)
            v.box(cx-5,h-7,z,cx+5,h-6,z,white)
        for rr in range(5,0,-1):v.octagon(cx,-13,h-6+5-rr,h-6+5-rr,rr,wood)
        finial(v,cx,-13,h-1,blue)
    # Front rime colonnade spans the icehouse and has a truly viable covered walk.
    v.box(-19,0,-7,19,0,-2,white)
    for x in range(-18,19,6):
        pillar(v,x,-3,1,7,log,white)
        if x<18:arch(v,x+3,1,-3,3,7,1,white,blue)
    v.box(-20,8,-8,20,8,-2,wood)
    for x in range(-19,20,3):
        v.box(x,9,-8,x,9,-2,SNOW)
    v.box(-2,1,-4,2,4,-2,AIR)
    v.box(-3,1,-8,3,4,-7,AIR)
    # Furnished market forecourt, alpine terrain drifts and lower ice ribs.
    for cx in (-12,12):
        for x in (cx-5,cx+5):
            v.box(x-1,1,15,x+1,1,16,wood)
            v.set(x,2,15,LANTERN)
    for x,z,r in ((-32,3,4),(31,-9,4),(-24,27,5),(21,28,5)):
        for y in range(-2,2):v.disk(x,z,y,y,max(1,r-(y+2)),frost if y<1 else SNOW)
    for z in (-8,4,14):
        for x in (-7,7):
            v.column(x,z,-14,-10,blue);v.set(x,-9,z,LIGHT)
    for x in (-5,5):
        v.box(x,-14,-12,x,-13,-10,wood);v.set(x,-12,-11,LANTERN)
    v.goal('entry',0,1,28);v.goal('covered rime walk',0,1,-5);v.goal('cold vault passage',0,-7,0);v.goal('deep gallery',0,-14,0)
    for (x,y,z),(name,_) in CHESTS.items():
        v.set(x,y-1,z,white);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
