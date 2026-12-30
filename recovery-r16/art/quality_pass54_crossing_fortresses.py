"""P54: differentiated bridge and cliff-town architecture, fortified northern halls."""
from architecture import *
from architecture_study03 import supported_stair

def amber(v):
    # The long bridge's continuous roof is broken by a raised, open-sided
    # lookout on one shoulder. The bridge remains a genuine thoroughfare;
    # its upper chamber is off-axis, reachable from the market lane.
    v.box(-11,5,5,-2,5,10,CUT)
    for x in (-10,-3):
        for z in (6,9):pillar(v,x,z,6,12,COLUMN,COPPER)
        v.line((x,0,4),(x,5,9),IVORY,1)
    for z in (6,9):arch(v,-6,6,z,3,6,1,IVORY,TEAL)
    for x in range(-12,0):
        y=13+round(5*(1-abs(x+6)/6));v.box(x,y-1,5,x,y,10,TEAL)
        v.box(x,y+1,9,x,y+1,10,COPPER)
    supported_stair(v,-16,3,-10,3,0,5,1,CUT)
    v.box(-10,5,3,-10,5,6,CUT);v.box(-10,6,3,-10,8,6,AIR)
    v.box(-8,6,8,-6,6,9,WOOD);v.set(-7,7,9,BOOK)
    v.box(-10,5,6,-5,5,7,CUT);v.box(-10,6,6,-5,8,7,AIR)
    v.goal('West bridge raised lookout and customs station',-5,6,8)
    # Deep secondary ribs run on the outward sides of the actual viaduct
    # rather than making it a solid wall over the ravine.
    for z in (-6,6):
        for x in range(-20,21):
            yy=-13+round(10*math.sqrt(max(0,1-(x/21)**2)))
            v.box(x,yy-2,z,x,yy,z,CUT)
            if x%4==0:v.box(x,yy+1,z,x,yy+2,z,COPPER)
        v.line((-20,-13,z),(-20,-2,z),IVORY,1);v.line((20,-13,z),(20,-2,z),IVORY,1)
    # Western sheltered lodging gains a true upper private chamber.
    v.box(-53,18,-10,-45,18,-3,WOOD);v.box(-53,19,-10,-45,23,-3,AIR)
    supported_stair(v,-46,-3,-46,-9,12,18,1,CUT)
    v.box(-46,18,-9,-45,18,-9,CUT);v.box(-46,19,-9,-45,21,-9,AIR)
    v.box(-52,19,-9,-50,19,-7,WOOD);v.set(-51,20,-8,LIGHT)
    v.box(-52,19,-5,-51,22,-4,BOOK)
    v.goal('Western upper caravan private lodging',-49,19,-6)

def rime(v):
    # Lower cliff wards gain asymmetrical monumental carved portal
    # facades and covered loggias. True usable internal stair loft in the
    # taller eastern guild, no intrusion into existing meltwater stream.
    for cx,side in ((-33,-1),(33,1)):
        for x in (cx-6,cx+6):
            v.box(x-1,3,26,x+1,5,28,CUT);pillar(v,x,27,5,12,COLUMN,TEAL if side<0 else COPPER)
        arch(v,cx,5,27,4,7,1,IVORY,BRICK)
        for x in range(cx-8,cx+9):
            y=12+round((5 if side<0 else 8)*(1-abs(x-cx)/8))
            v.box(x,y-1,25,x,y,28,SLATE if side<0 else TEAL)
            v.set(x,y+1,28,IVORY if x%3 else COPPER)
        # Distinct lower ward facade: cloth-dyer's stepped lintel and
        # guest house's bright ice-lancet architraves.
        for x in (cx-4,cx+4):
            v.box(x-1,7,27,x+1,10,27,ICE)
            v.box(x-2,6,27,x+2,6,28,IVORY)
    v.box(27,8,15,39,8,25,WOOD);v.box(27,9,15,39,10,25,AIR)
    supported_stair(v,38,24,38,20,4,8,1,CUT)
    v.box(37,8,20,38,8,20,CUT);v.box(37,9,20,38,11,20,AIR)
    v.box(28,9,16,30,9,18,WOOD);v.set(29,10,17,IVORY)
    v.goal('east lower winter hostel upper sleeping gallery',32,9,18)
    # Western lower cloth hall is a real high display rack with loom
    # and dye benches, not copied from the eastern guest house.
    v.box(-38,5,20,-36,5,23,WOOD)
    for x in (-38,-36):v.column(x,23,6,9,LOG)
    v.box(-38,9,23,-36,9,23,LOG);v.box(-37,7,23,-37,8,23,PURPLE)
    v.goal('west cloth finishing loom station',-35,5,22)
    for cx in (-33,33):
        supported_stair(v,cx,28,cx,19,12,4,3,CUT)
        v.box(cx-1,13,25,cx+1,13,25,AIR)

