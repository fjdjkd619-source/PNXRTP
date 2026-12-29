"""Honeyveil apiary guild: vaulted honeycomb chambers, open nectar terraces and cellar.
No bee AI or custom resource-pack dependency claimed.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_honeyveil_apiary"
CHESTS={
    (-11,2,7):("Honeyveil Waxworker's Cabinet",[(4,"honeycomb",3),(13,"string",2),(22,"gold_ingot",1)]),
    (16,5,-2):("Honeyveil Herbalist's Basket",[(4,"honey_bottle",2),(13,"bread",2),(22,"emerald",1)]),
    (0,-5,9):("Honeyveil Amber Covenant",[(4,"enchanted_book",1),(13,"honeycomb",4),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def honeyveil_apiary():
    v=Voxels(radius=48,low=-12,high=50)
    # organic terraces built into sloping honey garden
    for yy,r in ((-10,15),(-7,18),(-4,23)):
        v.octagon(0,0,yy,yy+2,r,STONE if yy<-4 else SAND)
    v.octagon(0,0,-3,0,23,STONE)
    v.octagon(0,0,0,0,22,GARDEN)
    for x,z,h in ((-20,-17,2),(22,-12,3),(20,17,4),(-19,16,2)):
        for y in range(-4,h+1):
            v.octagon(x,z,y,y,max(2,7-(y+4)//2),GARDEN if y==h else SAND)
        v.column(x,z,h+1,h+6,LOG);v.disk(x,z,h+6,h+7,3,LEAF2);v.set(x,h+8,z,LEAF)
    # central honeycomb guild chamber with amber coloured vertical ribs.
    v.octagon(0,0,1,1,10,CUT)
    v.octagon(0,0,2,12,10,SAND,8)
    v.octagon(0,0,2,11,8,AIR)
    v.octagon(0,0,12,12,11,IVORY,9)
    # elongated bee-skep crown with ribbed amber windows, not stacked gold cones
    last=11
    for y in range(13,30):
        r=max(2,round(10*math.sqrt(max(.035,1-((y-14)/16)**2))))
        v.disk(0,0,y,y,r,'yellow_stained_glass',max(1,r-2))
        if r<last:v.disk(0,0,y,y,last,'yellow_stained_glass',r)
        for x,z in circle_points(0,0,r):
            a=math.atan2(z,x)
            if abs(math.sin(a*6))<.30:v.set(x,y,z,'stripped_birch_log')
            elif (y+round(a*6))%6==0:v.set(x,y,z,COPPER)
        if y in (13,19,25):v.disk(0,0,y,y,r+1,SAND,r)
        last=r
    v.disk(0,0,29,30,4,COPPER)
    v.column(0,0,31,34,AMETHYST)
    for dx,dz in ((10,0),(-10,0),(0,10),(0,-10),(7,7),(-7,7),(7,-7),(-7,-7)):
        pillar(v,dx,dz,2,12,COLUMN,COPPER)
        prev=(dx,12,dz)
        for y in range(13,30):
            rr=math.sqrt(max(.05,1-((y-14)/16)**2))
            x=round(dx*rr);z=round(dz*rr)
            q=(x,y,z);v.line(prev,(prev[0],y,prev[2]),IVORY);v.line((prev[0],y,prev[2]),(x,y,prev[2]),IVORY);v.line((x,y,prev[2]),q,IVORY)
            prev=q
        v.line(prev,(prev[0],30,prev[2]),IVORY);v.line((prev[0],30,prev[2]),(0,30,prev[2]),IVORY);v.line((0,30,prev[2]),(0,30,0),IVORY)
    for z in (-10,10):arch(v,0,2,z,4,8,2,CUT,GOLD)
    for x in (-10,10):
        v.box(x-1,2,-2,x+1,5,2,AIR)
        v.box(x-1,6,-3,x+1,6,3,COPPER)
        v.box(x-1,7,-2,x+1,10,2,"yellow_stained_glass")
        for z in (-2,0,2):v.box(x,7,z,x,10,z,CUT)
    mosaic(v,0,0,1,6,CUT,GOLD)
    # waxwork interior: small benched work corners, candle-like warm blocks
    for x,z in ((-5,-4),(5,-4),(-5,5),(5,5)):
        v.box(x-1,2,z-1,x+1,2,z+1,WOOD)
        v.set(x,3,z,GOLD);v.set(x+1,3,z,LIGHT)
    # West waxworks under stepped, split ridge roof: storage and worktable.
    v.box(-22,1,-7,-9,1,12,CUT)
    v.box(-22,2,-7,-9,8,12,STONE)
    v.box(-20,2,-5,-11,7,10,AIR)
    v.box(-14,2,11,-11,5,12,AIR)
    v.box(-10,2,-2,-9,5,2,AIR)
    for z in (-6,0,6,11):pillar(v,-22,z,2,9,LOG,IVORY)
    for z in (-3,3,9):
        v.box(-22,4,z-1,-21,6,z+1,"yellow_stained_glass")
        v.box(-23,3,z-2,-21,3,z+2,CUT)
    v.box(-23,9,-8,-9,9,13,CUT)
    # workshop roof is a functional high timber loft, contrasting with tall glass crown
    for y in range(10,21):
        rx=max(1,round(8*math.sqrt(max(.03,1-((y-10)/11)**2))))
        v.box(-16-rx,y,-8,-16+rx,y,13,'spruce_planks')
        if rx>2:v.box(-15-rx,y,-7,-17+rx,y,12,AIR)
        for z in (-8,13):
            v.box(-16-rx,y,z,-16+rx,y,z,SAND)
            if rx>3:v.box(-17,y,z,-15,y,z,'yellow_stained_glass')
    v.box(-18,20,-9,-14,21,14,COPPER)
    v.box(-20,10,-6,-12,10,10,WOOD)
    stair(v,-20,10,-20,-2,1,10,width=2,m=WOOD)
    v.box(-21,11,-4,-19,14,0,AIR)
    v.box(-21,11,-3,-12,13,9,AIR)
    v.goal('wax loft',-15,11,7)
    for x in (-19,-14):
        v.box(x-1,11,8,x+1,11,9,WOOD);v.set(x,12,8,GOLD)
    for z in (-5,2,9):
        v.box(-19,11,z,-18,12,z+1,BOOK)
    for z in range(-7,13,3):
        v.box(-23,8,z-1,-22,9,z+1,IVORY)
        v.set(-24,9,z,GOLD)
    # A row of hand-shaped hexagonal honeycomb reliefs replaces the plain
    # stone side wall. Each is recessed against the actual workshop wall.
    for cz in (-4,3,10):
        for y in range(3,8):
            w=2 if y in (4,5,6) else 1
            v.box(-23,y,cz-w,-23,y,cz+w,COPPER)
            if w==2:v.box(-24,y,cz-1,-24,y,cz+1,'yellow_stained_glass')
    # Deliberately separate hives in the garden, each composed of block
    # bands and an entrance aperture; no simulated bees are implied.
    for cx,cz in ((-14,-12),(-6,-12),(6,-12),(14,-12)):
        v.box(cx-1,1,cz-1,cx+1,1,cz+1,CUT)
        v.box(cx-1,2,cz-1,cx+1,3,cz+1,GOLD)
        v.box(cx-1,3,cz-1,cx+1,3,cz-1,COPPER)
        v.set(cx,2,cz-1,DARK)
        v.box(cx-1,4,cz-1,cx+1,4,cz+1,SAND)
        v.set(cx,5,cz,COPPER)
    v.box(-20,2,-4,-19,4,8,BOOK)
    v.box(-17,2,5,-15,2,8,WOOD);v.set(-16,3,6,GOLD)
    # Raised east nectar / herbal terrace. Accessible by broad masonry stairs.
    v.box(9,1,-13,23,4,12,STONE)
    v.box(10,4,-12,22,4,11,CUT)
    for x in range(7,12):v.box(x,0,-9,x,min(4,x-7),-7,STONE)
    stair(v,7,-8,11,-8,0,4,3,CUT)
    for z in (-5,5):
        for x in (11,21):pillar(v,x,z,5,11,COLUMN,GOLD)
        arch(v,16,5,z,4,6,1,CUT,COPPER)
    # elongated east trellis, living canopy and giant decorative floral filigree
    for z in range(-7,8):
        for dx in range(-6,7):
            y=12+round(5*(1-abs(dx)/6))
            v.box(16+dx,y-1,z,16+dx,y,z,LEAF2 if z%3 else WOOD)
            if dx%3==0:v.set(16+dx,y+1,z,'yellow_stained_glass')
    v.box(15,18,-7,17,18,7,COPPER)
    for z in (-6,0,6):v.column(16,z,19,20,COPPER);v.set(16,21,z,AMETHYST)
    for x in (13,19):
        for z in (-2,2):
            v.box(x-1,5,z-1,x+1,5,z+1,GARDEN)
            v.set(x,6,z,LEAF2);v.set(x,7,z,FLOWER)
    # Secret family cellar with amber memorial mosaic and library niches.
    v.box(-8,-8,3,8,-4,15,SLATE)
    v.box(-6,-5,5,6,-2,13,AIR)
    v.box(-6,-6,5,6,-6,13,CUT)
    for z in range(17,9,-1):
        y=round(-6*(17-z)/7)
        v.box(-1,-8,z,1,y,z,STONE)
        v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,8,1,-6,10,CUT)
    v.box(-1,-5,8,1,-3,10,AIR)
    mosaic(v,0,7,-6,4,CUT,GOLD)
    for x in (-5,5):
        pillar(v,x,6,-5,-2,COLUMN,COPPER)
        pillar(v,x,11,-5,-2,COLUMN,COPPER)
        v.box(x,-5,8,x,-3,9,BOOK)
    # Curved formal nectar garden: connected stepped planters, outer
    # stone aviary posts, flower clusters and honeycomb emblem on gate.
    for x,z in ((-16,-14),(-8,-15),(8,-15),(16,-14),(-17,16),(17,16),(-7,18),(7,18)):
        v.box(x-2,1,z-1,x+2,1,z+1,CUT)
        for xx in range(x-1,x+2):v.set(xx,2,z,GARDEN)
        v.set(x,3,z,LEAF2);v.set(x+1,3,z,FLOWER)
    for x in (-5,5):pillar(v,x,-18,1,7,COLUMN,GOLD)
    arch(v,0,1,-18,4,6,1,CUT,COPPER)
    for dx,dz in ((0,0),(2,0),(-2,0),(1,2),(-1,2),(1,-2),(-1,-2)):
        v.set(dx,8+dz,-18,GOLD if dx==0 and dz==0 else AMETHYST)
    v.box(-1,9,-18,1,9,-18,CUT)
    # blooming honey gardens, raised sleeping pavilion and trellis entrance
    for x,z in ((-11,-18),(11,-18),(-16,16),(15,17)):
        v.box(x-3,0,z-3,x+3,0,z+3,GARDEN)
        for dx,dz in ((-2,-2),(0,-2),(2,-2),(-2,2),(0,2),(2,2)):v.set(x+dx,1,z+dz,'allium')
        for dx in (-2,2):v.column(x+dx,z,1,4,LOG);v.disk(x+dx,z,4,5,2,LEAF2)
    for x in (-7,7):
        for z in (-19,-14):pillar(v,x,z,1,6,LOG,SAND)
        v.box(x-2,6,-20,x+2,6,-13,WOOD)
        v.box(x-3,7,-19,x+3,7,-14,LEAF2)
        v.set(x,8,-17,LIGHT)
    for x in (-5,5):
        for z in (14,20):
            v.box(x-2,0,z-1,x+2,0,z+1,GARDEN)
            for dx in (-1,1):v.set(x+dx,1,z,'pink_petals')
    for x in (-6,6):
        v.box(x-2,2,1,x+2,2,2,WOOD);v.set(x,3,2,LANTERN)
    # upper workshop flank carved hexagon panels; reduce blank envelope
    for cz in (-4,3,10):
        for y in range(10,16):
            dz=2 if y in (11,12,13,14) else 1
            v.box(-23+(y-10)//3,y,cz-dz,-23+(y-10)//3,y,cz+dz,CUT)
            if y in (11,12,13,14):
                v.box(-24+(y-10)//3,y,cz-1,-24+(y-10)//3,y,cz+1,'yellow_stained_glass')
    for x in (-21,-16,-11):
        for z in (-8,13):
            v.column(x,z,2,9,LOG)
            v.box(x-2,4,z,x+2,6,z,'yellow_stained_glass')
            v.line((x-2,3,z),(x+2,7,z),LOG)
    # high wax loft observation bay with railing, attached access to functional loft
    v.box(-25,10,2,-21,10,8,WOOD)
    v.box(-24,11,3,-21,14,7,AIR)
    v.box(-25,11,2,-25,12,8,CUT)
    for z in (2,8):v.box(-25,11,z,-20,12,z,LOG)
    v.box(-21,11,3,-19,13,7,AIR)
    # A separate elevated herbal preparation lodge at the east trellis,
    # reachable with an actual stair, and a private drying balcony.
    v.box(12,9,-7,20,9,6,CUT)
    supported_stair(v,13,5,13,-2,4,9,3,CUT)
    for z in (-5,1,4):v.box(17,10,z,19,10,z+1,WOOD);v.set(18,11,z,LEAF2)
    v.box(14,10,-6,16,10,-5,WOOD);v.set(15,11,-6,GOLD)
    v.goal('herbalist upper drying lodge',17,10,3)
    v.goal('wax loft balcony',-23,11,5)
    for name,x,y,z in [('Nectar road',0,1,-21),('Guild center',0,2,0),('West workshop',-13,2,9),('Herbalist approach',11,5,-8),('Herbal terrace',16,5,0),('Rear garden',0,1,19),('Cellar descent',0,1,17),('Amber memorial',0,-5,7)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
