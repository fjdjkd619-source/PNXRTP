"""Sable Tide Sanctuary: hidden underwater reliquary and pressure-window hall.

The authored complex has a contained-water ceremonial tank and separate dry
passages. Real underwater placement and sealing require native acceptance.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_sable_tide_sanctuary'
CHESTS={
 (-20,1,-9):('The tidekeeper pearl',[(4,'nautilus_shell',1),(13,'prismarine_shard',4),(22,'gold_ingot',3)]),
 (20,1,-9):('Gatewarden of the drowned light',[(4,'trident',1),(13,'prismarine_crystals',4),(22,'emerald',3)]),
 (0,-11,-16):('The drowned sanctuary oath',[(4,'enchanted_book',1),(13,'echo_shard',3),(22,'diamond',2)])
}
def sable_tide_sanctuary():
    v=Voxels(radius=42,low=-15,high=40)
    # Thick structural lower foundations and two independent dry chambers.
    v.octagon(0,0,-14,-13,28,SLATE)
    v.octagon(0,0,-12,-2,28,DARK,25);v.octagon(0,0,-12,-2,25,AIR)
    v.octagon(0,0,-1,0,31,PRISM)
    v.box(-6,0,26,6,0,36,CUT)
    v.box(-4,1,25,4,5,36,AIR)
    # Dry central cloister: curved glazed envelope and interleaved ribbed
    # stone arches. Shell is continuous with actual windows, not open roof.
    for y in range(1,21):
        v.disk(0,0,y,y,15,PRISM,13)
        v.disk(0,0,y,y,12,AIR)
        for k in range(12):
            a=k*math.tau/12;x=round(14*math.cos(a));z=round(14*math.sin(a))
            v.box(x-1,y,z-1,x+1,y,z+1,COLUMN if y%5 else TEAL)
        if y%6==0:v.disk(0,0,y,y,16,IVORY,14)
    for y in range(21,32):
        r=max(1,round(16*math.sqrt(max(.02,1-((y-21)/12)**2))))
        v.disk(0,0,y,y,r,TEAL,max(0,r-2))
        if y%3==0:v.disk(0,0,y,y,r+1,IVORY,r)
        for k in range(8):
            a=k*math.tau/8;x=round(r*math.cos(a));z=round(r*math.sin(a));v.set(x,y,z,ICE)
    v.disk(0,0,32,32,9,IVORY);finial(v,0,0,33,GOLD)
    # A full ceremonial tank bounded on every side. Dry perimeter seating
    # surrounds the contained water, with a lowered glass central altar.
    v.disk(0,0,0,0,9,CUT)
    v.disk(0,0,1,1,9,CUT);v.disk(0,0,1,1,7,WATER)
    v.disk(0,0,2,2,7,AIR);v.disk(0,0,2,2,9,IVORY,8)
    v.disk(0,0,0,0,2,AMETHYST)
    v.column(0,0,1,7,PRISM);v.set(0,8,0,LIGHT)
    for k in range(8):
        a=k*math.tau/8;x=round(11*math.cos(a));z=round(11*math.sin(a))
        v.box(x-1,1,z-1,x+1,1,z+1,CUT);v.set(x,2,z,TEAL)
    # Dry entry passage with double-layer square locks and actual path.
    v.box(-6,1,13,6,10,26,DARK)
    v.box(-4,1,13,4,9,26,AIR)
    for z in (16,24):
        arch(v,0,1,z,4,7,1,IVORY,TEAL)
        v.box(-3,1,z-2,3,5,z+2,AIR)
    v.box(-4,1,10,4,5,14,AIR);v.box(-4,0,10,4,0,26,CUT)
    # Lateral pressure hall shafts with transparent side bays and ribbed
    # roof. Each leads to a different ritual purpose and chest.
    for side in (-1,1):
        cx=side*20
        v.box(cx-10,0,-16,cx+10,0,3,CUT)
        v.box(cx-10,1,-16,cx+10,12,3,PRISM)
        v.box(cx-9,1,-15,cx+9,11,2,AIR)
        for z in (-14,-8,-2):
            for x in (cx-9,cx+9):
                pillar(v,x,z,1,12,COLUMN,TEAL)
                v.box(x-1,5,z-2,x+1,9,z+2,ICE)
        for x in (cx-8,cx,cx+8):arch(v,x,1,-15,3,8,1,IVORY,GOLD)
        for y in range(13,20):
            half=max(1,10-(y-13))
            v.box(cx-half-1,y,-17,cx-half+1,y,4,TEAL)
            v.box(cx+half-1,y,-17,cx+half+1,y,4,TEAL)
        v.box(cx-4,20,-17,cx+4,20,4,CUT)
        v.box(min(11*side,cx-side*9),0,-4,max(11*side,cx-side*9),0,1,IVORY)
        v.box(min(11*side,cx-side*9),1,-3,max(11*side,cx-side*9),5,0,AIR)
    for side in (-1,1):
        x0,x1=sorted((side*10,side*16));v.box(x0,0,-3,x1,0,2,CUT);v.box(x0,1,-2,x1,5,1,AIR)
    # Distinct ritual furnishings: west pearl keeper's tiered altar, east
    # gatewarden armour stands represented by carved memorial silhouettes.
    v.box(-26,1,-12,-23,1,-8,WOOD);v.set(-24,2,-10,GOLD)
    v.box(-17,1,-13,-14,2,-11,CUT);v.set(-16,3,-12,AMETHYST)
    for z in (-13,-6):
        v.box(23,1,z,25,1,z+1,SLATE)
        v.column(24,z,2,5,COLUMN);v.set(24,6,z,GOLD)
    v.box(15,1,-13,18,1,-11,TEAL);v.set(16,2,-12,LIGHT)
    # Underfloor crypt: a hidden passage through the west column arcade,
    # separate dry tomb beneath the tank, with intentional stair.
    v.box(-18,-12,-22,18,-12,16,IVORY)
    v.box(-18,-11,-22,18,-7,16,SLATE)
    v.box(-16,-11,-20,16,-8,14,AIR)
    for x in (-11,11):
        for z in (-18,-9,0,9):pillar(v,x,z,-11,-8,COLUMN,TEAL)
    v.box(-4,-11,-20,4,-7,-13,DARK)
    v.box(-3,-11,-19,3,-8,-14,AIR)
    v.box(2,-11,-14,4,-8,-12,AIR)
    v.box(-1,-12,-18,1,-12,-15,GOLD)
    v.box(-2,-11,-18,-1,-10,-17,CUT);v.set(-2,-9,-18,AMETHYST)
    supported_stair(v,-10,24,-10,9,0,-12,3,CUT)
    v.box(-11,-12,8,-9,-12,10,CUT);v.box(-11,-11,8,-9,-8,10,AIR)
    # Re-cut only the dry passage and stair to avoid tank edits.
    v.box(-4,1,25,4,5,36,AIR)
    supported_stair(v,-10,24,-10,9,0,-12,3,CUT)
    v.goal('sea cloister entrance',0,1,35)
    v.goal('dry tank perimeter',0,1,11)
    v.goal('tidekeeper chamber',-20,1,-8)
    v.goal('gatewarden chamber',20,1,-8)
    v.goal('crypt stair foot',-10,-11,9)
    v.goal('crypt central aisle',0,-11,7)
    v.goal('drowned oath shrine',0,-11,-15)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
