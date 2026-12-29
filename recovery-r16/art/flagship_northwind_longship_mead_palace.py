"""Northwind Longship Mead Palace: large northern timber palace in the
silhouette of an upturned carved longship, inhabited feast hall and cellar."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_northwind_longship_mead_palace'
CHESTS={
 (-26,1,-7):('Northwind feast provision reserve',[(4,'bread',4),(13,'apple',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The shipwright tools',[(4,'iron_ingot',4),(13,'stick',5),(22,'spyglass',1)]),
 (0,15,4):('The high jarl saga',[(4,'book',3),(13,'gold_ingot',4),(22,'enchanted_book',1)]),
 (5,-7,-13):('The hidden northwind oath',[(4,'echo_shard',2),(13,'gold_ingot',3),(22,'enchanted_book',1)])
}
def northwind_longship_mead_palace():
    v=Voxels(radius=65,low=-12,high=69)
    # Large vessel-shaped hall, bowed rails, curved timber hull, carved
    # prow and stern; grounded stone footings and promenades.
    for x in range(-48,49):
        r=max(3,round(16*(1-(abs(x)/49)**2)**.7))
        for y in range(-2,1):v.box(x,y,-r,x,y,r,MOSS if y<0 else CUT)
        for y in range(1,17):
            rr=max(2,r-2+(y//8))
            v.box(x,y,-rr,x,y,-rr+2,LOG);v.box(x,y,rr-2,x,y,rr,LOG)
            v.box(x,y,-rr+3,x,y,rr-3,AIR)
        v.box(x,17,-r-1,x,17,r+1,SLATE)
        for z in (-r,r):
            if x%4==0:pillar(v,x,z,1,16,LOG,COPPER)
            if x%6==0:v.box(x-1,6,z-1,x+1,11,z+1,ICE)
            if x%8==0:v.box(x-1,5,z-2,x+1,5,z+2,CUT)
    # High upturned hull roof follows the longship curve, striped shingles
    # and exposed keel rib running lengthwise.
    for x in range(-48,49):
        w=max(2,round(17*(1-(abs(x)/49)**2)**.7))
        for z in range(-w,w+1):
            y=18+round(10*(1-abs(z)/max(1,w)))+round(7*(abs(x)/49)**3)
            v.box(x,y-4,z,x,y,z,SLATE if x%5 else WOOD)
        y=28+round(7*(abs(x)/49)**3)
        v.box(x,y,0,x,y+1,0,LOG)
    # Dragon-head prow and curling stern, ornament attached to ship roof.
    for side in (-1,1):
        v.line((side*45,30,0),(side*52,39,0),LOG,2)
        v.line((side*52,39,0),(side*54,45,0),WOOD,2)
        v.box(side*53-3,44,-2,side*53+3,47,2,LOG)
        v.box(side*56-2,44,-1,side*56+2,45,1,COPPER)
        for z in (-2,2):v.set(side*55,46,z,GOLD)
        v.line((side*52,45,0),(side*48,50,0),WOOD,1)
        v.set(side*48,51,0,GOLD)
    # A true central great hall with two occupied long-side galleries,
    # enormous timber columns, communal tables and throne.
    for x in range(-30,31,10):
        for z in (-9,9):pillar(v,x,z,1,16,LOG,COPPER)
    for x in (-26,-16,-6,6,16,26):
        v.box(x-3,1,-5,x+3,1,5,WOOD)
        for z in (-6,6):v.box(x-3,1,z,x+3,1,z,LOG)
        v.set(x,2,0,GOLD)
    v.box(-5,1,-13,5,1,-10,IVORY);v.box(-3,2,-13,3,4,-11,GOLD)
    # Distinct north workshop and south provision annex, angular practical
    # volumes with visible inset window panels.
    for side in (-1,1):
        cx=side*26
        v.box(cx-10,0,-13,cx+10,0,-4,CUT)
        v.box(cx-10,1,-13,cx+10,10,-4,WOOD)
        v.box(cx-9,1,-12,cx+9,9,-5,AIR)
        v.box(cx-4,1,-5,cx+4,6,-3,AIR)
        for x in (cx-8,cx,cx+8):
            pillar(v,x,-13,1,10,LOG,COPPER);v.box(x-2,4,-13,x+2,7,-13,ICE)
        for x in (cx-6,cx+5):
            v.box(x-2,1,-11,x+2,1,-9,WOOD);v.set(x,2,-10,BOOK if side<0 else COPPER)
    # Elevated jarl's gallery and bent stair with carved timber rail.
    v.box(-17,14,-10,17,14,10,WOOD)
    supported_stair(v,-15,11,-15,-7,0,14,3,CUT)
    for x in (-9,9):v.box(x-2,15,-8,x+2,15,-6,WOOD);v.set(x,16,-7,BOOK)
    for x in range(-14,15,4):v.set(x,15,10,GOLD)
    # Portal courtyard and exterior carved shields, arch supports.
    v.box(-7,0,13,7,0,30,CUT)
    v.box(-5,1,12,5,7,30,AIR)
    for x in (-8,8):pillar(v,x,16,1,12,LOG,COPPER)
    arch(v,0,1,17,6,11,2,LOG,GOLD);v.box(-4,1,15,4,8,30,AIR)
    for x in range(-36,37,8):
        r=max(3,round(16*(1-(abs(x)/49)**2)**.7))
        for z in (-r,r):
            for dx in (-2,-1,0,1,2):
                v.box(x+dx,9,z-1,x+dx,11,z+1,COPPER if abs(dx)<2 else GOLD)
            v.set(x,10,z,GOLD)
    # Hidden northwind oath chamber excavated beneath the hall.
    v.box(-11,-9,-20,11,-1,-5,STONE);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.set(6,1,0,WOOD)
    # Private raised saga-reading bay, seating and gilded side gallery.
    v.box(6,15,4,11,15,6,WOOD);v.set(9,16,5,BOOK)
    v.box(-10,15,-9,-8,16,-7,CUT)
    v.box(-8,15,7,-4,15,8,WOOD);v.set(-6,16,8,GOLD)
    v.goal('jarl saga reading corner',8,15,2)
    v.goal('ship hall approach',0,1,28);v.goal('west provision room',-26,1,-6);v.goal('east shipwright room',26,1,-6);v.goal('jarl upper gallery',0,15,2);v.goal('secret oath vault',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
