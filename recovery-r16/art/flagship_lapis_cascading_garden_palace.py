from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_lapis_cascading_garden_palace'
CHESTS={(-25,1,16):('Lower Fountain Steward Chest',[]),(25,1,16):('Garden Artisan Chest',[]),(0,13,-4):('Blue Court Reception Chest',[]),(-15,25,-20):('Upper Regent Archive',[]),(0,-11,6):('Secret Terrace Cistern Chest',[]),(0,-23,14):('Lapis Royal Treasury',[])}
SPAWNERS={}
def lapis_cascading_garden_palace():
    v=Voxels(radius=65,low=-35,high=69)
    blue='blue_terracotta';azure='blue_stained_glass';teal='cyan_terracotta';white='white_terracotta'
    # Three ascending, individually walled garden terraces, unequal outline and local crags.
    for cx,cz,r in ((-24,12,16),(22,18,17),(0,18,20),(0,-7,22)):
        v.disk(cx,cz,-4,0,r,DARK);v.disk(cx,cz,0,0,r,CUT)
    v.box(-35,-3,7,35,0,28,STONE)
    v.box(-29,0,-13,29,12,6,DARK);v.box(-29,12,-13,29,12,6,CUT)
    v.box(-24,12,-34,24,24,-14,STONE);v.box(-24,24,-34,24,24,-14,CUT)
    # Side retaining elevations: layered buttresses and narrow garden walks, not a featureless slab.
    for side in (-1,1):
        for y,z0,z1,x0 in ((1,-12,7,side*29),(13,-33,-14,side*24)):
            for z in range(z0+3,z1-1,6):
                v.box(x0,y-1,z-2,x0+side*3,y+10,z+2,PRISM)
                v.box(x0+side*2,y+2,z-1,x0+side*2,y+7,z+1,blue)
                v.box(x0+side*3,y+1,z-2,x0+side*3,y+1,z+2,white)
                v.box(x0+side*3,y+8,z-2,x0+side*3,y+8,z+2,white)
                v.box(x0+side,y+9,z-2,x0+side*3,y+10,z+2,CUT)
                v.column(x0+side*2,z,y+11,y+15,COLUMN);v.set(x0+side*2,y+16,z,GOLD)
            v.box(x0+side,y+10,z0,x0+side*3,y+10,z1,CUT)
            for z in range(z0+2,z1-1,6):
                v.box(x0+side*2,y+11,z-1,x0+side*2,y+11,z+1,GARDEN)
                v.column(x0+side*2,z,y+12,y+15,LOG);v.disk(x0+side*2,z,y+15,y+16,2,LEAF2)
    # Each terrace facade is a layered retaining arcade, deep recessed stone niches with colored tracery.
    for y0,z,half in ((1,7,29),(13,-14,24)):
        for cx in range(-half+4,half-3,8):
            arch(v,cx,y0,z,3,9,2,white,blue)
            v.box(cx-2,y0+2,z-1,cx+2,y0+6,z-1,azure)
            for x in (cx-3,cx+3):
                pillar(v,x,z+2,y0,y0+10,COLUMN,PRISM)
                v.box(x-1,y0+9,z+1,x+1,y0+10,z+3,white)
                v.set(x,y0+11,z+2,GOLD)
            v.box(cx-4,y0-1,z,cx+4,y0-1,z+2,PRISM)
        v.box(-half,y0+10,z-1,half,y0+11,z+2,CUT)
        for x in range(-half+1,half,4):v.set(x,y0+12,z+1,GOLD)
    # Contained ornamental pools at all three elevations and flower allees around actual walkable routes.
    for cx,cz,y,r in ((-17,20,1,5),(17,20,1,5),(-15,-4,13,5),(15,-4,13,5),(0,-25,25,5)):
        v.disk(cx,cz,y-1,y-1,r+1,PRISM);v.disk(cx,cz,y,y,r+1,CUT);v.disk(cx,cz,y,y,r,WATER)
        for t in range(0,360,90):
            a=math.radians(t);x=cx+round((r+1)*math.cos(a));z=cz+round((r+1)*math.sin(a))
            v.column(x,z,y+1,y+2,COLUMN);v.set(x,y+3,z,LIGHT)
    for y,z in ((1,12),(13,1),(25,-18)):
        for x in (-24,-10,10,24):
            v.box(x-2,y-1,z-2,x+2,y-1,z+2,CUT);v.box(x-1,y,z-1,x+1,y,z+1,GARDEN)
            v.column(x,z,y+1,y+5,LOG);v.disk(x,z,y+5,y+6,3,LEAF2);v.set(x,y+7,z,LIGHT)
    # Ground two inhabited pavilions: unequal gabled roofs and elaborate arched loggias, rear and side relief.
    for side in (-1,1):
        cx=side*28
        v.box(cx-8,1,8,cx+8,12,25,white);v.box(cx-7,1,9,cx+7,11,24,AIR)
        v.box(cx-3,1,25,cx+3,7,26,AIR)
        for z in (8,25):
            for x in (cx-5,cx+5):
                arch(v,x,1,z,2,8,2,PRISM,blue)
                pillar(v,x,z+(1 if z>10 else -1),1,12,COLUMN,PRISM)
        for z in (11,16,21):
            x=cx+side*8
            pillar(v,x+side,z,1,12,COLUMN,PRISM)
            v.box(x+side,5,z-1,x+side,9,z+1,azure)
            v.box(x+side*2,4,z-2,x+side*2,4,z+2,white)
            v.box(x+side*2,10,z-2,x+side*2,10,z+2,white)
        if side<0:
            for z in range(7,27):
                y=13+round(8*(1-abs(z-17)/10))
                v.box(cx-9,y-1,z,cx+9,y,z,blue if z%3 else teal)
        else:
            for k in range(7):v.box(cx-9+k,13+k,7+k,cx+9-k,13+k,26-k,teal if k%2 else blue)
        for x in (cx-5,cx+5):
            v.box(x-2,1,11,x+2,1,13,WOOD);v.set(x,2,12,LIGHT)
            v.box(x,1,19,x,5,21,BOOK)
    # The upper main palace has asymmetric towers, multilevel side balconies, deeply carved facade.
    for cx,h in ((-16,56),(16,47)):
        v.octagon(cx,-25,25,h,8,white,6);v.octagon(cx,-25,25,h-1,6,AIR)
        v.box(cx-2,25,-18,cx+2,30,-15,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(8*math.cos(a));z=-25+round(8*math.sin(a))
            pillar(v,x,z,25,h,COLUMN,PRISM)
            for y in range(30,h-4,9):
                v.box(x-1,y-1,z-1,x+1,y,z+1,PRISM)
                v.box(x-1,y+1,z-1,x+1,y+5,z+1,azure)
                v.box(x-2,y+6,z-2,x+2,y+6,z+2,white);v.set(x,y+7,z,GOLD)
        for y in (35,h):
            v.octagon(cx,-25,y,y,9,CUT,7)
            v.octagon(cx,-25,y+1,y+1,9,blue,8)
        v.octagon(cx,-25,h+1,h+1,8,PRISM)
        for k in range(9):
            r=max(1,8-k)
            v.octagon(cx,-25,h+2+k,h+2+k,r,blue if k%2 else teal,max(1,r-2))
        v.column(cx,-25,h+1,h+11,PRISM);v.set(cx,h+12,-25,GOLD)
    v.box(-10,25,-33,10,40,-16,white);v.box(-9,25,-32,9,39,-17,AIR)
    v.box(-4,25,-17,4,34,-15,AIR)
    for x in range(-8,9,4):
        arch(v,x,25,-16,2,10,2,COLUMN,PRISM)
        v.box(x-1,32,-17,x+1,37,-17,azure)
    for z in range(-35,-14):
        y=41+round(11*(1-abs(z+25)/10))
        v.box(-12,y-1,z,12,y,z,blue if z%3 else PRISM)
    for x in (-11,11):
        for z in (-33,-18):v.column(x,z,41,46,COLUMN);v.set(x,47,z,GOLD)
    for x in (-6,6):
        v.box(x-2,25,-30,x+2,25,-28,WOOD);v.set(x,26,-29,LIGHT)
        v.box(x,25,-22,x,29,-20,BOOK)
    # Middle reception open gallery between pools, ornate pointed roof and arched glazing.
    v.box(-9,12,-9,9,12,1,CUT);v.box(-9,13,-9,9,20,1,white);v.box(-8,13,-8,8,19,0,AIR)
    v.box(-3,13,1,3,17,1,AIR);v.box(-3,13,-9,3,17,-9,AIR)
    for x in (-6,0,6):
        pillar(v,x,1,13,20,COLUMN,PRISM)
        v.box(x-1,16,-9,x+1,19,-9,azure)
    for k in range(5):v.box(-10+k,21+k,-10+k,10-k,21+k,2-k,blue if k%2 else PRISM)
    # Actual broad stair routes from lower to middle and middle to upper terrace.
    supported_stair(v,0,20,0,8,0,12,3,CUT)
    v.box(-1,12,6,1,12,8,CUT);v.box(-1,13,6,1,16,8,AIR)
    supported_stair(v,0,-1,0,-13,12,24,3,CUT)
    v.box(-1,24,-15,1,24,-13,CUT);v.box(-1,25,-15,1,28,-13,AIR)
    # Real dry buried chambers beneath lower terrace, independent supported stairs.
    v.box(-26,-13,-10,26,-1,24,DARK);v.box(-24,-11,-8,24,-2,22,AIR);v.box(-24,-12,-8,24,-12,22,CUT)
    supported_stair(v,8,18,8,6,0,-12,3,CUT)
    for x in (-20,-12,12,20):
        for z in (-4,6,16):pillar(v,x,z,-11,-2,COLUMN,PRISM);v.box(x-1,-11,z-1,x+1,-10,z+1,BOOK);v.set(x,-9,z,LIGHT)
    v.box(-22,-25,-2,22,-13,24,SLATE);v.box(-20,-23,0,20,-14,22,AIR);v.box(-20,-24,0,20,-24,22,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    for x in (-16,-10,10,16):
        for z in (4,16):
            pillar(v,x,z,-23,-14,COLUMN,AMETHYST);v.box(x-1,-23,z-1,x+1,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.box(-3,-23,18,3,-22,20,PRISM);v.set(0,-21,19,GOLD)
    v.box(-28,0,27,0,0,28,CUT);v.box(-28,1,27,0,3,28,AIR)
    v.box(0,0,26,1,0,28,CUT);v.box(0,1,26,1,3,28,AIR)
    v.box(-29,0,24,-26,0,27,CUT);v.box(-29,1,24,-26,4,27,AIR)
    # Side retaining walls become deep, carved architectural elevations
    # rather than slabs. Three-dimensional relief ribs, recessed plinths
    # and contrasting carved capstones tie into the existing masonry.
    for side in (-1,1):
        for x,y,z0,z1 in ((side*29,1,-12,6),(side*24,13,-33,-14)):
            for z in range(z0+4,z1-2,5):
                v.box(x,y,z-2,x+side*2,y+2,z+2,PRISM)
                v.box(x+side*2,y+3,z-1,x+side*3,y+7,z+1,azure)
                v.box(x+side*2,y+2,z-2,x+side*3,y+2,z+2,white)
                v.box(x+side*2,y+8,z-2,x+side*4,y+9,z+2,CUT)
                v.line((x+side*4,y,z),(x+side*4,y+6,z),PRISM,1)
                v.line((x+side*4,y+6,z),(x+side*2,y+10,z),IVORY,1)
    # West middle terrace: inhabited water-steward office and elevated
    # carved loggia overlooking lower pools. Direct solid corbels extend
    # from the real terrace, not assumed floating masonry.
    v.box(-39,9,-7,-28,12,6,STONE)
    v.box(-39,12,-7,-27,12,6,CUT)
    v.box(-39,13,-7,-30,21,5,white);v.box(-38,13,-6,-31,20,4,AIR)
    v.box(-30,13,0,-29,17,3,AIR)
    for z in (-6,0,5):
        pillar(v,-39,z,13,22,COLUMN,PRISM)
        v.box(-40,16,z-1,-39,19,z+1,azure)
        v.box(-41,15,z-2,-39,15,z+2,CUT)
        v.box(-40,20,z-2,-39,21,z+2,IVORY)
    for x in range(-40,-28):
        yy=23+round(7*(1-abs(x+34.5)/6));v.box(x,yy-2,-8,x,yy,6,blue if x%3 else teal)
    v.box(-38,13,-5,-35,13,-4,WOOD);v.set(-36,14,-5,LIGHT)
    v.box(-38,13,1,-38,17,3,BOOK)
    v.box(-31,12,3,-9,12,3,CUT);v.box(-31,13,3,-9,15,3,AIR)
    # Eastern upper botanical loggia, deliberately open crescent canopy
    # with a contrasting ornamented dome and two walkable alcoves.
    v.box(23,21,-32,37,24,-19,STONE);v.box(23,24,-32,37,24,-19,CUT)
    for x in (25,35):
        for z in (-31,-20):pillar(v,x,z,25,34,COLUMN,COPPER)
    for z in (-31,-20):arch(v,30,25,z,5,10,2,IVORY,PRISM)
    v.box(24,35,-32,36,35,-19,CUT)
    for y in range(36,48):
        rr=max(1,6-(y-36)//2);v.octagon(30,-25,y-1,y,rr,teal,max(0,rr-2))
    finial(v,30,-25,48,GOLD)
    for z in (-29,-22):
        v.box(26,25,z-1,28,25,z+1,GARDEN);v.set(27,26,z,LEAF2)
    v.box(32,25,-28,35,25,-26,WOOD);v.set(33,26,-27,AMETHYST)
    v.box(16,24,-19,30,24,-17,CUT);v.box(16,25,-19,30,27,-17,AIR)
    v.box(29,24,-23,31,24,-18,CUT);v.box(29,25,-23,31,27,-18,AIR)
    v.goal('garden approach',0,1,26);v.goal('west fountain hall',-25,1,20);v.goal('east artisan hall',25,1,20);v.goal('middle reception',4,13,-2);v.goal('upper regent chamber',-15,25,-19);v.goal('secret terrace cistern',0,-11,9);v.goal('royal treasury',0,-23,13)
    v.goal('West middle water steward office',-35,13,1)
    v.goal('East upper botanical loggia',30,25,-23)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
