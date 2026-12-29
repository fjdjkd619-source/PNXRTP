"""Honeyveil apiary guild: vaulted honeycomb chambers, open nectar terraces and cellar.
No bee AI or custom resource-pack dependency claimed.
"""
from architecture import *
ROOT="fantasy_honeyveil_apiary"
CHESTS={
    (-11,2,7):("Honeyveil Waxworker's Cabinet",[(4,"honeycomb",3),(13,"string",2),(22,"gold_ingot",1)]),
    (16,5,-2):("Honeyveil Herbalist's Basket",[(4,"honey_bottle",2),(13,"bread",2),(22,"emerald",1)]),
    (0,-5,9):("Honeyveil Amber Covenant",[(4,"enchanted_book",1),(13,"honeycomb",4),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def honeyveil_apiary():
    v=Voxels(radius=36,low=-11,high=40)
    v.octagon(0,0,-3,0,23,STONE)
    v.octagon(0,0,0,0,22,GARDEN)
    # central honeycomb guild chamber with amber coloured vertical ribs.
    v.octagon(0,0,1,1,10,CUT)
    v.octagon(0,0,2,12,10,SAND,8)
    v.octagon(0,0,2,11,8,AIR)
    v.octagon(0,0,12,12,11,IVORY,9)
    for y,r in ((13,10),(14,9),(15,8),(16,7),(17,6),(18,5),(19,4),(20,3),(21,2)):
        v.octagon(0,0,y,y,r,GOLD if y%3 else CUT,max(1,r-2))
    v.octagon(0,0,22,22,3,COPPER)
    finial(v,0,0,23,AMETHYST)
    for dx,dz in ((10,0),(-10,0),(0,10),(0,-10),(7,7),(-7,7),(7,-7),(-7,-7)):
        pillar(v,dx,dz,2,12,COLUMN,COPPER)
        for y in range(13,21):
            x=round(dx*(22-y)/9);z=round(dz*(22-y)/9)
            v.set(x,y,z,IVORY)
    for z in (-10,10):arch(v,0,2,z,4,8,2,CUT,GOLD)
    for x in (-10,10):
        v.box(x-1,2,-2,x+1,5,2,AIR)
        v.box(x-1,6,-3,x+1,6,3,COPPER)
        v.box(x-1,7,-2,x+1,10,2,"yellow_stained_glass")
        for z in (-2,0,2):v.box(x,7,z,x,10,z,CUT)
    mosaic(v,0,0,1,6,CUT,GOLD)
    # waxwork interior: small benched work corners, candle-like warm blocks
    for x,z in ((-5,-4),(5,-4),(-5,5),(5,5)):
        v.box(x-1,2,z-1,x+1,2,z+1,WOOD)
        v.set(x,3,z,GOLD);v.set(x+1,3,z,LIGHT)
    # West waxworks under stepped, split ridge roof: storage and worktable.
    v.box(-22,1,-7,-9,1,12,CUT)
    v.box(-22,2,-7,-9,8,12,STONE)
    v.box(-20,2,-5,-11,7,10,AIR)
    v.box(-14,2,11,-11,5,12,AIR)
    v.box(-10,2,-2,-9,5,2,AIR)
    for z in (-6,0,6,11):pillar(v,-22,z,2,9,LOG,IVORY)
    for z in (-3,3,9):
        v.box(-22,4,z-1,-21,6,z+1,"yellow_stained_glass")
        v.box(-23,3,z-2,-21,3,z+2,CUT)
    v.box(-23,9,-8,-9,9,13,CUT)
    for cz,h in ((-4,17),(3,21),(10,15)):
        for y in range(10,h+1):
            r=max(1,round(7*(1-((y-10)/(h-9))**2)**0.7))
            v.octagon(-16,cz,y,y,r,COPPER if y%4==0 else GOLD,max(1,r-2))
        v.disk(-16,cz,h+1,h+1,2,CUT);finial(v,-16,cz,h+2,AMETHYST)
    for z in range(-7,13,3):
        v.box(-23,8,z-1,-22,9,z+1,IVORY)
        v.set(-24,9,z,GOLD)
    # A row of hand-shaped hexagonal honeycomb reliefs replaces the plain
    # stone side wall. Each is recessed against the actual workshop wall.
    for cz in (-4,3,10):
        for y in range(3,8):
            w=2 if y in (4,5,6) else 1
            v.box(-23,y,cz-w,-23,y,cz+w,COPPER)
            if w==2:v.box(-24,y,cz-1,-24,y,cz+1,'yellow_stained_glass')
    # Deliberately separate hives in the garden, each composed of block
    # bands and an entrance aperture; no simulated bees are implied.
    for cx,cz in ((-14,-12),(-6,-12),(6,-12),(14,-12)):
        v.box(cx-1,1,cz-1,cx+1,1,cz+1,CUT)
        v.box(cx-1,2,cz-1,cx+1,3,cz+1,GOLD)
        v.box(cx-1,3,cz-1,cx+1,3,cz-1,COPPER)
        v.set(cx,2,cz-1,DARK)
        v.box(cx-1,4,cz-1,cx+1,4,cz+1,SAND)
        v.set(cx,5,cz,COPPER)
    v.box(-20,2,-4,-19,4,8,BOOK)
    v.box(-17,2,5,-15,2,8,WOOD);v.set(-16,3,6,GOLD)
    # Raised east nectar / herbal terrace. Accessible by broad masonry stairs.
    v.box(9,1,-13,23,4,12,STONE)
    v.box(10,4,-12,22,4,11,CUT)
    for x in range(7,12):v.box(x,0,-9,x,min(4,x-7),-7,STONE)
    stair(v,7,-8,11,-8,0,4,3,CUT)
    for z in (-5,5):
        for x in (11,21):pillar(v,x,z,5,11,COLUMN,GOLD)
        arch(v,16,5,z,4,6,1,CUT,COPPER)
    for y,r in ((12,7),(13,6),(14,5),(15,4),(16,3),(17,2)):
        v.disk(16,0,y,y,r,GOLD,max(1,r-2))
    v.disk(16,0,18,18,2,CUT);finial(v,16,0,19,TEAL)
    for x in (13,19):
        for z in (-2,2):
            v.box(x-1,5,z-1,x+1,5,z+1,GARDEN)
            v.set(x,6,z,LEAF2);v.set(x,7,z,FLOWER)
    # Secret family cellar with amber memorial mosaic and library niches.
    v.box(-8,-8,3,8,-4,15,SLATE)
    v.box(-6,-5,5,6,-2,13,AIR)
    v.box(-6,-6,5,6,-6,13,CUT)
    for z in range(17,9,-1):
        y=round(-6*(17-z)/7)
        v.box(-1,-8,z,1,y,z,STONE)
        v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,8,1,-6,10,CUT)
    v.box(-1,-5,8,1,-3,10,AIR)
    mosaic(v,0,7,-6,4,CUT,GOLD)
    for x in (-5,5):
        pillar(v,x,6,-5,-2,COLUMN,COPPER)
        pillar(v,x,11,-5,-2,COLUMN,COPPER)
        v.box(x,-5,8,x,-3,9,BOOK)
    # Curved formal nectar garden: connected stepped planters, outer
    # stone aviary posts, flower clusters and honeycomb emblem on gate.
    for x,z in ((-16,-14),(-8,-15),(8,-15),(16,-14),(-17,16),(17,16),(-7,18),(7,18)):
        v.box(x-2,1,z-1,x+2,1,z+1,CUT)
        for xx in range(x-1,x+2):v.set(xx,2,z,GARDEN)
        v.set(x,3,z,LEAF2);v.set(x+1,3,z,FLOWER)
    for x in (-5,5):pillar(v,x,-18,1,7,COLUMN,GOLD)
    arch(v,0,1,-18,4,6,1,CUT,COPPER)
    for dx,dz in ((0,0),(2,0),(-2,0),(1,2),(-1,2),(1,-2),(-1,-2)):
        v.set(dx,8+dz,-18,GOLD if dx==0 and dz==0 else AMETHYST)
    v.box(-1,9,-18,1,9,-18,CUT)
    for name,x,y,z in [('Nectar road',0,1,-21),('Guild center',0,2,0),('West workshop',-13,2,9),('Herbalist approach',11,5,-8),('Herbal terrace',16,5,0),('Rear garden',0,1,19),('Cellar descent',0,1,17),('Amber memorial',0,-5,7)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
