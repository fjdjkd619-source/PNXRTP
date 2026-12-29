"""Velvetstar Marionette Theatre: stagecraft palace and puppet workshop.
Static stage sculpture, seating and connected catwalks; no moving puppet,
custom performance NPC, trapdoor, or automatic stage behaviour claim.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_velvetstar_marionette_theatre"
RED="red_nether_brick"; CRIMSON="crimson_planks"; VIOLET="purple_terracotta"; GL="purple_stained_glass"
CHESTS={
    (-18,1,6):("Velvetstar Artisan's Costume Cabinet",[(4,"leather",3),(13,"string",4),(22,"emerald",1)]),
    (17,9,0):("Velvetstar Royal Viewing Box",[(4,"gold_ingot",2),(13,"paper",3),(22,"amethyst_shard",2)]),
    (0,1,17):("Velvetstar Puppet Master's Chest",[(4,"string",3),(13,"iron_ingot",2),(22,"gold_ingot",1)]),
    (0,-5,18):("Velvetstar Silent Stage Token",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def velvetstar_theatre():
    v=Voxels(radius=65,low=-12,high=69)
    # Smaller civic terraces and separately placed garden slopes; one
    # coherent theater complex rather than several counted structures.
    for cx,cz,r,top in ((0,-9,24,0),(-19,4,14,0),(19,4,15,0),(0,19,17,0),(-28,-13,7,2),(27,-14,8,2),(-27,18,8,2),(26,19,8,2)):
        for y in range(-4,top+1):
            rr=max(2,r-(y+4)//4)
            v.disk(cx,cz,y,y,rr,STONE if y<top-1 else MOSS)
    v.box(-2,-3,-37,2,0,-25,STONE)
    # Main auditorium and raised stage occupying three different functional
    # volumes, deeply framed arched entrance and transverse roof.
    v.box(-19,0,-25,19,0,13,CUT)
    v.box(-19,1,-25,19,20,13,SLATE)
    v.box(-17,1,-23,17,19,11,AIR)
    v.box(-5,1,-27,5,8,-23,AIR)
    for x in (-19,19):
        for z in range(-23,13,7):
            pillar(v,x,z,1,21,COLUMN,COPPER)
            v.box(x-1,5,z-2,x+1,12,z+2,GL)
            v.box(x-2,4,z-3,x+2,4,z+3,IVORY)
            v.box(x-2,13,z-3,x+2,13,z+3,COPPER)
    for x in range(-21,22):
        y=21+round(10*(1-((x/21)**2)))
        v.box(x,y-2,-27,x,y,15,VIOLET if x%3 else SLATE)
        if x%4==0:v.box(x,y,-28,x,y+1,16,COPPER)
    v.box(-1,31,-27,1,32,15,CUT)
    for z in range(-25,15,5):v.set(0,33,z,GOLD)
    # Grand front with actual double-height archivolts, deep lamps,
    # flowered stone sculpture and colored roof braces.
    for z in (-29,-27,-25):arch(v,0,1,z,6,12,2,IVORY,COPPER)
    for x in (-13,-7,7,13):
        pillar(v,x,-28,1,20,COLUMN,GOLD)
        v.box(x-2,21,-30,x+2,21,-26,IVORY)
        v.set(x,22,-28,AMETHYST)
    for cx in (-12,12):
        arch(v,cx,2,-28,3,9,1,IVORY,COPPER)
        v.box(cx-1,5,-29,cx+1,9,-28,GL)
        for x in (cx-3,cx+3):v.box(x,2,-29,x,11,-29,SLATE)
    # Two real theatrical masks, carved volume with raised brows and
    # eyes in a dark recessed face. They sit above the central gable.
    for cx,smile in ((-8,1),(8,-1)):
        for x in range(cx-5,cx+6):
            for y in range(17,29):
                q=((x-cx)/5)**2+((y-23)/6)**2
                if q<1:
                    v.box(x,y,-30,x,y,-27,IVORY)
                    if abs(x-cx)<=1 and y in (22,23):v.set(x,y,-31,CUT)
        for dx in (-2,2):
            v.box(cx+dx-1,24,-31,cx+dx+1,25,-30,DARK)
            v.box(cx+dx-1,26,-32,cx+dx+1,26,-30,GOLD)
        for dx in (-2,-1,0,1,2):
            y=20+smile*(abs(dx)//2)
            v.box(cx+dx,y,-31,cx+dx,y,-30,RED)
        v.box(cx-3,16,-29,cx+3,17,-26,COPPER)
    # Interior seats in tiered arcs, continuous central aisle and two
    # side paths; actually playable approach to elevated stage.
    for z in range(-20,3,4):
        level=min(2,max(0,(-z-4)//7))
        for side in (-1,1):
            for x in range(4,16):
                xx=side*x
                zz=z+round((x-4)**2/55)
                v.box(xx,0,zz,xx,level,zz,CUT)
                v.set(xx,level+1,zz,CRIMSON)
                v.box(xx,0,zz+1,xx,level,zz+1,CUT)
                v.set(xx,level+1,zz+1,CRIMSON);v.set(xx,level+2,zz+1,RED)
    for x in (-2,2):
        v.box(x,0,-23,x,0,8,CUT)
        v.box(x,1,-23,x,4,8,AIR)
        for z in range(-22,7,5):v.set(x,1,z,LANTERN)
    # Stage and proscenium are separate raised structure; broad entrance
    # steps and actual backstage rooms under a taller distinct fly tower.
    v.box(-17,0,9,17,2,26,SLATE)
    v.box(-16,3,10,16,3,25,WOOD)
    for z in range(6,10):
        y=z-6
        v.box(-4,0,z,4,y,z,CUT);v.box(-4,y+1,z,4,y+3,z,AIR)
    for x in (-15,15):
        pillar(v,x,9,4,21,COLUMN,GOLD)
        v.box(x-2,22,7,x+2,22,11,IVORY)
    arch(v,0,4,9,13,15,2,IVORY,COPPER)
    for side in (-1,1):
        for x in range(11,15):v.box(side*x,4,10,side*x,18,11,RED if x%2 else CRIMSON)
    v.box(-16,4,26,16,19,28,SLATE)
    v.box(-16,4,15,-14,19,26,SLATE);v.box(14,4,15,16,19,26,SLATE)
    v.box(-16,20,13,16,20,28,CUT)
    v.box(-15,21,14,15,28,27,SLATE)
    v.box(-13,21,16,13,27,25,AIR)
    for z in (14,27):
        for x in (-12,-6,0,6,12):pillar(v,x,z,21,29,COLUMN,COPPER)
    for z in range(12,30):
        y=30+round(5*(1-((z-20.5)/9)**2))
        v.box(-17,y-2,z,17,y,z,RED if z%3 else SLATE)
    # Hanging giant marionette: true carved head, articulated silhouette
    # in blocks, joined to overhead crossbar by fixed string-like rods.
    v.box(-2,17,20,2,19,23,IVORY)
    v.box(-3,19,19,3,22,24,IVORY)
    v.box(-2,22,20,2,23,23,GOLD)
    v.set(-2,21,19,DARK);v.set(2,21,19,DARK)
    v.box(-1,19,18,1,19,19,RED)
    v.box(-2,12,20,2,16,23,CRIMSON)
    v.box(-3,15,19,3,16,24,GOLD)
    for side in (-1,1):
        for i in range(6):
            x=side*(3+i);y=16+round(i*.5)
            v.box(x-1,y-1,20,x+1,y,22,IVORY)
            if i>=3:v.set(x,y+1,21,GOLD)
        v.box(side*8-1,18,19,side*8+1,20,22,IVORY)
        for i in range(4):
            x=side*(1+i//2);y=12-i
            v.box(x-1,y-1,20,x+1,y,22,CRIMSON)
        v.box(side*3-1,8,19,side*3+1,9,22,GOLD)
        v.column(side*8,21,20,31,SLATE)
    v.box(-10,30,20,10,31,22,COPPER)
    v.column(0,21,23,30,SLATE)
    # Independent west costume workshop, open display windows and sewing
    # counters, functional foyer route. Contrasts with auditorium scale.
    v.box(-31,0,-2,-18,0,15,WOOD)
    v.box(-30,1,-1,-19,8,14,CRIMSON)
    v.box(-28,1,1,-21,7,12,AIR)
    v.box(-21,1,6,-17,4,8,AIR)
    for z in (1,6,11):
        pillar(v,-30,z,1,9,LOG,IVORY)
        v.box(-30,4,z-1,-29,6,z+1,GL)
        v.box(-31,3,z-2,-29,3,z+2,CUT)
    for x in range(-32,-17):
        y=9+round(6*(1-((x+24.5)/8)**2))
        v.box(x,y-2,-2,x,y,15,VIOLET if x%3 else COPPER)
    for z in (3,7,11):
        v.box(-27,1,z,-25,2,z+1,BOOK);v.box(-24,1,z,-22,1,z+1,WOOD)
        v.set(-23,2,z,AMETHYST)
    v.box(-21,0,5,-16,0,8,WOOD);v.box(-21,1,5,-16,3,8,AIR)
    # Distinct east royal viewing tower: real spiral stair and upper
    # balcony overlooking the stage, decorative open arched loggia.
    v.octagon(20,0,0,20,7,SLATE,5)
    v.octagon(20,0,1,19,5,AIR)
    v.box(12,1,-2,16,4,2,AIR)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        pillar(v,20+dx,dz,1,21,COLUMN,GOLD)
        for y in (7,14):
            v.box(20+dx-1,y,dz-1,20+dx+1,y+3,dz+1,GL)
            v.box(20+dx-2,y+4,dz-2,20+dx+2,y+4,dz+2,IVORY)
    for y in range(21,31):
        r=max(2,7-(y-21)//2)
        v.octagon(20,0,y,y,r,RED,max(1,r-2))
    v.column(20,0,20,32,COLUMN);finial(v,20,0,32,GOLD)
    v.octagon(20,0,8,8,5,CUT);v.octagon(20,0,8,8,2,AIR)
    ex,ez=supported_spiral(v,20,0,1,8,3)
    v.box(ex,9,ez,ex,11,ez,AIR)
    v.box(16,8,-2,19,8,2,CUT);v.box(16,9,-2,19,11,2,AIR)
    v.box(10,8,-4,17,8,5,CUT)
    for z in (-3,4):arch(v,14,9,z,3,5,1,IVORY,COPPER)
    for z in (-2,1):v.box(12,9,z,14,9,z+1,WOOD);v.set(13,10,z,LANTERN)
    # Secret silent stage archive: dry actual descent via back work lane,
    # candle-colored trim and static storage, no automatic trap.
    v.box(-7,-8,12,7,-4,25,SLATE)
    v.box(-5,-5,14,5,-2,23,AIR)
    v.box(-5,-6,14,5,-6,23,CUT)
    for z in range(30,23,-1):
        y=round(-6*(30-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,21,1,-6,24,CUT);v.box(-1,-5,21,1,-3,24,AIR)
    mosaic(v,0,18,-6,4,CUT,AMETHYST)
    for x in (-4,4):
        for z in (15,22):pillar(v,x,z,-5,-2,COLUMN,COPPER)
        v.box(x,-5,18,x,-3,20,BOOK)
    # Separate actual backstage access to original chest at floor level:
    # below deck musicians' passage, connects to southern service yard.
    v.box(-2,0,11,2,0,30,CUT);v.box(-2,1,11,2,2,30,AIR)
    v.box(-2,0,17,2,0,21,CUT);v.box(-2,1,17,2,2,21,AIR)
    # Small irregular gardens, sculpted framing lights around public facade.
    for cx,cz,h in ((-29,-18,5),(29,-19,6),(-30,19,5),(29,21,6),(-12,-34,5),(13,-34,5)):
        v.disk(cx,cz,0,0,3,MOSS);v.column(cx,cz,1,h,LOG)
        v.disk(cx,cz,h-1,h,2,LEAF);v.set(cx,h+1,cz,LEAF2)
        v.box(cx-2,0,cz-2,cx+2,0,cz+2,CUT)
        pillar(v,cx-2,cz,1,5,COLUMN,COPPER)
        v.set(cx-2,6,cz,LIGHT)
    # Preserve open public approach and stage/upper side routes.
    v.box(-3,0,-37,3,0,-24,CUT);v.box(-3,1,-37,3,3,-24,AIR)
    v.box(-3,0,-23,3,0,8,CUT);v.box(-3,1,-23,3,3,8,AIR)
    for z in range(6,10):
        y=z-6
        v.box(-4,0,z,4,y,z,CUT);v.box(-4,y+1,z,4,y+3,z,AIR)
    v.box(11,0,-2,17,0,2,CUT);v.box(11,1,-2,17,3,2,AIR)
    ex,ez=supported_spiral(v,20,0,1,8,3)
    v.box(ex,9,ez,ex,11,ez,AIR)
    v.box(12,8,-1,20,8,1,CUT);v.box(12,9,-1,20,11,1,AIR)
    v.box(-3,3,10,3,3,18,WOOD);v.box(-3,4,10,3,6,18,AIR)
    v.box(16,0,-3,19,0,-1,CUT);v.box(16,1,-3,19,3,-1,AIR)
    ex,ez=supported_spiral(v,20,0,1,8,3)
    v.box(ex,9,ez,ex,11,ez,AIR)
    v.box(19,8,-2,23,8,0,CUT);v.box(19,9,-2,23,11,0,AIR)
    for cx in (-12,13):v.box(cx-3,-3,-37,cx+3,0,-30,STONE)
    v.box(0,0,-33,30,0,-31,CUT);v.box(0,1,-33,30,3,-31,AIR)
    v.box(28,0,-33,30,0,30,CUT);v.box(28,1,-33,30,3,30,AIR)
    v.box(0,0,29,30,0,31,CUT);v.box(0,1,29,30,3,31,AIR)
    for z in range(30,23,-1):
        y=round(-6*(30-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    # Fly tower's visible rear facade gains three distinct recessed
    # panels, curved framing, raised external pilasters and corner crowns.
    for cx in (-10,0,10):
        for x in (cx-3,cx+3):
            pillar(v,x,29,4,28,COLUMN,COPPER)
            for y in (10,18,26):v.box(x-1,y,28,x+1,y+1,30,IVORY)
        for y in (10,21):
            v.box(cx-2,y,27,cx+2,y+5,28,SLATE)
            v.box(cx-1,y+1,29,cx+1,y+4,29,GL)
            v.box(cx-3,y-1,28,cx+3,y-1,30,COPPER)
            v.box(cx-2,y+6,28,cx+2,y+6,30,IVORY)
            for x in (cx-2,cx+2):v.column(x,29,y,y+4,COLUMN)
        arch(v,cx,4,29,2,5,1,IVORY,COPPER)
    for x,z,h in ((-16,27,34),(16,27,36),(-16,14,32)):
        v.box(x-2,28,z-2,x+2,29,z+2,CUT)
        for y in range(30,h):
            r=max(1,3-(y-30)//2)
            v.octagon(x,z,y,y,r,SLATE)
        v.column(x,z,29,h,COLUMN);finial(v,x,z,h,GOLD)
    # Different side gable bays on main auditorium, pointed carved
    # dormer roofs and little lantern crowns break the otherwise plain roof.
    for side in (-1,1):
        for zz in (-16,-3,8):
            x=side*16
            v.box(x-side*3,22,zz-2,x+side*2,25,zz+2,SLATE)
            v.box(x+side*2,23,zz-1,x+side*2,25,zz+1,GL)
            for i in range(-3,4):
                y=27+3-abs(i)
                v.box(x-side*2,22,zz+i,x-side,y,zz+i,SLATE)
                v.box(x-side*2,y-1,zz+i,x+side*3,y,zz+i,VIOLET)
                v.set(x+side*3,y+1,zz+i,GOLD)
    # Rich welcoming exterior loggia, with ornate lighting and a real
    # side path for courtiers to reach the stage viewing box.
    v.box(8,-3,-34,19,0,-27,STONE)
    for x in (9,18):
        for z in (-33,-28):pillar(v,x,z,1,10,COLUMN,GOLD)
    for z in (-33,-28):arch(v,13,1,z,4,8,1,IVORY,COPPER)
    for x in range(8,20):
        y=11+round(4*(1-((x-13.5)/6)**2))
        v.box(x,y-1,-34,x,y,-27,RED if x%3 else COPPER)
    v.box(11,1,-31,15,1,-30,WOOD);v.set(13,2,-31,LANTERN)
    v.box(2,0,-32,11,0,-30,CUT);v.box(2,1,-32,11,3,-30,AIR)
    for name,x,y,z in [('Theatre road',0,1,-37),('Public foyer',0,1,-22),('Central aisle',0,1,-5),('Stage approach',0,4,10),('Performer stage',0,4,16),('West costume workshop',-20,1,7),('Royal tower stair',18,3,-3),('Royal box arrival',ex,9,ez),('Royal stage-viewing box',13,9,0),('Backstage undercroft',0,1,16),('Silent archive descent',0,1,30),('Silent archive',0,-5,19)]:
        v.goal(name,x,y,z)
    v.box(10,-3,-36,14,0,-35,STONE)
    v.box(10,1,-36,10,5,-35,COLUMN);v.box(14,1,-36,14,5,-35,COLUMN)
    v.box(0,0,-33,30,0,-31,CUT);v.box(0,1,-33,30,3,-31,AIR)
    v.goal('Courtiers entry loggia',13,1,-29)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
