"""Thistlewick crooked apothecary: a small organic fantasy herbal settlement,
bent roof turrets, botanical drying lofts and a hidden root cellar."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_thistlewick_crooked_apothecary'
CHESTS={
 (-14,1,-7):('Thistlewick herb supplier',[(4,'wheat_seeds',4),(13,'apple',3),(22,'enchanted_book',1)]),
 (13,1,-10):('The crooked witch draught shelf',[(4,'glass_bottle',4),(13,'redstone',3),(22,'spyglass',1)]),
 (4,10,7):('The moon herbarium',[(4,'paper',5),(13,'amethyst_shard',2),(22,'enchanted_book',1)]),
 (-5,-7,-13):('The hidden mandrake notes',[(4,'book',3),(13,'bone',3),(22,'enchanted_book',1)])
}
def thistlewick_crooked_apothecary():
    v=Voxels(radius=38,low=-10,high=42)
    # Irregular stone terraces and garden paths connect three cottages.
    for cx,cz,r in [(-14,-6,12),(12,-7,14),(1,11,12)]:
        v.disk(cx,cz,-2,-1,r,MOSS);v.disk(cx,cz,0,0,r-1,WOOD)
    v.box(-10,0,-3,10,0,4,MOSS);v.box(-4,0,10,4,0,24,CUT)
    # Mushroom-shaped crooked main apothecary, curved walls and a swept
    # asymmetric conical roof, warped per-storey center, sculpted chimney.
    v.octagon(0,11,1,16,10,LOG,8);v.octagon(0,11,1,15,7,AIR)
    v.box(-3,1,19,3,6,23,AIR)
    for k in range(8):
        a=k*math.tau/8;x=round(9*math.cos(a));z=11+round(9*math.sin(a))
        pillar(v,x,z,1,16,LOG,COPPER)
        if z<19:
            v.box(x-1,5,z-1,x+1,8,z+1,GLASS)
            v.box(x-2,4,z-2,x+2,4,z+2,LOG)
    for y in range(17,34):
        r=max(1,round(13*(1-(y-17)/17)**.8))
        cx=round((y-17)**1.35/6)
        v.disk(cx,11,y,y,r,BRICK,max(0,r-3))
        if y%3==0:v.disk(cx,11,y,y,r+1,COPPER,r)
    v.column(8,11,31,37,LOG);v.set(8,38,11,LANTERN)
    # Two distinct less-tall buildings: herb supplier broad timber cottage
    # and orange sandstone draught laboratory with chimney and bay window.
    v.box(-24,1,-16,-4,9,3,LOG);v.box(-23,1,-15,-5,8,2,AIR)
    v.box(-8,1,2,-5,5,4,AIR)
    for z in (-13,-6,0):
        v.box(-24,4,z-1,-24,7,z+1,GLASS);v.box(-25,3,z-2,-24,3,z+2,CUT)
    for y in range(10,21):
        r=max(1,11-(y-10));v.box(-14-r-1,y,-17,-14-r+1,y,4,WOOD);v.box(-14+r-1,y,-17,-14+r+1,y,4,WOOD)
        if y%2==0:v.box(-14-r,y,-17,-14+r,y,-16,COPPER)
    v.box(-16,21,-17,-12,21,4,LOG)
    v.box(2,1,-18,24,10,3,SAND);v.box(3,1,-17,23,9,2,AIR)
    v.box(4,1,2,8,6,4,AIR)
    for x in (4,13,22):
        pillar(v,x,-18,1,10,COLUMN,COPPER);v.box(x-2,5,-18,x+2,8,-18,AMETHYST)
    for y in range(11,23):
        r=max(1,round(12*(1-(y-11)/12)**.7))
        v.box(13-r-1,y,-19,13-r+1,y,4,SLATE);v.box(13+r-1,y,-19,13+r+1,y,4,SLATE)
    v.box(11,23,-19,15,23,4,COPPER)
    for y in range(10,30):
        x=21+max(0,(y-19)//4);v.box(x-1,y,-14,x+1,y,-12,BRICK)
    v.box(22,29,-15,25,30,-11,CUT)
    # Deep bay windows, carved exposed timber, cornices and living planters
    # make the side walls individually legible rather than broad blank boxes.
    for z in (-14,-7,0):
        v.box(24,4,z-2,25,8,z+2,IVORY);v.box(25,5,z-1,25,7,z+1,GLASS)
        v.box(24,3,z-3,26,3,z+3,LOG)
        v.box(25,4,z-2,25,4,z+2,LEAF2)
        v.column(25,z-2,5,8,LOG);v.column(25,z+2,5,8,LOG)
        v.box(24,9,z-2,25,9,z+2,COPPER)
    for z in (-14,-7,0):
        v.column(-24,z-2,1,9,COLUMN);v.column(-24,z+2,1,9,COLUMN)
        v.box(-26,3,z-2,-24,3,z+2,LOG);v.box(-25,4,z-1,-25,4,z+1,LEAF)
        v.box(-25,8,z-2,-24,8,z+2,CUT)
    # Green garden plots, lattice pergola, raised herb beds and curing racks.
    for side in (-1,1):
        for z in (6,12,18):
            x=side*16
            v.box(x-4,-1,z-2,x+4,0,z+2,MOSS)
            v.box(x-3,1,z-1,x+3,1,z+1,GARDEN)
            for dx in (-2,0,2):v.set(x+dx,2,z,LEAF2 if dx else LEAF)
            v.box(x-4,1,z-2,x+4,1,z-2,LOG)
        v.box(side*16-4,0,5,side*16+4,0,20,WOOD)
    for x in (-5,5):
        for z in (-14,-2,14):v.box(x-2,1,z-1,x+2,1,z+1,WOOD);v.set(x,2,z,BOOK)
    for x in (-19,-10):
        for z in (-13,-2):v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,LEAF2)
    for x in (10,18):
        for z in (-15,-5):v.box(x-1,1,z-1,x+1,1,z+1,CUT);v.set(x,2,z,AMETHYST)
    # Actual loft and hidden root cellar with a dogleg entrance.
    v.octagon(0,11,9,9,8,WOOD)
    supported_stair(v,-6,17,-6,6,0,9,3,CUT)
    v.box(-4,10,6,-2,13,8,BOOK);v.box(3,10,14,5,10,16,WOOD);v.set(4,11,15,LEAF2)
    v.box(-11,-9,-18,3,-1,-5,MOSS);v.box(-10,-7,-17,2,-2,-6,AIR)
    supported_stair(v,-8,3,-8,-12,0,-8,3,CUT)
    for x in (-9,0):
        v.box(x,-7,-16,x+1,-4,-14,BOOK);v.box(x,-7,-10,x+1,-7,-9,WOOD)
    v.goal('garden gate',0,1,23);v.goal('herbalist room',-14,1,-4);v.goal('draught laboratory',13,1,-7);v.goal('main apothecary',0,1,12);v.goal('drying loft',0,10,11);v.goal('hidden root cellar',-2,-7,-12)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
