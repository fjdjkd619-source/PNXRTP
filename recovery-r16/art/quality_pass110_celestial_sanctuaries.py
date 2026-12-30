"""P110: hanging reliquary, sculpted hand precinct, crater terraces and cliff cloister."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
BRONZE='cut_copper';PATINA='oxidized_copper';LILAC='purple_terracotta';ONYX='polished_blackstone_bricks'
def reliquary(v):
    import flagship_aureate_reliquary as m
    p=keep(v,m)
    # The suspended west pod receives a high outer pilgrim promenade,
    # attached beneath its existing dome, distinct carved loggia bays.
    v.box(-31,24,7,-16,24,13,CUT);v.box(-30,25,7,-16,29,12,AIR)
    for x in (-30,-24,-18):
        pillar(v,x,13,25,33,COLUMN,TEAL)
        v.line((x,24,13),(x+3,17,9),IVORY,1)
    for x in range(-32,-15):
        y=33+round(4*(1-((x+24)/8)**2));v.box(x,y-1,11,x,y,14,TEAL);v.set(x,y+1,14,GOLD)
    v.box(-26,25,11,-22,25,12,WOOD);v.set(-24,26,12,BOOK)
    v.box(-18,24,5,-16,24,9,CUT);v.box(-18,25,5,-16,27,9,AIR)
    v.goal('West suspended saint promenade',-22,25,9)
    # Contrast the two major side elevations with deeper stone crown ribs,
    # light recessed lancets, and suspended arc braces.
    for z in (-11,11):
        for side in (-1,1):
            x=side*8
            v.line((x,27,z),(x,43,z),COLUMN,1)
            v.line((x,43,z),(side*5,51,z),IVORY,1)
            for y in (30,36,42):v.box(x-1,y,z-1,x+1,y+1,z+1,BRONZE)
    restore(v,p)

def fivefold(v):
    import flagship_fivefold_hand_sanctuary as m
    p=keep(v,m)
    # Give the bare circular ground real ritual precinct architecture:
    # two visibly unequal cloisters on the rear, with worship benches,
    # flower courts and access from the existing wrist aisle.
    for cx,cz,h,r in ((-24,-16,15,7),(24,-13,12,6)):
        v.octagon(cx,cz,0,0,r,CUT)
        v.octagon(cx,cz,1,6,r,IVORY,r-2)
        v.octagon(cx,cz,1,5,r-3,AIR)
        v.box(cx-2,1,cz+r-2,cx+2,4,cz+r,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a));pillar(v,x,z,1,8,COLUMN,GOLD)
        for y in range(8,h+1):
            rr=max(1,round(r*((h-y)/max(1,h-8))**(.7 if cx<0 else 1.2)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else BRONZE,max(1,rr-2))
        v.column(cx,cz,7,h,IVORY)
        v.box(cx-r,8,cz,cx+r,8,cz,BRONZE)
        v.box(cx-3,1,cz-2,cx+3,1,cz-1,WOOD);v.set(cx,2,cz-2,BOOK)
        v.box(cx-2,0,cz+r-1,cx+2,0,1,CUT);v.box(cx-2,1,cz+r,cx+2,3,1,AIR)
        v.box(min(cx,0),0,-1,max(cx,0),0,1,CUT);v.box(min(cx,0),1,-1,max(cx,0),3,1,AIR)
        v.goal('West fivefold mason memorial cloister' if cx<0 else 'East hand votive courtyard',cx,1,cz+1)
    # Sculpted wrist detailing and a band around the palm become legible
    # at distance through recessed-looking blue/bronze courses.
    for y in (7,12,17):
        r=12+round(y*.27)
        v.octagon(0,-7,y,y,r,BRONZE if y%2 else TEAL,r-1)
        for t in range(0,360,45):
            a=math.radians(t);x=round(r*math.cos(a));z=-7+round(r*math.sin(a));v.set(x,y+1,z,GOLD)
    for side in (-1,1):
        for i in range(8):
            x=side*(8+i);y=28+round(i*.65);z=-5+round((x/17)**2*6)
            v.box(x,y,z+1,x,y+1,z+2,BRONZE if i%2 else TEAL)
    restore(v,p)

def starfall(v):
    import flagship_starfall_shard_sanctuary as m
    p=keep(v,m)
    # A true upper measurement loggia extends on the eastern crater ridge,
    # without placing foundation or removing even one contained water cell.
    v.box(12,12,6,25,12,12,CUT);v.box(13,13,6,24,16,11,AIR)
    for x in (13,19,24):
        pillar(v,x,11,13,19,COLUMN,AMETHYST)
        v.line((x,12,11),(x,7,8),IVORY,1)
    for x in range(12,26):
        y=19+round(5*(1-((x-19)/7)**2));v.box(x,y-1,9,x,y,12,LILAC);v.set(x,y+1,12,IVORY)
    v.box(20,13,10,23,13,11,WOOD);v.set(21,14,11,BOOK)
    v.box(12,12,4,14,12,7,CUT);v.box(12,13,4,14,15,7,AIR)
    v.goal('Upper celestial ridge measurement loggia',18,13,8)
    # Keep meteor as an irregular sculpture; add a segmented stone halo
    # anchored to four existing support towers, visually separated from
    # crystal core with pale and black contrasting facets.
    for t in range(0,360,4):
        a=math.radians(t);x=round(13*math.cos(a));z=round(13*math.sin(a));y=18+round(2*math.sin(a*2))
        v.box(x-1,y,z-1,x+1,y+1,z+1,IVORY if t%12 else AMETHYST)
    for x,z in ((10,0),(-10,0),(0,10),(0,-10)):
        v.line((x,8,z),(round(x*1.3),18,round(z*1.3)),ONYX,1)
        v.line((round(x*1.3),18,round(z*1.3)),(round(x*.8),21,round(z*.8)),AMETHYST,1)
    restore(v,p)

def moonrift(v):
    import flagship_moonrift_cliff_sanctuary as m
    p=keep(v,m)
    # High ridge's two unlike chapels gain actual covered upper cliff walk,
    # preserving the cliff, water gardens and low sanctuary entrances.
    for x in range(3,21):
        y=37+round((x-3)/17);z=38
        v.box(x,y,z-1,x,y,z+1,CUT);v.box(x,y+1,z-1,x,y+3,z+1,AIR)
        if x%4==0:
            for dz in (-2,2):
                pillar(v,x,z+dz,y+1,y+5,COLUMN,GOLD)
                v.line((x,y,z+dz),(x,y-6,z+dz),IVORY,1)
        v.box(x,y+6,z-2,x,y+6,z+2,TEAL if x<12 else PATINA)
    v.box(3,37,35,5,37,38,CUT);v.box(3,38,35,5,40,38,AIR)
    v.box(18,38,34,20,38,38,CUT);v.box(18,39,34,20,41,38,AIR)
    v.goal('Covered high ridge scripture crossing',12,39,38)
    # Carved stone buttresses follow the cliff wall behind the lower nave,
    # not a featureless slab: frame existing upper rooms without changing rock.
    for x in (-14,-9,-5,13,22,27):
        for z in (29,40):
            v.line((x,24,z),(x,34,z),COLUMN,1)
            v.box(x-1,29,z-1,x+1,30,z+1,BRONZE)
            v.box(x-1,33,z-1,x+1,34,z+1,IVORY)
    restore(v,p)
