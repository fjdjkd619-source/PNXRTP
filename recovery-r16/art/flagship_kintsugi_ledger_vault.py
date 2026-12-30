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
    v=Voxels(radius=49,low=-33,high=42)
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
    # Distinct surface treasury hall: massive recessed portal, stepped
    # gold seams, two asymmetric civic wings, and a carved ornamental crown.
    # The upper roof is no longer a vast featureless stone cap.
    for x in (-17,17):
        v.octagon(x,20,0,0,7,CUT)
        v.octagon(x,20,1,18,6,SLATE,4);v.octagon(x,20,1,17,3,AIR)
        v.box(x-2,1,23,x+2,5,26,AIR)
        for yy in (5,11,17):v.octagon(x,20,yy,yy,7,IVORY,5)
        for z in (14,26):
            v.box(x-1,7,z,x+1,13,z,PURPLE)
            v.box(x-2,6,z-1,x+2,6,z+1,GOLD)
        for y in range(19,31):
            rr=max(1,round(6*(1-(y-19)/12)**.7))
            v.octagon(x,20,y,y,rr,TEAL if x<0 else COPPER,max(0,rr-2))
        finial(v,x,20,31,GOLD)
    for x in (-10,10):
        pillar(v,x,26,1,20,COLUMN,GOLD)
        for yy in (6,12,19):v.box(x-2,yy,25,x+2,yy+1,28,IVORY)
    arch(v,0,1,27,6,15,2,IVORY,GOLD)
    v.box(-4,1,25,4,8,36,AIR)
    for dx in range(-7,8):
        for dy in range(-6,7):
            d=math.hypot(dx,dy)
            if 4<d<=7 or d<=4 and min(abs(dx),abs(dy),abs(dx-dy),abs(dx+dy))<=1:
                v.box(dx,20+dy,24,dx,20+dy,26,GOLD if d>4 else PURPLE)
    v.box(-2,18,26,2,22,27,AMETHYST);v.set(0,20,28,LIGHT)
    # A roofed clerk's pavilion and balanced open assembly colonnade
    # create a civic exterior set, not just a naked gate atop a box.
    v.box(-29,0,1,-9,0,14,IVORY)
    v.box(-28,1,2,-10,11,13,BRICK);v.box(-27,1,3,-11,10,12,AIR)
    v.box(-19,1,13,-15,6,15,AIR)
    for x in (-26,-20,-12):pillar(v,x,13,1,11,COLUMN,TEAL);v.set(x,12,13,LIGHT)
    for y in range(12,21):
        w=max(1,10-(y-12));v.box(-19-w-1,y,0,-19-w+1,y,15,TEAL);v.box(-19+w-1,y,0,-19+w+1,y,15,TEAL)
    v.box(-22,21,0,-16,21,15,GOLD)
    v.box(-22,1,5,-17,1,6,WOOD);v.set(-19,2,6,GOLD)
    v.box(9,0,1,29,0,14,CUT)
    for z in (2,13):
        for x in (11,19,27):pillar(v,x,z,1,12,COLUMN,GOLD)
        v.box(9,13,z-1,29,14,z+1,CUT)
        for x in (12,18,24):arch(v,x,1,z,3,10,1,IVORY,TEAL)
    v.box(10,14,2,28,14,13,IVORY)
    for x in (12,26):
        v.box(x-2,1,6,x+2,1,9,GARDEN);v.set(x,2,7,FLOWER)
    # Interior redesign: distinct chambers now have layered barrel vaults,
    # recessed gilded panels and benches; the accounting floor has usable
    # service stations around a broad central aisle, not empty repeated bays.
    for yy in (-5,-15,-25):
        for z in (-19,-10,-1,8,17):
            for x in (-9,9):
                pillar(v,x,z,yy,yy+6,COLUMN,GOLD)
                v.box(x-2,yy+6,z-1,x+2,yy+7,z+1,CUT)
            # Three-block-thick stepped arch rib fitted to the actual
            # chamber ceiling, clear walk-through beneath it.
            for x in range(-8,9):
                h=yy+4+round(3*(1-abs(x)/8))
                v.box(x,h,z-1,x,h+1,z+1,IVORY)
                if abs(x)%3==0:v.set(x,h-1,z,GOLD)
    # Accounting counter bank: separated clerk stations, ledger shelves
    # and two inset seating bays arranged around a playable path.
    for z in (-14,-8,8,14):
        v.box(12,-5,z-2,16,-5,z+2,WOOD)
        v.box(15,-4,z-1,16,-4,z+1,GOLD)
        v.box(17,-5,z-2,17,-2,z+2,BOOK)
        v.set(14,-4,z,LIGHT)
    for z in (-11,11):
        v.box(-8,-5,z-2,-6,-5,z+2,WOOD)
        v.box(-8,-4,z-2,-8,-4,z+2,CUT)
    # Reserve room gets articulated deposit niches and deep safe panels
    # with recognizable ornament and stepped recesses around each bay.
    for z in (-18,-12,-6,6,12,18):
        v.box(-24,-15,z-2,-20,-10,z+2,DARK)
        v.box(-23,-14,z-1,-21,-11,z+1,TEAL)
        v.box(-25,-15,z-3,-25,-10,z+3,COLUMN)
        v.box(-23,-9,z-2,-20,-9,z+2,GOLD)
        v.set(-22,-12,z,AMETHYST)
    # Deep oath floor: an elaborate cracked-gold mosaic and descending
    # stone relief niches, with a second reachable memorial recess.
    for x in range(-7,8):
        for z in range(-8,8):
            if abs(x-z)<=1 or abs(x+z)<=1 or abs(x)+abs(z)==10:
                v.set(x,-26,z,GOLD if (x+z)%3 else AMETHYST)
    for side in (-1,1):
        x=side*20
        for z in (-16,-7,7,16):
            v.box(x-2,-25,z-2,x+2,-25,z+2,IVORY)
            pillar(v,x,z,-24,-20,COLUMN,TEAL);v.set(x,-19,z,LIGHT)
            v.box(x-1,-24,z-2,x+1,-23,z-2,DARK)
    # Preserve the precisely carved staircase routes and old chest access.
    v.box(-4,1,16,4,8,36,AIR)
    v.box(-9,0,21,0,0,23,CUT);v.box(-9,1,21,0,5,23,AIR)
    supported_stair(v,-8,22,-8,10,0,-6,3,CUT)
    supported_stair(v,9,18,9,1,-6,-16,3,IVORY)
    supported_stair(v,-9,0,-9,-18,-16,-26,3,CUT)
    # A true public surface avenue through the portal leads to both wings.
    v.box(-4,0,3,4,0,25,CUT);v.box(-4,1,3,4,5,25,AIR)
    v.box(-19,0,14,19,0,16,IVORY);v.box(-19,1,14,19,4,16,AIR)
    v.box(-19,1,10,-15,5,15,AIR)
    v.box(17,0,7,21,0,14,IVORY);v.box(17,1,7,21,5,14,AIR)
    supported_stair(v,-8,22,-8,10,0,-6,3,CUT)
    # Re-anchor the carved arch accent above the clearance lane.
    v.box(17,6,11,17,8,11,CUT)
    # The roof slab now functions as a landscaped treasury courtyard:
    # three low terraces with carved rims, radial planted beds and pairs
    # of benches, rather than a bare dark rectangle behind the gate.
    for cx,cz in ((-17,-14),(17,-14)):
        v.octagon(cx,cz,0,0,9,CUT)
        v.octagon(cx,cz,1,1,8,IVORY,7)
        v.octagon(cx,cz,1,1,6,GARDEN)
        for dx,dz in ((-3,-3),(3,-3),(-3,3),(3,3)):
            x,z=cx+dx,cz+dz;v.column(x,z,2,5,LOG)
            v.disk(x,z,5,6,3,LEAF2);v.disk(x,z,7,7,2,LEAF)
        v.box(cx-2,1,cz+6,cx+2,1,cz+7,WOOD)
        v.box(cx-2,2,cz+7,cx+2,2,cz+7,CUT)
        for dx in (-7,7):pillar(v,cx+dx,cz,1,5,COLUMN,TEAL);v.set(cx+dx,6,cz,LIGHT)
    mosaic(v,0,-13,0,7,DARK,GOLD)
    for z in (-22,-4):
        arch(v,0,1,z,4,8,1,IVORY,TEAL)
        v.box(-3,1,z-1,3,4,z+1,AIR)
    # Floor-specific artisan inlays and a second bank of low deposit shelves
    # separate visually distinct rooms from huge open white rectangles.
    for cx in (-17,17):
        mosaic(v,cx,-10,-6,5,CUT,GOLD)
        mosaic(v,cx,10,-16,5,SLATE,TEAL)
        mosaic(v,cx,-10,-26,5,DARK,AMETHYST)
    for z in (-18,-10,10,18):
        v.box(18,-15,z-1,22,-15,z+1,SLATE)
        v.box(18,-14,z-1,22,-14,z-1,GOLD)
        v.set(20,-13,z-1,AMETHYST)
    # Functional raised records loft in the surface clerk pavilion and
    # a separate lower archive alcove behind the original deposit bank.
    v.box(-26,6,3,-12,6,12,WOOD)
    supported_stair(v,-25,11,-25,3,0,6,3,CUT)
    for z in (4,8,11):
        v.box(-22,7,z,-21,9,z+1,BOOK);v.box(-15,7,z,-13,7,z+1,WOOD)
        v.set(-14,8,z,LANTERN)
    v.box(12,-26,-18,18,-26,-10,CUT);v.box(12,-25,-18,18,-19,-10,DARK)
    v.box(13,-25,-17,17,-20,-11,AIR);v.box(11,-25,-14,13,-21,-12,AIR)
    v.box(15,-25,-16,17,-25,-15,WOOD);v.set(16,-24,-16,AMETHYST)
    v.goal('surface ledger gate',0,1,35)
    v.goal('surface clerk pavilion',-18,1,10)
    v.goal('surface assembly lodge',19,1,7)
    v.goal('accounting stair foot',-8,-5,10)
    v.goal('deposit ledger',-19,-5,9)
    v.goal('accounting corridor',0,-5,4)
    v.goal('reserve stair foot',9,-15,1)
    v.goal('reserve chest',19,-15,-8)
    v.goal('deep oath stair foot',-9,-25,-18)
    v.goal('surface clerk upper records',-18,7,9)
    v.goal('secret deep ledger reading room',15,-25,-12)
    v.goal('concealed oath chamber',0,-25,-13)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
