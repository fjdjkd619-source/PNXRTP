"""Hearthroot Great Feast Hall: monumental root-wrapped cauldron pavilion,
communal banquet room, bakery and pantry. Kitchen objects are static sculptures."""
from architecture import *
ROOT="fantasy_hearthroot_feast_hall"
CHESTS={
    (-22,1,7):("Hearthroot Baker's Hamper",[]),
    (22,1,7):("Hearthroot Feast Keeper",[]),
    (0,10,-7):("Hearthroot Honoured Guest",[]),
    (0,-5,13):("Hearthroot Reserved Vintage",[]),
}
SPAWNERS={}
OAK="oak_planks"; BROWN="brown_terracotta"; COP="cut_copper"; ROOTWOOD="stripped_spruce_log"; GOLDGLASS="orange_stained_glass"
def hearthroot_feast_hall():
    v=Voxels(radius=54,low=-12,high=55)
    for cx,cz,r in ((-21,-4,18),(21,-4,18),(0,15,21),(0,-18,20)):
        for y in range(-6,1):v.octagon(cx,cz,y,y,r-(y+6)//3,'tuff')
        v.octagon(cx,cz,0,0,r-3,GARDEN)
    v.box(-29,0,-12,29,0,24,STONE)
    # Grand semi-open banquet hall with deep curved roof and raised ribbed
    # stone colonnade around the cauldron ritual centre.
    v.octagon(0,-7,0,0,23,CUT)
    for z in range(-24,10):
        half=round(14+5*math.sin(math.pi*(z+24)/34))
        for x in (-half,half):
            v.box(x-1,0,z,x+1,8,z,STONE)
            if z%5==0:pillar(v,x,z,1,11,ROOTWOOD,IVORY)
        for x in range(-half-2,half+3):
            y=11+round(11*(1-(abs(x)/(half+2))**1.7))
            v.box(x,y,z,x,y+1,z,BROWN)
            if z%5==0:v.box(x,y+1,z,x,y+2,z,WOOD)
            if x>-half-2:
                p=11+round(11*(1-(abs(x-1)/(half+2))**1.7))
                v.box(x,min(y,p),z,x,max(y,p),z,BROWN)
    v.box(-14,1,-24,14,9,-24,STONE)
    for x in range(-12,13,6):
        arch(v,x,2,-23,2,6,1,IVORY,WOOD)
        v.box(x-1,4,-24,x+1,7,-24,GOLDGLASS)
    # Open entrance colonnade and decorative timber ribs, genuine
    # banquet benches on both sides of clear central aisle.
    for x in (-15,-10,10,15):pillar(v,x,10,0,11,ROOTWOOD,STONE)
    for x in (-12,12):arch(v,x,1,10,3,8,1,IVORY,WOOD)
    v.box(-17,11,9,17,11,11,WOOD) 
    for x in (-9,9):
        for z in (-16,-7,2):
            v.box(x-2,1,z-3,x+2,1,z+3,OAK)
            for dx in (-3,3):v.box(x+dx,1,z-3,x+dx,1,z+3,WOOD)
            for zz in (z-2,z,z+2):v.set(x,2,zz,LANTERN)
    # Giant ornamental cauldron in a roof aperture. Its vessel is an
    # actual hollow sculpted volume, supported by three stone legs.
    for x,z in ((-5,-9),(5,-9),(0,-1)):
        v.box(x-2,0,z-2,x+2,9,z+2,SLATE)
        v.box(x-3,9,z-3,x+3,10,z+3,COP)
    for y in range(10,26):
        r=round(6+5*math.sin(math.pi*(y-10)/20))
        v.disk(0,-5,y,y,r,COP,max(0,r-2))
        if y in (10,12,22,25):v.disk(0,-5,y,y,r+1,SLATE,max(0,r-1))
    v.disk(0,-5,10,10,6,SLATE)
    for x in (-12,12):
        v.box(x-1,18,-7,x+1,21,-3,SLATE)
        v.box(x-2,19,-6,x+2,20,-4,COP)
    # A tall cauldron rim and symmetrical massive sculpted handles emerge
    # visibly above the hall rather than hiding behind the ordinary roof.
    for y in range(26,31):
        r=9+(y-26)//2
        v.disk(0,-5,y,y,r,COP,max(0,r-2))
        if y in (28,30):v.disk(0,-5,y,y,r+1,SLATE,max(0,r-1))
    for side in (-1,1):
        for y in range(22,31):
            x=side*round(10+5*math.sin(math.pi*(y-22)/8))
            v.box(x-1,y,-6,x+1,y,-4,COP)
        v.box(min(side*10,side*13),22,-6,max(side*10,side*13),23,-4,COP)
        v.box(min(side*10,side*12),30,-6,max(side*10,side*12),30,-4,COP)
    # Decorative crown: curved rising steam-like luminous fins
    # rendered as solid connected sculpture, not actual particles.
    for side in (-1,1):
        for y in range(26,35):
            x=side*round(6-(y-26)*.55)
            v.box(x-1,y,-6,x+1,y,-4,'white_stained_glass')
    v.box(-6,25,-6,6,25,-4,COP)
    # High spectator balcony accessed by side staircase, separate from vessel.
    v.box(-12,9,-19,12,9,-11,IVORY)
    v.box(-12,10,-19,12,13,-11,AIR)
    v.box(-2,9,-10,2,9,-7,CUT);v.box(-2,10,-10,2,13,-7,AIR)
    for x in (-10,10):
        v.box(x-2,10,-18,x+2,10,-14,WOOD);v.set(x,11,-16,LANTERN)
    for z in range(-1,-11,-1):
        y=-z-1
        v.box(2,0,z,4,y,z,STONE);v.box(2,y+1,z,4,y+3,z,AIR)
    v.box(0,9,-12,4,9,-10,IVORY);v.box(0,10,-12,4,12,-10,AIR)
    # West bakehouse and east service dormitory, distinct roof shapes.
    for cx,cz,h in ((-23,8,8),(23,8,11)):
        v.box(cx-8,0,cz-6,cx+8,0,cz+8,STONE)
        v.box(cx-8,1,cz-6,cx+8,h,cz+8,STONE)
        v.box(cx-6,1,cz-4,cx+6,h-1,cz+6,AIR)
        v.box(cx-2,1,cz+6,cx+2,4,cz+9,AIR)
        for x in (cx-8,cx,cx+8):
            for z in (cz-6,cz+8):pillar(v,x,z,1,h+1,ROOTWOOD,IVORY)
        for x in range(cx-9,cx+10):
            y=h+2+round((5 if cx<0 else 8)*(1-abs(x-cx)/9))
            v.box(x,y,cz-8,x,y,cz+10,WOOD)
            if x%3==0:v.box(x,y+1,cz-8,x,y+1,cz+10,BROWN)
            v.box(x,h+1,cz-6,x,y-1,cz-6,ROOTWOOD);v.box(x,h+1,cz+8,x,y-1,cz+8,ROOTWOOD)
        for x in (cx-4,cx+4):
            v.box(x-2,1,cz-1,x+2,1,cz+1,OAK);v.set(x,2,cz,LANTERN)
        if cx<0:
            for x in (cx-5,cx+5):
                v.box(x-2,1,cz-4,x+2,5,cz-2,BRICK);v.box(x-1,2,cz-2,x+1,3,cz-2,AIR)
                v.box(x-1,5,cz-4,x+1,19,cz-3,BRICK)
        else:
            v.box(cx-5,1,cz-3,cx-3,3,cz+2,BOOK)
    # Embedded giant root sweeps, carved natural ribs, accessible walks.
    for side in (-1,1):
        for z in (-22,-10,6):
            for t in range(10):
                x=side*(21-t//2);y=t;zz=z+t//3
                v.box(x-1,y,zz-1,x+1,y,zz+1,ROOTWOOD)
            v.disk(side*16,z+3,10,11,4,LEAF)
    # Root buttresses wrap up to the roof, with irregular organic foliage.
    for side in (-1,1):
        for z,h in ((-21,18),(3,15)):
            for y in range(8,h+1):
                x=side*round(20-5*(y-8)/max(1,h-8))
                v.box(x-1,y,z-1,x+1,y,z+1,ROOTWOOD)
            v.disk(side*15,z,h,h+2,4,LEAF)
            v.disk(side*15,z,h+2,h+3,2,LEAF2)
    # True lower food stores, alcoves and stairs from the courtyard.
    v.box(-8,-8,10,8,-1,22,SLATE);v.box(-6,-5,12,6,-2,20,AIR)
    v.box(-6,-6,12,6,-6,20,STONE)
    for z in range(27,21,-1):
        y=z-27
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,19,2,-6,22,STONE);v.box(-2,-5,19,2,-2,22,AIR)
    for x in (-5,5):
        v.box(x,-5,13,x,-3,19,WOOD);v.set(x,-2,17,LANTERN)
    v.box(-3,0,25,5,0,27,STONE)
    for z in range(27,21,-1):
        y=z-27
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for x in (-22,22):
        v.box(x-1,0,5,x+1,0,12,STONE);v.box(x-1,1,5,x+1,3,12,AIR)
    for label,x,y,z in [('Feast court entry',5,1,23),('Banquet centre',0,1,6),('Baker',-23,1,11),('Dormitory',23,1,11),('Spectator stair',3,1,-1),('High balcony',0,10,-12),('Food store descent',0,1,27),('Lower pantry',0,-5,18)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
