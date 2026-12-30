"""Saffron Sandglass Works: desert glassmaking workshops and windcatcher courtyard.
Static kilns and glassmaking props; no custom recipes or fire logic.
"""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT="fantasy_saffron_sandglass_works"
AMBER="orange_stained_glass"; REDSAND="red_sandstone"
CHESTS={
    (-12,1,7):("Saffron Glassblower's Cabinet",[(4,"glass",3),(13,"coal",2),(22,"gold_ingot",1)]),
    (12,2,-1):("Saffron Caravan Trade Samples",[(4,"glass_bottle",2),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,-5,9):("Saffron Sealed Recipe Vault",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"gold_ingot",1)]),
}
SPAWNERS={}

def saffron_sandglass():
    v=Voxels(radius=42,low=-12,high=40)
    # Curved dune shoulders and district-specific foundations.
    for cx,cz,r in ((-15,0,15),(15,0,14),(0,7,13),(0,-13,13),(-20,14,9),(19,15,9)):
        for y in range(-3,1):
            v.octagon(cx,cz,y,y,r+(1 if y<-1 else 0),REDSAND if y<0 else SAND)
    v.box(-24,-3,-10,-6,0,12,REDSAND);v.box(5,-3,-11,24,0,12,REDSAND)
    v.box(-2,-3,-21,2,0,21,REDSAND)
    for cx,cz,r,h in ((-23,-17,8,2),(22,-15,7,2),(-27,-2,6,3),(26,4,7,3),(-13,19,6,1),(14,20,7,2)):
        for y in range(-3,h+1):
            rr=max(2,r-(y+3)//2)
            v.disk(cx,cz,y,y,rr,REDSAND if y<0 else SAND)
    # West kiln workshop: three uniquely sized domed kiln volumes with
    # actual open maintenance space, tapered chimneys and copper trim.
    v.box(-24,1,-10,-6,9,12,SAND)
    v.box(-22,1,-8,-8,8,10,AIR)
    v.box(-14,1,11,-10,5,13,AIR)
    for z in (-8,-1,6):pillar(v,-24,z,1,10,COLUMN,COPPER)
    for z in (-7,0,7):
        v.box(-24,4,z-1,-23,7,z+1,AMBER)
        v.box(-25,3,z-2,-23,3,z+2,REDSAND)
        v.box(-25,8,z-2,-23,8,z+2,CUT)
    v.box(-25,10,-11,-5,10,13,REDSAND)
    for cx,cz,r,h in ((-19,-5,4,17),(-18,3,5,19),(-11,6,3,15)):
        for y in range(11,h):
            rr=max(1,round(r*(1-((y-11)/(h-10))**2)))
            v.octagon(cx,cz,y,y,rr,REDSAND,max(1,rr-2))
        v.column(cx,cz,10,h+3,COPPER)
        v.box(cx-1,h+1,cz-1,cx+1,h+1,cz+1,SLATE)
        v.box(cx-2,h+2,cz-2,cx+2,h+2,cz+2,SAND)
        v.box(cx-1,h+3,cz-1,cx+1,h+3,cz+1,COPPER)
    # Actual decorative static furnace mouths and worktables.
    for z in (-5,1,7):
        v.box(-22,1,z-1,-19,4,z+1,SLATE)
        v.box(-19,2,z,-19,3,z,COPPER)
        v.set(-19,2,z,LIGHT)
        v.box(-17,1,z-1,-15,1,z+1,WOOD)
        v.set(-16,2,z,GLASS)
    # East sample gallery: open pointed courts, carved triple-dimension
    # portal and a high vaulted roof of stacked desert brick.
    v.box(6,1,-10,23,1,11,CUT)
    for x in (8,21):
        for z in (-9,10):pillar(v,x,z,2,12,COLUMN,COPPER)
    for z in (-9,10):arch(v,15,2,z,6,9,2,SAND,REDSAND)
    for x in range(5,25):
        y=13+round(7*(1-((x-15)/10)**2))
        v.box(x,y-2,-11,x,y,12,REDSAND if x%4 else SAND)
        if x%3==0:v.box(x,y,-12,x,y+1,-11,COPPER)
    for x in (9,15,21):
        v.box(x-2,2,-5,x+2,2,-4,WOOD)
        v.set(x-1,3,-5,AMETHYST);v.set(x+1,3,-5,GLASS)
    for x in (8,21):
        for z in (-4,3):
            v.box(x,3,z-1,x,7,z+1,AMBER)
            v.box(x-1,2,z-2,x+1,2,z+2,SAND)
            v.box(x-1,8,z-2,x+1,8,z+2,COPPER)
    # Tall asymmetric windcatchers. Real open voids and fins distinguish
    # their profile from standard round towers or ornamental domes.
    for cx,cz,h in ((-20,14,30),(19,15,26)):
        v.box(cx-4,0,cz-4,cx+4,h,cz+4,SAND)
        v.box(cx-2,1,cz-2,cx+2,h-1,cz+2,AIR)
        for y in (5,11,17,h-2):
            v.box(cx-5,y,cz-5,cx+5,y,cz+5,REDSAND)
        for x in (cx-4,cx+4):
            v.box(x,h-9,cz-2,x,h-1,cz+2,AIR)
            for z in (-2,0,2):v.column(x,cz+z,h-9,h-1,COLUMN)
        for z in (cz-4,cz+4):
            v.box(cx-2,h-9,z,cx+2,h-1,z,AIR)
            for x in (cx-2,cx,cx+2):v.column(x,z,h-9,h-1,COLUMN)
        v.box(cx-5,h,cz-5,cx+5,h,cz+5,CUT)
        for x in (cx-4,cx+4):v.box(x,h+1,cz-4,x,h+3,cz+4,REDSAND)
        for z in (cz-4,cz+4):v.box(cx-4,h+1,z,cx+4,h+3,z,REDSAND)
        for x in (cx-4,cx+4):
            for z in (cz-4,cz+4):v.set(x,h+4,z,GOLD)
    # Open shaded central courtyard and sculptural sandglass fountain.
    mosaic(v,0,-1,0,9,SAND,REDSAND)
    v.disk(0,7,-1,-1,4,PRISM)
    v.disk(0,7,0,0,3,WATER)
    v.disk(0,7,0,0,4,CUT,4)
    for x in (-5,5):
        for z in (3,10):pillar(v,x,z,1,8,COLUMN,COPPER)
    for x in range(-6,7):
        y=9+round(3*(1-(x/6)**2))
        v.box(x,y-2,3,x,y,10,SAND if x%3 else COPPER)
    # Carved monumental dune facade, wide entry with triple arch and
    # thick, angular pilasters in decorative warm palette.
    for x in (-8,8):
        v.box(x-3,1,-20,x+3,15,-14,REDSAND)
        for z in (-20,-14):pillar(v,x,z,1,16,COLUMN,COPPER)
        v.box(x-4,16,-21,x+4,17,-13,SAND)
        for xx in (x-2,x+2):v.box(xx,18,-20,xx,20,-14,COPPER)
    for z in (-20,-18,-16):arch(v,0,1,z,5,11,2,SAND,REDSAND)
    v.box(-6,14,-20,6,15,-16,CUT)
    for x in range(-5,6,2):
        v.box(x-1,16,-20,x+1,17,-17,REDSAND);v.set(x,18,-18,GOLD)
    # Hidden subterranean recipe vault with real stair, varied alcoves.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    mosaic(v,0,9,-6,4,CUT,COPPER)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,COLUMN,COPPER)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Dune gardens with asymmetrical stone boulders and drought-resistant
    # ornamental clusters. Natural wavy border breaks rectangular foundation.
    for cx,cz,r in ((-22,-17,5),(21,-15,4),(-25,4,3),(25,4,4),(-13,19,4),(14,20,5)):
        for y in range(-2,1):v.disk(cx,cz,y,y,max(2,r-(y+2)//2),REDSAND if y<0 else SAND)
        v.set(cx,1,cz,GARDEN);v.set(cx,2,cz,LEAF);v.set(cx+1,1,cz,LEAF)
        v.box(cx-2,1,cz-1,cx-1,2,cz+1,CUT)
    # Deep carved desert screenwork, recessed tower vents with projecting
    # stone brackets, and fine geometric relief on the actual tower walls.
    for cx,cz,h in ((-20,14,30),(19,15,26)):
        for side in (-1,1):
            x=cx+side*4
            for y in range(6,h-11,6):
                v.box(x-side,y,cz-2,x+side*1,y+3,cz+2,REDSAND)
                v.box(x+side*2,y+1,cz-1,x+side*2,y+2,cz+1,AMBER)
                v.box(x+side*1,y-1,cz-3,x+side*3,y-1,cz+3,SAND)
                v.box(x+side*1,y+4,cz-2,x+side*3,y+4,cz+2,COPPER)
                v.set(x+side*3,y+3,cz,GOLD)
                for z in (-3,3):v.column(x+side*2,cz+z,y,y+3,COLUMN)
        for x in (cx-4,cx+4):
            for z in (cz-4,cz+4):
                v.column(x,z,1,h-2,COLUMN)
                for y in (5,11,17,h-2):
                    v.box(x-1,y,z-1,x+1,y,z+1,REDSAND)
    # Dyer/glass merchants occupy a real covered sample stall beside the
    # central court. Curved canopy and layered carved doors differ from
    # the kiln roof and raised wind towers.
    for x in (-5,5):
        for z in (-12,-7):pillar(v,x,z,1,7,COLUMN,COPPER)
    for x in range(-6,7):
        y=8+round(3*(1-(x/6)**2))
        v.box(x,y-2,-13,x,y,-6,SAND if x%3 else COPPER)
        v.set(x,y+1,-13,GOLD if x%3==0 else REDSAND)
    for cx in (-4,4):
        v.box(cx-1,1,-9,cx+1,1,-8,WOOD)
        v.set(cx,2,-9,GLASS)
    # Low natural dunes extend unevenly beyond the workshop perimeter,
    # rough sandstone and moss pockets break the rigid slab shape.
    for cx,cz,r in ((-27,-7,4),(27,-2,4),(-23,19,4),(24,17,4),(-16,-21,4)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,max(2,r-(y+3)//2),REDSAND if y<0 else SAND)
        for dx,dz in ((0,0),(-1,1),(2,-1)):
            v.set(cx+dx,1,cz+dz,CUT if dx else GARDEN)
            if dx==0:v.set(cx+dx,2,cz+dz,LEAF)
    # West kiln wall now has a genuine vaulted covered service corridor and
    # a low tall-open vent metalwork bay with benches and sample storage.
    v.box(-33,-3,-6,-24,0,9,REDSAND)
    for x in (-32,-25):
        for z in (-5,1,8):pillar(v,x,z,1,10,COLUMN,COPPER)
    for z in (-5,8):arch(v,-28,1,z,3,7,1,SAND,REDSAND)
    for x in range(-33,-23):
        y=11+round(4*(1-((x+28.5)/5)**2))
        v.box(x,y-1,-6,x,y,9,COPPER if x%3 else REDSAND)
    for z in (-3,1,5):
        v.box(-31,1,z,-29,1,z+1,WOOD)
        v.set(-30,2,z,GLASS)
        v.box(-33,4,z-1,-32,7,z+1,REDSAND)
        v.box(-33,5,z,-33,6,z,AMBER)
    v.box(-28,0,3,-22,0,6,CUT);v.box(-28,1,3,-22,4,6,AIR)
    # Different style elevated observation room in east tower: actual stair,
    # connected landing, pierced gallery and decorated parapets.
    v.box(17,0,9,21,0,14,CUT);v.box(17,1,10,21,4,13,AIR)
    v.box(17,12,13,21,12,17,SAND)
    ex,ez=supported_spiral(v,19,15,1,12,2)
    v.box(ex,13,ez,ex,15,ez,AIR)
    v.box(18,13,14,20,15,14,AIR)
    v.box(14,12,12,17,12,18,CUT)
    v.box(14,13,13,17,15,17,AIR)
    for z in (12,18):
        v.box(14,13,z,17,13,z,REDSAND)
        v.column(14,z,13,18,COLUMN)
    v.box(13,19,11,18,19,19,SAND)
    for x in range(13,19):v.set(x,20,11,COPPER)
    v.box(15,13,15,16,13,16,WOOD);v.set(15,14,16,LIGHT)
    # Western tower acquires carved stepped crown and a patterned, sun-facing
    # terrace at the top, rather than identical brick block caps.
    cx=-20;cz=14;h=30
    for y,r in ((31,5),(32,4),(33,4),(34,3),(35,2)):
        v.octagon(cx,cz,y,y,r,REDSAND,max(1,r-2))
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            v.set(cx+dx,y,cz+dz,CUT)
    v.column(cx,cz,30,36,COLUMN);finial(v,cx,cz,36,COPPER)
    for x in (-24,-16):
        for y in (8,15,22):
            for z in (10,18):
                v.box(x-1,y,z-1,x+1,y+1,z+1,REDSAND)
                v.box(x-2,y+2,z-2,x+2,y+2,z+2,SAND)
    # Deep geometric fine stone screen on the gallery's eastern wall and
    # patterned hanging lamps, actual recessed bays and shuttered lattice.
    for z in (-7,-1,5):
        v.box(23,3,z-2,24,8,z+2,REDSAND)
        for y in range(4,8):
            for zz in range(z-1,z+2):
                v.set(24,y,zz,AMBER if (y+zz)%2 else CUT)
        v.box(24,2,z-3,25,2,z+3,SAND)
        v.box(24,9,z-2,25,9,z+2,COPPER)
        for zz in (z-3,z+3):pillar(v,25,zz,2,9,COLUMN,REDSAND)
        v.set(25,10,z,LIGHT)
    # Small separate merchant's sheltered weighing area integrated with
    # local dunes and original courtyard without a broad flat yard.
    v.box(26,-3,-6,33,0,5,REDSAND)
    for x in (27,32):
        for z in (-5,4):pillar(v,x,z,1,6,COLUMN,COPPER)
    for x in range(26,34):
        y=7+round(3*(1-((x-29.5)/4)**2))
        v.box(x,y-1,-6,x,y,5,SAND if x%3 else COPPER)
    v.box(29,1,-2,31,1,0,WOOD);v.set(30,2,-1,GOLD)
    v.box(22,0,0,29,0,3,CUT);v.box(22,1,0,29,3,3,AIR)
    for label,x,y,z in [('Dune road',0,1,-21),('Glass court',0,1,-5),('West kiln hall',-12,1,8),('Sample gallery',15,2,0),('Fountain approach',0,1,2),('North windcatcher path',5,1,17),('Recipe descent',0,1,21),('Recipe vault',0,-5,10)]:
        v.goal(label,x,y,z)
    v.box(13,12,13,14,12,17,CUT)
    # North and south elevations of the now visible kiln block are
    # finished with deeply layered relief and open amber light wells.
    for cx in (-21,-15,-9):
        for zz in (-10,12):
            side=-1 if zz<0 else 1
            v.box(cx-2,2,zz,cx+2,8,zz,REDSAND)
            v.box(cx-1,4,zz+side,cx+1,7,zz+side,AMBER)
            v.box(cx-2,3,zz,cx+2,3,zz+2*side,SAND)
            v.box(cx-3,8,zz,cx+3,8,zz+2*side,COPPER)
            for x in (cx-2,cx+2):pillar(v,x,zz+side,2,7,COLUMN,SAND)
            v.box(cx-1,9,zz+side,cx+1,10,zz+side,REDSAND)
            v.set(cx,11,zz+side,GOLD)
    # Smaller rooftop kiln vents with bent copper chimney shoulders.
    for x,z,h in ((-19,-5,20),(-18,3,22),(-11,6,18)):
        for y in range(h+1,h+4):
            v.box(x-1,y,z-1,x+1,y,z+1,COPPER)
        v.box(x-2,h+4,z-2,x+2,h+4,z+2,SLATE)
        v.box(x-1,h+5,z-1,x+1,h+5,z+1,COPPER)
    v.box(-14,1,11,-10,5,14,AIR)
    # Reachable raised glass inspection mezzanine with amber projecting window and ledger desk.
    v.box(-31,7,0,-25,7,7,CUT);v.box(-31,8,0,-25,10,7,AIR)
    v.box(-29,8,4,-28,8,6,WOOD);v.set(-29,9,6,LANTERN)
    v.box(-26,8,4,-26,10,6,BOOK)
    v.box(-32,8,4,-32,10,6,REDSAND);v.box(-33,8,5,-33,9,5,AMBER)
    v.box(-33,10,4,-32,10,6,COPPER)
    supported_stair(v,-31,-6,-31,1,0,7,1,CUT)
    v.box(-31,7,1,-29,7,2,CUT);v.box(-31,8,1,-29,10,2,AIR)
    v.goal('Upper glass inspection gallery',-29,8,3)
    v.goal('West glass service corridor',-27,1,4)
    v.goal('Windtower upper landing',ex,13,ez)
    v.goal('Windtower observation gallery',15,13,14)
    v.goal('Merchant weighing shelter',28,1,2)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
