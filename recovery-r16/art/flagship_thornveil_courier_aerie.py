"""Thornveil courier aerie: cliff-side waystation with signal tower and winged roofs."""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_thornveil_courier_aerie"
CHESTS={
    (-12,1,7):("Thornveil Courier Satchel",[(4,"paper",3),(13,"bread",2),(22,"compass",1)]),
    (11,9,-2):("Thornveil Falconer's Stores",[(4,"feather",3),(13,"spyglass",1),(22,"emerald",1)]),
    (1,25,0):("Thornveil Beaconkeeper's Cache",[(4,"enchanted_book",1),(13,"amethyst_shard",3),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def courier_aerie():
    v=Voxels(radius=42,low=-13,high=69)
    # Tapered rugged stone foundation, with buttressed cliff edge.
    for y in range(-10,1):
        for x in range(-19,20):
            for z in range(-17,18):
                radial=(x/20)**2+(z/18)**2
                if radial<=((y+15)/15)**1.2:
                    v.set(x,y,z,DARK if (x+y+z)%4 else BASALT)
    v.octagon(0,0,0,0,18,STONE)
    # Western dispatch wing, broad arched timber/tracery windows.
    v.box(-19,-2,-8,-7,0,14,DARK)
    v.box(-18,1,-7,-8,8,13,CUT)
    v.box(-16,1,-5,-10,7,11,AIR)
    v.box(-14,1,12,-11,4,14,AIR)
    for z in (-6,0,6,12):
        pillar(v,-18,z,1,10,LOG,IVORY)
        v.box(-18,3,z-1,-18,6,z+1,ICE)
        v.box(-19,2,z-2,-18,2,z+2,IVORY)
        v.box(-19,7,z-2,-18,7,z+2,GOLD)
    for x in (-17,-9):
        for z in (-7,13):pillar(v,x,z,1,10,LOG,IVORY)
    # Roof ridge sweeps up at the northern and southern tips; the eaves
    # themselves are thick and physically joined at every stepped rise.
    for z in range(-9,16):
        lift=min(4,max(0,abs(z-3)-8))
        for dx in range(-7,8):
            y=10+max(0,7-abs(dx))+lift
            v.box(-13+dx,y-1,z,-13+dx,y,z,TEAL if z%4 else PRISM)
            if dx in (-7,7):v.box(-13+dx,y,z,-13+dx,y+1,z,CUT)
        v.box(-14,17+lift,z,-12,17+lift,z,GOLD)
    for x,z in ((-16,-4),(-16,4),(-10,-4)):
        v.box(x,1,z,x,3,z+2,BOOK)
    v.box(-13,1,-1,-11,1,2,WOOD)
    v.set(-12,2,0,LANTERN)
    # Central hollow signal needle, carved outer supports, elevated gallery.
    v.octagon(0,0,-1,0,8,CUT)
    v.octagon(0,0,1,24,7,CUT,5)
    v.octagon(0,0,1,23,5,AIR)
    for y in (4,9,16,23):
        v.octagon(0,0,y,y,8,IVORY,6)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        pillar(v,dx,dz,1,24,COLUMN,TEAL)
        for y in (5,12,19):
            if dx:
                v.box(dx-1,y,-1,dx+1,y+3,1,ICE)
                v.box(dx-1,y-1,-2,dx+1,y-1,2,CUT)
            else:
                v.box(-1,y,dz-1,1,y+3,dz+1,ICE)
                v.box(-2,y-1,dz-1,2,y-1,dz+1,CUT)
    v.box(-2,1,-8,2,5,-4,AIR)
    ex,ez=supported_spiral(v,0,0,1,24,3)
    v.octagon(0,0,24,24,9,CUT,4)
    v.box(-3,24,-3,3,24,3,CUT)
    ex,ez=supported_spiral(v,0,0,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    for dx,dz in ((-7,-7),(-7,7),(7,-7),(7,7)):
        pillar(v,dx,dz,25,30,COLUMN,GOLD)
    # Genuine signal lantern: open gallery and a suspended coloured glass
    # beacon inside the upper vaulted crown, cage connected by six ribs.
    for y in range(31,40):
        r=max(1,8-(y-31))
        v.octagon(0,0,y,y,r,TEAL,max(1,r-2))
    v.octagon(0,0,30,30,9,CUT,5)
    for y in range(30,34):v.disk(0,0,y,y,2,ICE)
    v.set(0,34,0,LIGHT)
    for dx,dz in ((4,0),(-4,0),(0,-4),(0,4)):
        v.box(dx,29,dz,dx,32,dz,COLUMN)
        v.line((dx,30,dz),(0,30,0),COLUMN)
        v.line((dx,30,dz),(dx*2,30,dz*2),COLUMN)
    v.box(0,34,0,0,40,0,GOLD)
    finial(v,0,0,41,AMETHYST)
    # East falconry terrace on stone corbels, reachable by an exterior stair.
    v.box(7,7,-10,23,8,10,STONE)
    for x in (9,15,21):
        v.box(x-1,1,-9,x+1,7,-7,DARK)
        v.box(x-2,7,-10,x+2,8,10,CUT)
    v.box(9,8,-8,21,8,8,CUT)
    for z in range(-14,-5):v.box(8,0,z,10,z+14,z,STONE)
    stair(v,9,-14,9,-6,0,8,3,STONE)
    # A small arched falcon pavilion, not a second version of the timber hall.
    for x in (12,19):
        for z in (-5,5):pillar(v,x,z,9,16,COLUMN,PRISM)
    for z in (-5,5):arch(v,15,9,z,3,6,1,CUT,GOLD)
    for y,r in ((17,7),(18,6),(19,5),(20,4),(21,3),(22,2)):
        v.disk(15,0,y,y,r,PRISM,max(1,r-2))
    v.disk(15,0,23,23,2,CUT);finial(v,15,0,24,TEAL)
    for x,z in ((12,-2),(18,2)):
        v.column(x,z,9,12,LOG);v.box(x-2,12,z,x+2,12,z,WOOD);v.set(x,13,z,LANTERN)
    for x in range(10,23,4):
        v.box(x,9,9,x+2,9,9,CUT);v.set(x,10,9,GOLD)
    # Low entry court with letter-sorting posts, stone planting pockets.
    v.box(-5,0,-17,5,0,-6,STONE)
    for x in (-5,5):
        pillar(v,x,-16,1,7,COLUMN,GOLD)
    arch(v,0,1,-16,4,6,1,CUT,TEAL)
    for x,z in ((-4,-10),(4,-10),(-5,14),(4,14)):
        v.box(x-1,1,z-1,x+1,1,z+1,CUT);v.set(x,2,z,GARDEN);v.set(x,3,z,LEAF2)
    # Sculpted flying buttresses flanking the needle support the wing,
    # leaving its actual lower entry and upper stairs unaffected.
    for sign in (-1,1):
        for i in range(10):
            x=sign*(16-i);y=10+i;z=9
            v.box(x,y,z,x,y+1,z+1,IVORY)
            if i:v.box(x+sign,y,z,x+sign,y,z+1,CUT)
        v.box(sign*16,9,8,sign*16,10,11,STONE)
        v.box(sign*7,19,7,sign*7,20,10,CUT)
        v.box(sign*7,19,6,sign*7,19,7,CUT)
    # Gold-and-cyan relief on the tower's upper face. Narrow central
    # mullions remain outside the actual interior staircase.
    for x,z in ((7,0),(-7,0),(0,7),(0,-7)):
        for y in (10,17):
            v.box(x,y,z,x,y+1,z,GOLD)
            if x:
                v.box(x+int(x/7),y,z-1,x+int(x/7),y,z+1,TEAL)
                v.box(x+int(x/7),y+1,z,x+int(x/7),y+2,z,IVORY)
            else:
                v.box(x-1,y,z+int(z/7),x+1,y,z+int(z/7),TEAL)
                v.box(x,y+1,z+int(z/7),x,y+2,z+int(z/7),IVORY)
    for label,x,y,z in [('Mail road',0,1,-17),('Dispatch wing',-13,1,11),('Signal stair',0,1,-6),('Signal gallery',ex,25,ez),('Falconry stair approach',9,1,-14),('Falconry platform',11,9,-7),('Falconry pavilion',15,9,0)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
