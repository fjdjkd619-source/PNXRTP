"""Starfall Shard Sanctuary: monumental impact crater shrine and living meteor altar.
Static sculptural meteor, contained luminous basin and accessible view galleries;
no actual falling meteor, magical combat/boss, moving ritual or custom effects.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_starfall_shard_sanctuary"
BLACK="blackstone"; TUFF="tuff"; OBS="obsidian"; GLOW="purple_stained_glass"; WHITE2="calcite"
CHESTS={
    (-23,1,-1):("Starfall Pilgrim's Cache",[(4,"book",2),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (20,13,5):("Starfall Upper Shard Observatory",[(4,"spyglass",1),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (6,-3,6):("Starfall Crater Altar",[(4,"amethyst_shard",3),(13,"gold_ingot",2),(22,"diamond",1)]),
    (0,-11,15):("Starfall Buried Core",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def starfall_shard_sanctuary():
    v=Voxels(radius=65,low=-19,high=69)
    # The crater's geology is explicitly irregular at all elevations,
    # stones fractured asymmetrically into valleys and raised shoulders.
    for x in range(-39,40):
        for z in range(-35,36):
            d=(x/39)**2+(z/35)**2
            edge=1+0.12*math.sin(x/6)+0.08*math.cos(z/5)
            if d<edge:
                r=math.sqrt(max(0,d))
                floor=-4+round(10*max(0,(r-.48)/.52)**1.25)+round(2*math.sin(x/9)*math.cos(z/7))
                if r<.52:floor=-4
                for y in range(-7,floor+1):
                    v.set(x,y,z,BLACK if y<-3 else (TUFF if (x+y+z)%4 else SLATE))
    # Contained luminous central lake around an elevated ritual platform,
    # shallow water at crater floor, no active glow or damage mechanic.
    v.octagon(0,0,-5,-5,13,PRISM)
    v.octagon(0,0,-4,-4,12,WATER,5)
    v.octagon(0,0,-4,-4,13,SLATE,12)
    v.octagon(0,0,-4,-4,5,CUT)
    v.box(-2,-4,-18,2,-4,-4,CUT)
    v.box(-2,-3,-18,2,-1,-4,AIR)
    v.box(-2,-4,4,2,-4,18,CUT);v.box(-2,-3,4,2,-1,18,AIR)
    v.box(4,-4,4,9,-4,8,CUT);v.box(4,-3,4,9,-1,8,AIR)
    v.box(5,-3,9,8,-2,10,AMETHYST)
    v.set(6,-1,9,LIGHT)
    # Monumental fractured meteor sculpture: ellipsoidal irregular shape
    # tilted across its own axes, embedded luminous facets and giant
    # splinter blades bending out of the parent mass.
    for y in range(18,39):
        frac=(y-28)/10
        r=max(2,round(10*max(0,1-frac*frac)**.7))
        cx=round((y-28)/4);cz=round(math.sin(y/5)*2)
        for x in range(cx-r-1,cx+r+2):
            for z in range(cz-r-1,cz+r+2):
                q=((x-cx)/(r+.2))**2+((z-cz)/(r+.2))**2
                edge=1+0.13*math.sin((x+y)/3)+.1*math.cos((z-y)/4)
                if q<edge:
                    v.set(x,y,z,AMETHYST if (x*7+y*5+z*13)%19==0 else (OBS if (x+z)%4 else BLACK))
    for cx,cz,h,dx,dz in ((-6,-3,42,-7,-3),(6,2,47,5,4),(-2,6,40,-2,9)):
        for y in range(30,h+1):
            t=(y-30)/max(1,h-30)
            x=cx+round(dx*t);z=cz+round(dz*t);r=max(1,3-round(t*2))
            v.disk(x,z,y,y,r,AMETHYST if y%3 else OBS)
        v.set(x,h+1,z,LIGHT)
    # Fused crystal ribs arch from the shrine's perimeter to the meteor,
    # intentional fantasy support sculpture rather than levitation logic.
    for dx,dz in ((10,0),(-10,0),(0,10),(0,-10)):
        for i in range(24):
            y=-3+i;x=round(dx*(1-i/30));z=round(dz*(1-i/30))
            r=2 if i<9 else 1
            v.box(x-r,y,z-r,x+r,y,z+r,OBS)
            if i%4==0:v.box(x-r-1,y,z-r-1,x+r+1,y,z+r+1,AMETHYST)
    # Four roofless ritual portals, carved black and ivory arches frame
    # the central meteor with local civic terraces, not another palace.
    for cx,cz in ((-15,0),(15,0),(0,-15),(0,15)):
        v.box(cx-3,-5,cz-3,cx+3,-4,cz+3,CUT)
        for x in (cx-2,cx+2):
            pillar(v,x,cz,-3,5,COLUMN,COPPER)
            v.box(x-1,6,cz-1,x+1,6,cz+1,IVORY)
        arch(v,cx,-3,cz,2,6,1,IVORY,AMETHYST)
        v.box(cx-2,7,cz-1,cx+2,7,cz+1,SLATE)
        v.set(cx,8,cz,AMETHYST)
    # North access follows the sloped crater floor with a supported
    # descending stair to central platform and flanking viewing niches.
    for z in range(-33,-17):
        y=max(-4,4-(z+33))
        v.box(-3,-8,z,3,y,z,STONE)
        v.box(-3,y+1,z,3,y+3,z,AIR)
    v.box(-3,-4,-18,3,-4,-12,CUT);v.box(-3,-3,-18,3,-1,-12,AIR)
    # Western pilgrims' shrine built into irregular crag, lower reading
    # chamber, deep portal, two distinct carved roof spurs.
    v.box(-31,-4,-8,-16,0,9,STONE)
    v.box(-30,1,-7,-17,9,8,SLATE)
    v.box(-28,1,-5,-19,8,6,AIR)
    v.box(-19,1,-2,-15,4,2,AIR)
    for x in (-30,-17):
        for z in (-6,7):pillar(v,x,z,1,10,COLUMN,AMETHYST)
    for x in range(-31,-15):
        y=11+round(7*(1-((x+23.5)/8)**2))
        v.box(x,y-2,-8,x,y,9,SLATE if x%3 else OBS)
        v.set(x,y,-9,AMETHYST)
    for z in (-4,1,5):
        v.box(-29,3,z-1,-29,6,z+1,GLOW)
        v.box(-30,2,z-2,-28,2,z+2,IVORY)
        v.box(-30,7,z-2,-28,7,z+2,COPPER)
        v.box(-27,1,z,-25,2,z,BOOK)
    v.box(-23,1,4,-21,1,6,WOOD);v.set(-22,2,5,LANTERN)
    # Reachable west terrace connects shrine to crater through graded stair.
    for x in range(-17,-12):
        y=-(x+17)
        v.box(x,-7,-2,x,y,2,STONE);v.box(x,y+1,-2,x,y+3,2,AIR)
    v.box(-13,-4,-2,-9,-4,2,CUT);v.box(-13,-3,-2,-9,-1,2,AIR)
    # East astronomical high lookout: slender faceted tower with genuine
    # spiral stair, balcony projecting inward and contrasting crystal crown.
    v.octagon(20,5,-4,19,7,BLACK,5)
    v.octagon(20,5,-3,18,5,AIR)
    v.box(12,-3,3,16,0,7,AIR)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        x=20+dx;z=5+dz
        pillar(v,x,z,-3,20,COLUMN,COPPER)
        for y in (2,9,15):
            v.box(x-1,y,z-1,x+1,y+3,z+1,SLATE)
            v.set(x,y+1,z,GLOW)
            v.box(x-2,y+4,z-2,x+2,y+4,z+2,WHITE2)
    for y in range(20,31):
        r=max(2,7-(y-20)//2)
        v.octagon(20,5,y,y,r,GLOW,max(1,r-2))
        if y%3==0:v.octagon(20,5,y,y,r+1,IVORY,r)
    v.box(13,19,5,27,19,5,CUT);v.column(20,5,19,32,COLUMN);finial(v,20,5,32,AMETHYST)
    v.octagon(20,5,12,12,5,CUT);v.octagon(20,5,12,12,2,AIR)
    ex,ez=supported_spiral(v,20,5,-3,12,3)
    v.box(ex,13,ez,ex,15,ez,AIR)
    v.box(16,12,4,20,12,7,CUT);v.box(16,13,4,20,15,7,AIR)
    v.box(9,12,3,17,12,7,CUT)
    for x in (10,16):
        for z in (3,7):pillar(v,x,z,13,18,COLUMN,AMETHYST)
    v.box(9,19,3,17,19,7,SLATE)
    v.box(11,13,6,13,13,7,WOOD);v.set(12,14,6,BOOK)
    # Lower approach on south/east avoids water: raised platform across
    # crater rim, no untested water swimming shortcut.
    v.box(4,-4,6,18,-4,8,CUT);v.box(4,-3,6,18,-1,8,AIR)
    v.box(12,-4,3,18,-4,6,CUT);v.box(12,-3,3,18,-1,6,AIR)
    # Secret buried impact core reliquary, physically carved and dry.
    v.box(-8,-14,8,8,-8,24,SLATE)
    v.box(-6,-11,10,6,-7,22,AIR)
    v.box(-6,-12,10,6,-12,22,CUT)
    for z in range(27,19,-1):
        y=round(-12+8*(z-19)/8)
        v.box(-1,-14,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-12,17,1,-12,20,CUT);v.box(-1,-11,17,1,-9,20,AIR)
    mosaic(v,0,15,-12,5,SLATE,AMETHYST)
    v.box(-1,-12,14,1,-12,16,CUT);v.box(-1,-11,14,1,-9,16,AIR)
    for x in (-4,4):
        for z in (12,20):pillar(v,x,z,-11,-7,COLUMN,AMETHYST)
        v.box(x,-11,15,x,-9,18,BOOK)
    # Real scattered jagged crystal deposits and rocky shoulders,
    # accenting the impact's varied irregular shape instead of a ring wall.
    for cx,cz,h in ((-30,-18,10),(27,-16,12),(-33,15,9),(31,16,10),(-13,29,8),(17,28,11)):
        v.disk(cx,cz,0,2,4,BLACK)
        for i in range(6):
            x=cx+round(i*math.sin(cx)/4);z=cz+round(i*math.cos(cz)/4)
            v.box(x-1,i+1,z-1,x+1,i+2,z+1,OBS if i%2 else AMETHYST)
        v.column(cx,cz,2,h,BLACK);v.set(cx,h+1,cz,AMETHYST)
    # Rear real stair approach and existing lookout route preserved.
    v.box(-2,-4,7,2,-4,27,CUT);v.box(-2,-3,7,2,-1,27,AIR)
    for z in range(27,19,-1):
        y=round(-12+8*(z-19)/8)
        v.box(-1,-14,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    for i in range(5):
        x=-17+i;y=-i
        v.box(x,-7,-2,x,y,2,STONE);v.box(x,y+1,-2,x,y+3,2,AIR)
    ex,ez=supported_spiral(v,20,5,-3,12,3)
    v.box(ex,13,ez,ex,15,ez,AIR)
    v.box(9,12,4,17,12,6,CUT);v.box(9,13,4,17,15,6,AIR)
    for name,x,y,z in [('Crater lip road',0,5,-33),('Crater stair bottom',0,-3,-18),('Central meteor altar',0,-3,-2),('West pilgrim shrine',-23,1,0),('West crater stair',-17,1,0),('Inner altar island',6,-3,5),('East lookout bottom',15,-3,5),('Upper lookout stair',ex,13,ez),('Meteor viewing balcony',12,13,5),('South core descent',0,-3,27),('Buried impact core',0,-11,16)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