def icebound(v):
    # West's broad woodland barracks becomes a genuine raised dormitory
    # floor, preserving the existing ground piers and snow-covered eaves.
    v.box(-22,8,-8,-10,8,8,WOOD);v.box(-22,9,-8,-10,11,8,AIR)
    supported_stair(v,-21,6,-21,0,2,8,1,CUT)
    v.box(-21,8,0,-20,8,0,CUT);v.box(-21,9,0,-20,11,0,AIR)
    for z in (-6,5):
        v.box(-19,9,z-1,-16,9,z+1,WOOD);v.box(-19,10,z-1,-18,10,z+1,IVORY)
    v.goal('west upper winter ranger sleeping quarter',-16,9,1)
    # Deep gate shoulders and two different sculptural ice gables grow
    # from the existing tower's thick front: a curved canopy, snowflake
    # relief centered on the tower and contrasting side balustrades.
    for x in (-8,8):
        v.box(x-1,16,5,x+1,18,7,SLATE);pillar(v,x,7,19,29,COLUMN,ICE)
        v.box(x-1,27,6,x+1,29,8,CUT);v.set(x,30,7,LIGHT)
    for x in range(-8,9):
        yy=30+round(5*(1-abs(x)/8));v.box(x,yy-2,6,x,yy,7,ICE)
        v.set(x,yy+1,7,IVORY)
    for x in (-6,6):
        v.box(x-1,19,5,x+1,21,6,IVORY);v.set(x,22,6,ICE)
    # Eastern quartermaster's enclosed inventory and dry insulated chest
    # station, distinct from the west sleeping floor.
    v.box(18,3,-7,21,3,-5,WOOD);v.set(20,4,-6,BOOK)
    v.box(20,3,4,22,3,7,STONE);v.set(21,4,5,GOLD)
    v.goal('east insulated supply inventory desk',17,3,-6)

def rook(v):
    # Formerly massive plain rear curtain gets projecting Gothic niches
    # and staggered slender stone pillars with a deep multi-tier crown.
    # The relief is supported by existing keep and stone ridge.
    for x in (14,22,30,38):
        v.box(x-2,18,-24,x+2,19,-22,CUT)
        pillar(v,x,-24,19,34,COLUMN,SLATE)
        v.box(x-2,23,-24,x+2,24,-22,IVORY)
        for dx in (-1,1):v.box(x+dx,25,-24,x+dx,31,-23,COLUMN)
        v.box(x,25,-24,x,31,-24,ICE)
        v.box(x-2,32,-24,x+2,33,-22,IVORY)
        finial(v,x,-23,34,TEAL)
    for x in range(12,42):
        yy=36+round(3*(1-abs(x-26)/15));v.box(x,yy-1,-24,x,yy,-22,CUT)
        if x%3==0:v.set(x,yy+1,-23,GOLD)
    # Existing upper command pavilion gets a shaped balcony and campaign
    # chart table, connected to the roof. It is not a new floating turret.
    v.box(20,38,5,33,38,9,IVORY)
    for x in (20,33):v.line((x,32,5),(x,38,8),CUT,1);pillar(v,x,8,39,43,COLUMN,TEAL)
    v.box(20,44,6,33,44,9,SLATE)
    for x in range(22,33,3):v.set(x,39,9,GOLD)
    v.box(23,39,7,26,39,8,WOOD);v.set(24,40,8,BOOK)
    v.goal('Upper command south-facing loggia',28,39,7)
    # Low barracks loft has distinct route records and strong shelves.
    v.box(-27,7,-6,-25,7,-4,WOOD);v.set(-26,8,-5,BOOK)
    v.box(-17,7,4,-15,7,6,WOOD);v.set(-16,8,5,GOLD)
    v.goal('Upper barracks supply records station',-19,7,4)
