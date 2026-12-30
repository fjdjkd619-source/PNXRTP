"""P114: falcon signal courts, silk suspended bazaars, windcatcher arcades and barley inn."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
PATINA='oxidized_copper';BRONZE='cut_copper';RED='red_terracotta';CREAM='smooth_sandstone';SILK='red_wool';GOLDEN='yellow_wool'
def falcon(v):
    import flagship_steppe_falcon_caravan_belfry as m
    p=keep(v,m)
    # East route hall gains an upper map-reading lookout, contrasting
    # the existing west saddle register. Ground pier bearings stay exact.
    v.box(14,13,-5,26,13,9,WOOD);v.box(14,14,-5,26,15,9,AIR)
    supported_stair(v,15,7,15,2,8,13,1,CUT)
    v.box(15,13,2,17,13,2,CUT);v.box(15,14,2,17,16,2,AIR)
    supported_stair(v,15,7,15,2,8,13,1,CUT)
    v.box(21,14,-1,24,14,1,WOOD);v.set(22,15,0,BOOK)
    v.goal('Upper east falcon route lookout',20,14,2)
    # A bronze crown and contrasting sculptural feather vanes below
    # the existing falcon emblem make the wing silhouette less uniform.
    for side in (-1,1):
        for k in range(7):
            x=side*(7+k*2);y=40+round(k*.9)
            v.line((x,y,-5),(x+side*2,y-3,-7),BRONZE,1)
            v.set(x+side*2,y-3,-8,GOLD)
        v.line((side*3,40,-9),(side*5,42,-7),GOLD,1)
    v.box(-2,39,-12,2,40,-11,BRONZE);v.set(0,39,-13,GOLD)
    for cx,c in ((-20,RED),(20,PATINA)):
        for x in range(cx-4,cx+5):
            yy=24+round(5*(1-((x-cx)/4)**2));v.box(x,yy-1,8,x,yy,12,c);v.set(x,yy+1,12,IVORY)
        for x in (cx-4,cx+4):v.column(x,11,16,25,LOG)
    restore(v,p)

def silk(v):
    import flagship_steppe_silk_crown_bazaar as m
    p=keep(v,m)
    # A second meaningfully occupied hanging cloth inspection balcony
    # runs under the fabric roof. No new ground writing; tether to canopy.
    v.box(-16,11,-8,-7,11,2,WOOD);v.box(-15,12,-7,-7,15,1,AIR)
    for x,z in ((-15,-7),(-15,1),(-9,-7),(-9,1)):
        v.column(x,z,11,25,LOG)
        v.box(x-1,16,z-1,x+1,16,z+1,COPPER)
    for z in (-6,0):
        v.box(-15,12,z,-12,12,z+1,WOOD);v.set(-14,13,z,SILK if z<0 else GOLDEN)
    v.box(-9,11,-6,-6,11,-4,WOOD);v.box(-9,12,-6,-6,14,-4,AIR)
    v.goal('Upper silk merchant hanging inspection balcony',-11,12,-4)
    # Individual shallow tent-edge awnings and decorative crest stitches
    # on front and rear, never a copied full extra roof.
    for x in range(-20,21,5):
        for z in (-17,17):
            y=23+round(10*(1-(abs(x)/27)**.8))-round(4*(abs(z)/21)**1.4)
            for i in range(-2,3):v.column(x+i,z,y-3+abs(i)//2,y,CREAM if x%10 else GOLDEN)
            v.set(x,y-4,z,GOLD)
    for cx,cz,c in ((-19,-8,PATINA),(19,7,RED)):
        for x in range(cx-3,cx+4):
            y=12-abs(x-cx)//2;v.box(x,y-1,cz-2,x,y,cz+2,c);v.set(x,y+1,cz+2,GOLD)
        for x in (cx-3,cx+3):v.column(x,cz,7,11,LOG)
    restore(v,p)

def saffron(v):
    import flagship_saffron_windcatcher_palace as m
    p=keep(v,m)
    # Genuine north-facing scholars' garden loggia extends the east upper
    # library, carved roof arches frame views above the exact pools.
    v.box(22,6,-21,24,6,6,CUT);v.box(22,7,-21,24,10,6,AIR)
    for z in (-20,-13,-6,1,6):
        pillar(v,22,z,7,13,COLUMN,TEAL)
        v.line((22,6,z),(25,1,z),CREAM,1)
    for z in range(-22,8):
        y=13+round(3*(1-((z+7)/15)**2));v.box(21,y-1,z,24,y,z,PATINA);v.set(21,y+1,z,GOLD)
    v.box(23,7,-10,24,7,-8,WOOD);v.set(24,8,-9,BOOK)
    v.box(22,6,-7,29,6,-6,CUT);v.box(22,7,-7,29,9,-6,AIR)
    v.goal('Upper garden-facing royal scholars loggia',23,7,-15)
    # Different crown treatments make only two of four towers contrast:
    # the west front uses a low stepped wind vane, east rear a pointed cap.
    for cx,cz,base,h in ((-29,-25,38,44),(29,18,44,50)):
        for y in range(base,h+1):
            rr=max(1,round(6*((h-y)/max(1,h-base))**(.7 if cx<0 else 1.3)))
            v.octagon(cx,cz,y,y,rr,PATINA if cx<0 else TEAL,max(1,rr-2))
        v.column(cx,cz,base,h,GOLD)
        for dx in (-5,5):v.line((cx+dx,base-3,cz),(cx+dx//2,base+2,cz),CREAM,1)
    restore(v,p)

    for z in (-8,4):v.column(21,z,8,13,COLUMN)

def cloudbarley(v):
    import flagship_cloudbarley_pass as m
    p=keep(v,m)
    # Actual high inn overlooking terrace with connected gallery from
    # original private lodging; use the existing rocky shoulder for braces.
    v.box(-36,36,-24,-23,36,-14,CUT);v.box(-35,37,-24,-23,40,-15,AIR)
    for x in (-34,-29,-24):
        pillar(v,x,-14,37,43,LOG,IVORY)
        v.line((x,36,-14),(x,29,-17),LOG,1)
    for x in range(-37,-22):
        y=43+round(7*(1-((x+30)/7.5)**2));v.box(x,y-1,-17,x,y,-13,TEAL);v.set(x,y+1,-13,GOLD)
    v.box(-30,37,-16,-27,37,-15,WOOD);v.set(-29,38,-15,BOOK)
    v.box(-32,36,-24,-30,36,-16,CUT);v.box(-32,37,-24,-30,39,-16,AIR)
    v.goal('Upper barley pass inn sheltered cliff lookout',-31,37,-18)
    # The lower lane's roofscape gains varied individual gables and
    # window-bay supports rather than extra repeated houses.
    for cx,z,h,c in ((-39,24,13,TEAL),(-21,25,11,COPPER)):
        for x in range(cx-5,cx+6):
            y=h+round(4*(1-((x-cx)/5)**2));v.box(x,y-1,z+2,x,y,z+6,c)
            v.set(x,y+1,z+6,IVORY)
        for x in (cx-5,cx+5):v.line((x,5,z+4),(x,h,z+4),LOG,1)
    restore(v,p)
