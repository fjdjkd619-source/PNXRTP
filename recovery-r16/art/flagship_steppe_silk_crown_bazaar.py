"""Steppe Silk Crown Bazaar: monumental striped fabric-inspired tensile canopy over caravan stalls.
Dry natural candidate with sparse clustered posts and narrow authored walkways, no terrain slab."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_steppe_silk_crown_bazaar"
CHESTS={
(-19,2,7):("Silk Crown west cloth merchant",[(4,"string",4),(13,"emerald",2),(22,"enchanted_book",1)]),
(19,2,7):("Silk Crown east spice merchant",[(4,"gold_ingot",3),(13,"bread",2),(22,"enchanted_book",1)]),
(0,12,-4):("Silk Crown guild ledger",[(4,"paper",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(0,1,-17):("Silk Crown concealed dye cabinet",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def steppe_silk_crown_bazaar():
    v=Voxels(radius=65,low=-3,high=87)
    # sparse local pier footings and narrow paths; no full courtyard floor or ground levelling
    for x,z in ((-24,-13),(-24,13),(24,-13),(24,13),(-8,-20),(8,-20),(-8,20),(8,20)):
        v.box(x-1,0,z-1,x+1,1,z+1,STONE)
        h=20 if abs(x)>20 else 27
        pillar(v,x,z,2,h,LOG,IVORY)
        for y in (5,12,18):
            v.box(x-1,y,z-1,x+1,y,z+1,COPPER)
        finial(v,x,z,h+1,GOLD)
    v.box(0,0,-23,0,0,23,CUT)
    v.box(-21,0,7,21,0,7,WOOD)
    v.box(-11,0,-13,11,0,-13,WOOD)
    # huge flowing striped canopy, catenary curves attach to real pillars and ridge
    for z in range(-20,21):
        for x in range(-26,27):
            if (abs(x)/27)**2+(abs(z)/22)**2>1.2:continue
            y=23+round(10*(1-(abs(x)/27)**.8))-round(4*(abs(z)/21)**1.4)
            # panels intentionally alternate woven ochre/crimson/cream textile motifs
            mat=('red_wool' if (x+z//4)%9<4 else 'yellow_wool' if (x+z//4)%9<7 else 'white_wool')
            v.set(x,y,z,mat)
            v.set(x,y-1,z,mat)
            if x%6==0:v.set(x,y+1,z,LOG)
    for x in (-24,24):
        for z in (-13,13):
            v.column(x,z,20,27,LOG)
    for x in (-8,8):
        for z in (-20,20):v.column(x,z,23,30,LOG)
    # Embroidered scalloped valance and hanging textile patterns, all tied to the canopy.
    for x in range(-22,23,4):
        for side in (-1,1):
            z=side*17
            y=23+round(10*(1-(abs(x)/27)**.8))-round(4*(abs(z)/21)**1.4)
            v.box(x-1,y-3,z-1,x+1,y-1,z+1,'red_wool' if x%8==0 else 'yellow_wool')
            v.set(x,y-4,z,GOLD)
    for z in range(-14,15,4):
        for side in (-1,1):
            x=side*24
            y=23+round(10*(1-(abs(x)/27)**.8))-round(4*(abs(z)/21)**1.4)
            v.box(x,y-3,z-1,x,y-1,z+1,'white_wool' if z%8==0 else 'red_wool')
            v.set(x,y-4,z,GOLD)
    # central elegant crown ridge and ceremonial lantern suspended from the tent structure
    for z in range(-18,19):
        y=33-round(4*(abs(z)/19)**1.4)
        v.box(-1,y,z,1,y+1,z,COPPER)
        if z%4==0:v.set(0,y+2,z,GOLD)
    for cx,cz in ((-12,0),(12,0),(0,-11),(0,11)):
        y=29 if cx else 31
        v.column(cx,cz,16,y,LOG)
        v.octagon(cx,cz,17,17,2,COPPER)
        v.octagon(cx,cz,18,21,2,'orange_stained_glass',1)
        v.set(cx,19,cz,LIGHT);v.octagon(cx,cz,22,22,2,CUT)
    # six individually styled trade kiosks; raised narrow floors and thin feet
    for i,(cx,cz,mat) in enumerate(((-19,7,'red_wool'),(19,7,'yellow_wool'),(-19,-8,TEAL),(19,-8,BRICK),(-9,17,COPPER),(9,17,BLUE))):
        for dx in (-3,3):
            for dz in (-2,2):
                v.set(cx+dx,0,cz+dz,CUT);pillar(v,cx+dx,cz+dz,1,7,LOG,IVORY)
        v.box(cx-3,1,cz-2,cx+3,1,cz+2,WOOD)
        v.set(cx,0,cz-3,CUT)
        for dx in range(-4,5):
            y=8+round(2*(1-abs(dx)/4))
            v.box(cx+dx,y-1,cz-3,cx+dx,y,cz+3,mat if dx%2 else IVORY)
        v.box(cx-2,2,cz+1,cx+2,2,cz+1,WOOD);v.set(cx,3,cz+1,LIGHT)
        v.box(cx+2,2,cz-1,cx+2,4,cz,BOOK)
        # narrow approach from central path; raised kiosk furnished at y=2
        v.box(min(cx,0),0,cz-3,max(cx,0),0,cz-3,CUT)
    # upper guild gallery hanging between structural axes, genuinely walkable
    v.box(-9,11,-11,9,11,4,WOOD)
    for x,z in ((-8,-10),(8,-10),(-8,3),(8,3)):
        v.line((x,11,z),(x,29,z),LOG)
        v.box(x-1,11,z-1,x+1,12,z+1,CUT)
    for x in (-9,9):
        for z in range(-10,5,4):v.box(x,12,z,x,14,z,COLUMN)
        v.box(x,15,-11,x,15,4,COPPER)
    for x in (-7,7):
        v.box(x-1,12,-8,x+1,12,-6,WOOD);v.set(x,13,-7,LIGHT)
        v.box(x,12,-3,x,15,0,BOOK)
    supported_stair(v,-2,18,-2,7,0,11,3,CUT)
    v.box(-3,11,4,-1,11,7,CUT);v.box(-3,12,4,-1,14,7,AIR)
    v.box(-3,0,18,-1,0,22,CUT);v.box(-3,1,19,-1,3,22,AIR)
    # concealed dye cabinet at rear, little ground pad and tiled wooden relief façade
    v.box(-4,0,-18,4,0,-15,CUT);v.box(-4,1,-18,4,6,-18,WOOD)
    for x in (-4,4):
        pillar(v,x,-18,1,8,LOG,IVORY);v.box(x-1,7,-19,x+1,8,-17,CUT)
    v.box(-2,1,-17,-1,3,-16,BOOK);v.box(2,1,-17,3,1,-16,WOOD);v.set(3,2,-17,LIGHT)
    v.box(-4,8,-19,4,8,-16,COPPER)
    v.goal('silk bazaar ground entrance',0,1,22);v.goal('west cloth market',-19,2,6);v.goal('east spice market',19,2,6);v.goal('guild upper ledger',0,12,-2);v.goal('hidden dye cabinet',0,1,-16)
    for i,(cx,cz) in enumerate(((-19,-8),(19,-8),(-9,17),(9,17))):v.goal('secondary market kiosk '+str(i),cx,2,cz)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
