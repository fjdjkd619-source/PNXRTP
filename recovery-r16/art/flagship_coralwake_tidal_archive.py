"""Coralwake tidal archive: pressure-gallery architecture with shell-inspired vault.
The author model contains dry walkable rooms and bounded water; ocean-site admission is open.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_coralwake_tidal_archive"
CORAL='pink_stained_glass'; ROSE='pink_terracotta'; PEARL='calcite'
CHESTS={
    (-15,1,8):("Coralwake Cartographer's Cabinet",[(4,"paper",3),(13,"compass",1),(22,"prismarine_shard",3)]),
    (17,1,2):("Coralwake Tide Garden Reserve",[(4,"prismarine_crystals",2),(13,"gold_ingot",2),(22,"emerald",1)]),
    (0,-5,9):("Coralwake Below the Pearl Shell",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def coralwake_archive():
    v=Voxels(radius=42,low=-12,high=40)
    # Lined moat and independent reef foundations, rather than a universal flat podium.
    for cx,cz,r in ((0,0,22),(-17,3,13),(17,1,13),(0,-18,9),(0,18,9),(-21,-12,6),(22,-12,6),(-22,16,6),(22,16,6)):
        for y in range(-4,1):
            v.octagon(cx,cz,y,y,r+(2 if y<-2 else 0),PRISM if y<0 else CUT)
    # Original ring is retained with actual bottom/side lining; sculpted
    # coral outcrops support separate viewing galleries and terrace paths.
    for cx,cz,r in ((-25,-8,7),(25,-4,7),(-19,22,6),(21,20,7),(-9,-25,6),(11,-24,7)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),PRISM if y<-1 else PEARL)
    # Continuous contained outer tidal moat. Rooms remain dry with actual
    # carved interiors; no claim that an uncontrolled ocean is sealed.
    v.octagon(0,0,-1,-1,22,PRISM)
    v.octagon(0,0,0,0,21,WATER,17)
    v.octagon(0,0,0,0,22,IVORY,21)
    # Shell vault, oriented around a radial fan rather than a round dome.
    # Actual pressure wall and interior glass: broad fan ribs curve back.
    v.box(-11,1,-10,11,9,13,PEARL)
    v.box(-9,1,-8,9,8,11,AIR)
    v.box(-3,1,-12,3,5,-8,AIR)
    v.box(-3,1,11,3,5,14,AIR)
    for z in range(-12,15):
        for x in range(-13,14):
            h=10+round(10*max(0,1-(x/13)**2)**0.7*max(0.35,1-abs(z-1)/20))
            v.box(x,h-1,z,x,h,z,CORAL if z%4 else PEARL)
    for z in range(-11,15,4):
        for x in range(-13,14):
            h=10+round(10*max(0,1-(x/13)**2)**0.7*max(0.35,1-abs(z-1)/20))
            v.box(x,h-2,z,x,h+1,z,PEARL)
        for side in (-1,1):
            x=side*12
            pillar(v,x,z,1,11,COLUMN,ROSE)
            v.box(x-1,12,z-2,x+1,13,z+2,IVORY)
    for z in (-9,-2,5,12):
        for side in (-1,1):
            x=side*11
            v.box(x-1,3,z-2,x+1,7,z+2,PRISM)
            v.box(x,4,z-1,x,6,z+1,GLASS)
            v.box(x-2,2,z-3,x+2,2,z+3,PEARL)
            v.box(x-2,8,z-3,x+2,8,z+3,ROSE)
    # Distinct expanding shell crest, a fan of ivory ribs and embedded
    # rose panes that actually join the shell back.
    for i,x in enumerate(range(-9,10,3)):
        for y in range(19,27-abs(x)//3):
            z=-12+round((y-19)*0.45)
            v.box(x-1,y-1,z,x+1,y,z+1,PEARL)
            v.set(x,y+1,z,AMETHYST)
    for x in range(-10,11):
        y=20+round(5*(1-(x/10)**2))
        v.box(x,y-2,-12,x,y,-10,PEARL)
        v.set(x,y+1,-12,ROSE)
    mosaic(v,0,1,0,7,PEARL,PRISM)
    for x in (-7,7):
        for z in (-5,3,9):
            v.box(x-1,1,z-1,x+1,1,z+1,WOOD)
            v.set(x,2,z,AMETHYST)
    # Western chart room with angular glazed bay and coral window frames.
    v.box(-22,0,-5,-11,0,11,CUT)
    v.box(-22,1,-5,-11,8,11,ROSE)
    v.box(-20,1,-3,-13,7,9,AIR)
    v.box(-14,1,9,-11,4,11,AIR)
    v.box(-13,1,2,-10,4,4,AIR)
    for z in (-4,2,8):
        pillar(v,-22,z,1,9,COLUMN,PEARL)
        v.box(-22,3,z-1,-21,6,z+1,GLASS)
    for x in range(-23,-10):
        y=9+round(5*(1-((x+17)/7)**2))
        v.box(x,y-2,-6,x,y,12,CORAL if x%3 else PEARL)
    v.box(-20,1,-2,-19,3,7,BOOK)
    v.box(-16,1,3,-14,1,5,WOOD);v.set(-15,2,4,AMETHYST)
    # East open but dry gallery with a real viewing wall and coral garden.
    v.box(11,0,-8,23,0,10,CUT)
    for x in (12,22):
        for z in (-7,9):pillar(v,x,z,1,9,COLUMN,PEARL)
    for z in (-7,9):arch(v,17,1,z,4,7,1,PEARL,ROSE)
    for y,r in ((10,7),(11,6),(12,5),(13,4),(14,3),(15,2)):
        v.disk(17,1,y,y,r,PEARL,max(1,r-2))
    v.column(17,1,9,16,PEARL);finial(v,17,1,16,ROSE)
    for x,z in ((14,3),(20,6),(20,-4)):
        v.box(x-1,1,z-1,x+1,1,z+1,GARDEN)
        v.set(x,2,z,LEAF2);v.set(x+1,2,z,FLOWER)
    for z in range(-5,8,3):
        v.box(22,2,z-1,22,6,z+1,GLASS)
        v.box(22,1,z-2,22,1,z+2,PEARL)
    # Entrance bridge across actual bounded moat, and separate rear exit.
    for z in (-24,18):
        v.box(-3,0,z,3,0,z+4,CUT)
        for x in (-3,3):pillar(v,x,z+2,1,7,COLUMN,ROSE)
        arch(v,0,1,z+2,3,6,1,PEARL,GOLD)
    v.box(-3,0,-22,3,0,-12,CUT)
    v.box(-3,0,13,3,0,24,CUT)
    # Secret archive chamber below shell floor with actual rear stair.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    for z in range(23,16,-1):
        y=round(-6*(23-z)/6)
        v.box(-1,-8,z,1,y,z,PEARL);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,17,CUT);v.box(-1,-5,13,1,-3,17,AIR)
    mosaic(v,0,9,-6,4,PEARL,AMETHYST)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,COLUMN,ROSE)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Sculpted coral columns and uneven rocky edge, not generic trees.
    for cx,cz in ((-22,-12),(22,-12),(-22,16),(22,16)):
        v.disk(cx,cz,0,0,3,PEARL)
        v.column(cx,cz,1,7,ROSE)
        for side in (-1,1):
            for i in range(3):
                x=cx+side*i;y=4+i
                v.box(x,y-1,cz,x,y,cz,ROSE)
            v.set(cx+side*2,7,cz,AMETHYST)
        v.set(cx,8,cz,PEARL)
    # Solid side passages over any moat cells ensure actual dry supported
    # access. The carved side-room thresholds remain open.
    for side in (-1,1):
        a,b=sorted((side*9,side*20))
        v.box(a,0,2,b,0,4,CUT);v.box(a,1,2,b,3,4,AIR)
    # Anchor the tall shell crest into the curved library vault.
    for x in (-6,0,6):
        v.box(x-1,13,-12,x+1,22,-9,PEARL)
    # Sculpted fan facade: actual projecting radial ribs and inset pink
    # glass scallops open above a deep three-dimensional portal. The
    # former flat pale gable is no longer an undifferentiated slab.
    for cx in (-9,-5,0,5,9):
        for y in range(7,22-abs(cx)//3):
            x=round(cx*(0.6+(y-7)*0.4/15))
            v.box(x-1,y,-14,x+1,y,-12,PEARL)
            if y%3==0:v.set(x,y,-15,ROSE)
        for y in (10,15):
            v.box(cx-1,y,-13,cx+1,y+2,-12,CORAL)
            v.set(cx,y+3,-14,AMETHYST)
    for z in (-15,-13):arch(v,0,1,z,4,8,2,PEARL,ROSE)
    for x in (-7,7):
        pillar(v,x,-14,1,11,COLUMN,PEARL)
        v.box(x-2,12,-16,x+2,12,-12,ROSE)
        v.set(x,13,-14,AMETHYST)
    v.box(-2,1,-17,2,4,-8,AIR)
    # Irregular reef-like outgrowths disrupt the perfectly regular outer
    # pool border. Existing water lining remains; no open ocean claim.
    for cx,cz,r in ((-24,-7,4),(24,-3,4),(-18,20,5),(21,19,4),(-8,-24,4),(10,-24,4)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,max(2,r-(y+3)//2),PRISM if y<0 else PEARL)
        for dx,dz in ((0,0),(-2,1),(2,-1)):
            x=cx+dx;z=cz+dz
            v.column(x,z,1,4,ROSE)
            v.box(x-1,3,z,x+1,3,z,ROSE)
            v.set(x,5,z,AMETHYST)
    # East gallery rear pearl tracery and light, asymmetric side porch
    # adds depth without hiding the useful dry route.
    for z in (-4,3,7):
        pillar(v,23,z,1,8,COLUMN,PEARL)
        v.box(23,3,z-1,24,6,z+1,CORAL)
        v.box(23,2,z-2,25,2,z+2,ROSE)
        v.box(23,7,z-2,25,7,z+2,PEARL)
        v.set(24,8,z,AMETHYST)
    # New upper sea-facing pearl observatory, distinct from round side
    # gallery. Staggered shell ribs climb into an open lantern crown.
    v.box(10,9,-9,24,9,-1,CUT)
    for x in (11,23):
        for z in (-8,-2):pillar(v,x,z,10,19,COLUMN,PEARL)
    for z in (-8,-2):arch(v,17,10,z,5,8,2,PEARL,ROSE)
    for x in range(10,25):
        y=20+round(6*(1-((x-17)/7)**2))
        v.box(x,y-1,-9,x,y,-1,CORAL if x%3 else PEARL)
        if x%3==0:v.box(x,y,-10,x,y+1,-9,PEARL)
    for x in (12,22):
        for z in (-7,-3):
            v.box(x,11,z-1,x,15,z+1,GLASS)
            v.box(x-1,15,z-2,x+1,16,z+2,PEARL)
    v.box(14,10,-7,16,10,-5,WOOD);v.set(15,11,-6,LIGHT)
    # Reachable supported external stair from east tide gallery through
    # a clear landing, without crossing the existing lower guest path.
    for z in range(8,-2,-1):
        y=8-z
        v.box(24,y-1,z,26,y,z,CUT)
        v.box(24,y+1,z,26,y+3,z,AIR)
        v.set(27,y,z,PEARL);v.set(27,y+1,z,ROSE)
    v.box(23,9,-3,26,9,-1,CUT);v.box(23,10,-3,26,12,-1,AIR)
    v.box(22,0,7,26,0,9,CUT);v.box(22,1,7,26,3,9,AIR)
    # Recessed west reading bay with elaborate open trellis shell instead
    # of a massive plain rectangular window wall.
    v.box(-30,-3,-5,-22,0,10,PRISM)
    for x in (-29,-23):
        for z in (-4,3,9):pillar(v,x,z,1,9,COLUMN,ROSE)
    for z in (-4,9):arch(v,-26,1,z,3,7,1,PEARL,ROSE)
    for z in range(-5,11):
        y=10+round(4*(1-((z-2.5)/8)**2))
        v.box(-30,y-1,z,-22,y,z,CORAL)
        if z%3==0:v.box(-31,y,-5,-30,y,10,PEARL)
    for z in (-2,3,7):
        v.box(-29,1,z,-27,1,z+1,WOOD);v.set(-28,2,z,LIGHT)
        v.box(-30,3,z-1,-29,6,z+1,GLASS)
    v.box(-26,0,1,-19,0,3,CUT);v.box(-26,1,1,-19,4,3,AIR)
    # Oyster-shaped abutments and layered sculptural coral relief on the
    # formerly flat rear shell. Fanned ribs rise from rock rather than paint.
    for side in (-1,1):
        for i in range(5):
            x=side*(11-i);y=10+i;z=13+i//2
            v.box(x-1,y-2,z-1,x+1,y+1,z+1,PEARL)
            v.box(x-1,y+2,z,x+1,y+2,z+2,ROSE)
        for cx,cz,r in ((side*19,16,4),(side*26,-7,3),(side*15,-22,4)):
            for y in range(-3,1):
                v.disk(cx,cz,y,y,max(2,r-(y+3)//2),PRISM if y<0 else PEARL)
            v.column(cx,cz,1,6,ROSE)
            for dx,dz in ((2,0),(-2,0),(0,2)):
                v.box(cx+dx-1,4,cz+dz-1,cx+dx+1,5,cz+dz+1,ROSE)
                v.box(cx+dx-1,6,cz+dz-1,cx+dx+1,6,cz+dz+1,AMETHYST)
    for label,x,y,z in [('Pearl approach',0,1,-24),('Main shell hall',0,1,-5),('West chart archive',-15,1,7),('East tide gallery',17,1,0),('Rear exit',0,1,18),('Buried descent',0,1,23),('Buried archive',0,-5,10)]:
        v.goal(label,x,y,z)
    for z in range(8,-2,-1):
        y=8-z
        v.box(24,y-1,z,26,y,z,CUT)
        v.box(24,y+1,z,26,y+3,z,AIR)
    v.box(20,9,-4,26,9,-1,CUT);v.box(20,10,-4,26,12,-1,AIR)
    # A second reachable pearl scribe balcony inside the west loggia, glazed cantilever and chart fixtures.
    v.box(-29,8,1,-23,8,7,CUT);v.box(-29,9,1,-23,11,7,AIR)
    v.box(-25,9,4,-24,9,6,WOOD);v.set(-24,10,6,LANTERN)
    v.box(-28,9,5,-28,11,7,BOOK)
    v.box(-30,9,2,-30,10,4,CORAL);v.box(-31,11,1,-30,11,5,PEARL)
    supported_stair(v,-28,9,-28,1,0,8,1,CUT)
    v.box(-28,8,1,-26,8,2,CUT);v.box(-28,9,1,-26,11,2,AIR)
    supported_stair(v,-28,9,-28,1,0,8,1,CUT)
    v.goal('Upper western tide scriptorium',-25,9,3)
    v.goal('West reading loggia',-26,1,2)
    v.goal('Pearl upper observatory',21,10,-4)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
