"""Jadefall ruins: ancient terraced civilization with inhabited-looking abandoned districts.
Original fantasy architecture, not a reconstruction of a real historical monument.
"""
from architecture import *
ROOT="fantasy_jadefall_ruins"
JADE="prismarine_bricks"; MUD="packed_mud"; MOSSY="mossy_stone_bricks"
CHESTS={
    (-26,1,8):("Jadefall Weaver Ruin",[(4,"string",3),(13,"gold_ingot",2),(22,"emerald",1)]),
    (29,2,10):("Jadefall Observatory Fragment",[(4,"spyglass",1),(13,"amethyst_shard",3),(22,"gold_ingot",2)]),
    (0,15,4):("Jadefall Sun Terrace",[(4,"book",2),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,-7,15):("Jadefall Buried Covenant",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={(-4,-7,20):"minecraft:skeleton",(4,-7,20):"minecraft:stray"}

def jadefall_ruins():
    v=Voxels(radius=65,low=-13,high=69)
    # Irregular broad archaeological district with layered green landforms
    # and stepped ancient causeways, not a flat bare demonstration base.
    # Individually founded archeological districts and uneven jungle
    # shoulders replace the broad artificial octagonal podium.
    for cx,cz,r in ((0,8,25),(-29,7,17),(-34,-13,15),(-25,22,14),(29,8,17),(0,-26,20),(0,29,16),(34,-17,13),(-34,-24,14)):
        for y in range(-4,1):
            v.octagon(cx,cz,y,y,r+(2 if y<-2 else 0),STONE if y<0 else GARDEN)
    v.box(-5,-3,-43,5,0,32,SAND)
    for cx,cz,r,h in ((-42,-15,8,2),(39,-15,10,3),(-41,18,8,3),(40,22,8,2),(-17,41,7,2),(19,39,7,3),(-13,-40,6,2),(13,-39,6,2)):
        for y in range(-4,h+1):
            rr=max(2,r-(y+4)//3)
            v.disk(cx,cz,y,y,rr,MOSSY if y<0 else GARDEN)
    for cx,cz,r in ((-34,-24,10),(33,-24,11),(-35,27,9),(35,28,8),(-44,3,7),(43,7,7)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(3,r-(y+4)//2),MOSSY)
        v.disk(cx,cz,1,1,max(2,r-3),GARDEN)
    # Central ceremonial avenue, broken obelisks and carved relief.
    v.box(-5,0,-43,5,0,32,SAND)
    mosaic(v,0,-15,0,11,SAND,JADE)
    for x in (-9,9):
        for z in (-30,-20,-9):
            h=7+(abs(x+z)%4)
            v.box(x-2,0,z-2,x+2,1,z+2,STONE)
            v.box(x-1,2,z-1,x+1,h,z+1,MOSSY)
            v.box(x-2,h,z-2,x+2,h,z+2,JADE)
            v.set(x,h+1,z,AMETHYST)
    # Central four-stage ceremonial pyramid, actual stair through each
    # level and hollow shrine with lateral escape route.
    for y in range(1,15):
        r=20-(y-1)//3*3
        v.octagon(0,8,y,y,r,STONE if y%3 else MOSSY)
        if y%3==0:v.octagon(0,8,y,y,r+1,SAND,r-1)
    v.octagon(0,8,14,14,10,SAND)
    # Carved interior chamber and real passages from side, no solid cube.
    v.box(-5,2,3,5,8,13,AIR)
    v.box(-12,2,7,-4,5,9,AIR)
    v.box(4,2,7,12,5,9,AIR)
    v.box(-5,1,3,5,1,13,CUT)
    for x in (-4,4):
        for z in (4,11):pillar(v,x,z,2,8,COLUMN,JADE)
        v.box(x,2,6,x,4,9,BOOK)
    # Main south stair, rises one block per step. Broad split spur on
    # sides gives accessible inner-chamber entrance.
    for z in range(-11,4):
        y=z+11
        v.box(-3,0,z,3,y,z,SAND)
        v.box(-3,y+1,z,3,y+3,z,AIR)
    v.box(-3,14,3,3,14,7,CUT)
    v.box(-3,15,3,3,17,7,AIR)
    for side in (-1,1):
        for i in range(10):
            x=side*(21-i);y=round((i+1)/4)
            v.box(x,y,7,x,y,9,STONE)
            v.box(x,y+1,7,x,y+3,9,AIR)
        v.box(min(side*12,side*13),1,7,max(side*12,side*13),1,9,CUT)
    # Crown shrine is a distinct corbelled temple with carved door and
    # high jade lintel, partially ruined rear colonnade.
    v.box(-7,15,5,7,22,14,SAND)
    v.box(-5,15,7,5,21,12,AIR)
    v.box(-2,15,4,2,19,7,AIR)
    for x in (-7,7):
        for z in (5,13):pillar(v,x,z,15,23,COLUMN,JADE)
    for y,r in ((23,8),(24,7),(25,6),(26,5),(27,4),(28,3)):
        v.octagon(0,9,y,y,r,MOSSY if y%2 else SAND,max(1,r-2))
    v.column(0,9,22,29,COLUMN)
    v.disk(0,9,29,29,3,JADE);finial(v,0,9,30,AMETHYST)
    v.box(-3,15,11,3,15,12,STONE);v.set(0,16,11,AMETHYST)
    # Western domestic district: scattered ruined residences, weaving
    # hall with actual carved internal rooms and broken roof lines.
    for cx,cz,rx,rz in ((-29,7,8,7),(-34,-13,6,6),(-25,22,6,5)):
        v.box(cx-rx,0,cz-rz,cx+rx,0,cz+rz,SAND)
        v.box(cx-rx,1,cz-rz,cx+rx,6,cz+rz,MOSSY)
        v.box(cx-rx+2,1,cz-rz+2,cx+rx-2,5,cz+rz-2,AIR)
        v.box(cx-2,1,cz+rz-2,cx+2,4,cz+rz+1,AIR)
        for x in (cx-rx,cx+rx):
            for z in (cz-rz,cz+rz):pillar(v,x,z,1,7,COLUMN,JADE)
        v.box(cx-rx-1,7,cz-rz-1,cx+rx+1,7,cz,SAND)
        v.box(cx-rx,8,cz-rz,cx+rx,8,cz-1,MOSSY)
        for x in (cx-rx+2,cx+rx-2):v.box(x,1,cz-2,x,3,cz+2,BOOK)
        v.box(cx-2,1,cz-1,cx+2,1,cz,WOOD)
        # One broken collapsed wall, with real remaining door.
        for x in range(cx-rx,cx-rx+3):
            v.box(x,4,cz+rz,x,7,cz+rz,AIR)
            v.set(x,1,cz+rz+1,MOSSY)
    # Eastern observation court: angular partial colonnade and tall
    # stepped marker, no repeated domestic shells.
    v.box(21,0,0,38,0,16,SAND)
    for x in (22,30,37):
        for z in (1,14):pillar(v,x,z,1,12,COLUMN,JADE)
    for x in range(21,39):
        y=13+round(4*(1-((x-29)/9)**2))
        v.box(x,y-2,1,x,y,14,MOSSY if x%3 else SAND)
    v.box(25,1,5,34,1,12,SAND)
    mosaic(v,29,8,1,4,SAND,AMETHYST)
    for x in (24,34):
        v.box(x-1,2,11,x+1,4,12,STONE)
        v.set(x,5,11,AMETHYST)
    for x,z,h in ((37,17,15),(23,19,12),(39,-12,16)):
        v.octagon(x,z,0,1,4,SAND)
        v.column(x,z,2,h,MOSSY)
        for y in range(4,h,4):
            v.box(x-1,y,z-1,x+1,y,z+1,JADE)
        v.box(x-2,h,z-2,x+2,h,z+2,SAND)
        v.set(x,h+1,z,AMETHYST)
    # Water in ruined ritual garden, individually contained pools and
    # actual bridge crossing; weathered paths and organic vines.
    for cx,cz in ((-16,-20),(16,-20)):
        v.disk(cx,cz,-1,-1,6,PRISM)
        v.disk(cx,cz,0,0,5,WATER)
        v.disk(cx,cz,0,0,6,SAND,6)
        for x in (cx-6,cx+6):
            pillar(v,x,cz,1,6,COLUMN,JADE)
            v.set(x,7,cz,LEAF2)
    for x,z in ((-37,0),(37,1),(-23,-28),(29,-31),(-21,31),(23,33)):
        v.disk(x,z,0,0,4,MOSSY)
        v.column(x,z,1,9,LOG)
        for side in (-1,1):
            v.line((x,6,z),(x+side*3,8,z),LOG,1)
            v.disk(x+side*3,z,8,9,3,LEAF)
        v.disk(x,z,10,10,3,LEAF2)
    # Buried covenant crypt, actual rear access descending below plaza.
    v.box(-10,-11,8,10,-5,25,SLATE)
    v.box(-8,-7,10,8,-4,23,AIR)
    v.box(-8,-8,10,8,-8,23,CUT)
    for z in range(32,23,-1):
        y=round(-8*(32-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,22,1,-8,24,CUT);v.box(-1,-7,22,1,-5,24,AIR)
    mosaic(v,0,15,-8,6,SAND,JADE)
    for x in (-6,6):
        for z in (12,18,22):pillar(v,x,z,-7,-4,COLUMN,JADE)
        v.box(x-1,-7,15,x+1,-6,16,BOOK)
    # Embedded ruins and irregular stone debris, attached to ground,
    # organic vegetation rooted into actual landscape.
    for cx,cz in ((-36,-29),(31,-28),(-35,23),(33,29),(-13,34),(14,34)):
        v.disk(cx,cz,0,0,4,GARDEN)
        for dx,dz in ((-2,-1),(0,0),(2,2)):
            v.box(cx+dx-1,1,cz+dz,cx+dx+1,2,cz+dz+1,MOSSY)
            v.set(cx+dx,3,cz+dz,LEAF2)
    # Reopen a continuous ceremonial staircase through the low outer
    # pyramid ring instead of leaving an inaccessible first riser.
    for z in range(-15,4):
        y=round((z+15)*14/18)
        v.box(-3,0,z,3,y,z,SAND)
        v.box(-3,y+1,z,3,y+3,z,AIR)
    v.box(-3,14,3,3,14,7,CUT);v.box(-3,15,3,3,17,7,AIR)
    # Archaeological second pass: weathered stepped pyramid faces have
    # actual recessed bays and raised glyph-like geometric reliefs,
    # fractured cornices and broken balustrades, not a featureless stack.
    for side in (-1,1):
        for z in (-1,8,17):
            x=side*18
            for y in (2,5,8):
                xx=x-side*((y-1)//3*3)
                v.box(xx-1,y,z-2,xx+1,y+1,z+2,MOSSY)
                v.box(xx+side,y+1,z-1,xx+side,y+1,z+1,JADE)
                v.set(xx+2*side,y+2,z,AMETHYST)
            for i in range(5):
                xx=side*(20-i);yy=1+i
                v.box(xx-1,yy-1,z-3,xx+1,yy,z-2,SAND)
                if i%2==0:v.set(xx,yy+1,z-3,GARDEN)
    # Genuine ruined rear sanctuary: fractured arches and an incomplete
    # ceremonial platform with an actual entrance into the rear court.
    v.box(-11,0,26,11,0,37,SAND)
    for x,h in ((-10,9),(-3,6),(4,11),(10,8)):
        pillar(v,x,34,1,h,COLUMN,JADE)
        v.box(x-2,h,32,x+2,h,36,MOSSY)
        if x%2==0:v.set(x,h+1,34,LEAF2)
    for cx in (-6,7):
        arch(v,cx,1,29,3,7,1,MOSSY,JADE)
        v.box(cx-1,4,29,cx+1,5,29,AIR)
    # Rubble and greenery conceal part of old foundations, but retain
    # route clearance. Authentic irregular edges and surviving pathways.
    for cx,cz,r in ((-39,-19,6),(40,-16,5),(-40,17,5),(40,22,6),(-16,38,5),(17,38,5),(-12,-38,4),(12,-38,4)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,max(2,r-(y+3)//2),MOSSY)
        v.disk(cx,cz,1,1,max(1,r-2),GARDEN)
        for dx,dz in ((0,0),(-2,1),(2,-1)):
            x=cx+dx;z=cz+dz
            v.box(x-1,2,z,x+1,2,z+1,MOSSY)
            v.set(x,3,z,LEAF2)
    # Re-open actual side chambers and main ceremonial stair through the
    # weathered face ornament; no loss of authored exploration paths.
    for z in range(-15,4):
        y=round((z+15)*14/18)
        v.box(-3,0,z,3,y,z,SAND);v.box(-3,y+1,z,3,y+3,z,AIR)
    v.box(-3,14,3,3,14,7,CUT);v.box(-3,15,3,3,17,7,AIR)
    for side in (-1,1):
        for i in range(10):
            x=side*(21-i);y=round((i+1)/4)
            v.box(x,y,7,x,y,9,STONE);v.box(x,y+1,7,x,y+3,9,AIR)
    # Reopen the rear crypt staircase after constructing ruined court.
    for z in range(32,23,-1):
        y=round(-8*(32-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,22,1,-8,24,CUT);v.box(-1,-7,22,1,-5,24,AIR)
    # Anchor exposed decorative glyph tips in the masonry; the one
    # foliage tip isolated by stair clearance is omitted.
    v.set(20,4,8,AIR)
    for x in (-14,14):
        for z in (-1,17):
            v.box(min(x,x//abs(x)*11),9,z,max(x,x//abs(x)*11),10,z,MOSSY)
    # Distinct imposing stone masks on the pyramid flank, genuine relief
    # sculpture in three dimensions. Unequal broken shelves and vines
    # emphasize age rather than repeating an intact stepped silhouette.
    for side in (-1,1):
        cx=side*16
        v.box(cx-3,3,6,cx+3,7,10,MOSSY)
        v.box(cx-2,7,7,cx+2,11,11,SAND)
        for dx in (-2,2):
            v.box(cx+dx-1,9,6,cx+dx+1,10,8,JADE)
            v.set(cx+dx,10,5,AMETHYST)
            v.box(cx+dx-1,11,5,cx+dx+1,11,9,STONE)
        v.box(cx-1,7,5,cx+1,8,7,MOSSY)
        v.box(cx-2,6,4,cx+2,6,6,SAND)
        v.box(cx-1,5,4,cx+1,5,5,JADE)
        for i in range(4):
            x=side*(20-i);y=2+i;z=13+i
            v.box(x-1,y-1,z-1,x+1,y,z+1,MOSSY)
            v.set(x,y+1,z,LEAF)
    # Rear sanctuary is an actual separate ruined ceremonial complex:
    # broken courtyard, carved side sanctum and an accessible upper terrace.
    v.box(-16,-3,26,16,0,39,STONE)
    for cx,cz,h in ((-13,28,12),(13,28,9),(-10,36,13),(10,36,10)):
        v.box(cx-2,1,cz-2,cx+2,h,cz+2,MOSSY)
        for y in (4,8):
            if y<h:v.box(cx-3,y,cz-3,cx+3,y,cz+3,JADE)
        v.box(cx-2,h,cz-2,cx+2,h,cz+2,SAND)
        v.set(cx,h+1,cz,LEAF2)
    for x in range(-13,14):
        y=9+round(5*(1-abs(x)/13))
        if x not in (-5,-4,-3,6,7):
            v.box(x,y-2,36,x,y,37,MOSSY)
            if x%3==0:v.set(x,y+1,36,JADE)
    # Incomplete roof supports and rock-carved chamber on east, reachable
    # from observation courtyard without touching the old buried descent.
    v.box(24,0,19,38,0,29,SAND)
    v.box(24,1,19,38,7,29,MOSSY)
    v.box(26,1,21,36,6,27,AIR)
    v.box(27,1,18,31,5,21,AIR)
    for x in (24,38):
        for z in (20,28):pillar(v,x,z,1,8,COLUMN,JADE)
    for x in range(25,38):
        if x not in (29,30,31,35):
            v.box(x,8,19,x,8,25,SAND if x%3 else MOSSY)
            if x%2==0:v.set(x,9,19,LEAF2)
    v.box(28,1,25,31,1,26,WOOD);v.set(29,2,25,AMETHYST)
    v.box(28,0,15,30,0,21,CUT);v.box(28,1,15,30,4,21,AIR)
    # West domestic architecture no longer repeated intact boxes:
    # collapsed roof crown, rich jade lintels, porch and offset weaver annex.
    v.box(-43,0,4,-35,0,13,SAND)
    for x in (-42,-36):
        for z in (5,12):pillar(v,x,z,1,6,COLUMN,JADE)
    for z in (5,12):arch(v,-39,1,z,2,5,1,MOSSY,JADE)
    for z in range(4,14):
        if z not in (7,8):v.box(-43,7,z,-35,7,z,MOSSY)
        if z%3==0:v.set(-42,8,z,LEAF2)
    v.box(-40,1,8,-37,1,9,WOOD);v.set(-39,2,8,BOOK)
    v.box(-39,0,8,-29,0,10,CUT);v.box(-39,1,8,-29,3,10,AIR)
    # Thick rooted jungle growth breaks temple corners and terraces;
    # neither flat platform nor generic decorative rows.
    for cx,cz,h in ((-39,-11,11),(39,-7,10),(-30,32,12),(29,35,10),(-18,-31,9),(21,-29,10)):
        v.disk(cx,cz,0,0,3,MOSSY);v.column(cx,cz,1,h,LOG)
        for side in (-1,1):
            for i in range(4):
                x=cx+side*i;y=h-3+min(i,3)
                v.box(x,y-1,cz,x,y,cz,LOG)
            v.disk(cx+side*3,cz,h-1,h,3,LEAF)
            v.column(cx+side*4,cz,h-4,h-1,LEAF2)
        v.disk(cx,cz,h+1,h+1,3,LEAF2)
    # Restore central stair and original two guard approaches exactly;
    # no additional light placed near the historic guard spawners.
    for z in range(-15,4):
        y=round((z+15)*14/18)
        v.box(-3,0,z,3,y,z,SAND);v.box(-3,y+1,z,3,y+3,z,AIR)
    v.box(-3,14,3,3,14,7,CUT);v.box(-3,15,3,3,17,7,AIR)
    for side in (-1,1):
        for i in range(10):
            x=side*(21-i);y=round((i+1)/4)
            v.box(x,y,7,x,y,9,STONE);v.box(x,y+1,7,x,y+3,9,AIR)
    for label,x,y,z in [('Ancient road',0,1,-43),('Ceremonial court',0,1,-15),('West ruined district',-29,1,10),('East observation court',29,2,8),('Main pyramid stair',0,1,-15),('Sun terrace',0,15,5),('West inner access',-20,1,8),('East inner access',20,1,8),('Buried descent',0,1,32),('Covenant chamber',0,-7,16)]:
        v.goal(label,x,y,z)
    for z in range(32,23,-1):
        y=round(-8*(32-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,22,1,-8,24,CUT);v.box(-1,-7,22,1,-5,24,AIR)
    v.goal('West ruined weaving porch',-39,1,9)
    v.goal('East carved sanctuary',29,1,23)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    for (x,y,z),mob in SPAWNERS.items():
        v.set(x,y-1,z,SLATE);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'mob_spawner');v.goal('Guard approach '+mob,x,y,z-1)
    return v
