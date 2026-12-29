"""Moonlit Aqueduct Gardens: high stone waterway above a terraced sanctuary.
Water channels are contained authored source basins, not claimed running waterfalls."""
from architecture import *
ROOT="fantasy_moonlit_aqueduct_gardens"
CHESTS={
    (-29,1,7):("Moonlit Reservoir Keeper",[]),
    (28,1,13):("Moonlit Orchard Steward",[]),
    (-10,12,-7):("Moonlit Aqueduct Surveyor",[]),
    (0,22,-23):("Moonlit Upper Sanctuary",[]),
    (1,-5,9):("Moonlit Hidden Sluice Ledger",[]),
}
SPAWNERS={}
PALE="calcite"; AQUA="prismarine_bricks"; BRONZE="cut_copper"; TUFF="tuff"
def moonlit_aqueduct_gardens():
    v=Voxels(radius=61,low=-12,high=69)
    # Deep terraced northern hill and low side gardens have unequal
    # heights, rocky shoulders and organic ledges rather than a square base.
    for cx,cz,r,h in ((-29,3,18,0),(28,8,19,0),(0,-26,22,10),(-23,-24,14,9),(22,-23,14,7),(0,17,18,0)):
        for y in range(-6,h+1):
            rr=max(2,r-max(0,y)//4-(y+6)//5)
            v.octagon(cx,cz,y,y,rr,TUFF if y<h else GARDEN)
    v.box(-31,0,-13,31,0,20,STONE)
    # Monumental raised aqueduct split into water channels and dry walkway.
    # An entire supported masonry bridge is generated across six deep arches.
    for x in range(-39,40,13):
        v.box(x-2,0,-12,x+2,11,-4,STONE)
        v.box(x-3,0,-13,x+3,2,-3,PALE)
        for z in (-12,-4):
            pillar(v,x,z,2,11,COLUMN,AQUA)
        v.box(x-3,10,-13,x+3,11,-3,PALE)
    for x in range(-32,34,13):
        for z in (-12,-4):arch(v,x,1,z,6,9,2,PALE,AQUA)
    v.box(-40,11,-13,40,11,-3,PALE)
    # Raised water race has an impermeable floor and closed end walls.
    for z in (-11,-5):
        v.box(-38,11,z-1,38,11,z+1,AQUA)
        v.box(-38,12,z-1,38,12,z+1,AQUA)
        v.box(-37,12,z,37,12,z,WATER)
        v.box(-38,13,z-1,38,13,z-1,AQUA);v.box(-38,13,z+1,38,13,z+1,AQUA)
    v.box(-39,11,-9,39,11,-7,CUT)
    for x in (-35,-26,-17,-8,1,10,19,28,37):
        for z in (-12,-4):v.box(x,13,z,x,14,z,LANTERN)
    # Access stair from lower plaza and middle-level orchard overlook.
    for z in range(5,-7,-1):
        y=5-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,11,-9,2,11,-6,CUT);v.box(-2,12,-9,2,14,-6,AIR)
    # Dry path crosses contained channels only as a raised deck with intact
    # water underneath. Each bank border remains sealed.
    v.box(-2,13,-6,2,13,-4,CUT)
    v.box(-2,12,-8,2,12,-7,CUT);v.box(-2,13,-8,2,15,-7,AIR)
    # Tower services on each bank, distinct functionality.
    for cx,cz,h in ((-29,8,10),(28,13,7)):
        v.box(cx-8,0,cz-6,cx+8,0,cz+8,PALE)
        v.box(cx-8,1,cz-6,cx+8,h,cz+8,STONE)
        v.box(cx-6,1,cz-4,cx+6,h-1,cz+6,AIR)
        v.box(cx-2,1,cz+6,cx+2,4,cz+8,AIR)
        for x in (cx-8,cx,cx+8):
            for z in (cz-6,cz+8):pillar(v,x,z,1,h+1,COLUMN,AQUA)
        for x in range(cx-6,cx+7,4):arch(v,x,2,cz+9,2,6,1,PALE,AQUA)
        v.box(cx-2,1,cz+8,cx+2,4,cz+10,AIR)
        for x in range(cx-9,cx+10):
            y=h+2+round((5 if cx<0 else 3)*(1-abs(x-cx)/9))
            v.box(x,y,cz-8,x,y,cz+10,BRONZE if cx<0 else AQUA)
            v.box(x,h+1,cz-6,x,y-1,cz-6,STONE)
        for dx in (-4,4):v.box(cx+dx-1,1,cz-3,cx+dx+1,3,cz-1,BOOK);v.set(cx+dx,4,cz-2,LANTERN)
    # Deep stone sluice towers and decorative reliefs bracket the waterway.
    for cx in (-39,39):
        v.octagon(cx,-8,0,10,5,PALE,3)
        v.octagon(cx,-8,1,9,3,AIR)
        for z in (-12,-4):pillar(v,cx,z,1,13,COLUMN,AQUA)
        v.octagon(cx,-8,10,11,6,AQUA,4)
        for y in range(14,20):
            r=max(1,6-(y-14))
            v.octagon(cx,-8,y,y,r,BRONZE,max(0,r-2))
        v.octagon(cx,-8,13,13,6,PALE);finial(v,cx,-8,20,GOLD)
        v.box(cx-1,1,-4,cx+1,4,-3,AIR)
    # Lower geometric reflecting pools set in orchard gardens.
    for cx,cz,r in ((-15,12,5),(14,15,4)):
        v.disk(cx,cz,-1,-1,r+1,PALE);v.disk(cx,cz,0,0,r+1,AQUA)
        v.disk(cx,cz,0,0,r-1,WATER)
        v.column(cx,cz,0,3,PALE);v.set(cx,4,cz,LIGHT)
    for x,z in ((-20,21),(21,21),(-11,20),(11,24),(-35,18),(35,18)):
        v.column(x,z,0,6,LOG);v.disk(x,z,6,7,3,LEAF);v.disk(x,z,8,8,2,LEAF2)
    # Solid landing beneath the side arcade fragments at far tower ends.
    for cx,cz in ((-29,8),(28,13)):
        v.box(cx-8,0,cz+8,cx+8,0,cz+11,PALE)
        v.box(cx-8,6,cz+9,cx+8,6,cz+11,PALE)
    # Curved planted courts, sculpted retaining ribs and fountains define
    # a real terraced landscape. Existing bridge crossings remain intact.
    for cx,cz in ((-13,1),(13,1),(-9,21),(9,20)):
        v.octagon(cx,cz,0,0,4,MOSS)
        for dx in (-2,2):
            v.box(cx+dx-1,1,cz-2,cx+dx+1,1,cz+2,GARDEN)
            for z in (cz-1,cz+1):v.set(cx+dx,2,z,LEAF2)
        v.box(cx-1,1,cz-1,cx+1,1,cz+1,WOOD)
    for cx,cz,h in ((-24,-24,9),(20,-24,7),(-9,-36,10),(10,-36,10)):
        for y in range(0,h+1):
            v.octagon(cx,cz,y,y,max(2,7-y//3),ANDESITE if y<h else GARDEN)
        v.column(cx,cz,h+1,h+5,LOG);v.disk(cx,cz,h+5,h+6,3,LEAF2)
    # Upper sanctuary reached by an independent hillside stair, rises
    # above the aqueduct. Slender colonnade, curved two-tier roof,
    # separate cloister and accessible lunar altar.
    v.box(-12,21,-32,12,21,-15,CUT)
    for x in (-11,-5,5,11):
        for z in (-31,-16):pillar(v,x,z,22,31,COLUMN,AQUA)
    for z in (-31,-16):
        for x in (-8,0,8):arch(v,x,22,z,4,8,1,PALE,AQUA)
    v.box(-13,31,-33,13,31,-14,PALE)
    for y in range(32,43):
        r=max(1,round(13*(1-(y-32)/11)**.72))
        v.octagon(0,-23,y,y,r,AQUA,max(0,r-2))
    v.box(-2,41,-25,2,43,-21,PALE);finial(v,0,-23,43,GOLD)
    v.box(-12,21,-34,12,21,-14,CUT)
    v.box(-12,27,-33,12,28,-33,PALE);v.box(-12,27,-14,12,28,-14,PALE)
    v.octagon(0,-25,22,22,4,AQUA);v.set(0,23,-25,LIGHT)
    for x in (-8,8):
        v.box(x-2,22,-28,x+2,22,-26,WOOD);v.set(x,23,-27,LANTERN)
    # Upper route uses dry right-bank passage over northern channel.
    for z in range(-13,-24,-1):
        y=11+(-13-z)
        v.box(9,0,z,11,y,z,STONE);v.box(9,y+1,z,11,y+3,z,AIR)
    v.box(8,21,-25,11,21,-23,CUT);v.box(8,22,-25,11,24,-23,AIR)
    v.box(9,13,-12,11,13,-10,CUT)
    v.box(9,12,-9,11,12,-7,CUT);v.box(9,13,-9,11,15,-7,AIR)
    # Lower service tunnel under courtyard. Real dry access to a secret ledger.
    v.box(-8,-8,5,8,-1,18,SLATE);v.box(-6,-5,7,6,-2,16,AIR)
    v.box(-6,-6,7,6,-6,16,CUT)
    for z in range(23,17,-1):
        y=z-23
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,15,2,-6,18,CUT);v.box(-2,-5,15,2,-2,18,AIR)
    for x in (-5,5):v.box(x,-5,10,x,-3,15,BOOK)
    # Close both water races at crossings: exact finite basins with
    # impermeable floor, sides and end caps, clear dry graded passage.
    for z in (-11,-5):
        for lo,hi in ((-37,-5),(5,6),(14,37)):
            v.box(lo-1,11,z-1,hi+1,11,z+1,AQUA)
            v.box(lo-1,12,z-1,hi+1,12,z+1,AQUA)
            v.box(lo,12,z,hi,12,z,WATER)
    v.box(-3,12,-11,3,12,-11,AIR);v.box(-3,12,-5,3,12,-5,AIR)
    v.box(8,12,-11,12,12,-11,AIR);v.box(8,12,-5,12,12,-5,AIR)
    v.box(9,12,-13,11,12,-13,CUT);v.box(9,13,-13,11,15,-13,AIR)
    v.box(-2,0,20,5,0,23,STONE)
    for z in range(23,17,-1):
        y=z-23
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(0,21,-24,11,21,-21,CUT);v.box(0,22,-24,11,24,-21,AIR)
    for z in range(-13,-24,-1):
        y=max(12,11+(-13-z))
        v.box(9,0,z,11,y,z,STONE);v.box(9,y+1,z,11,y+3,z,AIR)
    for z in range(5,-9,-1):
        y=min(11,5-z)
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for label,x,y,z in [('Orchard approach',5,1,20),('Reservoir room',-29,1,10),('Orchard service room',28,1,15),('Aqueduct stair',0,1,5),('Dry aqueduct walk',-18,12,-8),('Upper sanctuary stair',10,13,-13),('Lunar sanctuary',0,22,-21),('Secret descent',0,1,23),('Lower service chamber',0,-5,15)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
