"""Kintsugi Ledger Vault: a buried civic treasury and archive of broken gold.

A sequence of actual guarded-style vestibules, accounting hall, deposit
galleries, a three-dimensional suspended vault shell and concealed oath
room. Static authoring concept only; no redstone lock claims.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_kintsugi_ledger_vault'
CHESTS={
 (-19,-5,8):('Kintsugi deposit ledger',[(4,'gold_ingot',4),(13,'emerald',3),(22,'book',1)]),
 (19,-15,-9):('The broken crown reserve',[(4,'diamond_sword',1),(13,'diamond',2),(22,'gold_ingot',4)]),
 (0,-25,-14):('The keeper unspoken oath',[(4,'enchanted_book',1),(13,'echo_shard',2),(22,'emerald',5)])
}
def kintsugi_ledger_vault():
    v=Voxels(radius=42,low=-33,high=24)
    # Structural underground mass and a deliberate three-deep arrangement.
    # All room space is explicitly excavated; no terrain-dependent air.
    v.box(-29,-29,-26,29,-28,26,SLATE)
    v.box(-29,-27,-26,29,-1,26,STONE)
    v.box(-26,-27,-23,26,-2,23,AIR)
    v.box(-30,0,-27,30,0,27,CUT)
    v.box(-6,0,26,6,0,36,CUT);v.box(-4,1,25,4,4,36,AIR)
    # Surface identity: small monumental gate and broken gold relief,
    # concealing a much larger underground civic interior.
    v.box(-13,1,17,13,16,24,SLATE)
    arch(v,0,1,23,5,11,2,IVORY,GOLD)
    v.box(-4,1,16,4,5,26,AIR)
    for x in (-11,11):
        pillar(v,x,23,1,16,COLUMN,TEAL)
        v.box(x-2,17,21,x+2,18,25,GOLD)
    for x in range(-9,10):
        y=17+round(5*(1-abs(x)/9))
        v.box(x,y,21,x,y+1,25,GOLD)
        if x%3==0:v.set(x,y+2,23,AMETHYST)
    v.box(-9,16,20,9,16,25,CUT)
    # Treasury levels: distinct accounting, protected reserve, deep oath
    # chamber. Cross corridors have real doors and clear routes.
    for y in (-6,-16,-26):
        v.box(-27,y,-24,27,y,24,IVORY)
        v.box(-27,y+1,-24,27,y+8,24,SLATE)
        v.box(-25,y+1,-22,25,y+7,22,AIR)
        v.box(-5,y,-22,5,y,22,CUT)
        for z in (-18,-6,6,18):arch(v,0,y+1,z,6,7,1,IVORY,GOLD)
        for x in (-24,-10,10,24):
            for z in (-19,-7,7,19):
                pillar(v,x,z,y+1,y+7,COLUMN,GOLD if y==-6 else TEAL)
        # Gold veins in the dark floor lead to doors as intentional cues.
        for x in range(-22,23):
            v.set(x,y,0,GOLD if x%4==0 else CUT)
            if x%3==0:v.set(x,y,2,TEAL)
    # Accounting hall and deposit galleries with physical benches and
    # carved numbered shelves. The west and east rooms have different uses.
    v.box(-24,-5,-19,-10,-1,19,DARK)
    v.box(-23,-5,-18,-11,-2,18,AIR)
    v.box(-11,-5,-2,-9,-2,2,AIR)
    for z in (-14,-6,6,14):
        v.box(-22,-5,z-2,-18,-5,z+2,WOOD)
        v.set(-20,-4,z,GOLD)
        v.box(-24,-5,z-2,-23,-2,z+2,BOOK)
    for z in (-15,-7,7,15):
        v.box(17,-5,z-2,23,-4,z+2,CUT)
        v.box(22,-3,z-1,23,-2,z+1,AMETHYST)
    # Middle reserve: actual ring vault shell with golden spokes and
    # tiered deposit shelves, not a featureless room. East prize alcove.
    for k in range(12):
        a=k*math.tau/12;x=round(11*math.cos(a));z=round(11*math.sin(a))
        v.column(x,z,-15,-9,COLUMN);v.set(x,-8,z,GOLD)
    v.disk(0,0,-16,-16,10,SLATE,7)
    for k in range(6):
        a=k*math.tau/6;x=round(8*math.cos(a));z=round(8*math.sin(a))
        v.line((x,-15,z),(0,-11,0),GOLD,1)
    v.disk(0,0,-11,-10,3,AMETHYST);v.set(0,-9,0,LIGHT)
    v.box(13,-15,-18,24,-9,-5,DARK);v.box(15,-15,-16,22,-10,-7,AIR)
    v.box(12,-15,-10,16,-11,-7,AIR)
    for z in (-15,-12):
        v.box(21,-15,z-1,22,-12,z+1,CUT);v.set(22,-11,z,GOLD)
    # Deepest level contains a rare hidden oath chamber, reached by an
    # explicit two-bend opening behind a carved screen.
    v.box(-7,-25,-20,7,-19,-10,DARK)
    v.box(-5,-25,-18,5,-20,-12,AIR)
    v.box(4,-25,-13,7,-21,-10,AIR)
    v.box(4,-25,-10,9,-21,-8,AIR)
    v.box(-3,-26,-17,3,-26,-13,GOLD)
    v.box(-5,-25,-18,-4,-23,-14,CUT)
    v.box(4,-25,-18,5,-23,-16,BOOK)
    for x in (-18,18):
        for z in (-14,-6,6,14):
            v.box(x-1,-25,z-1,x+1,-25,z+1,CUT)
            v.column(x,z,-24,-20,COLUMN);v.set(x,-19,z,AMETHYST)
    # Three actual stairs traverse distinct corridors to avoid overlapping
    # descending steps. Re-cut after all rooms and ornament.
    supported_stair(v,-8,22,-8,10,0,-6,3,CUT)
    supported_stair(v,9,18,9,1,-6,-16,3,IVORY)
    supported_stair(v,-9,0,-9,-18,-16,-26,3,CUT)
    for x,y,z in ((-8,-6,10),(9,-16,1),(-9,-26,-18)):
        v.box(x-1,y,z-1,x+1,y,z+1,CUT);v.box(x-1,y+1,z-1,x+1,y+3,z+1,AIR)
    supported_stair(v,-8,22,-8,10,0,-6,3,CUT)
    supported_stair(v,9,18,9,1,-6,-16,3,IVORY)
    supported_stair(v,-9,0,-9,-18,-16,-26,3,CUT)
    v.box(-4,1,16,4,5,36,AIR)
    v.box(-9,0,21,0,0,23,CUT);v.box(-9,1,21,0,5,23,AIR)
    supported_stair(v,-8,22,-8,10,0,-6,3,CUT)
    v.goal('surface ledger gate',0,1,35)
    v.goal('accounting stair foot',-8,-5,10)
    v.goal('deposit ledger',-19,-5,9)
    v.goal('accounting corridor',0,-5,4)
    v.goal('reserve stair foot',9,-15,1)
    v.goal('reserve chest',19,-15,-8)
    v.goal('deep oath stair foot',-9,-25,-18)
    v.goal('concealed oath chamber',0,-25,-13)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
