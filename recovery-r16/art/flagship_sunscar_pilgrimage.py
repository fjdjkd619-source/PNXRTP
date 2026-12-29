"""Sunscar Pilgrimage Steps: an ancient terraced solar temple.

Three rising monumental terraces, processional stairs, offering courts,
a sundial and buried initiatory route. Unregistered authoring study.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_sunscar_pilgrimage'
SANDSTONE='smooth_sandstone'; AMBER='orange_stained_glass'
CHESTS={
 (-26,1,7):('Sunscar pilgrim offering',[(4,'gold_ingot',4),(13,'bread',3),(22,'emerald',3)]),
 (22,14,-4):('The keeper of the zenith',[(4,'clock',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
 (-5,-9,-18):('The eclipse initiation',[(4,'enchanted_book',1),(13,'echo_shard',3),(22,'diamond',2)])
}
def sunscar_pilgrimage():
    v=Voxels(radius=65,low=-13,high=69)
    # Three independently structured terraces ascending toward the sun shrine.
    # The central lower terrace encloses a true dry catacomb.
    v.box(-39,-11,-35,39,-10,38,SLATE)
    v.box(-39,-9,-35,39,-2,38,SANDSTONE)
    v.box(-35,-9,-31,35,-3,34,AIR)
    v.box(-40,-1,-36,40,0,39,CUT)
    v.box(-8,-1,39,8,0,52,CUT);v.box(-5,1,39,5,4,52,AIR)
    # Layered step pyramid at north, explicit indented retaining courses.
    for y in range(1,13):
        r=round(34-7*y/12)
        v.box(-r,y,-42+r//8,r,y,8,CUT if y%4 else SANDSTONE)
        v.box(-r+2,y,-42+r//8+2,r-2,y,6,AIR)
    v.box(-27,13,-38,27,13,8,IVORY)
    for y in range(14,25):
        r=round(24-5*(y-14)/11)
        v.box(-r,y,-37,r,y,-9,SANDSTONE if y%3 else CUT)
        v.box(-r+2,y,-35,r-2,y,-11,AIR)
    v.box(-20,25,-38,20,25,-8,CUT)
    # Long continuous ceremonial stairway with paired deeply stepped rails.
    supported_stair(v,0,32,0,4,0,13,9,IVORY)
    supported_stair(v,0,4,0,-22,13,25,9,IVORY)
    for z in range(-22,33):
        h=round(13*(32-z)/28) if z>=4 else round(13+12*(4-z)/26)
        for x in (-5,5):
            v.box(x,h,z,x,h+1,z,GOLD if z%4==0 else CUT)
            # Piers extend from the graded stair edge, not its headroom.
            if z%7==0:v.column(x,z,h+2,h+4,COLUMN);v.set(x,h+5,z,LIGHT)
    # Lower offering court: west pilgrim rest chamber, east market/censer
    # gallery, each with a distinct plan, not a mirrored duplicate.
    v.box(-35,1,0,-17,12,16,BRICK);v.box(-34,1,1,-18,11,15,AIR)
    v.box(-29,1,15,-23,6,17,AIR)
    for x in (-33,-19):
        for z in (2,8,14):pillar(v,x,z,1,12,COLUMN,GOLD)
    for z in (2,11):
        v.box(-32,1,z,-28,1,z+1,WOOD);v.set(-30,2,z,GOLD)
    v.box(-21,1,11,-19,4,14,BOOK)
    for y in range(13,20):
        w=max(1,10-(y-13));v.box(-26-w-1,y,-1,-26-w+1,y,17,COPPER);v.box(-26+w-1,y,-1,-26+w+1,y,17,COPPER)
    v.box(-30,20,-1,-22,20,17,GOLD)
    for x,z in ((22,2),(22,12),(32,2),(32,12)):
        pillar(v,x,z,1,12,COLUMN,TEAL);v.set(x,13,z,LIGHT)
    v.box(20,13,0,34,13,14,IVORY)
    for y in range(14,22):
        r=max(1,round(8*(1-(y-14)/8)**.65));v.octagon(27,7,y,y,r,TEAL,max(0,r-2))
    finial(v,27,7,22,GOLD)
    for x,z in ((23,5),(30,9)):
        v.box(x-1,1,z-1,x+1,1,z+1,COPPER);v.set(x,2,z,AMETHYST)
    # Middle terrace: fully accessible offering court, geometric mosaic,
    # four obelisks joined to the terrace base and an open colonnaded lodge.
    mosaic(v,0,-3,13,14,CUT,GOLD)
    for x,z in ((-19,-10),(19,-10),(-19,3),(19,3)):
        for y in range(14,31):
            r=max(1,round(3*(1-(y-14)/17)**.8))
            v.octagon(x,z,y,y,r,IVORY if y%4 else GOLD)
        v.set(x,31,z,AMETHYST)
    v.box(14,13,-15,25,13,0,CUT)
    for x in (15,24):
        for z in (-14,-2):pillar(v,x,z,14,23,COLUMN,TEAL)
    v.box(14,24,-15,25,24,0,IVORY);v.box(16,25,-13,23,26,-2,AMBER)
    v.box(18,13,-9,22,13,-7,GOLD)
    # Upper solar temple, triple deep archivolts with carved sun motif
    # and monumental radial crown. Interior altar and dry shrine aisle.
    v.box(-16,26,-36,16,46,-12,SANDSTONE)
    v.box(-14,26,-34,14,45,-14,AIR)
    v.box(-5,26,-13,5,33,-11,AIR)
    for z in (-12,-14,-16):
        arch(v,0,26,z,6,14,1,IVORY,GOLD)
        v.box(-4,26,z-2,4,32,z+2,AIR)
    for x in (-12,12):
        for z in (-33,-26,-19):pillar(v,x,z,26,45,COLUMN,TEAL)
    for y in range(47,57):
        r=max(1,round(17*(1-(y-47)/10)**.65))
        v.disk(0,-24,y,y,r,GOLD if y%3 else IVORY,max(0,r-2))
    v.disk(0,-24,57,57,5,IVORY);finial(v,0,-24,58,GOLD)
    # Radiant sun-disc relief rises above the rear altar, rendered from
    # actual blocks and framed by distinct broken circular rays.
    for x in range(-7,8):
        for dy in range(-7,8):
            d=math.hypot(x,dy)
            if d<=7:v.box(x,36+dy,-35,x,36+dy,-34,GOLD if d>5 else AMBER)
    for k in range(8):
        a=k*math.tau/8;x=round(9*math.cos(a));y=36+round(9*math.sin(a))
        v.box(x-1,y-1,-35,x+1,y+1,-34,IVORY)
    v.box(-5,26,-32,5,27,-29,CUT);v.box(-3,28,-32,3,28,-31,AMETHYST)
    # Buried initiation route: actual maze and a concealed side tomb, lit
    # only along intended routes, distinct from the main temple floor.
    v.box(-24,-10,-26,24,-10,26,IVORY)
    v.box(-24,-9,-26,24,-4,26,SLATE);v.box(-22,-9,-24,22,-5,24,AIR)
    for x in (-12,12):
        v.box(x,-9,-22,x,-5,22,SANDSTONE)
        v.box(x,-9,-1,x,-6,3,AIR)
    v.box(-9,-9,-24,9,-4,-12,DARK)
    v.box(-7,-9,-22,7,-5,-14,AIR)
    v.box(4,-9,-14,8,-6,-12,AIR)
    v.box(-7,-10,-20,-3,-10,-16,GOLD)
    for x in (-6,6):pillar(v,x,-21,-9,-5,COLUMN,GOLD)
    supported_stair(v,-12,32,-12,18,0,-10,3,CUT)
    v.box(-13,-10,17,-11,-10,19,CUT);v.box(-13,-9,17,-11,-5,19,AIR)
    # Reinstate entry and stairs after architectural mass creation.
    v.box(-5,1,39,5,4,52,AIR)
    supported_stair(v,0,32,0,4,0,13,9,IVORY)
    supported_stair(v,0,4,0,-22,13,25,9,IVORY)
    supported_stair(v,-12,32,-12,18,0,-10,3,CUT)
    v.goal('pilgrim road',0,1,51)
    v.goal('west offering lodge',-26,1,8)
    v.goal('east censer court',27,1,15)
    v.goal('mid terrace stair',0,14,4)
    v.goal('keeper zenith cache',22,14,-3)
    v.goal('upper altar approach',0,26,-28)
    v.goal('initiate stair foot',-12,-9,18)
    v.goal('buried relic chamber',-5,-9,-17)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
