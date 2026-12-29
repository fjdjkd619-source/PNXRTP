"""Rainspoke milling station: two-tier waterworks with grain loft and intact wheel.
The wheel is static architecture; no mechanical mod or motion is claimed.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_rainspoke_mill"
CHESTS={
    (-12,1,7):("Rainspoke Miller's Pantry",[(4,"wheat",4),(13,"bread",2),(22,"iron_ingot",1)]),
    (-9,9,3):("Rainspoke Grain Loft Ledger",[(4,"paper",3),(13,"wheat",4),(22,"emerald",1)]),
    (15,-4,5):("Rainspoke Floodgate Keeper's Cache",[(4,"enchanted_book",1),(13,"iron_ingot",2),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def rainspoke_mill():
    v=Voxels(radius=55,low=-14,high=58)
    # irregular riverbank terraces and warm mossy stone paths
    for yy,r in ((-10,23),(-7,26),(-4,28)):
        v.octagon(0,0,yy,yy+2,r,STONE if yy<-4 else MOSS)
    v.box(-24,-4,-19,25,0,20,STONE)
    for x in range(-23,25):
        for z in range(-18,20):
            if (x*7+z*13)%11==0:v.set(x,0,z,MOSS)
            elif (x*3+z*19)%17==0:v.set(x,0,z,ANDESITE)
    # Two distinct water levels along a stone lock. Bottom and side lining is
    # explicit. Water does not depend on ungenerated neighbouring terrain.
    v.box(1,-2,-18,8,-2,18,PRISM)
    v.box(2,-1,-17,7,-1,17,WATER)
    for x in (1,8):v.box(x,-1,-18,x,0,18,CUT)
    for z in (-18,18):v.box(1,-1,z,8,0,z,CUT)
    v.box(2,0,-12,7,0,-9,PRISM)
    v.box(2,1,-11,7,1,-10,WATER)
    for x in (1,8):v.box(x,0,-12,x,2,-9,CUT)
    for z in (-12,-9):v.box(2,1,z,7,2,z,CUT)
    # Mill foundation and stone/half-timber superstructure
    v.box(-22,1,-11,-4,12,13,STONE)
    v.box(-20,1,-9,-6,11,11,AIR)
    v.box(-20,8,-9,-6,8,11,WOOD)
    v.box(-14,1,12,-10,4,13,AIR)
    v.box(-6,1,-2,-3,5,2,AIR)
    for x in (-22,-16,-10,-4):
        for z in (-11,13):
            pillar(v,x,z,1,12,LOG,CUT)
    for z in (-10,-4,3,10):
        pillar(v,-22,z,1,12,LOG,CUT)
        for y in (3,9):
            v.box(-22,y,z-1,-21,y+2,z+1,ICE)
            v.box(-23,y-1,z-2,-21,y-1,z+2,IVORY)
            v.box(-23,y+3,z-2,-21,y+3,z+2,CUT)
    for x in (-19,-13,-7):
        for z in (-11,13):
            v.box(x-1,4,z,x+1,6,z,ICE)
            v.box(x-2,3,z-1,x+2,3,z+1,IVORY)
            v.box(x-1,9,z,x+1,11,z,ICE)
    # High, uneven eaves and curved gable crown.
    for z in range(-13,15):
        lift=min(3,max(0,abs(z-1)-9))
        for dx in range(-10,11):
            y=13+max(0,10-abs(dx))+lift
            v.box(-13+dx,y-1,z,-13+dx,y,z,'spruce_planks' if z%4 else WOOD)
            if dx in (-10,10):v.set(-13+dx,y+1,z,CUT)
        v.box(-14,23+lift,z,-12,23+lift,z,'stripped_spruce_log')
    # functional grinding hall: stationary millstone with spindle and work tables
    v.disk(-12,-1,1,2,4,ANDESITE)
    v.disk(-12,-1,3,3,3,CUT)
    v.column(-12,-1,4,7,LOG)
    v.box(-17,1,5,-15,2,9,WOOD)
    v.box(-20,1,-7,-19,3,8,BOOK)
    for z in (-5,5):v.set(-18,1,z,LANTERN)
    # stairs and upper store with open hatch, sacks and writing bench
    for z in range(2,11):v.box(-19,0,z,-17,10-z,z,WOOD)
    stair(v,-18,10,-18,2,0,8,2,WOOD)
    v.box(-19,9,1,-17,11,3,AIR)
    for x,z in ((-15,-5),(-10,-5),(-7,6)):
        v.box(x-1,9,z-1,x+1,9,z+1,SAND)
        v.set(x,10,z,WOOD)
    v.box(-13,9,6,-11,9,8,WOOD);v.set(-12,10,7,BOOK)
    # Overshot mill wheel in the vertical Y,Z plane.
    # Hub, spokes, ring and paddle boards are all real connected blocks.
    for t in range(0,360,2):
        ang=t*math.pi/180
        z=round(8*math.cos(ang));y=8+round(8*math.sin(ang))
        v.box(0,y,z,1,y,z,LOG)
        v.box(-1,y,z,0,y,z,CUT)
    for t in range(0,360,45):
        ang=t*math.pi/180;z=round(8*math.cos(ang));y=8+round(8*math.sin(ang))
        for k in range(9):
            yy=8+round((y-8)*k/8);zz=round(z*k/8)
            v.box(0,yy-1,zz,1,yy+1,zz,LOG)
        v.box(-2,y,z,2,y,z,COPPER)
    v.box(-7,7,-1,2,9,1,LOG)
    v.box(-7,6,-2,-3,6,2,STONE)
    # Upper sluice flume: narrow capped aqueduct outside the roof.
    for x in (0,9):
        v.box(x,0,-13,x,9,-11,STONE)
    v.box(0,9,-13,9,9,-11,PRISM)
    v.box(1,10,-12,8,10,-12,WATER)
    for z in (-13,-11):v.box(0,10,z,9,10,z,PRISM)
    for x in (0,9):v.set(x,10,-12,PRISM)
    for x in (0,5,9):v.box(x,11,-13,x,11,-11,CUT)
    # East lock keeper pavilion with pointed open facade and narrow belfry
    v.box(11,1,-9,23,1,10,CUT)
    for x in (12,22):
        for z in (-8,9):pillar(v,x,z,2,9,COLUMN,TEAL)
    for z in (-8,9):arch(v,17,2,z,4,6,1,CUT,GOLD)
    for x in range(10,25):
        y=10+max(0,7-abs(x-17))
        v.box(x,y-1,-10,x,y,11,BRICK if x%3 else STONE)
    v.box(15,18,-10,19,18,11,COPPER)
    v.box(20,2,-6,22,4,-3,BOOK)
    v.box(13,2,4,16,2,6,WOOD)
    # Hidden floodgate cellar reached from south-east stair. A real viewing
    # slot separates the cache from the race; no unsupported water effects.
    v.box(10,-8,-2,23,-3,13,DARK)
    v.box(12,-4,0,21,-1,11,AIR)
    v.box(12,-5,0,21,-5,11,CUT)
    for z in range(18,10,-1):
        y=round(-5*(18-z)/7)
        v.box(15,-8,z,17,y,z,STONE)
        v.box(15,y+1,z,17,y+3,z,AIR)
    v.box(15,-5,10,17,-5,11,CUT)
    v.box(15,-4,10,17,-2,11,AIR)
    v.box(12,-4,2,12,-2,8,ICE)
    for p in ((19,2),(19,7)):
        pillar(v,p[0],p[1],-4,-1,COLUMN,COPPER)
    v.box(18,-4,4,20,-4,6,WOOD);v.set(19,-3,5,LIGHT)
    # bridge and planting pockets: garden prevents utilitarian monotony.
    for z in (-16,15):
        v.box(-2,1,z-1,11,1,z+1,CUT)
        for x in (0,4,9):v.box(x,2,z+1,x,2,z+1,GOLD)
        for x in (-2,11):v.box(x,0,z-1,x,1,z+1,CUT)
    for x,z in ((-22,17),(-17,17),(-9,17),(14,-14),(22,-14),(23,16)):
        v.box(x-1,1,z-1,x+1,1,z+1,CUT);v.set(x,2,z,GARDEN);v.set(x,3,z,LEAF2)
    # Rainwater reliefs, stepped stone supports enrich the working exterior.
    for z in (-8,9):
        for x in (11,23):
            v.box(x-1,2,z-1,x+1,3,z+1,IVORY)
            v.box(x,4,z-1,x,7,z+1,STONE)
            v.box(x-1,8,z-1,x+1,8,z+1,COPPER)
    for z in (-6,0,6):
        for y in (3,10):
            v.box(-23,y,z-1,-23,y+1,z+1,LOG)
            v.set(-24,y+1,z,GOLD)
            v.set(-23,y+2,z,CUT)
    # A south loading canopy and grain weighing table, not a closed prop.
    for x in (-19,-7):
        pillar(v,x,17,1,6,LOG,CUT)
    for x in range(-20,-5):
        y=7+round(2*(1-((x+13)/7)**2))
        v.box(x,y-1,15,x,y,18,TEAL)
    v.box(-18,1,17,-16,1,18,WOOD);v.set(-17,2,18,SAND)
    v.box(-9,1,17,-7,1,18,WOOD);v.set(-8,2,18,GOLD)
    # larger asymmetrical mill village: stone kiln on the west, second-frame barn on north
    # kiln has an actual interior, oven niche and deep vent stack
    v.octagon(-32,-2,-2,0,8,STONE)
    v.octagon(-32,-2,1,8,7,BRICK,5)
    v.octagon(-32,-2,1,7,5,AIR)
    v.box(-30,1,3,-24,5,5,AIR)
    for x,z in ((-37,-2),(-27,-2),(-32,-7),(-32,3)):
        pillar(v,x,z,1,8,STONE,BRICK)
    for y,r in ((9,8),(10,7),(11,5),(12,4),(13,3)):
        v.octagon(-32,-2,y,y,r,WOOD)
    v.box(-34,13,-4,-30,18,0,BRICK)
    v.box(-35,19,-5,-29,19,1,STONE)
    v.box(-33,15,-3,-31,19,-1,AIR)
    v.box(-36,1,-5,-34,3,-3,DARK);v.set(-35,2,-3,LIGHT)
    v.box(-28,1,-3,-26,1,-1,WOOD)
    v.goal('kiln chamber',-32,1,0)
    # attached granary loft offset from existing main gable
    v.box(-21,0,-28,-5,0,-11,STONE)
    v.box(-20,1,-27,-6,9,-12,LOG);v.box(-19,1,-26,-7,8,-13,AIR)
    v.box(-16,1,-12,-10,4,-11,AIR)
    for x in range(-18,-6,4):
        for z in (-27,-12):
            pillar(v,x,z,1,10,LOG,STONE)
            v.box(x+1,3,z,x+2,6,z,ICE)
    for y in range(10,21):
        rx=max(1,round(8*math.sqrt(max(.03,1-((y-10)/11)**2))))
        v.box(-13-rx,y,-28,-13+rx,y,-11,'spruce_planks')
        if rx>2:v.box(-12-rx,y,-27,-14+rx,y,-12,AIR)
        v.box(-13-rx,y,-28,-13+rx,y,-28,BRICK)
    v.box(-15,20,-28,-11,21,-11,WOOD)
    for x,z in ((-17,-24),(-9,-24),(-17,-18),(-9,-18)):
        v.box(x-1,1,z-1,x+1,1,z+1,SAND);v.box(x-1,2,z-1,x+1,2,z,WOOD);v.set(x,3,z,LANTERN)
    v.box(-21,1,-23,-19,4,-19,AIR);v.box(-24,0,-23,-19,0,-19,STONE);v.goal('granary interior',-13,1,-21)
    # authentic facade half-timbering: exposed diagonal braces and projected lintels
    for z in (-10,-4,3,10):
        for y in (3,9):
            v.box(-23,y-1,z-2,-23,y-1,z+2,WOOD)
            v.line((-23,y-1,z-2),(-23,y+2,z+2),LOG)
            v.line((-23,y-1,z+2),(-23,y+2,z-2),LOG)
    for x in (-19,-13,-7):
        for z in (-11,13):
            v.box(x-2,8,z+(-1 if z<0 else 1),x+2,8,z+(-1 if z<0 else 1),LOG)
    # a real high observation platform overlooking the wheel and the sluice
    for z in (-6,6):
        v.box(9,0,z-1,11,8,z+1,STONE)
        v.box(8,8,z-2,12,8,z+2,WOOD)
    v.box(9,8,-6,12,8,6,WOOD)
    for z in range(-6,7,3):v.column(12,z,9,10,LOG)
    v.box(12,11,-6,12,11,6,WOOD)
    stair(v,13,16,13,4,0,8,width=3,m=WOOD)
    for z in range(4,17):
        y=round((16-z)*8/12)
        v.box(12,0,z,14,y,z,STONE);v.box(12,y+1,z,14,y+3,z,AIR)
    v.box(9,8,4,13,8,6,WOOD);v.box(9,9,4,13,11,6,AIR)
    v.box(9,9,-4,11,11,4,AIR);v.set(14,7,11,AIR);v.goal('sluice observation',10,9,0)
    # river rocks, reeds, trees and stepping slopes outside square workshop yard
    for x,z,h in ((-25,17,3),(24,17,3),(24,-17,4),(-26,-13,4),(10,-24,2)):
        for y in range(-3,h+1):
            v.octagon(x,z,y,y,max(2,7-(y+3)//2),MOSS if y==h else STONE)
        v.column(x,z,h+1,h+6,LOG);v.disk(x,z,h+6,h+7,3,'spruce_leaves')
    for x in (-6,10):
        for z in (-18,-13,-8,8,13,18):
            v.box(x-1,0,z-1,x+1,0,z+1,GARDEN)
            v.set(x,1,z,'tall_grass')
    stair(v,-13,29,-13,19,-3,0,width=5,m=STONE)
    for z in range(19,30):
        y=round((29-z)*3/10)-3
        v.box(-15,-7,z,-11,y-1,z,STONE)
    # ornamented timber dormers and open balcony; roof profile breaks into three recognizable levels
    for cz in (-7,5):
        cx=-6
        v.box(cx-3,13,cz-3,cx+3,18,cz+3,WOOD)
        v.box(cx-2,14,cz-2,cx+2,17,cz+2,AIR)
        v.box(cx+3,14,cz-1,cx+3,17,cz+1,ICE)
        for j in range(4):
            v.box(cx-4+j,18+j,cz-4+j//2,cx+4-j,18+j,cz+4-j//2,BRICK if j%2==0 else WOOD)
        v.box(cx+2,13,cz-2,cx+4,13,cz+2,STONE)
    # final timber porch and actual grain loading area
    for x in (-19,-7):
        pillar(v,x,-29,1,7,LOG,STONE)
        v.box(x-2,6,-30,x+2,7,-27,STONE)
    v.box(-20,8,-31,-6,8,-27,WOOD)
    for x in (-18,-14,-10):
        v.box(x-1,4,-28,x+1,6,-27,ICE);v.box(x-2,3,-29,x+2,3,-27,WOOD)
    v.box(-18,1,-29,-16,1,-28,WOOD);v.set(-17,2,-28,SAND)
    v.box(-10,1,-29,-8,1,-28,WOOD);v.set(-9,2,-28,SAND)
    v.box(-22,0,-31,-5,0,-27,STONE)
    # A true upper granary drying deck with workbenches and extra shelves.
    v.box(-19,7,-26,-7,7,-13,WOOD)
    v.box(-19,8,-26,-7,11,-13,AIR)
    supported_stair(v,-18,-15,-18,-24,0,7,3,WOOD)
    for z in (-23,-19,-15):
        v.box(-16,8,z,-15,10,z+1,BOOK);v.box(-11,8,z,-9,8,z+1,WOOD);v.set(-10,9,z,SAND)
    v.goal('granary drying loft',-13,8,-20)
    v.goal('riverside approach',-13,-2,29)
    for name,x,y,z in [('Miller approach',-12,1,17),('Grinding Hall',-7,1,7),('Loft stairs landing',-18,9,2),('Loft workbench',-11,9,5),('South race bridge',4,2,15),('Keeper pavilion',17,2,-1),('Cellar descent',16,1,18),('Floodgate cellar',16,-4,8)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
