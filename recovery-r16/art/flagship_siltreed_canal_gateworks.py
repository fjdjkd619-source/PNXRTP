"""Siltreed Canal Gateworks: terraced navigation locks and maintenance complex.
Water is contained, static. No moving gates, actual navigation lock logic or NPCs claimed.
"""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT="fantasy_siltreed_canal_gateworks"
CHESTS={
    (-17,1,-22):("Siltreed Dockmaster Ledger",[(4,"paper",3),(13,"iron_ingot",2),(22,"emerald",1)]),
    (18,9,16):("Siltreed Upper Gatekeeper",[(4,"gold_ingot",2),(13,"copper_ingot",3),(22,"spyglass",1)]),
    (-17,13,9):("Siltreed Counterweight Loft",[(4,"iron_ingot",2),(13,"redstone",3),(22,"emerald",1)]),
    (0,-5,2):("Siltreed Forgotten Sluice Token",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def siltreed_gateworks():
    v=Voxels(radius=65,low=-12,high=69)
    # River follows a gently winding terraced valley. Three separately
    # sealed channels, lower harbour and high headwater basin.
    for cx,cz,r,top in ((-15,-22,13,0),(15,-22,14,0),(-16,0,13,4),(16,0,13,4),(-16,22,14,8),(16,22,15,8),(-22,33,10,8),(23,29,9,8)):
        for y in range(-4,top+1):
            rr=max(3,r-(y+4)//4)
            v.disk(cx,cz,y,y,rr,STONE if y<top-1 else MOSS)
    for z0,z1,floor in ((-36,-13,0),(-11,11,4),(13,35,8)):
        # Solid masonry lock lining and retaining cheeks; towpaths run above water.
        v.box(-9,-4,z0,9,floor,z1,STONE)
        v.box(-8,floor-1,z0+1,8,floor-1,z1-1,PRISM)
        v.box(-7,floor,z0+1,7,floor,z1-1,WATER)
        for side in (-1,1):
            x=side*8
            v.box(x-1,floor,z0,x+1,floor+1,z1,CUT)
            for z in range(z0+2,z1-1,5):
                v.box(x-1,floor-2,z-1,x+1,floor,z+1,SLATE)
                v.set(x,floor+2,z,LANTERN)
        v.box(-9,floor,z0,9,floor,z0,CUT)
        v.box(-9,floor,z1,9,floor,z1,CUT)
    # Visible open weir gate mass at both lock transitions. Unequal stone
    # piers, deep timber gratings, double archivolts, bronze decorative teeth.
    for zz,lev in ((-12,4),(12,8)):
        v.box(-10,-4,zz-1,10,lev+1,zz+1,STONE)
        for x in (-10,10):
            v.box(x-2,lev+1,zz-2,x+2,lev+13,zz+2,DARK)
            for z in (zz-2,zz+2):pillar(v,x,z,lev+2,lev+14,COLUMN,COPPER)
            v.box(x-3,lev+15,zz-3,x+3,lev+15,zz+3,CUT)
            finial(v,x,zz,lev+16,GOLD)
        for x in range(-8,9):
            y=lev+10+round(5*(1-(x/9)**2))
            v.box(x,y-2,zz-1,x,y,zz+1,STONE)
            v.set(x,y+1,zz,COPPER if x%3 else CUT)
            # Fixed gate grille, open gaps above dry lock boundary.
            if x%3==0:v.box(x,lev+2,zz,x,lev+9,zz,LOG)
        v.box(-8,lev+5,zz-1,8,lev+5,zz+1,COPPER)
    # Real towpaths, supported inclined stairs and crosswalks. Two banks
    # independently climb to the upper canal, so no fictitious lift teleport.
    for side in (-1,1):
        cx=side*12
        for z in range(-36,36):
            y=0 if z<=-15 else min(4,z+15) if z< -11 else 4 if z<=9 else min(8,4+z-9) if z<13 else 8
            v.box(cx-2,-3,z,cx+2,y,z,STONE if z%4 else MOSS)
            v.box(cx-2,y+1,z,cx+2,y+3,z,AIR)
            if z%5==0:
                x=cx+side*2
                v.set(x,y+1,z,CUT);v.set(x,y+2,z,LANTERN)
    # Three actual transverse pedestrian crossings, over the canal and its
    # retaining walls, with distinct arches and ornamental balusters.
    for zz,lev,height in ((-26,0,3),(0,4,4),(25,8,3)):
        for x in range(-12,13):
            y=lev+min(height,max(0,12-abs(x)))
            v.box(x,y-1,zz-1,x,y,zz+1,CUT)
            v.box(x,y+1,zz-1,x,y+3,zz+1,AIR)
            for z in (zz-2,zz+2):
                v.box(x,y-1,z,x,y,z,STONE)
                v.set(x,y+1,z,CUT if x%3 else COPPER)
        # actual curve under pedestrian crossing, never replacing water itself
        for x in (-8,8):
            v.box(x-1,lev+1,zz-3,x+1,lev+2,zz+3,STONE)
    # The historic lower dockmaster and exchange sits on pilings, with a
    # contrasting wood gabled roof and covered loggia.
    v.box(-25,-3,-30,-12,0,-15,STONE)
    v.box(-24,0,-29,-13,0,-16,WOOD)
    v.box(-24,1,-29,-13,7,-16,WOOD)
    v.box(-22,1,-27,-15,6,-18,AIR)
    v.box(-15,1,-23,-12,4,-21,AIR)
    for x in (-24,-13):
        for z in (-28,-23,-17):
            pillar(v,x,z,1,8,LOG,CUT)
            v.box(x-1,4,z-1,x+1,6,z+1,GLASS)
            v.box(x-1,3,z-2,x+1,3,z+2,CUT)
    for x in range(-26,-11):
        y=9+round(7*(1-abs(x+18.5)/7.5))
        v.box(x,y-2,-30,x,y,-15,'spruce_planks' if x%3 else LOG)
        if x%3==0:v.set(x,y+1,-30,COPPER)
    v.box(-21,1,-27,-19,3,-24,BOOK)
    v.box(-18,1,-25,-16,1,-24,WOOD);v.set(-17,2,-25,LANTERN)
    # Raised counterweight tower and mechanical gallery: accessible loft
    # above lower gate level, distinct bronze and gray palette, visible gear.
    v.box(-23,4,3,-11,4,15,CUT)
    v.octagon(-17,9,5,24,7,SLATE,5)
    v.octagon(-17,9,5,23,5,AIR)
    v.box(-13,5,7,-10,8,11,AIR)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        x=-17+dx;z=9+dz
        pillar(v,x,z,5,25,COLUMN,COPPER)
        for y in (10,18):
            v.box(x-1,y,z-1,x+1,y+3,z+1,GLASS)
            v.box(x-2,y-1,z-2,x+2,y-1,z+2,CUT)
            v.box(x-2,y+4,z-2,x+2,y+4,z+2,COPPER)
    for y,r in ((25,8),(26,7),(27,6),(28,5),(29,4),(30,2)):
        v.octagon(-17,9,y,y,r,SLATE,max(1,r-2))
    v.box(-23,24,9,-11,24,9,CUT);v.column(-17,9,24,31,COLUMN);finial(v,-17,9,31,COPPER)
    v.octagon(-17,9,12,12,5,CUT);v.octagon(-17,9,12,12,2,AIR)
    ex,ez=supported_spiral(v,-17,9,5,12,3)
    v.box(ex,13,ez,ex,15,ez,AIR)
    v.box(-19,12,8,-15,12,10,CUT)
    v.box(-19,13,8,-15,14,10,AIR)
    v.box(-20,13,11,-19,14,12,BOOK)
    # Giant exposed mechanism at west face. Open copper ring and spokes,
    # mounted visibly to the machine tower with thick bearing yoke.
    for t in range(0,360,2):
        a=t*math.pi/180;y=17+round(7*math.sin(a));z=9+round(7*math.cos(a))
        v.box(-25,y-1,z,-23,y+1,z,COPPER)
        if t%15==0:v.box(-26,y-1,z-1,-25,y+1,z+1,GOLD)
    for t in range(0,360,45):
        a=t*math.pi/180
        for i in range(8):
            y=17+round(i*math.sin(a));z=9+round(i*math.cos(a))
            v.box(-24,y-1,z,-23,y+1,z,LOG)
    v.box(-25,16,8,-17,18,10,SLATE)
    # Upper lockkeeper terrace against the hill, architecturally a
    # round-fronted stone hall with planted conservatory and timber roof.
    v.box(12,7,12,26,8,22,STONE)
    v.box(13,9,13,25,17,21,CUT)
    v.box(15,9,14,23,16,20,AIR)
    v.box(12,9,15,15,12,17,AIR)
    for x in (13,25):
        for z in (14,20):pillar(v,x,z,9,18,COLUMN,TEAL)
    for z in (13,21):arch(v,19,9,z,5,7,1,IVORY,COPPER)
    for z in range(12,23):
        y=19+round(5*(1-((z-17)/6)**2))
        v.box(12,y-1,z,26,y,z,COPPER if z%3 else CUT)
    v.box(22,9,18,23,9,20,WOOD);v.set(22,10,19,LANTERN)
    v.box(15,9,19,16,11,20,BOOK)
    # Northern wetland garden, stepped bank planters and sparse willows.
    for cx,cz,top in ((-23,-9,4),(23,-11,4),(-24,21,8),(26,26,8),(-16,34,8),(19,34,8)):
        v.disk(cx,cz,top,top,3,MOSS)
        v.column(cx,cz,top+1,top+6,LOG)
        for side in (-1,1):
            v.box(cx+side,top+5,cz,cx+side*2,top+6,cz,LOG)
            v.disk(cx+side*2,cz,top+6,top+7,2,LEAF)
            v.column(cx+side*3,cz,top+4,top+6,LEAF2)
        v.disk(cx,cz,top+8,top+8,2,LEAF2)
    # Discreet dry sluice maintenance vault beneath the center lock,
    # reached from east bank by real descent (sealed beneath water).
    v.box(-7,-8,-4,7,-3,8,SLATE)
    v.box(-5,-5,-2,5,-1,6,AIR)
    v.box(-5,-6,-2,5,-6,6,CUT)
    v.box(5,-8,0,14,1,4,STONE)
    for x in range(14,4,-1):
        y=x-10
        v.box(x,-8,1,x,y,3,STONE)
        v.box(x,y+1,1,x,y+3,3,AIR)
    v.box(3,-6,1,5,-6,3,CUT);v.box(3,-5,1,5,-3,3,AIR)
    mosaic(v,0,2,-6,4,CUT,COPPER)
    for x in (-4,4):
        for z in (-1,5):pillar(v,x,z,-5,-2,COLUMN,TEAL)
    # Cut the visual severity of formerly near-vertical bank faces by
    # adding separately tapered natural soil shoulders and smaller stone shelves.
    for cx,cz,r,h in ((-26,-25,9,0),(27,-25,10,1),(-28,-1,8,4),(29,2,9,4),(-26,19,10,7),(27,21,11,7),(-19,37,8,7),(24,38,7,5)):
        for y in range(-4,h+1):
            rr=max(2,r-(y+4)//2)
            v.disk(cx,cz,y,y,rr,STONE if y<h-2 else MOSS)
        for q in (-2,2):
            v.set(cx+q,h+1,cz,GARDEN);v.set(cx+q,h+2,cz,LEAF)
    # Both gates have individually recessed arch surrounds, carved
    # upper spandrels, lantern brackets and lock-wheel sculptural motifs.
    for zz,lev in ((-12,4),(12,8)):
        for x in (-10,10):
            for side in (-1,1):
                z=zz+side*3
                for xx in (x-2,x+2):pillar(v,xx,z,lev+3,lev+13,COLUMN,COPPER)
                v.box(x-2,lev+6,z-side,x+2,lev+10,z,SLATE)
                v.box(x-1,lev+7,z,x+1,lev+9,z,GLASS)
                v.box(x-3,lev+5,z,x+3,lev+5,z+side,CUT)
                v.box(x-3,lev+11,z,x+3,lev+11,z+side,IVORY)
                v.set(x,lev+12,z+side,LIGHT)
        for x in range(-7,8):
            y=lev+10+round(5*(1-(x/9)**2))
            v.box(x,y-1,zz-2,x,y,zz+2,IVORY)
            if x%3==0:v.set(x,y+1,zz-2,GOLD)
    # Separate lower mooring kiosk with covered open windows and actual
    # access from the east bank, distinct from the timber ledger house.
    v.box(14,-3,-31,24,0,-23,STONE)
    for x in (15,23):
        for z in (-30,-24):pillar(v,x,z,1,10,LOG,CUT)
    for z in range(-31,-22):
        y=8+round(4*(1-((z+27)/5)**2))
        v.box(14,y-1,z,24,y,z,COPPER if z%3 else CUT)
    v.box(18,1,-29,21,1,-28,WOOD);v.set(19,2,-29,LANTERN)
    v.box(12,0,-28,17,0,-26,CUT);v.box(12,1,-28,17,3,-26,AIR)
    # Final step and dry walking aisle through the relief floor.
    v.box(5,-5,1,5,-5,3,CUT);v.box(5,-4,1,5,-2,3,AIR)
    v.box(0,-6,1,4,-6,3,CUT);v.box(0,-5,1,4,-3,3,AIR)
    # Tread paths at gatekeepers and loft, clear enough for players.
    v.box(12,8,14,16,8,18,CUT);v.box(12,9,14,16,11,18,AIR)
    v.box(-14,4,7,-10,4,11,CUT);v.box(-14,5,7,-10,7,11,AIR)
    ex,ez=supported_spiral(v,-17,9,5,12,3)
    v.box(ex,13,ez,ex,15,ez,AIR)
    for name,x,y,z in [('Lower west towpath',-12,1,-35),('Dockmaster hall',-18,1,-21),('Lower cross bridge',0,4,-26),('West middle towpath',-12,5,-5),('Middle cross bridge',0,9,0),('Counterweight tower',-15,5,9),('Counterweight loft',ex,13,ez),('Upper west towpath',-12,9,20),('Upper crossing',0,12,25),('Upper lockkeeper',18,9,17),('East middle towpath',12,5,-4),('Sluice entrance',14,5,2),('Secret maintenance vault',0,-5,3)]:
        v.goal(name,x,y,z)
    v.goal('Lower lock mooring kiosk',18,1,-27)
    # New lower dockhouse upper cargo-inspection loft, supported stair and lit chart shelf.
    v.box(-22,6,-25,-15,6,-19,WOOD);v.box(-22,7,-25,-15,9,-19,AIR)
    v.box(-16,7,-23,-16,9,-20,BOOK);v.set(-17,8,-20,LIGHT)
    v.box(-20,7,-20,-19,7,-19,WOOD)
    supported_stair(v,-22,-29,-22,-23,0,6,1,WOOD)
    v.box(-22,6,-23,-20,6,-22,WOOD);v.box(-22,7,-23,-20,9,-22,AIR)
    supported_stair(v,-22,-29,-22,-23,0,6,1,WOOD)
    v.goal('Upper dock cargo-inspection loft',-19,7,-22)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
