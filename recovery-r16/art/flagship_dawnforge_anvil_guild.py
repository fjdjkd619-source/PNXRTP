"""Dawnforge Anvil Guild: grand blacksmith house supporting a colossal
hollow anvil sculpture with usable upper gallery, workshops and secret archive."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_dawnforge_anvil_guild'
CHESTS={
 (-26,1,-7):('Dawnforge metalworker reserve',[(4,'iron_ingot',4),(13,'coal',6),(22,'enchanted_book',1)]),
 (26,1,-7):('The gilded smith trade stock',[(4,'gold_ingot',4),(13,'copper_ingot',3),(22,'spyglass',1)]),
 (0,15,4):('Anvil guildmaster patterns',[(4,'paper',5),(13,'emerald',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The master alloy secret',[(4,'gold_ingot',4),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def dawnforge_anvil_guild():
    v=Voxels(radius=61,low=-10,high=49)
    # Central forged-metal silhouette: hollow pedestal, curved waist,
    # large winged horn and square heel, with walkable upper chamber.
    v.box(-17,-2,-15,17,0,15,BASALT)
    v.box(-15,1,-13,15,10,13,DARK);v.box(-13,1,-11,13,9,11,AIR)
    v.box(-5,1,11,5,7,18,AIR);v.box(-5,0,12,5,0,25,CUT)
    for y in range(11,21):
        r=9+abs(y-15)//2
        v.box(-r,y,-10,r,y,10,SLATE);v.box(-r+2,y,-8,r-2,y,8,AIR)
    v.box(-29,21,-14,31,23,14,SLATE)
    v.box(-28,24,-13,30,30,13,DARK);v.box(-26,24,-11,28,29,11,AIR)
    for x in range(-48,-29):
        r=max(1,round((x+49)*.65))
        v.box(x,21,-r,x,26,r,BASALT)
        if x%4==0:v.box(x,26,-r,x,27,r,COPPER)
    v.box(-29,31,-14,31,32,14,SLATE)
    v.box(-29,33,-12,31,33,12,BASALT)
    for x in range(-28,31,5):v.box(x,33,-12,x,33,12,COPPER)
    v.box(29,23,-14,39,30,14,SLATE)
    for z in (-10,-4,4,10):
        v.box(32,25,z-1,39,27,z+1,ICE);v.box(31,24,z-2,39,24,z+2,COPPER)
    # A monumental static hammer lies diagonally over the anvil roof, with
    # a massive forged head, metal binding and visible timber handle.
    v.line((17,33,5),(-12,46,-7),LOG,2)
    v.box(-18,43,-13,-7,47,-2,DARK)
    v.box(-19,44,-14,-18,46,-1,COPPER)
    v.box(-7,44,-14,-6,46,-1,COPPER)
    v.box(-17,47,-12,-8,48,-3,SLATE)
    # Deep contrasting carved emblem panels and metal rivets.
    for side in (-1,1):
        z=side*14
        for x in range(-26,29,6):
            v.box(x-1,22,z,x+1,30,z+side,COPPER)
            v.set(x,25,z+2*side,GOLD)
        v.box(-26,30,z,29,31,z+side,COPPER)
    for dx in range(-6,7):
        for dy in range(-5,6):
            if abs(dx)+abs(dy)<=7:
                v.box(dx,25+dy,15,dx,25+dy,16,GOLD if abs(dx)+abs(dy)>5 else DARK)
    # Two distinct forge wings: western casting hall and east guild shop.
    for side in (-1,1):
        cx=side*26
        v.box(cx-11,0,-15,cx+11,0,15,CUT);v.box(cx-11,1,-15,cx+11,13,15,BRICK if side<0 else DARK)
        v.box(cx-10,1,-14,cx+10,12,14,AIR);v.box(cx-4,1,14,cx+4,7,16,AIR)
        v.box(min(side*12,cx),1,-5,max(side*12,cx),6,5,AIR)
        for z in (-12,-4,4,12):
            x=cx+side*11;pillar(v,x,z,1,13,COLUMN,COPPER)
            v.box(x-1,6,z-1,x+1,10,z+1,'orange_stained_glass')
            v.box(x-2,5,z-2,x+2,5,z+2,SLATE)
        for y in range(14,24):
            r=max(1,11-(y-14));v.box(cx-r-1,y,-16,cx-r+1,y,16,SLATE)
            v.box(cx+r-1,y,-16,cx+r+1,y,16,SLATE)
        v.box(cx-3,24,-16,cx+3,24,16,COPPER)
        for z in (-10,0,10):
            v.box(cx-6,1,z-2,cx-3,1,z+2,WOOD);v.set(cx-4,2,z,COPPER if side<0 else GOLD)
            v.box(cx+5,1,z-2,cx+7,4,z+2,SLATE);v.set(cx+6,5,z,LIGHT)
    # Smelter chimneys with sculpted crowns, not actual machine logic.
    for cx,cz,h in ((-40,-10,38),(-38,8,32),(37,-12,28)):
        v.box(cx-2,0,cz-2,cx+2,0,cz+2,CUT);v.box(cx-2,1,cz-2,cx+2,h,cz+2,BRICK)
        for y in range(6,h,8):v.box(cx-3,y,cz-3,cx+3,y,cz+3,COPPER)
        v.box(cx-3,h,cz-3,cx+3,h+1,cz+3,SLATE);v.set(cx,h+2,cz,GOLD)
    # A true enclosed pattern gallery, stair and upper anvil chamber.
    v.box(-10,14,-9,10,14,9,CUT)
    supported_stair(v,-8,14,-8,-3,0,14,3,CUT)
    v.box(-7,15,-8,-5,18,-6,BOOK);v.box(5,15,-8,7,18,-6,BOOK)
    v.box(-4,15,5,4,15,7,WOOD);v.set(0,16,6,GOLD)
    # Secret archive cellar below the forge and a real access stair.
    v.box(-11,-9,-20,11,-1,-5,SLATE);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.goal('guild entrance',0,1,23);v.goal('west casting hall',-26,1,-4);v.goal('east guild shop',26,1,-4);v.goal('anvil pattern gallery',0,15,2);v.goal('secret alloy archive',0,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
