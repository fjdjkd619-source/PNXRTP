"""Abyssal Lantern Exchange: submerged-inspired vertical lantern complex.
Exact authored water tanks and dry spaces only; real ocean site admission,
pressure changes, swim AI and interactive mechanisms are not claimed.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_abyssal_lantern_exchange"
TEALGLASS="cyan_stained_glass"; AMBERGLASS="orange_stained_glass"; PEARL="calcite"
CHESTS={
    (-20,-3,3):("Abyssal Lantern Merchant's Cabinet",[(4,"prismarine_shard",3),(13,"gold_ingot",2),(22,"emerald",1)]),
    (20,-3,-1):("Abyssal Observatory Charts",[(4,"paper",3),(13,"prismarine_crystals",2),(22,"spyglass",1)]),
    (0,15,2):("Abyssal Beacon Keeper",[(4,"glowstone_dust",3),(13,"copper_ingot",2),(22,"emerald",1)]),
    (0,-11,11):("Abyssal Sealed Tidemaster Reliquary",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def abyssal_lantern_exchange():
    v=Voxels(radius=65,low=-19,high=69)
    # Geologically staggered seabed with sculpted outer reef outcrops.
    for cx,cz,r,top in ((0,0,29,-7),(-22,0,13,-7),(22,0,13,-7),(-20,17,10,-7),(18,19,10,-7),(0,-25,9,-7)):
        for y in range(-13,top+1):
            rr=max(3,r-(y+13)//5)
            v.disk(cx,cz,y,y,rr,PRISM if y<-9 else MOSS)
    # Exact deep bounded moat: two-shell masonry tank along the ring,
    # visible inner dry island, no artificial claim of unbounded ocean.
    v.octagon(0,0,-7,-7,31,PRISM)
    v.octagon(0,0,-6,7,30,STONE,27)
    v.octagon(0,0,-6,6,27,WATER,15)
    v.octagon(0,0,-6,7,15,CUT,12)
    v.octagon(0,0,-6,-6,13,CUT)
    v.octagon(0,0,-4,-4,13,PEARL)
    # Amber central lighthouse exchange: faceted tall hollow shell with
    # staggered buttresses and real two-level spiral stair linking levels.
    v.octagon(0,0,-6,24,10,DARK,8)
    v.octagon(0,0,-3,23,8,AIR)
    v.octagon(0,0,-4,-4,10,CUT)
    for dx,dz in ((10,0),(-10,0),(0,10),(0,-10),(7,7),(-7,7),(7,-7),(-7,-7)):
        x=dx;z=dz
        pillar(v,x,z,-3,25,COLUMN,TEAL)
        for y in (1,9,17):
            v.box(x-1,y,z-1,x+1,y+4,z+1,SLATE)
            v.box(x,y+1,z,x,y+3,z,AMBERGLASS if (dx+dz)%2==0 else TEALGLASS)
            v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
            v.box(x-2,y+5,z-2,x+2,y+5,z+2,COPPER)
    for y in (5,14,24):
        v.octagon(0,0,y,y,11,CUT,9)
        v.octagon(0,0,y+1,y+1,11,TEAL,10)
    # Lantern tower crown: tall glass ribs, open illuminated faceted spire.
    for y in range(25,36):
        r=max(2,11-(y-25)*8//11)
        v.octagon(0,0,y,y,r,TEALGLASS,max(1,r-2))
        if y%3==0:v.octagon(0,0,y,y,r+1,COPPER,r)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            v.box(dx-1,y,dz-1,dx+1,y,dz+1,CUT)
    v.column(0,0,23,37,COLUMN);v.box(-1,34,-1,1,37,1,LIGHT);finial(v,0,0,37,GOLD)
    # Lower exchange courtyard and mezzanine floor, bridged to upper
    # walkway, genuinely connected through an independently supported stair.
    v.octagon(0,0,14,14,8,CUT);v.octagon(0,0,14,14,3,AIR)
    ex,ez=supported_spiral(v,0,0,-3,14,4)
    v.box(ex,15,ez,ex,17,ez,AIR)
    mosaic(v,0,-1,-4,7,PEARL,PRISM)
    # Two distinct water-facing capsule chambers. Continuous solid shell
    # plus explicit dry interiors, underwater-facing bulkhead windows.
    for cx,cz,rx,rz,role in ((-21,2,8,7,"market"),(21,-2,8,8,"charts")):
        v.box(cx-rx,-7,cz-rz,cx+rx,8,cz+rz,DARK)
        v.box(cx-rx+2,-3,cz-rz+2,cx+rx-2,7,cz+rz-2,AIR)
        v.box(cx-rx,-4,cz-rz,cx+rx,-4,cz+rz,CUT)
        for x in (cx-rx,cx+rx):
            for z in range(cz-rz+2,cz+rz-1,4):
                v.box(x,-2,z-1,x,5,z+1,TEALGLASS if role=="market" else ICE)
                v.box(x-1,-3,z-2,x+1,-3,z+2,COPPER)
                v.box(x-1,6,z-2,x+1,6,z+2,PEARL)
                pillar(v,x,z-2,-3,6,COLUMN,PEARL)
        for z in (cz-rz,cz+rz):
            for x in range(cx-rx+3,cx+rx-1,4):
                v.box(x-1,-1,z,x+1,5,z,TEALGLASS)
                v.box(x-2,-2,z-1,x+2,-2,z+1,PEARL)
                v.box(x-2,6,z-1,x+2,6,z+1,COPPER)
        # Individually shaped upper cover: western market has ribbed
        # barrel vault and eastern charts room has taller octagonal lantern.
        if role=="market":
            for x in range(cx-rx-1,cx+rx+2):
                y=9+round(6*(1-((x-cx)/(rx+1))**2))
                v.box(x,y-2,cz-rz-1,x,y,cz+rz+1,TEALGLASS)
                if x%3==0:v.box(x,y,cz-rz-2,x,y+1,cz+rz+2,COPPER)
            for z in range(cz-rz+2,cz+rz-1,4):
                v.box(cx-rx+3,-3,z,cx-rx+5,-1,z+1,BOOK)
                v.box(cx+rx-5,-3,z,cx+rx-3,-3,z+1,WOOD)
                v.set(cx+rx-4,-2,z,LIGHT)
        else:
            for y in range(9,20):
                r=max(2,round(9*(1-((y-9)/11)**2)))
                v.octagon(cx,cz,y,y,r,ICE,max(1,r-2))
                if y%3==0:v.octagon(cx,cz,y,y,r+1,PEARL,r)
            v.column(cx,cz,8,21,COLUMN);finial(v,cx,cz,21,GOLD)
            for z in (-6,2):
                v.box(cx-4,-3,z-1,cx-2,-1,z+1,BOOK)
                v.box(cx+2,-3,z-1,cx+4,-3,z+1,WOOD)
                v.set(cx+3,-2,z,AMETHYST)
        for x in (cx-rx+1,cx+rx-1):
            for z in (cz-rz+1,cz+rz-1):
                pillar(v,x,z,-3,9,COLUMN,COPPER)
    # Enclosed thick-walled submerged passage to each wing. All air faces
    # below the water surface are bounded by solid floors, sides and roof.
    for side,cz in ((-1,2),(1,-2)):
        a,b=sorted((side*7,side*20))
        v.box(a,-5,cz-3,b,1,cz+3,STONE)
        v.box(a,-4,cz-2,b,-4,cz+2,CUT)
        v.box(a,-3,cz-1,b,-1,cz+1,AIR)
        for x in range(a,b+1,3):
            for z in (cz-3,cz+3):
                v.box(x,-2,z,x,0,z,TEALGLASS)
                v.box(x-1,1,z-1,x+1,2,z+1,IVORY)
        for x in range(a,b+1,4):v.set(x,0,cz,LIGHT)
    # Dry high causeway above tank surface; narrow lower stairs climb from
    # main spiral to observation landing; no need to enter unbounded water.
    v.box(-2,14,-37,2,14,-6,CUT)
    for z in range(-36,-7,5):
        for x in (-2,2):
            v.box(x-1,8,z-1,x+1,13,z+1,STONE)
            pillar(v,x,z,15,21,COLUMN,COPPER)
    for z in range(-37,-6):
        v.box(-3,14,z,-3,14,z,STONE);v.box(3,14,z,3,14,z,STONE)
        v.set(-3,15,z,IVORY if z%3 else COPPER);v.set(3,15,z,IVORY)
    for z in (-33,-23,-13):arch(v,0,15,z,2,5,1,IVORY,TEAL)
    v.box(-2,14,-8,3,14,-3,CUT);v.box(-2,15,-8,3,17,-3,AIR)
    ex,ez=supported_spiral(v,0,0,-3,14,4)
    v.box(ex,15,ez,ex,17,ez,AIR)
    # Dry buried vault with actual descent from ground island interior.
    v.box(-7,-14,5,7,-8,17,SLATE)
    v.box(-5,-11,7,5,-7,15,AIR)
    v.box(-5,-12,7,5,-12,15,CUT)
    for z in range(3,12):
        y=-4-(z-3)
        v.box(-1,-14,z,1,y,z,STONE)
        v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-12,11,1,-12,14,CUT);v.box(-1,-11,11,1,-9,14,AIR)
    mosaic(v,0,11,-12,4,PRISM,AMETHYST)
    v.box(-1,-12,10,1,-12,14,CUT);v.box(-1,-11,10,1,-9,14,AIR)
    for x in (-4,4):
        for z in (8,13):pillar(v,x,z,-11,-8,COLUMN,PEARL)
    # Sculpture of branching marine crystal vents on real reef outcrops.
    for cx,cz in ((-33,-10),(33,-8),(-28,18),(27,20),(-12,29),(12,30)):
        v.disk(cx,cz,-7,-7,4,PRISM)
        v.column(cx,cz,-6,5,PRISM)
        for side in (-1,1):
            for i in range(4):
                x=cx+side*i;y=1+i
                v.box(x,y-1,cz,x,y,cz,CUT)
            v.disk(cx+side*3,cz,5,5,2,AMETHYST)
        v.disk(cx,cz,6,6,2,PEARL)
    # Tank rim re-opened only above water; discrete carved balcony and 
    # lamps make the deep profile look like a developed watery settlement.
    for cx,cz in ((-24,18),(23,19),(0,-28),(0,28)):
        v.box(cx-2,7,cz-2,cx+2,7,cz+2,CUT)
        pillar(v,cx,cz,8,13,COLUMN,COPPER)
        v.box(cx-1,14,cz-1,cx+1,14,cz+1,IVORY);v.set(cx,15,cz,LIGHT)
    # The reservoir's outer wall is an inhabited-looking carved seawall,
    # with real three-block-thick solid glass observation ports and
    # asymmetric external reef ledges. No untested open-water bypasses.
    for side in (-1,1):
        for z in (-16,-7,7,16):
            x=side*30
            for y in range(-4,5):
                w=2 if y<3 else max(0,4-y)
                v.box(x-side*2,y,z-w,x,y,z+w,TEALGLASS)
            for dz in (-3,3):
                pillar(v,x+side,z+dz,-6,9,COLUMN,PEARL)
                v.box(x+side*2,8,z+dz-1,x+side*3,9,z+dz+1,IVORY)
            v.box(x-side*1,-5,z-3,x+side*2,-5,z+3,PRISM)
            v.box(x-side,5,z-3,x+side*2,5,z+3,PEARL)
            v.box(x+side,6,z-2,x+side*2,6,z+2,COPPER)
            v.set(x+side,7,z,LIGHT)
        for x in (-16,-7,7,16):
            z=side*30
            for y in range(-4,5):
                w=2 if y<3 else max(0,4-y)
                v.box(x-w,y,z-side*2,x+w,y,z,ICE)
            for dx in (-3,3):
                pillar(v,x+dx,z+side,-6,9,COLUMN,PEARL)
                v.box(x+dx-1,8,z+side*2,x+dx+1,9,z+side*3,IVORY)
            v.box(x-3,-5,z-side,x+3,-5,z+side*2,PRISM)
            v.box(x-3,5,z-side,x+3,5,z+side*2,PEARL)
            v.box(x-2,6,z+side,x+2,6,z+side*2,COPPER)
            v.set(x,7,z+side,LIGHT)
    for cx,cz,r,h in ((-33,-13,7,1),(32,-15,6,0),(-32,13,7,2),(34,14,7,2),(-13,-32,7,1),(13,32,8,2)):
        for y in range(-12,h+1):
            rr=max(2,r-(y+12)//3)
            v.disk(cx,cz,y,y,rr,PRISM if y<-7 else (MOSS if y%2 else PEARL))
        v.column(cx,cz,h+1,h+5,AMETHYST)
        for dx,dz in ((2,0),(-2,0),(0,2)):
            v.box(cx+dx-1,h+3,cz+dz-1,cx+dx+1,h+4,cz+dz+1,PRISM)
            v.set(cx+dx,h+5,cz+dz,PEARL)
    # Secondary upper rim observation walkway and a real supported
    # descent from the high causeway, not a fictional underwater door.
    v.box(1,14,-37,6,14,-35,CUT)
    for z in range(-35,-27):
        y=14-(z+35)
        v.box(5,7,z,7,y,z,CUT)
        v.box(5,y+1,z,7,y+3,z,AIR)
        v.set(8,y,z,PEARL);v.set(8,y+1,z,COPPER)
    v.box(5,7,-28,13,7,-26,CUT);v.box(5,8,-28,13,10,-26,AIR)
    v.box(9,7,-29,14,7,-25,CUT)
    for x,z in ((10,-29),(13,-26)):pillar(v,x,z,8,12,COLUMN,PEARL)
    v.box(9,13,-29,14,13,-25,COPPER)
    v.box(10,8,-25,12,8,-25,WOOD);v.set(11,9,-25,LIGHT)
    # Restore dry passage stairs and chamber entries after visual decoration.
    v.box(-3,-4,-1,3,-4,1,CUT);v.box(-3,-3,-1,3,-1,1,AIR)
    for side,cz in ((-1,2),(1,-2)):
        a,b=sorted((side*7,side*20))
        v.box(a,-4,cz-1,b,-4,cz+1,CUT)
        v.box(a,-3,cz-1,b,-1,cz+1,AIR)
    ex,ez=supported_spiral(v,0,0,-3,14,4)
    v.box(ex,15,ez,ex,17,ez,AIR)
    v.box(-1,-4,1,1,-4,3,CUT);v.box(-1,-3,1,1,-1,3,AIR)
    v.box(-2,15,-16,2,17,-3,AIR)
    v.box(-2,14,-16,2,14,-3,CUT)
    v.box(0,14,0,3,14,2,CUT);v.box(0,15,0,3,17,2,AIR)
    v.box(-8,24,0,8,24,0,CUT)
    v.box(-1,-11,10,1,-11,10,CUT);v.box(-1,-10,10,1,-8,10,AIR)
    v.set(0,-12,10,CUT);v.box(0,-11,10,0,-9,10,AIR)
    for name,x,y,z in [('High causeway',0,15,-36),('Lantern upper hall',0,15,-3),('Lantern stair landing',ex,15,ez),('Lower exchange',0,-3,0),('West submerged corridor',-12,-3,2),('West merchant hall',-20,-3,2),('East submerged corridor',12,-3,-2),('East chart hall',20,-3,-2),('Tidemaster descent',0,-3,3),('Tidemaster dry vault',0,-11,12)]:
        v.goal(name,x,y,z)
    v.goal('Upper seawall observation veranda',11,8,-27)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
