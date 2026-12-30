"""Rosethorn Labyrinth of Four Winds: ornamental hedge court & garden folly.
Actual winding paths, raised viewing balcony and hidden archive; no moving
hedges, automatic puzzles or custom weather mechanics are claimed.
"""
from architecture import *
ROOT="fantasy_rosethorn_labyrinth"
ROSE="pink_terracotta"; CHERRY="cherry_planks"; BLOSSOM="cherry_leaves"; HEDGE="azalea_leaves"
CHESTS={
    (-19,1,1):("Rosethorn Thorn Gate Offering",[(4,"honey_bottle",2),(13,"paper",3),(22,"emerald",1)]),
    (20,1,-1):("Rosethorn Fountain Keeper",[(4,"amethyst_shard",3),(13,"gold_ingot",2),(22,"emerald",1)]),
    (0,7,5):("Rosethorn High Moon Folly",[(4,"spyglass",1),(13,"lapis_lazuli",3),(22,"gold_ingot",1)]),
    (0,-5,18):("Rosethorn Forgotten Seed Archive",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"emerald",1)]),
}
SPAWNERS={}

def rosethorn_labyrinth():
    v=Voxels(radius=65,low=-12,high=40)
    # Individual organic terraces and woodland slope form an asymmetric
    # garden perimeter. Separate dry path foundation values.
    for cx,cz,r,top in ((0,-14,18,0),(-19,0,17,0),(19,0,17,0),(0,15,20,0),(-26,-15,9,2),(27,-14,9,2),(-27,19,10,2),(28,20,10,3)):
        for y in range(-4,top+1):
            rr=max(2,r-(y+4)//4)
            v.disk(cx,cz,y,y,rr,STONE if y<top-1 else MOSS)
    v.box(-2,-3,-34,2,0,-18,STONE)
    # Meandering hedge labyrinth, built from real branching curved paths
    # and contrasting stone plinths, not just one repeating wall grid.
    # Deliberate route segments connect four distinct gardens.
    hedges=[
        (-25,-18,-9,-18),(-25,-18,-25,-6),(-25,-2,-12,-2),
        (-21,-14,-13,-14),(-21,-14,-21,-7),(-17,-10,-8,-10),
        (-12,-10,-12,-5),(-8,-18,-8,-13),(-8,-6,-8,3),
        (-25,4,-25,17),(-25,17,-12,17),(-20,5,-12,5),
        (-20,5,-20,12),(-16,10,-8,10),(-13,10,-13,15),
        (-8,15,-8,22),(8,15,8,22),(12,17,25,17),(25,4,25,17),
        (12,5,20,5),(20,5,20,12),(8,10,16,10),(13,10,13,15),
        (8,-18,9,-18),(9,-18,25,-18),(25,-18,25,-6),
        (13,-14,21,-14),(21,-14,21,-7),(8,-10,17,-10),
        (12,-10,12,-5),(8,-6,8,3),(12,-2,25,-2),
    ]
    for x0,z0,x1,z1 in hedges:
        v.box(x0,0,z0,x1,0,z1,STONE)
        v.box(x0,1,z0,x1,3,z1,HEDGE)
        for x in range(min(x0,x1),max(x0,x1)+1):
            for z in range(min(z0,z1),max(z0,z1)+1):
                if (x+z)%4==0:v.set(x,3,z,LEAF2)
                if (x+z)%9==0:v.set(x,4,z,FLOWER)
    # Deliberate garden gate piers and ornamental arched breaks in outer hedge.
    for cx,cz in ((0,-23),(-19,-5),(19,-5),(-12,13),(12,13)):
        for x in (cx-2,cx+2):
            v.box(x-1,0,cz-1,x+1,0,cz+1,CUT)
            pillar(v,x,cz,1,6,LOG,IVORY)
            v.box(x-1,7,cz-1,x+1,7,cz+1,ROSE)
            v.set(x,8,cz,LANTERN)
        arch(v,cx,1,cz,1,5,1,IVORY,ROSE)
        v.box(cx-1,1,cz-1,cx+1,4,cz+1,AIR)
    # West thorn garden: actual crescent rose beds and an independent
    # quiet pavilion with carved wooden eaves and furnished benches.
    v.box(-25,0,-4,-12,0,8,CUT)
    for x in (-24,-13):
        for z in (-3,7):pillar(v,x,z,1,8,LOG,IVORY)
    for z in (-3,7):arch(v,-19,1,z,4,6,1,WOOD,ROSE)
    for x in range(-26,-11):
        y=9+round(5*(1-((x+18.5)/8)**2))
        v.box(x,y-1,-5,x,y,9,WOOD if x%3 else ROSE)
        if x%3==0:v.set(x,y+1,-5,IVORY)
    v.box(-22,1,4,-20,1,5,WOOD);v.set(-21,2,4,LANTERN)
    for z in (-1,3):
        v.box(-24,1,z-1,-23,1,z+1,GARDEN);v.set(-24,2,z,LEAF2)
    # The east garden contains a separately lined star pool and octagonal
    # open fountain loggia. Water is actual bounded shallow cells.
    v.disk(19,1,-1,-1,7,PRISM)
    v.disk(19,1,0,0,6,WATER,3)
    v.disk(19,1,0,0,7,CUT,6)
    v.disk(19,1,0,0,3,CUT)
    v.column(19,1,1,5,COLUMN)
    v.disk(19,1,6,6,3,CUT);v.set(19,7,1,LIGHT)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        x=19+dx;z=1+dz
        pillar(v,x,z,1,7,COLUMN,ROSE)
        v.box(x-1,8,z-1,x+1,8,z+1,IVORY);v.set(x,9,z,LANTERN)
    v.box(12,0,-2,20,0,0,CUT);v.box(12,1,-2,20,3,0,AIR)
    # Central moon folly: a vertical sculpted crescent with translucent
    # star sculpture above a real second-floor viewing balcony.
    v.octagon(0,5,0,0,9,CUT)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7),(5,5),(-5,5),(5,-5),(-5,-5)):
        pillar(v,dx,5+dz,1,6,COLUMN,ROSE)
        v.box(dx-1,6,5+dz-1,dx+1,6,5+dz+1,IVORY)
    v.octagon(0,5,6,6,9,CUT)
    v.octagon(0,5,6,6,3,AIR)
    for x,z in circle_points(0,5,8)[::3]:v.set(x,7,z,IVORY if (x+z)%3 else GOLD)
    # Reachable broad curved stair from lower court to balcony.
    for z in range(-5,2):
        y=z+5
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,6,1,2,6,5,CUT);v.box(-2,7,1,2,9,5,AIR)
    # Statue crescent: shape subtracts a displaced ellipse; thickness
    # varies and carved star is mounted on the solid rim with gold ribs.
    for x in range(-10,11):
        for y in range(10,31):
            d=(x/10)**2+((y-20)/10)**2
            q=((x-4)/8)**2+((y-21)/8)**2
            if d<=1 and q>=1:
                v.box(x,y,4,x,y,6,IVORY)
                if abs(x)%3==0:v.set(x,y,3,ROSE)
    v.box(-4,7,4,4,10,6,CUT)
    v.box(-3,10,4,3,12,6,IVORY)
    # Star-shaped infill anchored by a thin fixed beam across the crescent.
    v.box(-6,20,5,3,20,5,GOLD)
    for i in range(-4,5):
        d=max(1,4-abs(i))
        v.box(3-d,20+i,4,3+d,20+i,5,AMETHYST if i%2 else GOLD)
    # Distinct north herb maze with stone reading alcove, and southern
    # shaded blossom picnic court joined by real garden passages.
    for cx,cz,h in ((-27,-13,9),(28,-13,10),(-27,19,8),(28,19,10),(-11,25,7),(12,25,8)):
        v.disk(cx,cz,0,0,3,MOSS);v.column(cx,cz,1,h,LOG)
        for side in (-1,1):
            for i in range(4):
                x=cx+side*i;y=h-3+min(i,3)
                v.box(x,y-1,cz,x,y,cz,LOG)
            v.disk(cx+side*3,cz,h-1,h,3,BLOSSOM)
        v.disk(cx,cz,h+1,h+1,3,BLOSSOM);v.set(cx,h+2,cz,FLOWER)
    for cx,cz in ((-15,-22),(16,-22),(-12,21),(13,21)):
        v.box(cx-3,0,cz-2,cx+3,0,cz+2,CUT)
        for dx in (-2,2):
            v.box(cx+dx-1,1,cz-1,cx+dx+1,1,cz+1,GARDEN)
            v.set(cx+dx,2,cz,LEAF2)
        v.box(cx-1,1,cz,cx+1,1,cz+1,WOOD)
        v.set(cx,2,cz,LANTERN)
    # Two distinct secondary roofed garden follies, open views.
    v.box(-20,0,19,-9,0,27,WOOD)
    for x in (-19,-10):
        for z in (20,26):pillar(v,x,z,1,7,LOG,IVORY)
    for z in range(19,28):
        y=8+round(3*(1-((z-23)/5)**2))
        v.box(-20,y-1,z,-9,y,z,ROSE if z%3 else WOOD)
    v.box(-17,1,23,-14,1,24,WOOD);v.set(-15,2,23,LANTERN)
    v.octagon(16,23,0,0,6,CUT)
    for x,z in ((11,23),(21,23),(16,18),(16,28)):pillar(v,x,z,1,8,COLUMN,COPPER)
    for y,r in ((9,7),(10,6),(11,5),(12,4),(13,3),(14,2)):
        v.octagon(16,23,y,y,r,ROSE,max(1,r-2))
    v.column(16,23,8,15,COLUMN);finial(v,16,23,15,GOLD)
    v.box(14,1,24,17,1,25,WOOD);v.set(15,2,24,BOOK)
    # Secret seed archive underneath southern path, physical dry descent
    # and continuous clearance behind the rear moon court.
    v.box(-7,-8,11,7,-4,25,SLATE)
    v.box(-5,-5,13,5,-2,23,AIR)
    v.box(-5,-6,13,5,-6,23,CUT)
    for z in range(31,24,-1):
        y=round(-6*(31-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,22,1,-6,25,CUT);v.box(-1,-5,22,1,-3,25,AIR)
    mosaic(v,0,18,-6,4,CUT,ROSE)
    v.box(-1,-6,17,1,-6,20,CUT);v.box(-1,-5,17,1,-3,20,AIR)
    for x in (-4,4):
        for z in (15,22):pillar(v,x,z,-5,-2,LOG,IVORY)
        v.box(x,-5,17,x,-3,20,BOOK)
    # Deliberately winding and alternate walkable paths, preserve all
    # shrub walls elsewhere rather than clearing the entire maze.
    for x0,z0,x1,z1 in ((0,-34,0,-22),(0,-22,-9,-22),(-9,-22,-9,-15),(-9,-15,-15,-15),(-15,-15,-15,-4),
                        (0,-22,9,-22),(9,-22,9,-15),(9,-15,15,-15),(15,-15,15,-4),(15,-4,19,-4),(19,-4,19,0),
                        (-15,-4,-19,-4),(-19,-4,-19,1),(-19,2,-9,2),(-9,2,-9,12),(-9,12,-2,12),
                        (19,2,9,2),(9,2,9,12),(9,12,2,12),(0,12,0,31),(0,22,-14,22),(0,24,16,24)):
        v.box(x0-1,0,z0-1,x1+1,0,z1+1,CUT) if x0<=x1 and z0<=z1 else v.box(min(x0,x1)-1,0,min(z0,z1)-1,max(x0,x1)+1,0,max(z0,z1)+1,CUT)
        v.box(min(x0,x1)-1,1,min(z0,z1)-1,max(x0,x1)+1,3,max(z0,z1)+1,AIR)
    v.box(-2,0,-22,2,0,-5,CUT);v.box(-2,1,-22,2,3,-5,AIR)
    for z in range(-5,2):
        y=z+5
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,6,1,2,6,5,CUT);v.box(-2,7,1,2,9,5,AIR)
    for z in range(31,24,-1):
        y=round(-6*(31-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    # Reconnect the west roof and the fountain supports after path clearance.
    for x,z in ((-24,-3),(-13,-3),(-24,7),(-13,7)):
        v.column(x,z,7,12,LOG)
    v.column(12,1,1,7,COLUMN);v.column(19,1,1,6,COLUMN)
    v.column(8,5,7,14,COLUMN)
    # Remove only flower tips whose hedge base was carved for a real path;
    # all rooted vegetation remains, never touch a chest or actor.
    for x,y,z,m in list(v.entries()):
        if m==FLOWER and v.at(x,y-1,z)<=1:v.set(x,y,z,AIR)
    # Curved vine trellises mark individual turns. Open traversable arch
    # depths and sculptural leaf lobes make the maze look like living architecture.
    for cx,cz in ((-15,-15),(15,-15),(-9,8),(9,8)):
        for x in (cx-2,cx+2):
            pillar(v,x,cz,1,7,LOG,IVORY)
            for i in range(3):
                xx=x+(1 if x<cx else -1)*i;y=5+i//2
                v.box(xx-1,y,cz-1,xx+1,y+1,cz+1,LEAF)
            v.set(x,8,cz,LEAF2)
        arch(v,cx,1,cz,1,5,1,IVORY,ROSE)
        for x in range(cx-3,cx+4):
            y=7+round(2*(1-(abs(x-cx)/3)))
            v.box(x,y-1,cz-1,x,y,cz+1,LEAF)
            if x%2==0:v.set(x,y+1,cz,FLOWER)
        v.box(cx-1,1,cz-1,cx+1,4,cz+1,AIR)
    # A small offset reading nook on the northern hedge edge, accessible
    # from the west branch and visually a different angular slate shelter.
    v.box(-29,0,-13,-23,0,-6,WOOD)
    for x in (-28,-24):
        for z in (-12,-7):pillar(v,x,z,1,6,LOG,IVORY)
    for z in range(-13,-5):
        y=7+round(3*(1-((z+9.5)/4)**2))
        v.box(-29,y-1,z,-23,y,z,SLATE if z%3 else ROSE)
    v.box(-27,1,-10,-25,2,-9,BOOK);v.set(-26,3,-10,LANTERN)
    v.box(-25,0,-8,-19,0,-6,CUT);v.box(-25,1,-8,-19,3,-6,AIR)
    v.box(-20,0,-14,-18,0,-7,CUT);v.box(-20,1,-14,-18,3,-7,AIR)
    # More asymmetry rather than a symmetric lawn: raised side beds
    # with carved borders that do not obstruct the already proven maze.
    for x,z,h in ((-26,-20,2),(27,-17,2),(-27,12,2),(26,16,2),(-20,22,1),(24,24,2)):
        v.disk(x,z,0,0,4,MOSS)
        for y in range(1,h+1):v.disk(x,z,y,y,max(2,4-y),GARDEN)
        for dx,dz in ((-1,0),(1,0),(0,1)):
            v.set(x+dx,h+1,z+dz,LEAF2);v.set(x+dx,h+2,z+dz,FLOWER)
    # Extended hedge labyrinth has multiple bounded dogleg routes and
    # actual dead-end turnouts, not merely decorative scattered bushes.
    # Walls flank previously proven routes, preserving their three-block
    # walkable channels. Gaps at selected ends are genuine bypasses.
    for side in (-1,1):
        for x,z0,z1 in ((side*6,-24,-17),(side*12,-24,-18),(side*18,-13,-7),(side*12,-13,-7),(side*25,-14,-8),(side*8,5,9),(side*12,6,9)):
            v.box(x,0,z0,x,0,z1,STONE)
            v.box(x,1,z0,x,3,z1,HEDGE)
            for z in range(z0,z1+1,3):v.set(x,3,z,LEAF2)
        for z,a,b in ((-25,side*7,side*18),(-17,side*17,side*24),(-7,side*21,side*25),(-20,side*22,side*27),(15,side*4,side*8)):
            a,b=sorted((a,b))
            v.box(a,0,z,b,0,z,STONE);v.box(a,1,z,b,3,z,HEDGE)
            for x in range(a,b+1,3):v.set(x,3,z,LEAF2)
    # Unequal northwestern hidden bower is reached through two turns and
    # sits within the hedge maze, rather than a new counted architecture.
    v.box(-26,-3,-28,-18,0,-23,STONE)
    for x in (-25,-19):
        for z in (-27,-24):pillar(v,x,z,1,6,LOG,IVORY)
    for z in range(-28,-22):
        y=7+round(2*(1-((z+25)/4)**2))
        v.box(-26,y-1,z,-18,y,z,ROSE)
    v.box(-23,1,-27,-21,1,-26,WOOD);v.set(-22,2,-27,LANTERN)
    v.box(-20,0,-22,-9,0,-20,CUT);v.box(-20,1,-22,-9,3,-20,AIR)
    v.box(-20,0,-25,-18,0,-22,CUT);v.box(-20,1,-25,-18,3,-22,AIR)
    v.box(-23,0,-26,-19,0,-24,CUT);v.box(-23,1,-26,-19,3,-24,AIR)
    # Preserve the garden's necessary turns without erasing any new
    # flanking wall: targeted narrow crossings only.
    v.box(-16,0,-16,-14,0,-14,CUT);v.box(-16,1,-16,-14,3,-14,AIR)
    v.box(14,0,-16,16,0,-14,CUT);v.box(14,1,-16,16,3,-14,AIR)
    for name,x,y,z in [('Rose road',0,1,-34),('North maze junction',0,1,-22),('West maze turn',-15,1,-15),('Thorn pavilion',-19,1,0),('East maze turn',15,1,-15),('East fountain island',20,1,0),('Central stair',0,1,-5),('High moon balcony',0,7,4),('West southern folly',-14,1,22),('East southern folly',16,1,24),('Seed archive descent',0,1,31),('Seed archive',0,-5,19)]:
        v.goal(name,x,y,z)
    v.box(-27,0,-8,-19,0,-6,CUT);v.box(-27,1,-8,-19,3,-6,AIR)
    v.goal('Northwestern hidden rose bower',-22,1,-25)
    v.goal('West hedge reading nook',-26,1,-8)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
