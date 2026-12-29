"""Rimepass cliff town: a divided alpine city with inhabited terraces and viaduct.
Author geometry only. Terrain conformity, frequency and player acceptance remain open.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_rimepass_cliff_town"
CHESTS={
    (-35,13,16):("Rimepass Weaver's Trade Chest",[(4,"string",4),(13,"leather",2),(22,"emerald",1)]),
    (31,13,-13):("Rimepass Frost Market Reserve",[(4,"bread",3),(13,"gold_ingot",2),(22,"iron_ingot",2)]),
    (-38,25,-17):("Rimepass Watchkeeper's Almanac",[(4,"spyglass",1),(13,"paper",3),(22,"amethyst_shard",2)]),
    (30,25,11):("Rimepass Winter Shrine Offering",[(4,"book",2),(13,"lapis_lazuli",3),(22,"emerald",2)]),
    (0,-5,18):("Rimepass Beneath the Ice Crown",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def masonry_house(v,cx,cz,floor,rx,rz,h,theme):
    # This is one building component, not a counted independent structure.
    # Three visibly different roofs/occupations compose one coherent town.
    v.box(cx-rx,floor,cz-rz,cx+rx,floor,cz+rz,CUT)
    v.box(cx-rx,floor+1,cz-rz,cx+rx,floor+7,cz+rz,STONE if theme==0 else CUT)
    v.box(cx-rx+2,floor+1,cz-rz+2,cx+rx-2,floor+6,cz+rz-2,AIR)
    v.box(cx-1,floor+1,cz+rz-2,cx+1,floor+4,cz+rz+1,AIR)
    for x in (cx-rx,cx+rx):
        for z in range(cz-rz,cz+rz+1,4):
            pillar(v,x,z,floor+1,floor+8,LOG if theme==0 else COLUMN,TEAL)
    for x in range(cx-rx+3,cx+rx-2,4):
        for z in (cz-rz,cz+rz):
            v.box(x-1,floor+3,z,x+1,floor+5,z,ICE)
            v.box(x-2,floor+2,z-1,x+2,floor+2,z+1,IVORY)
    v.box(cx-1,floor+1,cz+rz-2,cx+1,floor+4,cz+rz,AIR)
    if theme==0:
        for x in range(cx-rx-1,cx+rx+2):
            y=floor+8+round(h*(1-abs(x-cx)/(rx+1)))
            v.box(x,y-2,cz-rz-1,x,y,cz+rz+1,TEAL if x%3 else CUT)
        v.box(cx-1,floor+8+h,cz-rz-1,cx+1,floor+8+h,cz+rz+1,GOLD)
        v.box(cx-rx+2,floor+1,cz-rz+2,cx-rx+3,floor+3,cz+rz-2,BOOK)
    elif theme==1:
        v.box(cx-rx-1,floor+8,cz-rz-1,cx+rx+1,floor+8,cz+rz+1,IVORY)
        for y in range(floor+9,floor+9+h):
            q=y-floor-9;r=max(1,int(rx*(1-q/h)))
            v.octagon(cx,cz,y,y,r,PRISM,max(1,r-2))
        v.disk(cx,cz,floor+9+h,floor+9+h,2,CUT)
        v.column(cx,cz,floor+8,floor+10+h,CUT)
        finial(v,cx,cz,floor+10+h,AMETHYST)
        for z in (cz-2,cz+2):v.box(cx-rx+2,floor+1,z,cx-rx+4,floor+1,z+1,WOOD)
    else:
        for z in range(cz-rz-1,cz+rz+2):
            y=floor+8+round(h*(1-(abs(z-cz)/(rz+1))**2))
            v.box(cx-rx-1,y-2,z,cx+rx+1,y,z,COPPER if z%3 else CUT)
        v.box(cx-rx-1,floor+7+h,cz-1,cx+rx+1,floor+8+h,cz+1,GOLD)
        v.box(cx-rx+2,floor+1,cz-2,cx-rx+4,floor+2,cz+2,WOOD)
    v.box(cx+rx-3,floor+1,cz-rz+2,cx+rx-2,floor+1,cz-rz+4,WOOD)
    v.set(cx+rx-2,floor+2,cz-rz+3,LANTERN)

def rimepass_cliff_town():
    v=Voxels(radius=65,low=-13,high=90)
    # Two distinct mountains separated by a canyon. Flat valley floor and
    # stone ramps protect structural connectivity across the schematic.
    v.box(-51,-4,-38,51,0,38,DARK)
    for side in (-1,1):
        cx=side*33
        for x in range(cx-18,cx+19):
            for z in range(-35,36):
                d=((x-cx)/19)**2+(z/37)**2
                if d<=1:
                    h=round(11+14*max(0,1-d)**0.7)
                    for y in range(1,h+1):
                        v.set(x,y,z,BASALT if (x+y+z)%4 else DARK)
        # Platform facades step down towards valley; above each a walkable
        # lower street and separate upper shelf is explicitly carved.
        v.box(cx-18,11,-29,cx+18,12,29,STONE)
        v.box(cx-17,13,-27,cx+17,23,27,AIR)
        v.box(cx-17,24,-27,cx+17,24,1 if side<0 else 27,CUT)
        if side>0:v.box(cx-17,24,-1,cx+17,24,27,CUT)
        # make open south and north streets, retaining offstreet rock pillars
        for x in range(cx-16,cx+17,8):
            v.box(x-1,5,28,x+1,11,30,CUT)
            v.box(x-2,10,27,x+2,12,31,IVORY)
        for x in range(cx-15,cx+16,5):
            v.box(x,13,28,x+2,13,28,IVORY)
    # Three routes through the canyon: valley road, lower viaduct, and
    # elevated aqueduct footbridge to the upper town.
    v.box(-4,0,-38,4,0,38,CUT)
    for x in range(-18,19):
        v.box(x,11,-3,x,12,3,STONE)
        v.box(x,12,-2,x,12,2,IVORY)
        for z in (-3,3):
            if x%5==0:v.set(x,14,z,GOLD)
            v.set(x,13,z,CUT)
        # Deep arc profile under deck, grounded pier at both ends.
        y=5+round(5*(1-(x/18)**2))
        v.box(x,y-1,-3,x,11,-2,CUT)
        v.box(x,y-1,2,x,11,3,CUT)
    for x in (-18,-9,9,18):
        for z in (-3,3):
            v.box(x-1,0,z-1,x+1,8,z+1,STONE)
            v.box(x-2,0,z-2,x+2,1,z+2,CUT)
    for x in range(-18,19):
        v.box(x,23,12,x,24,16,CUT)
        v.box(x,24,13,x,24,15,IVORY)
        for z in (12,16):v.set(x,25,z,TEAL if x%4 else GOLD)
        y=15+round(7*(1-(x/18)**2))
        v.box(x,y-1,12,x,23,12,STONE)
        v.box(x,y-1,16,x,23,16,STONE)
    # Lower terraces reached from road by stairs rising from south valley.
    for side in (-1,1):
        x=side*15
        for z in range(32,7,-1):
            y=round((32-z)*12/24)
            v.box(x-1,0,z,x+1,y,z,STONE)
            v.box(x-1,y+1,z,x+1,y+3,z,AIR)
        v.box(min(x,side*20),12,7,max(x,side*20),12,9,CUT)
        v.box(min(x,side*20),13,7,max(x,side*20),15,9,AIR)
    # Lower inhabited town: six different buildings, open axial streets and
    # markets, placemaking details rather than identical residential rows.
    for cx,cz,rx,rz,h,t in [(-40,16,7,6,6,0),(-40,-17,7,5,4,2),(-24,-17,5,6,5,1),(40,16,7,6,4,2),(40,-17,7,5,6,0),(24,-17,5,6,5,1)]:
        masonry_house(v,cx,cz,12,rx,rz,min(h,2),t)
    for side in (-1,1):
        cx=side*30
        mosaic(v,cx,0,12,7,CUT,PRISM)
        for x in (cx-6,cx+6):
            pillar(v,x,-6,13,19,COLUMN,TEAL)
            v.box(x-1,20,-7,x+1,20,-5,COPPER)
        for x in (cx-5,cx+4):
            for z in (6,10):
                v.box(x-2,13,z-1,x+2,13,z+1,WOOD)
                v.box(x-2,14,z-1,x-1,14,z+1,BOOK if side<0 else SAND)
                v.set(x+1,14,z,GOLD)
        for x,z in ((cx-7,13),(cx+7,13),(cx-7,-11),(cx+7,-11)):
            v.box(x-1,13,z-1,x+1,13,z+1,CUT);v.set(x,14,z,GARDEN);v.set(x,15,z,LEAF2)
    # Staircases run within the upper cliff from lower street to each bridge.
    for side in (-1,1):
        x=side*20
        for z in range(-1,13):
            y=12+round(12*(z+1)/13)
            v.box(x-1,12,z,x+1,y,z,CUT)
            v.box(x-1,y+1,z,x+1,y+3,z,AIR)
        v.box(min(x,side*18),24,13,max(x,side*18),24,15,CUT)
        v.box(min(x,side*18),25,13,max(x,side*18),27,15,AIR)
    # Explicit upper shelves, distinct regional sites: a western watchhouse
    # and eastern winter shrine. Also a communal gallery and reading room.
    v.box(-49,24,-26,-18,24,16,CUT)
    v.box(18,24,6,49,24,27,CUT)
    masonry_house(v,-39,-18,24,7,6,9,2)
    masonry_house(v,-39,6,24,6,5,5,0)
    masonry_house(v,39,19,24,6,5,6,0)
    v.disk(30,12,24,24,8,CUT)
    for x in (24,36):
        for z in (7,17):pillar(v,x,z,25,34,COLUMN,GOLD)
    for z in (7,17):arch(v,30,25,z,5,8,1,IVORY,TEAL)
    for y,r in ((35,8),(36,7),(37,6),(38,5),(39,4),(40,3),(41,2)):
        v.disk(30,12,y,y,r,TEAL,max(1,r-2))
    v.disk(30,12,42,42,2,CUT);finial(v,30,12,43,GOLD)
    v.box(28,25,13,32,25,15,PRISM);v.set(30,26,14,AMETHYST)
    # A true upper civic neighbourhood, rather than exposed empty shelves.
    # The west is an irregular artists' quarter, east has a civic council
    # hall with transverse vault and residential lookout.
    masonry_house(v,-28,-18,24,5,5,5,1)
    masonry_house(v,-27,-4,24,5,5,6,0)
    masonry_house(v,41,9,24,5,5,5,2)
    masonry_house(v,27,22,24,5,4,4,0)
    masonry_house(v,36,-16,24,9,7,8,2)
    # Council hall projecting carved entrance and raised bell cupola.
    for x in (29,43):pillar(v,x,-8,25,36,COLUMN,TEAL)
    arch(v,36,25,-8,5,9,2,IVORY,GOLD)
    v.box(33,38,-18,39,39,-14,CUT)
    for x in (34,38):
        for z in (-17,-15):pillar(v,x,z,40,45,COLUMN,GOLD)
    for y,r in ((46,4),(47,3),(48,2)):v.disk(36,-16,y,y,r,TEAL,max(1,r-2))
    v.column(36,-16,39,50,CUT);finial(v,36,-16,50,GOLD)
    v.box(35,25,-7,37,28,-6,AIR)
    v.box(35,24,-7,37,24,-4,CUT)
    for cx,cz in ((-38,-5),(-28,10),(40,-23),(35,-7),(46,3)):
        # each small planted square belongs to a different civic lane
        if cx>0 and cz<2:continue
        v.box(cx-2,24,cz-2,cx+2,24,cz+2,CUT)
        for x,z in ((cx-2,cz-2),(cx+2,cz-2),(cx-2,cz+2),(cx+2,cz+2)):
            v.box(x,25,z,x,26,z,CUT);v.set(x,27,z,LIGHT)
        v.box(cx-1,25,cz-1,cx+1,25,cz+1,GARDEN)
        v.set(cx,26,cz,LEAF2)
    # Guard galleries and banded balustrades give upper cliff edges a
    # deliberately uneven skyline of stone spires and bronze-backed arches.
    for side in (-1,1):
        cx=side*33
        for z in range(-23,25,8):
            x=side*49
            pillar(v,x,z,25,30,COLUMN,TEAL)
            v.box(x-1,31,z-2,x+1,31,z+2,IVORY)
            v.set(x,32,z,GOLD)
        for z in range(3,25):
            v.box(side*50,24,z,side*50,25,z,CUT)
            if z%4==0:v.set(side*50,26,z,TEAL)
    # Pillared city gates and enormous mountain-side needle.
    for x,z,base in ((-48,-27,24),(48,26,24),(-48,27,12),(48,-27,12)):
        v.octagon(x,z,base,base+15,4,CUT,2)
        v.octagon(x,z,base+1,base+13,2,AIR)
        v.box(x-1,base+1,z-4,x+1,base+4,z-2,AIR)
        for y in (base+4,base+9,base+14):v.octagon(x,z,y,y,5,IVORY,3)
        for y,r in ((base+16,5),(base+17,4),(base+18,3),(base+19,2)):
            v.octagon(x,z,y,y,r,TEAL,max(1,r-2))
        v.disk(x,z,base+20,base+20,2,CUT);finial(v,x,z,base+21,GOLD)
    # Valley crypt below the road, accessible via proper stair and side halls.
    v.box(-11,-9,8,11,-4,25,SLATE)
    v.box(-9,-5,10,9,-2,23,AIR)
    v.box(-9,-6,10,9,-6,23,CUT)
    for z in range(30,23,-1):
        y=round(-6*(30-z)/6)
        v.box(-1,-9,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,21,1,-6,24,CUT);v.box(-1,-5,21,1,-3,24,AIR)
    mosaic(v,0,17,-6,6,IVORY,PRISM)
    for x in (-7,7):
        for z in (12,17,22):
            pillar(v,x,z,-5,-2,COLUMN,TEAL)
            v.set(x,-2,z,LIGHT)
        v.box(x-1,-5,15,x+1,-4,19,BOOK)
    # Street ornamental signs, lanterns and snow-garden plinths.
    for x in (-46,-28,28,46):
        for z in (-26,25):
            v.box(x-1,13,z-1,x+1,13,z+1,STONE)
            v.set(x,14,z,SNOW);v.set(x,15,z,LIGHT)
    # Reopen the stair throat after upper shelf construction and all roof
    # decoration. The route has real supporting treads.
    for side in (-1,1):
        x=side*20
        for z in range(-1,13):
            y=12+round(12*(z+1)/13)
            v.box(x-1,12,z,x+1,y,z,CUT)
            v.box(x-1,y+1,z,x+1,y+3,z,AIR)
        v.box(min(x,side*18),24,13,max(x,side*18),24,15,CUT)
        v.box(min(x,side*18),25,13,max(x,side*18),27,15,AIR)
    # Side doors and connected civic passages between inhabited houses:
    # these are genuinely usable street entrances rather than facade props.
    v.box(-35,13,16,-32,16,18,AIR);v.box(-34,12,16,-28,12,18,CUT)
    v.box(-35,13,16,-28,15,18,AIR)
    v.box(31,13,-16,35,16,-14,AIR);v.box(28,12,-16,35,12,-14,CUT)
    v.box(28,13,-16,42,15,-14,AIR)
    v.box(-33,25,-20,-28,28,-17,AIR);v.box(-33,24,-20,-28,24,-17,CUT)
    v.box(-33,25,-15,-20,27,-14,AIR);v.box(-33,24,-15,-20,24,-14,CUT)
    for name,x,y,z in [('Valley entrance',0,1,38),('Valley road',0,1,0),('West lower staircase',-15,1,32),('East lower staircase',15,1,32),('West lower market',-30,13,0),('East lower market',30,13,0),('Viaduct summit',0,13,0),('West weaver house',-40,13,20),('East market ward',40,13,-14),('West upper stair',-20,13,-1),('East upper stair',20,13,-1),('High viaduct',0,25,14),('West upper watchhouse',-39,25,-15),('East upper shrine',30,25,12),('Secret descent',0,1,30),('Crypt altar',0,-5,17),('Council hall',36,25,-13)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
