"""P115: icekeeper gallery, upper feast circle, moon garden and rose herbarium."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
FROST='packed_ice';DEEP='blue_ice';SNOW='snow_block';ROSE='pink_terracotta';CHERRY='cherry_planks';GLASSROSE='pink_stained_glass';PATINA='oxidized_copper';REDWOOD='mangrove_planks'
def blueglass(v):
    import flagship_blueglass_icehouse as m
    p=keep(v,m)
    # Upper temperature ledger floor opens into a sculpted exterior ice
    # inspection veranda above the north-facing forecourt.
    v.box(-16,7,-11,0,7,-5,CUT);v.box(-15,8,-11,-1,11,-6,AIR)
    for x in (-15,-10,-5):
        pillar(v,x,-5,8,14,COLUMN,DEEP)
        v.line((x,7,-5),(x,2,-8),IVORY,1)
    for x in range(-17,2):
        y=14+round(5*(1-((x+8)/9.5)**2));v.box(x,y-1,-7,x,y,-4,FROST if x%3 else DEEP);v.set(x,y+1,-4,SNOW)
    v.box(-7,8,-7,-5,8,-6,WOOD);v.set(-6,9,-6,BOOK)
    v.box(-11,7,-13,-10,7,-10,CUT);v.box(-11,8,-13,-10,10,-10,AIR)
    v.goal('Upper winter icekeeper specimen lookout',-10,8,-7)
    # Roofline dormers articulate the long building, contrasting two icy
    # curved gables without touching the actual underground guardian rooms.
    for cx,h in ((-15,25),(13,23)):
        for x in range(cx-5,cx+6):
            yy=h-abs(x-cx);v.box(x,yy-1,-18,x,yy,-10,DEEP);v.set(x,yy+1,-18,SNOW)
        for x in (cx-5,cx+5):v.line((x,10,-17),(x,h-4,-17),COLUMN,1)
    restore(v,p)

def feast(v):
    import flagship_hearthroot_feast_hall as m
    p=keep(v,m)
    # Raised feast balcony extends in a crescent around cauldron's side,
    # furnishing actual upper dining alcoves without blocking ground aisle.
    for t in range(0,181,4):
        a=math.radians(t);x=round(13*math.cos(a));z=-5-round(10*math.sin(a))
        v.disk(x,z,9,9,2,WOOD);v.disk(x,z,10,12,1,AIR)
        if t%20==0:
            v.set(x,10,z-1,COPPER);v.line((x,9,z),(round(x*.8),5,z),LOG,1)
    v.box(-2,9,-15,2,9,-12,CUT);v.box(-2,10,-15,2,12,-12,AIR)
    v.box(-11,10,-12,-9,10,-11,WOOD);v.set(-10,11,-12,BOOK)
    v.goal('Raised hearthroot feast crescent musicians table',-10,10,-10)
    # The giant cauldron's arms and rim become visibly different carved
    # forged handles with warm copper/gold inset, no new fluid/actor logic.
    for side in (-1,1):
        for i in range(7):
            x=side*(11+i);y=23+round(5*math.sin(i*math.pi/6));z=-5
            v.box(x-1,y-1,z-1,x+1,y+1,z+1,COPPER)
            if i%2==0:v.set(x,y+2,z,GOLD)
        v.line((side*17,23,-5),(side*13,18,-5),SLATE,1)
    for cx,z in ((-23,13),(23,13)):
        for x in range(cx-4,cx+5):
            y=12+round(4*(1-((x-cx)/4)**2));v.box(x,y-1,z-2,x,y,z+2,WOOD);v.set(x,y+1,z+2,IVORY)
        for x in (cx-4,cx+4):v.column(x,z,6,12,LOG)
    restore(v,p)

def petalmoon(v):
    import flagship_petalmoon_tea_pavilion as m
    p=keep(v,m)
    # Actual elevated eastern reading alcove opens onto a tiny private
    # crescent flower balcony, matching the existing intimate proportions.
    v.box(20,8,-8,27,8,-3,CHERRY);v.box(20,9,-8,27,12,-3,AIR)
    for x in (20,24,27):
        pillar(v,x,-3,9,14,LOG,IVORY)
        v.line((x,8,-3),(x,4,-5),LOG,1)
    for x in range(19,29):
        y=14+round(4*(1-((x-23.5)/5)**2));v.box(x,y-1,-5,x,y,-2,ROSE);v.set(x,y+1,-2,CHERRY)
    v.box(25,9,-5,27,9,-4,WOOD);v.set(26,10,-4,BOOK)
    v.box(22,8,-8,24,8,-6,CHERRY);v.box(22,9,-8,24,11,-6,AIR)
    v.goal('Private elevated blossom reading balcony',23,9,-5)
    # Curved blossom ornaments on front and rear gables, with distinct
    # pastel roof ribs and real shaded tea-room windows, not giant towers.
    for z in (-11,11):
        for cx in (-9,9):
            for i in range(-3,4):
                y=15+round(2*(1-abs(i)/3));v.box(cx+i,y-1,z,cx+i,y,z,CHERRY);v.set(cx+i,y+1,z,ROSE)
            for x in (cx-3,cx+3):v.line((x,9,z),(x,15,z),LOG,1)
    restore(v,p)

def roseglass(v):
    import flagship_roseglass_herbal_cloister as m
    p=keep(v,m)
    # A true upper glazed rose herbarium side promenade provides garden
    # viewing in the existing pastel architecture, new raised planters.
    v.box(9,9,-17,16,9,-6,CUT);v.box(9,10,-17,16,13,-6,AIR)
    for z in (-16,-11,-6):
        pillar(v,16,z,10,16,COLUMN,ROSE)
        v.line((16,9,z),(14,4,z),IVORY,1)
    for z in range(-18,-5):
        y=16+round(4*(1-((z+12)/6)**2));v.box(13,y-1,z,17,y,z,GLASSROSE);v.set(17,y+1,z,CHERRY)
    v.box(14,10,-14,16,10,-12,GARDEN);v.set(15,11,-13,'cherry_leaves')
    v.box(8,9,-8,11,9,-7,CUT);v.box(8,10,-8,11,12,-7,AIR)
    v.goal('Upper herbarium rose propagation veranda',12,10,-9)
    # Different carved apothecary/guest wing gables with white floral
    # relief and warm pastel shades, no changes to pond/cellar/terrain.
    for cx,z,h,c in ((-23,16,18,ROSE),(23,16,21,REDWOOD)):
        for x in range(cx-5,cx+6):
            y=h-abs(x-cx);v.box(x,y-1,z-2,x,y,z+2,c);v.set(x,y+1,z+2,IVORY)
        for x in (cx-5,cx+5):v.line((x,8,z+1),(x,h-4,z+1),COLUMN,1)
    restore(v,p)
