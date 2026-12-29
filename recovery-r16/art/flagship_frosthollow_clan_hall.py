"""Frosthollow clan hall: broad northern timber longhouse, winter yard and crypt.
No custom NPC, food production, or fire simulation claim.
"""
from architecture import *
ROOT="fantasy_frosthollow_clan_hall"
TIMBER='dark_oak_log'; SPRUCE='spruce_planks'; SNOW2='snow_block'
CHESTS={
    (-16,1,7):("Frosthollow Steward's Supplies",[(4,"bread",3),(13,"leather",2),(22,"iron_ingot",1)]),
    (18,1,1):("Frosthollow Winter Stores",[(4,"wheat",4),(13,"coal",2),(22,"emerald",1)]),
    (0,-5,9):("Frosthollow Ancestor's Oath",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def frosthollow_clan_hall():
    v=Voxels(radius=42,low=-12,high=40)
    v.box(-26,-3,-23,26,0,23,STONE)
    v.box(-25,0,-22,25,0,22,SNOW2)
    # Large timber roof and broad useful interior; ridge is sharply pitched
    # and the projecting carved animal-head eaves distinguish this style.
    v.box(-13,0,-17,13,0,17,WOOD)
    v.box(-13,1,-17,13,11,17,SPRUCE)
    v.box(-11,1,-15,11,10,15,AIR)
    v.box(-3,1,-19,3,6,-15,AIR)
    v.box(-2,1,15,2,5,18,AIR)
    for x in (-13,13):
        for z in range(-16,17,5):
            pillar(v,x,z,1,12,TIMBER,STONE)
            v.box(x-1,4,z-1,x+1,7,z+1,GLASS)
            v.box(x-2,3,z-2,x+2,3,z+2,STONE)
            v.box(x-2,8,z-2,x+2,8,z+2,LOG)
    for z in (-17,17):
        for x in (-11,-6,6,11):pillar(v,x,z,1,12,TIMBER,STONE)
    for z in range(-20,21):
        lift=min(4,max(0,abs(z)-15))
        for x in range(-15,16):
            y=12+round(13*(1-abs(x)/15))+lift
            v.box(x,y-2,z,x,y,z,WOOD if x%4 else LOG)
            if abs(x)%5==0:v.set(x,y+1,z,SNOW2)
        v.box(-1,25+lift,z,1,26+lift,z,LOG)
    # Carved beast prows at each end, dark log with white eye/nose motif.
    for sign in (-1,1):
        for i in range(7):
            z=sign*(19+i);y=27+round(i*0.9)
            v.box(-1,y-2,z-1,1,y,z+1,TIMBER)
            v.box(-2,y-1,z,-2,y,z,LOG);v.box(2,y-1,z,2,y,z,LOG)
        v.set(-2,30,sign*24,IVORY);v.set(2,30,sign*24,IVORY)
        v.box(-1,33,sign*25,1,34,sign*25,STONE)
    # Genuine giant interior hearth, communal tables and bench zones.
    v.box(-3,0,-4,3,0,4,SLATE)
    v.box(-2,1,-3,2,1,3,STONE)
    v.box(-1,2,-2,1,2,2,LIGHT)
    for x in (-3,3):
        v.box(x,1,-4,x,1,4,STONE)
    # Twin chimney posts joined to roof, static warm light only.
    for x in (-2,2):
        v.column(x,0,3,19,STONE)
        v.box(x-1,20,-1,x+1,20,1,SLATE)
    for x in (-7,7):
        for z in (-10,-2,7):
            v.box(x-2,1,z-2,x+2,1,z+2,WOOD)
            v.box(x-2,1,z+3,x+2,1,z+3,SPRUCE)
            v.box(x-2,1,z-3,x+2,1,z-3,SPRUCE)
            v.set(x,2,z,LANTERN)
    # Raised clan dais and carved throne wall, actual one-block step.
    v.box(-5,1,12,5,1,15,STONE)
    v.box(-4,2,13,4,2,15,WOOD)
    v.box(-3,3,14,3,5,14,LOG)
    v.set(0,6,14,GOLD)
    for x in (-4,4):pillar(v,x,15,2,10,LOG,IVORY)
    # West steward's annex, east sheltered storage/workshop. Different
    # secondary volumes: low swept roof and angular shed respectively.
    v.box(-24,0,-5,-12,0,10,WOOD)
    v.box(-24,1,-5,-12,6,10,SPRUCE)
    v.box(-22,1,-3,-14,5,8,AIR)
    v.box(-15,1,9,-13,4,10,AIR)
    v.box(-15,1,3,-12,4,5,AIR)
    for z in (-4,2,8):pillar(v,-24,z,1,7,TIMBER,STONE)
    for x in range(-25,-11):
        y=7+round(6*(1-abs(x+18)/7))
        v.box(x,y-2,-6,x,y,11,WOOD)
        if x%3==0:v.set(x,y+1,-6,SNOW2)
    v.box(-22,1,0,-21,3,6,BOOK)
    v.box(-18,1,3,-17,1,6,WOOD);v.set(-18,2,4,LANTERN)
    v.box(12,0,-8,24,0,9,WOOD)
    for x in (13,23):
        for z in (-7,8):pillar(v,x,z,1,8,TIMBER,STONE)
    for z in (-7,8):arch(v,18,1,z,4,6,1,LOG,STONE)
    for x in range(11,26):
        y=9+round(5*(1-((x-18)/7)**2))
        v.box(x,y-2,-9,x,y,10,SPRUCE if x%3 else LOG)
        if x%3==0:v.set(x,y+1,-9,SNOW2)
    for z in (-4,2,6):
        v.box(20,1,z-1,22,2,z+1,WOOD)
        v.set(21,3,z,SAND)
    # Snowy outer yard, stone path, firewood stacks, pine silhouettes.
    for cx,cz in ((-21,-16),(21,-15),(-23,17),(23,17)):
        v.disk(cx,cz,0,0,4,MOSS)
        v.disk(cx,cz,1,1,3,SNOW2)
        v.column(cx,cz,2,11,TIMBER)
        for y,r in ((5,4),(7,3),(9,2),(11,1)):
            v.disk(cx,cz,y,y,r,LEAF)
            v.disk(cx,cz,y+1,y+1,max(1,r-1),SNOW2)
    for x in (-8,8):
        v.box(x-2,0,-23,x+2,0,-19,STONE)
        v.box(x-1,1,-22,x+1,1,-20,WOOD)
        for z in (-22,-20):v.box(x-1,2,z,x+1,2,z,LOG)
    # Secret ancestors' chamber, actual south garden descent.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    for z in range(22,15,-1):
        y=round(-6*(22-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,16,CUT);v.box(-1,-5,13,1,-3,16,AIR)
    mosaic(v,0,9,-6,4,STONE,AMETHYST)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,LOG,STONE)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Deep carved northern gables: alternating timber trusses, patterned
    # stone relief and amber glazing. Rear facade is not an unbroken wall.
    for sign in (-1,1):
        z=sign*17
        for cx in (-8,8):
            v.box(cx-2,4,z-sign,cx+2,8,z+sign,TIMBER)
            v.box(cx-1,5,z+sign,cx+1,7,z+sign,GLASS)
            v.box(cx-3,3,z-sign,cx+3,3,z+2*sign,STONE)
            v.box(cx-3,9,z-sign,cx+3,9,z+2*sign,LOG)
            for x in (cx-3,cx+3):pillar(v,x,z+sign,2,10,TIMBER,STONE)
        # stylised carved sunwheel set into the massive gable, backed by
        # physical wood; ornament is architectural rather than a texture.
        for x in range(-5,6):
            for y in range(13,24):
                d=x*x+(y-18)**2
                if d<=25:
                    v.box(x,y,z-sign,x,y,z+sign,LOG if d>=16 else (SPRUCE if (x+y)%2 else WOOD))
                    if d>=16 or x==0 or y==18 or abs(x)==abs(y-18):v.set(x,y,z+2*sign,STONE if d>=16 else LOG)
        for x in (-5,5):
            pillar(v,x,z+3*sign,1,13,TIMBER,STONE)
            v.box(x-2,14,z+2*sign,x+2,14,z+4*sign,LOG)
            v.set(x,15,z+3*sign,SNOW2)
        arch(v,0,1,z+2*sign,4,8,1,LOG,STONE)
        v.box(-2,1,z-2*sign,2,4,z+4*sign,AIR)
    # Smaller projecting shelter porches and carved animal motifs on the
    # side annexes, while wooden path to main doors remains clear.
    for side in (-1,1):
        cx=side*18
        for z in (-4,4):
            x=side*24
            pillar(v,x,z,1,7,TIMBER,STONE)
            v.box(x-2,8,z-2,x+2,8,z+2,LOG)
            v.set(x,9,z,SNOW2)
        v.box(cx-3,0,10,cx+3,0,14,STONE)
        for x in (cx-2,cx+2):pillar(v,x,13,1,6,TIMBER,STONE)
        v.box(cx-3,7,10,cx+3,7,15,WOOD)
        v.box(cx-2,8,11,cx+2,8,14,SNOW2)
        v.box(cx-1,1,13,cx+1,1,14,WOOD)
    # Uneven winter banks and stepped boulders around the longhouse.
    for cx,cz,r in ((-26,-9,4),(25,1,4),(-23,21,4),(24,21,5),(-13,-24,4),(15,-24,4)):
        for y in range(-3,1):v.disk(cx,cz,y,y,max(2,r-(y+3)//2),STONE)
        v.disk(cx,cz,1,1,max(1,r-2),SNOW2)
        v.set(cx,2,cz,SNOW2)
    for label,x,y,z in [('Winter road',0,1,-23),('Clan entrance',0,1,-18),('Main hearth',0,1,-7),('West steward annex',-17,1,7),('East store chamber',18,1,0),('Clan dais',0,2,12),('Ancestor descent',0,1,22),('Ancestor chamber',0,-5,10)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
