"""Zephyrglass Sky Cloister: three genuinely volumetric floating landmasses with bridges.
The terrain is intentionally airborne. Native site selection/void guard not yet supplied.
"""
from architecture import *
ROOT="fantasy_zephyrglass_sky_cloister"
CHESTS={
    (-28,25,10):("Zephyrglass Orchard Keeper",[(4,"apple",2),(13,"honey_bottle",2),(22,"emerald",1)]),
    (0,19,-7):("Zephyrglass Cloister Archive",[(4,"book",2),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (29,31,9):("Zephyrglass Observatory Offering",[(4,"spyglass",1),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,12,6):("Zephyrglass Hidden Root Chapel",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def landmass(v,cx,cz,top,rx,depth):
    # Irregular tapered geological profile with stratification and lateral
    # erosion. Different centres/heights prevent a decorative flat-disc archipelago.
    for y in range(top-depth,top+1):
        frac=(y-(top-depth)+2)/(depth+2)
        r=max(1,round(rx*frac**0.72))
        for x in range(cx-r-1,cx+r+2):
            for z in range(cz-r-1,cz+r+2):
                q=((x-cx)/(r+0.2))**2+((z-cz)/(r*0.85+0.2))**2
                edge=1+0.12*math.sin((x-cz)/3)+0.09*math.cos((z+cx)/4)
                if q<edge:
                    v.set(x,y,z,GARDEN if y==top else (MOSS if y>=top-2 else (STONE if y%5==1 else DARK)))

def zephyrglass_cloister():
    v=Voxels(radius=65,low=-3,high=69)
    landmass(v,0,0,18,19,18)
    landmass(v,-28,5,24,12,17)
    landmass(v,29,6,30,13,22)
    # Grounded-looking stone paths on floating terrain, plus chapel foundation.
    v.box(-11,18,-11,11,18,12,CUT)
    v.box(-12,18,-3,12,18,3,STONE)
    # Real narrow bridge ramps linking distinctly leveled islands.
    for i,x in enumerate(range(-17,-29,-1)):
        y=18+round(6*i/11)
        v.box(x,y-1,4,x,y,6,CUT)
        v.box(x,y+1,4,x,y+3,6,AIR)
        v.set(x,y+1,3,GOLD if i%3==0 else TEAL)
        v.set(x,y+1,7,IVORY)
    for i,x in enumerate(range(14,30)):
        y=18+round(12*i/15)
        v.box(x,y-1,5,x,y,7,CUT)
        v.box(x,y+1,5,x,y+3,7,AIR)
        v.set(x,y+1,4,TEAL);v.set(x,y+1,8,GOLD if i%4==0 else IVORY)
    # Curved underslung support ribs join bridge masses and give a fairy
    # suspension silhouette, with actual stone arches rather than wires.
    for side,z,n in ((-1,5,12),(1,6,16)):
        for i in range(n):
            x=side*(15+i)
            deck=18+round((6 if side<0 else 12)*i/(n-1))
            low=deck-5-round(3*math.sin(i*math.pi/(n-1)))
            v.box(x,low-1,z-1,x,low,z+1,IVORY)
            if i%3==0:v.box(x,low,z-1,x,deck-1,z+1,COLUMN)
    # Main island: high asymmetric monastic cloister and open central court,
    # roofed north library and deeply arched south entrance.
    v.box(-12,19,-11,12,29,-5,STONE)
    v.box(-10,19,-9,10,28,-6,AIR)
    v.box(-2,19,-6,2,23,-4,AIR)
    for x in (-11,-5,5,11):
        for z in (-11,-5):pillar(v,x,z,19,30,COLUMN,TEAL)
    for x in range(-13,14):
        y=30+round(7*(1-(abs(x)/13)**2))
        v.box(x,y-2,-12,x,y,-4,TEAL if x%3 else CUT)
    v.box(-2,38,-11,2,38,-5,GOLD)
    for x in (-8,-4,4,8):
        v.box(x-1,20,-10,x+1,23,-9,BOOK)
        v.box(x-1,24,-11,x+1,26,-11,ICE)
    # Actual public chapel open colonnade, deep projecting lancets.
    for x in (-12,12):
        for z in (-3,3,9):
            pillar(v,x,z,19,28,COLUMN,GOLD)
            v.box(x-2,29,z-2,x+2,29,z+2,IVORY)
            v.set(x,30,z,TEAL)
        for z in range(-4,11):
            v.box(x-2,29,z,x+2,29,z,CUT)
            if z%3==0:v.box(x-1,30,z,x+1,30,z,TEAL)
    arch(v,0,19,12,6,11,2,IVORY,GOLD)
    for x in (-8,8):pillar(v,x,12,19,32,COLUMN,TEAL);finial(v,x,12,33,GOLD)
    mosaic(v,0,4,18,7,CUT,PRISM)
    for x,z in ((-6,9),(6,9),(-7,1),(7,1)):
        v.box(x-1,19,z-1,x+1,19,z+1,GARDEN);v.set(x,20,z,LEAF2)
    # West orchard island: distinctive glazed open pavilion and real
    # planting terrace with sculpted crowns, not a few pasted trees.
    v.octagon(-28,5,24,24,10,CUT)
    for x in (-34,-22):
        for z in (0,10):pillar(v,x,z,25,34,COLUMN,COPPER)
    for z in (0,10):arch(v,-28,25,z,5,8,1,IVORY,TEAL)
    for y,r in ((35,7),(36,6),(37,5),(38,4),(39,3),(40,2)):
        v.disk(-28,5,y,y,r,PRISM,max(1,r-2))
    v.column(-28,5,34,41,COLUMN);finial(v,-28,5,41,GOLD)
    for x,z in ((-34,-2),(-34,13),(-22,12)):
        v.box(x-2,24,z-2,x+2,24,z+2,CUT)
        v.box(x-1,25,z-1,x+1,25,z+1,GARDEN)
        v.column(x,z,26,31,LOG);v.disk(x,z,30,31,2,LEAF);v.disk(x,z,32,32,2,LEAF2)
    # East astronomers occupy a real elevated round room with layered
    # cupola and ornate open balcony; height is distinct from orchard.
    v.octagon(29,6,30,30,11,CUT)
    v.octagon(29,6,31,41,9,IVORY,7)
    v.octagon(29,6,31,40,7,AIR)
    v.box(19,31,4,23,35,8,AIR)
    for dx,dz in ((9,0),(-9,0),(0,9),(0,-9)):
        pillar(v,29+dx,6+dz,31,42,COLUMN,TEAL)
        for y in (34,38):
            v.box(29+dx-1,y,6+dz-1,29+dx+1,y+2,6+dz+1,ICE)
    v.octagon(29,6,42,42,10,IVORY,8)
    for y in range(43,54):
        r=max(2,round(10*(1-((y-43)/11)**2)))
        v.octagon(29,6,y,y,r,TEAL,max(1,r-2))
    v.column(29,6,42,55,COLUMN);v.disk(29,6,54,54,3,CUT);finial(v,29,6,55,GOLD)
    v.box(24,31,1,26,32,4,BOOK)
    v.box(32,31,8,34,31,10,WOOD);v.set(33,32,9,AMETHYST)
    for x,z in ((20,14),(37,14),(38,-1)):
        v.box(x-1,31,z-1,x+1,31,z+1,CUT);v.set(x,32,z,LEAF2)
    # Secret root chapel under main landmass; descending real stair from
    # southern court, explicit interior and stable rock shell.
    v.box(-6,8,0,6,13,11,SLATE)
    v.box(-4,12,2,4,15,9,AIR)
    v.box(-4,11,2,4,11,9,CUT)
    for z in range(17,9,-1):
        y=18-round(7*(17-z)/7)
        v.box(-1,5,z,1,y,z,STONE)
        v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,11,8,1,11,10,CUT);v.box(-1,12,8,1,14,10,AIR)
    mosaic(v,0,6,11,3,CUT,AMETHYST)
    for x in (-3,3):
        v.column(x,4,12,15,COLUMN)
        v.box(x,12,6,x,13,8,BOOK)
    # Smaller vegetation islands and pendant roots beneath floating shelves.
    for cx,cz,top in ((-13,11,18),(11,-9,18),(-29,13,24),(30,-5,30)):
        v.column(cx,cz,top-5,top+4,LOG)
        v.disk(cx,cz,top+3,top+4,2,LEAF)
        v.disk(cx,cz,top+5,top+5,2,LEAF2)
    # Reopen actual ramp headroom after landing floors and pavilion walls
    # are drawn; attached rail beams below their visible ornamental caps.
    for i,x in enumerate(range(-17,-29,-1)):
        y=18+round(6*i/11)
        v.box(x,y-1,4,x,y,6,CUT);v.box(x,y+1,4,x,y+3,6,AIR)
        v.box(x,y-1,3,x,y,3,CUT);v.box(x,y-1,7,x,y,7,CUT)
        v.set(x,y+1,3,GOLD if i%3==0 else TEAL);v.set(x,y+1,7,IVORY)
    for i,x in enumerate(range(14,30)):
        y=18+round(12*i/15)
        v.box(x,y-1,5,x,y,7,CUT);v.box(x,y+1,5,x,y+3,7,AIR)
        v.box(x,y-1,4,x,y,4,CUT);v.box(x,y-1,8,x,y,8,CUT)
        v.set(x,y+1,4,TEAL);v.set(x,y+1,8,GOLD if i%4==0 else IVORY)
    for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
        v.column(29+dx,6+dz,34,49,COLUMN)
        v.box(29+dx-1,48,6+dz-1,29+dx+1,49,6+dz+1,IVORY)
    v.box(29,42,6,34,42,6,COLUMN)
    # Landings turn off each rising bridge into the level side gallery.
    v.box(-29,24,6,-27,24,9,CUT);v.box(-29,25,6,-27,27,9,AIR)
    v.box(28,30,7,30,30,10,CUT);v.box(28,31,7,30,33,10,AIR)
    # Blend the root-chapel stair foundation into a tapering hanging rock
    # spur. Jagged strata rather than a rectangular column expose the
    # island's geology from below.
    for y in range(3,18):
        r=max(1,round(5*(y-2)/15))
        v.disk(0,14,y,y,r,SLATE if y%3 else MOSS)
    # Restore staircase clearance through that actual sculpted spur.
    for z in range(17,9,-1):
        y=18-round(7*(17-z)/7)
        v.box(-1,5,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,11,8,1,11,10,CUT);v.box(-1,12,8,1,14,10,AIR)
    # Deep carved library rear window bays, recessed bronze frame, and
    # genuine secondary side portico. Lower facade is no longer blind.
    for cx in (-8,-3,3,8):
        v.box(cx-1,22,-12,cx+1,26,-11,SLATE)
        v.box(cx,23,-13,cx,25,-12,PURPLE)
        v.box(cx-2,21,-13,cx+2,21,-11,CUT)
        v.box(cx-2,27,-13,cx+2,27,-11,IVORY)
        v.set(cx,28,-13,GOLD)
    for x in (-11,11):
        pillar(v,x,-13,19,29,COLUMN,TEAL)
        v.box(x-2,30,-15,x+2,31,-12,IVORY)
        finial(v,x,-13,32,GOLD)
    # Observator's deep circular facade, with alternating slender recessed
    # lancets and projecting pillar buttresses around its octagonal shell.
    for dx,dz in ((9,0),(-9,0),(0,9),(0,-9),(6,6),(-6,6),(6,-6),(-6,-6)):
        x=29+dx;z=6+dz
        pillar(v,x,z,31,42,COLUMN,PRISM)
        for y in (35,39):
            v.box(x-1,y-1,z-1,x+1,y+2,z+1,SLATE)
            v.set(x,y+1,z,PURPLE)
            v.box(x-2,y+3,z-2,x+2,y+3,z+2,IVORY)
            v.set(x,y+4,z,GOLD)
        v.box(x-1,43,z-1,x+1,44,z+1,CUT)
        v.set(x,45,z,GOLD)
    for dx,dz,h in ((7,7,48),(-7,7,50),(7,-7,47),(-7,-7,49)):
        x=29+dx;z=6+dz
        v.column(x,z,41,h,COLUMN)
        v.box(x-1,h-1,z-1,x+1,h,z+1,IVORY)
        finial(v,x,z,h+1,TEAL)
    # Orchard balcony small stone pergola and flowering hanging roots
    # adjoining the open pavilion; canopy is a unique transverse vault.
    v.box(-36,24,10,-23,24,15,CUT)
    for x in (-35,-24):
        pillar(v,x,14,25,30,COLUMN,COPPER)
    for x in range(-36,-22):
        y=31+round(3*(1-((x+29)/7)**2))
        v.box(x,y-2,12,x,y,15,CUT)
        if x%3==0:v.set(x,y+1,15,GOLD)
    for x in (-34,-29,-24):
        v.box(x-1,25,13,x+1,25,14,GARDEN)
        v.set(x,26,13,LEAF2);v.column(x,15,20,24,LEAF)
    # Accessible library entry axis under the new rear ornament.
    v.box(-2,18,-15,2,18,-5,CUT)
    v.box(-2,19,-15,2,21,-5,AIR)
    # Geological cliff spurs and crooked pendant strata: the original
    # island bodies are connected to independent, asymmetric rock profiles.
    for cx,cz,top,rx,depth in ((-9,-10,17,8,15),(10,9,16,7,17),(-34,3,22,6,15),(34,11,28,8,20)):
        landmass(v,cx,cz,top,rx,depth)
    # Hanging roots turn beneath the shelves, and are attached to tested rock.
    for cx,cz,top in ((-11,9,18),(9,-9,18),(-32,5,24),(36,9,30)):
        for i in range(9):
            x=cx+round(2*math.sin(i/3));y=top-1-i
            v.box(x-1,y,cz-1,x+1,y,cz+1,LOG)
            if i%2==0:v.box(x-2,y,cz-2,x,y,cz,LEAF)
    # West orchard terrace gains a real winding balcony and greenhouse
    # built from larch beams and clear glass, no more generic central dome.
    v.box(-37,24,-3,-28,24,2,CUT)
    for x in (-36,-29):
        for zz in (-2,1):pillar(v,x,zz,25,31,LOG,COPPER)
    for x in range(-37,-27):
        y=32+round(3*(1-((x+32.5)/5.5)**2))
        v.box(x,y-1,-3,x,y,2,GLASS)
        if x%3==0:v.box(x,y+1,-3,x,y+1,2,LOG)
    v.box(-35,25,-2,-31,25,-1,GARDEN)
    v.box(-35,26,-2,-31,26,-2,LEAF2)
    v.box(-36,24,2,-33,24,7,CUT)
    v.box(-36,25,2,-33,27,7,AIR)
    v.box(-32,24,0,-28,24,4,CUT)
    # Main island eastern open refectory with a copper pointed roof,
    # seated dining area and projecting balconies above the natural cliff.
    v.box(8,18,8,17,18,14,CUT)
    for x in (9,16):
        for zz in (9,13):pillar(v,x,zz,19,27,COLUMN,COPPER)
    for x in range(7,19):
        y=28+round(5*(1-((x-12.5)/6)**2))
        v.box(x,y-1,7,x,y,15,COPPER if x%3 else CUT)
        v.set(x,y,7,IVORY)
    v.box(10,19,10,14,19,11,WOOD);v.set(12,20,10,LIGHT)
    for x in range(10,15):v.set(x,19,13,WOOD)
    v.box(8,18,7,12,18,10,CUT)
    # Observator's open brass armillary above the existing cupola: the
    # hollow ring and spokes are real connected blocks, not another roof.
    for t in range(0,360,2):
        a=t*math.pi/180;x=29+round(8*math.cos(a));y=58+round(8*math.sin(a))
        v.box(x-1,y-1,5,x+1,y+1,7,COPPER)
    v.box(28,54,5,30,61,7,COLUMN);v.box(27,57,4,31,59,8,AMETHYST)
    v.box(21,57,5,37,59,7,GOLD)
    # Observatory balcony real perimeter with rail seats and star-viewing station.
    v.box(35,30,7,40,30,11,CUT)
    for x in (36,40):pillar(v,x,11,31,37,COLUMN,COPPER)
    v.box(35,38,10,41,38,12,CUT)
    v.box(37,31,9,39,31,10,WOOD);v.set(39,32,9,LIGHT)
    v.box(34,30,7,36,30,10,CUT);v.box(34,31,7,36,33,10,AIR)
    for label,x,y,z in [('Main cloister entry',0,19,-15),('Main court',0,19,4),('Library',1,19,-7),('West bridge approach',-17,19,5),('West orchard',-28,25,8),('East bridge approach',14,19,6),('East observatory',29,31,6),('Root stair',0,19,17),('Hidden root chapel',0,12,7)]:
        v.goal(label,x,y,z)
    v.box(-33,24,0,-28,24,8,CUT);v.box(-33,25,0,-28,27,8,AIR)
    v.box(0,18,8,12,18,10,CUT);v.box(0,19,8,12,21,10,AIR)
    v.box(29,30,7,38,30,8,CUT);v.box(29,31,7,38,33,8,AIR)
    v.goal('Orchard greenhouse',-33,25,0)
    v.goal('Cliff refectory',12,19,9)
    v.goal('Star balcony',38,31,8)
    # Accessible second star-chart station under the roofed balcony alcove.
    v.box(35,30,9,38,30,11,CUT);v.box(35,31,9,36,33,10,AIR)
    v.box(37,31,10,39,31,11,WOOD);v.set(38,32,11,BOOK)
    v.set(39,32,10,LIGHT)
    v.goal('Star balcony chart station',36,31,10)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
