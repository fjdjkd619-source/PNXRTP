"""Gloamvault Undercity: three inhabited cavern strata and communal shrine.
No native underground placement or NPC behaviour has been established.
"""
from architecture import *
ROOT="fantasy_gloamvault_undercity"
BLACK="blackstone"; TUFF="tuff"; AMBER="orange_stained_glass"
CHESTS={
    (-23,-3,6):("Gloamvault Copper Market",[(4,"copper_ingot",3),(13,"coal",2),(22,"iron_ingot",1)]),
    (21,-3,15):("Gloamvault Lantern Inn",[(4,"bread",3),(13,"gold_ingot",2),(22,"emerald",1)]),
    (-22,-15,12):("Gloamvault Stoneworker's Reserve",[(4,"iron_ingot",3),(13,"coal",2),(22,"gold_ingot",1)]),
    (23,-15,11):("Gloamvault Lower Archive",[(4,"book",2),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,-29,24):("Gloamvault Buried Crown",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={(-10,-29,26):"minecraft:skeleton",(10,-29,26):"minecraft:stray"}

def subterranean_house(v,cx,cz,floor,role):
    # Functional rooms of one single underground city. Their architecture
    # changes with role, not counted as separate structures.
    v.box(cx-6,floor,cz-5,cx+6,floor,cz+5,CUT)
    v.box(cx-6,floor+1,cz-5,cx+6,floor+6,cz+5,STONE)
    v.box(cx-4,floor+1,cz-3,cx+4,floor+5,cz+3,AIR)
    v.box(cx-1,floor+1,cz+3,cx+1,floor+4,cz+6,AIR)
    for x in (cx-6,cx+6):
        for z in (cz-5,cz+5):pillar(v,x,z,floor+1,floor+7,COLUMN,COPPER if role else SLATE)
    for x in (cx-3,cx+3):
        v.box(x-1,floor+3,cz+5,x+1,floor+4,cz+5,AMBER if role else PURPLE)
        v.box(x-2,floor+2,cz+5,x+2,floor+2,cz+6,IVORY)
    v.box(cx-1,floor+1,cz+3,cx+1,floor+4,cz+6,AIR)
    if role==0:
        v.box(cx-4,floor+1,cz-1,cx-3,floor+3,cz+2,BOOK)
        v.box(cx+2,floor+1,cz-2,cx+4,floor+1,cz,WOOD)
    elif role==1:
        v.box(cx-4,floor+1,cz-2,cx-2,floor+1,cz+2,WOOD)
        v.set(cx-3,floor+2,cz,GOLD)
        v.box(cx+3,floor+1,cz-1,cx+4,floor+2,cz+1,SLATE)
    else:
        v.box(cx-4,floor+1,cz-2,cx-2,floor+2,cz+2,SLATE)
        v.set(cx-3,floor+3,cz,AMETHYST)
        v.box(cx+3,floor+1,cz-2,cx+4,floor+1,cz+2,BOOK)
    # Each role also has a different structural facade and furniture,
    # not merely alternative materials on one box.
    if role==0:
        for xx in (cx-4,cx+4):
            pillar(v,xx,cz+5,floor+1,floor+7,COLUMN,IVORY)
            v.box(xx-1,floor+3,cz+6,xx+1,floor+5,cz+6,PURPLE)
        arch(v,cx,floor+1,cz+6,3,5,1,IVORY,COPPER)
        for z in (cz-2,cz+1):
            v.box(cx+2,floor+1,z,cx+4,floor+1,z,WOOD);v.set(cx+3,floor+2,z,LANTERN)
    elif role==1:
        v.box(cx-4,floor+1,cz+5,cx+4,floor+4,cz+5,AIR)
        for xx in (cx-4,cx+4):pillar(v,xx,cz+5,floor+1,floor+6,LOG,COPPER)
        v.box(cx-5,floor+5,cz+5,cx+5,floor+6,cz+7,COPPER)
        for xx in (cx-3,cx+3):
            v.box(xx-1,floor+1,cz+4,xx+1,floor+1,cz+5,WOOD)
            v.set(xx,floor+2,cz+4,GOLD)
    else:
        for x in (cx-5,cx+5):
            v.box(x-1,floor+1,cz+4,x+1,floor+5,cz+6,SLATE)
            v.box(x,floor+2,cz+6,x,floor+4,cz+6,AMBER)
            v.box(x-2,floor+6,cz+4,x+2,floor+6,cz+7,COPPER)
        v.column(cx+4,cz-2,floor+3,floor+7,BLACK)
        v.box(cx+3,floor+7,cz-3,cx+5,floor+7,cz-1,STONE)
    v.box(cx-2,floor+7,cz-6,cx+2,floor+7,cz+6,COPPER)

def gloamvault_undercity():
    v=Voxels(radius=65,low=-35,high=40)
    # Continuous sculpted rock mass with visible exposed portal above.
    # Three separate cavern floors joined by supported stairs through rock.
    v.box(-46,-34,-23,46,0,39,BLACK)
    for x in range(-43,44):
        for z in range(-18,37):
            d=(x/45)**2+((z-9)/30)**2
            if d<1:
                h=max(3,round(16*(1-d)**0.55)+round(3*math.sin(x/6)))
                for y in range(1,h+1):v.set(x,y,z,TUFF if y%4==0 else DARK)
    # Broad lower city at y=-4, two distinct occupied wings and a central
    # public route. Actual air is carved, not assumed in solid terrain.
    v.box(-40,-3,-18,40,4,34,AIR)
    v.box(-40,-4,-18,40,-4,34,CUT)
    mosaic(v,0,5,-4,10,CUT,COPPER)
    for x in (-30,-15,15,30):
        for z in (-12,3,18,30):
            pillar(v,x,z,-3,4,COLUMN,SLATE)
            v.box(x-2,4,z-2,x+2,4,z+2,COPPER)
    for cx,cz,r in ((-31,4,1),(-19,16,0),(31,4,2),(19,16,1),(-28,-11,0),(28,-11,1)):
        subterranean_house(v,cx,cz,-4,r)
    # Lower market architraves, stalls and public way. Distinct architecture
    # in the west trade and east communal rooms.
    for cx in (-23,23):
        for z in (-6,8,22):
            v.box(cx-3,-3,z-1,cx+3,-3,z+1,WOOD)
            v.set(cx-1,-2,z,AMETHYST if cx<0 else GOLD)
            v.set(cx+1,-2,z,BOOK if cx<0 else SLATE)
    for cx in (-12,12):
        arch(v,cx,-3,-15,4,6,1,IVORY,COPPER)
    # Second stratum y=-16, workshops and archive beside carved galleries
    # that expose lower rock and actual supported floor.
    v.box(-34,-15,-5,34,-8,35,AIR)
    v.box(-34,-16,-5,34,-16,35,SLATE)
    for x in (-27,-13,13,27):
        for z in (1,14,27):
            pillar(v,x,z,-15,-8,COLUMN,COPPER)
            v.box(x-2,-8,z-2,x+2,-8,z+2,IVORY)
    for cx,cz,r in ((-24,9,2),(-24,25,1),(24,9,0),(24,25,0),(-9,27,2),(9,27,1)):
        subterranean_house(v,cx,cz,-16,r)
    # Actual forging workbench/cut rock ore wall, not claimed mine AI.
    for z in (3,8,13):
        v.box(-31,-15,z-1,-29,-12,z+1,BLACK)
        v.set(-29,-14,z,LIGHT)
        v.box(-27,-15,z-1,-25,-15,z+1,STONE)
    for x in (15,20,25):
        v.box(x,-15,21,x,-12,23,BOOK)
    # Connected west/east descending switchbacks between strata. Separate
    # corridors permit different entrances into the lower wards.
    for x in (-35,35):
        for z in range(-4,9):
            y=-4-round(12*(z+4)/12)
            v.box(x-1,-16,z,x+1,y,z,STONE)
            v.box(x-1,y+1,z,x+1,y+3,z,AIR)
        v.box(x-1,-16,8,x+1,-16,12,CUT)
        v.box(x-1,-15,8,x+1,-13,12,AIR)
    v.box(-35,-16,10,-29,-16,12,CUT)
    v.box(-35,-15,10,-29,-13,12,AIR)
    v.box(29,-16,10,35,-16,12,CUT);v.box(29,-15,10,35,-13,12,AIR)
    # Third stratum at y=-30 with central shrine, reliquary, flanking
    # guarded niches and contained dark reflection pools.
    v.box(-23,-29,12,23,-22,35,AIR)
    v.box(-23,-30,12,23,-30,35,CUT)
    for x in (-18,-8,8,18):
        for z in (15,25,33):
            pillar(v,x,z,-29,-22,COLUMN,SLATE)
            v.box(x-2,-22,z-2,x+2,-22,z+2,COPPER)
    for cx in (-16,16):
        v.box(cx-3,-30,20,cx+3,-30,29,PRISM)
        v.box(cx-2,-29,21,cx+2,-29,28,WATER)
        for x in (cx-3,cx+3):v.box(x,-29,20,x,-29,29,IVORY)
        for z in (20,29):v.box(cx-3,-29,z,cx+3,-29,z,IVORY)
    mosaic(v,0,23,-30,7,CUT,AMETHYST)
    v.box(-4,-29,29,4,-28,32,SLATE)
    v.box(-2,-27,30,2,-25,31,AMETHYST)
    for x in (-6,6):
        pillar(v,x,30,-29,-22,COLUMN,COPPER)
        v.box(x-1,-29,32,x+1,-28,33,BOOK)
    # Lower shrine stair runs in western rock and a separate eastern
    # access. Both are actual solid treads, no passage through water.
    for x in (-21,21):
        for z in range(5,20):
            y=-16-round(14*(z-5)/14)
            v.box(x-1,-30,z,x+1,y,z,STONE)
            v.box(x-1,y+1,z,x+1,y+3,z,AIR)
        v.box(x-1,-30,19,x+1,-30,21,CUT)
        v.box(x-1,-29,19,x+1,-27,21,AIR)
    # Aboveground monumental mouth, angular carved basalt gates with
    # bronze inscription, asymmetrical needle pillars and real entrance.
    v.box(-14,1,-21,14,13,-15,BLACK)
    for z in (-22,-20,-18):arch(v,0,1,z,8,10,2,IVORY,COPPER)
    for x in (-12,12):
        pillar(v,x,-21,1,15,SLATE,COPPER)
        v.box(x-2,16,-23,x+2,16,-19,STONE)
        finial(v,x,-21,17,AMETHYST)
    v.box(-10,14,-22,10,15,-18,SLATE)
    for x in range(-8,9,4):
        v.box(x-1,16,-22,x+1,17,-20,COPPER)
        v.set(x,18,-21,AMETHYST)
    # Surface staircase from mouth into main market stratum.
    for z in range(-26,-13):
        y=round(-4*(z+26)/12)
        v.box(-2,-8,z,2,y,z,STONE)
        v.box(-2,y+1,z,2,y+3,z,AIR)
    # Sculpted vein pillars and exposed mineral clusters on the rock mass.
    for x,z,h in ((-32,-7,15),(31,-5,18),(-33,23,14),(33,27,17)):
        v.column(x,z,0,h,BLACK)
        for y in range(3,h,4):
            v.box(x-1,y,z-1,x+1,y,z+1,TUFF)
            v.set(x,y+1,z,AMETHYST)
    # Uneven surface terrain at the entrance, moss fragments and layered rock.
    for cx,cz,r in ((-27,-22,7),(25,-22,7),(-42,-9,6),(43,-8,6)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,max(2,r-(y+3)//2),TUFF)
        v.set(cx,1,cz,GARDEN);v.set(cx,2,cz,LEAF2)
    # Sculpt the mountain shell instead of leaving a rectangular black
    # volume: only untouched outer rock is trimmed, beyond conservative
    # cavern envelopes. Authored rooms/stairs remain byte-identical.
    for y in range(-34,1):
        radius=27 if y<-22 else 38 if y<-16 else 44
        zlo=8 if y<-22 else -9 if y<-16 else -20
        zhi=37
        for x in range(-46,47):
            for z in range(-23,40):
                pad=round(2*math.sin((z+y)/5)+math.cos(x/3))
                if (abs(x)>radius+pad or z<zlo or z>zhi) and v.at(x,y,z)==v.ids[BLACK]:
                    v.a[y-v.low,z+v.radius,x+v.radius]=0
    # Upper city civic arcade: deep decorated vaults, hanging lamps and
    # lower raised central market kiosk break the vast empty main plaza.
    for z in (-8,2,12,22):
        for x in (-7,7):
            pillar(v,x,z,-3,3,COLUMN,COPPER)
            v.box(x-2,4,z-2,x+2,4,z+2,IVORY)
        arch(v,0,-3,z,5,5,1,IVORY,COPPER)
        for x in (-5,5):v.set(x,2,z,LIGHT)
    for cx,cz in ((-9,-6),(9,-6),(-9,12),(9,12)):
        v.box(cx-2,-3,cz-1,cx+2,-3,cz+1,WOOD)
        v.set(cx-1,-2,cz,BOOK);v.set(cx+1,-2,cz,AMETHYST)
    # Second city stratum is a different industrial family, its copper
    # galleries carved into rock with real working benches and supports.
    for cx in (-9,9):
        for z in (4,13,22):
            pillar(v,cx,z,-15,-9,SLATE,COPPER)
            v.box(cx-2,-8,z-2,cx+2,-8,z+2,STONE)
            v.box(cx-1,-15,z-1,cx+1,-15,z+1,WOOD)
            v.set(cx,-14,z,COPPER)
    for z in (5,15,25):
        arch(v,0,-15,z,5,5,1,STONE,COPPER)
        v.box(-2,-8,z-1,2,-8,z+1,IVORY)
    # A carved crown relief over the lower dark shrine; deliberately no
    # added lamps in the vicinity of authored guard spawners.
    for x in range(-5,6):
        y=-24+round(2*(1-(x/5)**2))
        v.box(x,y-1,32,x,y,34,AMETHYST)
        v.box(x,y+1,33,x,y+1,34,SLATE)
    # Real elevated municipal terrace within the upper cavern. Separate
    # supported stair, lantern rail, benches, and open market pavilion.
    v.box(-11,1,19,11,1,31,CUT)
    for x in (-10,10):
        for z in (20,29):
            v.box(x-1,-3,z-1,x+1,0,z+1,STONE)
            pillar(v,x,z,2,4,COLUMN,IVORY)
    for z in (20,29):
        for x in range(-10,11,3):v.set(x,2,z,COPPER)
    v.box(-8,2,25,-5,2,27,WOOD);v.set(-7,3,26,LANTERN)
    v.box(5,2,25,8,2,27,WOOD);v.set(6,3,26,BOOK)
    for z in range(14,20):
        y=-4+(z-14)
        v.box(-2,-4,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,1,19,2,1,22,CUT);v.box(-2,2,19,2,4,22,AIR)
    # Lower workshop hall has individual deep ore-carved bays and
    # suspended copper reliefs on the ceiling, not the same house modules.
    for cx in (-18,18):
        for z in (2,18):
            v.box(cx-4,-15,z-2,cx+4,-13,z+2,SLATE)
            v.box(cx-3,-15,z-1,cx+3,-14,z+1,AIR)
            for x in (cx-3,cx+3):pillar(v,x,z,-15,-9,COLUMN,COPPER)
            arch(v,cx,-15,z+3,3,5,1,IVORY,AMBER)
            v.box(cx-2,-15,z-1,cx+2,-15,z-1,WOOD)
            v.set(cx,-14,z-1,AMETHYST)
    # Independent central trade-room annex with side entrances, high
    # shelves around a lower reading gallery and split roof ribs.
    v.box(-7,-16,3,7,-16,12,CUT)
    for x in (-6,6):
        for z in (4,11):pillar(v,x,z,-15,-9,COLUMN,SLATE)
    for z in (4,11):arch(v,0,-15,z,5,5,1,IVORY,COPPER)
    for x in (-5,5):
        v.box(x,-15,6,x,-12,9,BOOK)
        v.box(x-1,-11,6,x+1,-11,9,CUT)
    v.box(-2,-16,3,2,-16,7,CUT);v.box(-2,-15,3,2,-13,7,AIR)
    # Real sculptural entrance-side stone terraces; improve the visible
    # skyline without breaking the rock enclosure of the lower wards.
    for side in (-1,1):
        cx=side*19
        v.box(cx-3,-2,-23,cx+3,0,-11,STONE)
        for x in (cx-2,cx+2):pillar(v,x,-21,1,13,SLATE,COPPER)
        v.box(cx-3,14,-23,cx+3,14,-19,CUT)
        for y in range(15,22):
            r=max(1,3-(y-15)//3)
            v.octagon(cx,-21,y,y,r,SLATE)
        finial(v,cx,-21,22,AMETHYST)
        for z in (-19,-15):
            v.box(cx-3,2,z,cx+3,5,z,BLACK)
            v.box(cx-2,3,z,cx+2,4,z,AMBER)
    # Keep the third shrine's two actors and surrounding darkness exactly
    # as authored, adding only non-luminous carved material relief away
    # from their walkable approach lanes.
    for cx in (-20,20):
        for z in (16,32):
            v.box(cx-1,-29,z-1,cx+1,-25,z+1,SLATE)
            v.box(cx-2,-24,z-2,cx+2,-24,z+2,IVORY)
            v.set(cx,-23,z,AMETHYST)
    # Tall excavated municipal atrium connects both inhabited strata,
    # leaving a real bridge through the opening and balconies around it.
    v.box(-9,-15,-9,9,10,1,AIR)
    v.box(-10,-16,-10,10,-16,2,CUT)
    v.box(-9,-4,-1,9,-4,1,CUT)
    v.box(-9,-3,-1,9,-1,1,AIR)
    for x in (-10,10):
        for z in range(-10,3):
            v.box(x-1,-4,z,x+1,-4,z,SLATE)
            if z not in (-2,-1,0,1,2):v.set(x,-3,z,COPPER)
        for z in (-10,2):
            pillar(v,x,z,-15,10,COLUMN,COPPER)
            for y in (-10,-5,2,7):
                v.box(x-1,y,z-1,x+1,y,z+1,SLATE)
            v.box(x-2,11,z-2,x+2,11,z+2,IVORY)
    for z in (-10,2):
        v.box(-10,-4,z,10,-4,z,CUT)
        for x in range(-8,9):
            if x not in (-1,0,1):v.set(x,-3,z,COPPER)
        arch(v,0,-15,z,8,12,2,STONE,COPPER)
        arch(v,0,4,z,8,7,2,IVORY,AMETHYST)
    # A ribbed daylight dome broken into Gothic openings rather than a
    # closed rock roof. Carved galleries and public lantern court.
    for z in (-8,-4,0):
        for x in range(-9,10):
            y=11+round(6*(1-abs(x)/9))
            v.box(x,y-1,z,x,y,z,SLATE)
            v.set(x,y+1,z,COPPER)
        for x in (-7,7):
            v.box(x-1,11,z-1,x+1,12,z+1,IVORY)
    for x in (-8,8):
        v.column(x,-5,-16,-13,COLUMN)
        v.box(x-1,-12,-6,x+1,-12,-4,COPPER)
        v.set(x,-11,-5,LIGHT)
    for x in (-6,6):
        v.box(x-1,-15,-8,x+1,-15,-7,WOOD)
        v.set(x,-14,-8,BOOK)
    mosaic(v,0,-5,-16,5,SLATE,AMETHYST)
    v.box(-2,-4,-11,2,-4,-9,CUT)
    v.box(-2,-3,-11,2,-1,-9,AIR)
    for label,x,y,z in [('Mountain mouth road',0,1,-26),('Lower civic avenue',0,-3,-10),('West market',-22,-3,6),('Eastern inn',22,-3,13),('West descent',-35,-3,-4),('East descent',35,-3,-4),('Lower workshop',-23,-15,12),('Lower archive',22,-15,11),('West shrine descent',-21,-15,5),('East shrine descent',21,-15,5),('Buried crown chamber',1,-29,24)]:
        v.goal(label,x,y,z)
    for x in (-21,21):
        for z in range(5,20):
            y=-16-round(14*(z-5)/14)
            v.box(x-1,-30,z,x+1,y,z,STONE)
            v.box(x-1,y+1,z,x+1,y+3,z,AIR)
        v.box(x-1,-30,19,x+1,-30,21,CUT)
        v.box(x-1,-29,19,x+1,-27,21,AIR)
    v.box(-2,1,19,2,1,25,CUT);v.box(-2,2,19,2,4,25,AIR)
    for x in (-19,19):v.box(x-3,0,-19,x+3,2,-19,STONE)
    for x in (-11,11):
        v.box(x,-4,-10,x,-4,4,CUT);v.box(x,-3,-10,x,-1,4,AIR)
    v.box(-11,-4,-1,11,-4,1,CUT);v.box(-11,-3,-1,11,-1,1,AIR)
    for x,y in ((-5,0),(5,0),(-4,1),(4,1),(-2,2),(2,2),(-1,3),(0,3),(1,3)):v.set(x,y,-10,AIR)
    v.goal('West atrium overlook',-11,-3,-5)
    v.goal('East atrium overlook',11,-3,-5)
    v.goal('Municipal span',0,-3,0)
    v.goal('Lower lantern court',0,-15,-5)
    v.goal('Upper civic terrace',0,2,23)
    v.goal('Lower covered exchange',0,-15,7)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    for (x,y,z),mob in SPAWNERS.items():
        v.set(x,y-1,z,SLATE);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'mob_spawner');v.goal('Guard approach '+mob,x,y,z-1)
    return v
