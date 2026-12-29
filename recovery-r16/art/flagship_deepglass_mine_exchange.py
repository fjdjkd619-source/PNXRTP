"""Deepglass mine exchange: a carved underworld mining station and crystal mill.

Three elevations around a deep excavated shaft, stone viaduct, forge chambers,
ore sorting gallery, hidden memorial and a traversable surface gate.
Unregistered author concept; no functional machinery or native claim.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_deepglass_mine_exchange'
CHESTS={
 (-26,-11,5):('The quarry payroll',[(4,'iron_ingot',4),(13,'coal',6),(22,'bread',3)]),
 (26,-21,-8):('Deepglass mineral assessor',[(4,'diamond_pickaxe',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
 (-8,-31,-15):('The buried miners oath',[(4,'enchanted_book',1),(13,'echo_shard',3),(22,'emerald',4)])
}
def deepglass_mine_exchange():
    v=Voxels(radius=61,low=-39,high=24)
    # Exact deep excavation box with solid shell, floors at three levels.
    # An eight-sided real shaft opens upward; every room is carved explicitly.
    v.box(-38,-35,-31,38,-34,31,SLATE)
    v.box(-38,-33,-31,38,0,31,STONE)
    v.box(-35,-33,-28,35,-1,28,AIR)
    v.box(-38,0,-31,38,0,31,CUT)
    v.box(-8,0,25,8,0,46,CUT);v.box(-4,1,25,4,5,46,AIR)
    # Main deep shaft: octagonal void down to the bottom, flanked by
    # walkable rings and curved supporting ribs visible from the surface.
    for y in range(-33,1):v.octagon(0,0,y,y,12,AIR)
    for y in (-32,-22,-12,0):
        v.octagon(0,0,y,y,15,IVORY,12)
        for k in range(12):
            a=k*math.tau/12;x=round(14*math.cos(a));z=round(14*math.sin(a))
            v.set(x,y+1,z,TEAL)
            if k%3==0:v.set(x,y+2,z,LIGHT)
        # Horizontal gallery extensions to each carved wing.
        v.box(-35,y,-25,-12,y,25,CUT)
        v.box(12,y,-25,35,y,25,CUT)
        v.box(-35,y,22,35,y,28,IVORY)
        v.box(-35,y,-28,35,y,-22,IVORY)
    for k in range(8):
        a=k*math.tau/8;x=round(16*math.cos(a));z=round(16*math.sin(a))
        for y in range(-32,1):
            v.box(x-1,y,z-1,x+1,y,z+1,SLATE if y%5 else CUT)
            if y%10==0:v.box(x-2,y,z-2,x+2,y,z+2,GOLD)
    # Surface portal: scored stone, timber hoist ramps and a tall skeletal
    # derrick. A static sculptural gear pulley is attached to the structure.
    arch(v,0,1,31,7,13,2,IVORY,GOLD)
    for x in (-18,18):
        for z in (-10,10):
            pillar(v,x,z,1,18,LOG,COPPER)
            v.line((x,2,z),(x//2,18,z),LOG,1)
    v.box(-20,18,-2,20,19,2,LOG)
    for x in (-18,18):v.box(x-1,18,-10,x+1,19,10,LOG)
    v.column(0,0,6,18,IRON if 'IRON' in globals() else 'iron_block')
    v.disk(0,0,5,6,3,COPPER);v.set(0,4,0,LIGHT)
    # Level one: clerks' payroll and inhabited break room. Wall stripes
    # follow the carved galleries and divide the two usable functions.
    v.box(-34,-11,-14,-17,-3,14,SLATE)
    v.box(-33,-11,-13,-18,-4,13,AIR)
    v.box(-18,-11,-3,-16,-7,3,AIR)
    for z in (-11,-5,9):
        v.box(-32,-11,z,-29,-10,z+2,WOOD)
        v.set(-31,-9,z,GOLD)
    for x in (-31,-25,-20):
        v.box(x,-11,11,x+1,-7,12,BOOK)
    for x in (-31,-20):pillar(v,x,-12,-11,-4,COLUMN,TEAL)
    # Opposite ore sorting floor: stepped processing troughs and fixed
    # copper hoppers represented as architectural fixtures, not machine logic.
    for z in (-16,-7,7,16):
        v.box(19,-11,z-2,28,-11,z+2,SLATE)
        for x in (20,24,28):
            v.box(x-1,-10,z-1,x+1,-9,z+1,COPPER)
            v.set(x,-8,z,'iron_block')
    for x in (19,30):
        for z in (-22,-10,2,14):pillar(v,x,z,-11,-3,COLUMN,COPPER)
    # Level two: ore assessor archive and a separate crystal exchange
    # on the western wall, with true cut niches and mineral infill.
    v.box(18,-21,-17,34,-13,15,DARK)
    v.box(20,-21,-15,32,-14,13,AIR)
    v.box(17,-21,-3,20,-17,3,AIR)
    for z in (-13,-5,9):
        v.box(30,-21,z,31,-18,z+1,BOOK);v.set(31,-17,z,GOLD)
    v.box(23,-21,-11,27,-21,-10,WOOD)
    v.set(25,-20,-11,AMETHYST)
    for k,z in enumerate((-16,-8,0,8,16)):
        v.box(-34,-21,z-2,-30,-15,z+2,STONE)
        v.box(-33,-20,z-1,-30,-17,z+1,AIR)
        v.box(-34,-20,z-1,-34,-17,z+1,AMETHYST if k%2 else PRISM)
        pillar(v,-29,z-2,-21,-16,COLUMN,TEAL)
        pillar(v,-29,z+2,-21,-16,COLUMN,TEAL)
        v.set(-31,-20,z,LIGHT)
    # Deepest level: burial memorial below the mining station. Curved
    # sarcophagus room accessed through concealed dogleg; no fake door.
    v.box(-15,-31,-20,-3,-24,-10,DARK)
    v.box(-14,-31,-19,-4,-25,-11,AIR)
    v.box(-8,-31,-11,-6,-27,-9,AIR)
    v.box(-14,-31,-19,-13,-27,-18,BOOK)
    v.box(-10,-32,-17,-6,-32,-13,GOLD)
    v.box(-11,-31,-17,-10,-30,-13,SLATE)
    v.box(-6,-31,-17,-5,-30,-13,SLATE)
    for x in (-13,-4):pillar(v,x,-19,-31,-25,COLUMN,TEAL)
    v.box(-18,-32,-16,-7,-32,-13,CUT)
    v.box(-18,-31,-16,-12,-28,-14,AIR)
    v.box(-13,-31,-14,-8,-28,-13,AIR)
    # Central shaft crystal and load ties to actual lower bedrock slab.
    for y in range(-31,-3):
        r=max(1,round(5*(1-abs(y+17)/15)))
        v.octagon(0,0,y,y,r,AMETHYST)
        if y%5==0:v.octagon(0,0,y,y,r+1,PRISM,r)
    v.column(0,0,-34,-28,SLATE)
    for k in range(6):
        a=k*math.tau/6;x=round(14*math.cos(a));z=round(14*math.sin(a))
        v.line((0,-20,0),(x,-22,z),COPPER,1)
    # Real external switchback service stair along the western gallery,
    # returning east on each level, with explicit supported treads.
    supported_stair(v,-25,24,-25,7,0,-12,5,IVORY)
    supported_stair(v,-24,7,-24,24,-12,-22,5,CUT)
    supported_stair(v,-23,24,-23,7,-22,-32,5,IVORY)
    for x,y,z in ((-25,-12,7),(-24,-22,24),(-23,-32,7)):
        v.box(x-2,y,z-2,x+2,y,z+2,CUT);v.box(x-2,y+1,z-2,x+2,y+3,z+2,AIR)
    # Re-cut only intentional stair corridors after floor/room authoring.
    supported_stair(v,-25,24,-25,7,0,-12,5,IVORY)
    supported_stair(v,-24,7,-24,24,-12,-22,5,CUT)
    supported_stair(v,-23,24,-23,7,-22,-32,5,IVORY)
    v.box(-5,1,29,5,5,46,AIR)
    v.goal('surface gallery gate',0,1,44)
    v.goal('upper headframe',0,1,23)
    v.goal('payroll chamber',-26,-11,6)
    v.goal('sorting gallery',23,-11,0)
    v.goal('assessor chamber',26,-21,-7)
    v.goal('crystal exchange',-27,-21,0)
    v.goal('deep service landing',-23,-31,7)
    v.goal('miners memorial',-8,-31,-14)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
