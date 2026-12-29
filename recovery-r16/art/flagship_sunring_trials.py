"""Sunring Trials: ceremonial arena with walkable galleries and service tunnels.
The arena is static Minecraft architecture; no combat mod, boss AI or event logic.
"""
from architecture import *
ROOT="fantasy_sunring_trials"
CHESTS={
    (-17,1,1):("Sunring Apprentice's Trophy",[(4,"iron_ingot",2),(13,"bread",2),(22,"gold_ingot",1)]),
    (16,8,2):("Sunring Grandstand Patron",[(4,"book",2),(13,"emerald",2),(22,"amethyst_shard",2)]),
    (0,-5,9):("Sunring Champion's Hidden Cache",[(4,"diamond_sword",1),(13,"gold_ingot",2),(22,"diamond",1)]),
}
SPAWNERS={}

def sunring_trials():
    v=Voxels(radius=42,low=-12,high=40)
    v.octagon(0,0,-3,0,29,STONE)
    v.box(-4,-2,-36,4,0,-27,CUT)
    # Elliptical open arena; layered seating rows form a genuine amphitheater.
    for y in range(1,9):
        r=17+y
        v.disk(0,0,y,y,r,CUT,r-2)
        v.disk(0,0,y-1,y-1,r,STONE,r-3)
    v.disk(0,0,0,0,17,SAND)
    mosaic(v,0,0,0,14,SAND,COPPER)
    # Inner and outer ring walkways. Outer retaining wall is perforated
    # by deep archways and decorative buttresses.
    v.disk(0,0,8,8,27,IVORY,24)
    v.disk(0,0,9,13,27,CUT,25)
    for dx,dz in ((27,0),(-27,0),(0,27),(0,-27),(19,19),(-19,19),(19,-19),(-19,-19)):
        pillar(v,dx,dz,1,14,COLUMN,TEAL)
        v.box(dx-2,14,dz-2,dx+2,15,dz+2,IVORY)
        v.set(dx,16,dz,GOLD)
    for t in range(0,360,15):
        ang=t*math.pi/180;x=round(26*math.cos(ang));z=round(26*math.sin(ang))
        v.column(x,z,10,12,TEAL)
        v.box(x-1,13,z-1,x+1,13,z+1,IVORY)
    # Cut a broad accessible entrance on south, and a real second gated
    # return axis for spectators at north.
    for z in range(-29,-15):
        v.box(-3,1,z,3,11,z,AIR);v.box(-3,0,z,3,0,z,CUT)
    for z in range(15,30):
        v.box(-3,1,z,3,11,z,AIR);v.box(-3,0,z,3,0,z,CUT)
    for z in (-27,27):arch(v,0,1,z,4,9,2,IVORY,GOLD)
    # Seating stairs at four intercardinal locations. Straight sample
    # tracks have one rise per horizontal step and explicit headroom.
    for side in (-1,1):
        for x in range(14,26):
            y=round((x-14)*8/11)
            xx=side*x
            zz=4 if side>0 else 8
            v.box(xx,0,zz,xx,y,zz+2,STONE)
            v.box(xx,y+1,zz,xx,y+3,zz+2,AIR)
        zz=4 if side>0 else 8
        v.box(side*25,8,zz,side*27,8,zz+2,CUT)
        v.box(side*25,9,zz,side*27,11,zz+2,AIR)
    # Raised eastern royal loggia replaces a part of upper wall. Distinct
    # carved arches, deep curved roof, and a floor connected to ring.
    v.box(13,7,-5,25,7,5,CUT)
    v.box(13,8,-5,25,11,5,AIR)
    for x in (14,19,24):
        for z in (-5,5):pillar(v,x,z,8,15,COLUMN,GOLD)
    for x in range(13,26):
        y=16+round(5*(1-((x-19)/6)**2))
        v.box(x,y-2,-6,x,y,6,TEAL if x%3 else CUT)
        v.box(x,y,-7,x,y,-6,GOLD)
    for z in (-5,5):arch(v,19,8,z,4,6,1,IVORY,COPPER)
    v.box(19,8,-2,22,8,2,WOOD);v.set(21,9,0,AMETHYST)
    # West training wing is lower: shaded practice room, bench and trophy shelf.
    v.box(-26,0,-6,-13,0,6,CUT)
    v.box(-26,1,-6,-13,7,6,STONE)
    v.box(-24,1,-4,-15,6,4,AIR)
    v.box(-15,1,-2,-12,4,2,AIR)
    for x in (-25,-14):
        for z in (-6,6):pillar(v,x,z,1,8,COLUMN,COPPER)
    for z in range(-7,8):
        y=8+round(5*(1-(abs(z)/7)**2))
        v.box(-27,y-1,z,-12,y,z,COPPER if z%3 else IVORY)
    v.box(-25,13,-1,-13,13,1,GOLD)
    v.box(-23,1,-3,-21,3,3,BOOK)
    v.box(-20,1,-3,-18,1,-1,WOOD)
    # Monumental south facade with paired asymmetrical tower needles,
    # performance-banner relief and actually open central entrance.
    for x,h in ((-8,20),(8,24)):
        v.octagon(x,-26,1,h,5,CUT,3)
        v.octagon(x,-26,2,h-2,3,AIR)
        for y in (5,10,15,h):v.octagon(x,-26,y,y,6,IVORY,4)
        for y in range(h+1,h+6):
            r=max(1,5-(y-h));v.octagon(x,-26,y,y,r,TEAL,max(1,r-2))
        v.column(x,-26,1,h+5,CUT);finial(v,x,-26,h+6,GOLD)
        for z in (-31,-21):
            v.box(x-1,7,z,x+1,12,z,ICE)
            v.box(x-2,6,z-1,x+2,6,z+1,COPPER)
    arch(v,0,1,-30,5,11,2,IVORY,GOLD)
    v.box(-5,13,-30,5,14,-27,CUT)
    for x in range(-4,5):v.set(x,15,-29,AMETHYST if x%2 else GOLD)
    # Concealed under-arena passage, real service corridor and trophy room.
    v.box(-10,-8,3,10,-4,18,DARK)
    v.box(-8,-5,5,8,-2,16,AIR)
    v.box(-8,-6,5,8,-6,16,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    for x in (-6,6):
        for z in (7,14):pillar(v,x,z,-5,-2,COLUMN,TEAL)
        v.box(x-1,-5,9,x+1,-4,11,BOOK)
    mosaic(v,0,9,-6,5,CUT,AMETHYST)
    # North ceremonial tribune and six distinct open spectator bays.
    # Raised canopies, banners and vertical trim make the seating bowl
    # read as architecture; the existing concourse remains open.
    for theta in (45,75,105,135,225,315):
        ang=theta*math.pi/180;x=round(25*math.cos(ang));z=round(25*math.sin(ang))
        v.box(x-1,8,z-1,x+1,8,z+1,CUT)
        pillar(v,x,z,9,16,COLUMN,TEAL)
        v.box(x-2,17,z-2,x+2,17,z+2,IVORY)
        v.box(x-1,18,z-1,x+1,18,z+1,TEAL)
        v.set(x,19,z,GOLD)
        # a suspended stone-banner relief anchored to the column cap
        if abs(x)>=abs(z):
            dx=1 if x>0 else -1
            v.box(x+dx,14,z-1,x+dx,16,z+1,COPPER)
            v.set(x+2*dx,15,z,GOLD)
        else:
            dz=1 if z>0 else -1
            v.box(x-1,14,z+dz,x+1,16,z+dz,COPPER)
            v.set(x,15,z+2*dz,GOLD)
    for x in (-7,7):
        v.box(x-2,1,25,x+2,3,28,STONE)
        v.box(x-1,4,26,x+1,5,27,CUT)
        v.set(x,6,26,GOLD)
    for label,x,y,z in [('South road',0,1,-35),('Arena center',0,1,0),('West training room',-17,1,0),('East seating stair',14,1,5),('East loggia',16,8,1),('West balcony',-26,9,9),('North concourse',2,1,20),('Hidden descent',0,1,21),('Champion vault',0,-5,10)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
