"""Mistfen stilt hamlet: compact marsh community with boardwalks and flooded gardens."""
from architecture import *
ROOT="fantasy_mistfen_stilt_hamlet"
CHESTS={
    (-18,5,7):("Mistfen Reedweaver's Basket",[(4,"string",3),(13,"wheat",2),(22,"emerald",1)]),
    (17,5,-4):("Mistfen Fisher's Stores",[(4,"cod",2),(13,"fishing_rod",1),(22,"gold_ingot",1)]),
    (0,-5,9):("Mistfen Buried Rain Offering",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"emerald",1)]),
}
SPAWNERS={}

def cabin(v,cx,cz,floor,rx,rz,style):
    v.box(cx-rx,floor,cz-rz,cx+rx,floor,cz+rz,WOOD)
    for x in (cx-rx+1,cx+rx-1):
        for z in (cz-rz+1,cz+rz-1):v.box(x-1,0,z-1,x+1,floor-1,z+1,LOG)
    v.box(cx-rx,floor+1,cz-rz,cx+rx,floor+5,cz+rz,WOOD)
    v.box(cx-rx+1,floor+1,cz-rz+1,cx+rx-1,floor+4,cz+rz-1,AIR)
    v.box(cx-1,floor+1,cz+rz-1,cx+1,floor+3,cz+rz+1,AIR)
    for z in (cz-rz,cz+rz):
        for x in (cx-rx,cx+rx):pillar(v,x,z,floor+1,floor+6,LOG,CUT)
    for x in (-2,2):
        v.box(cx+x,floor+3,cz-rz,cx+x,floor+4,cz-rz,ICE)
        v.box(cx+x-1,floor+2,cz-rz-1,cx+x+1,floor+2,cz-rz+1,CUT)
    if style==0:
        for x in range(cx-rx-1,cx+rx+2):
            y=floor+6+max(0,rx+1-abs(x-cx))
            v.box(x,y-2,cz-rz-1,x,y,cz+rz+1,TEAL)
        v.box(cx-1,floor+7+rx,cz-rz-1,cx+1,floor+7+rx,cz+rz+1,GOLD)
    elif style==1:
        v.box(cx-rx-1,floor+6,cz-rz-1,cx+rx+1,floor+6,cz+rz+1,CUT)
        for y in range(floor+7,floor+12):
            r=max(1,rx+1-(y-floor-7))
            v.octagon(cx,cz,y,y,r,PRISM,max(1,r-2))
        v.disk(cx,cz,floor+12,floor+12,2,CUT);v.column(cx,cz,floor+6,floor+13,LOG)
        finial(v,cx,cz,floor+13,TEAL)
    else:
        for z in range(cz-rz-1,cz+rz+2):
            y=floor+6+round(4*(1-((z-cz)/(rz+1))**2))
            v.box(cx-rx-1,y-2,z,cx+rx+1,y,z,COPPER if z%3 else CUT)
        v.box(cx-rx-1,floor+10,cz-1,cx+rx+1,floor+10,cz+1,GOLD)
    v.box(cx-rx+2,floor+1,cz-rz+2,cx-rx+2,floor+2,cz+rz-2,BOOK)
    v.box(cx+rx-3,floor+1,cz-rz+2,cx+rx-2,floor+1,cz-rz+3,WOOD)

def mistfen_hamlet():
    v=Voxels(radius=42,low=-12,high=40)
    v.octagon(0,0,-3,0,29,STONE)
    # Contained marsh depression with actual water surface and stone banks.
    v.octagon(0,0,-1,-1,25,PRISM)
    v.octagon(0,0,0,0,24,WATER)
    v.octagon(0,0,0,0,26,STONE,24)
    # boardwalk spanning water, each beam stands on its own supported posts.
    v.box(-2,4,-33,2,4,27,WOOD)
    v.box(-25,4,-2,25,4,2,WOOD)
    for z in range(-27,28,5):
        for x in (-2,2):
            v.box(x-1,0,z-1,x+1,3,z+1,LOG)
            v.set(x,5,z,LIGHT)
    for x in range(-25,26,5):
        for z in (-2,2):
            v.box(x-1,0,z-1,x+1,3,z+1,LOG)
            v.set(x,5,z,LIGHT)
    for z in range(-34,-27):
        y=round((z+34)*4/6)
        v.box(-2,-2,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    # Six separate village dwellings at various angles of the marsh,
    # including fish market, weaver and circular herbalist.
    for cx,cz,rx,rz,style in ((-18,7,5,4,0),(18,-4,5,4,2),(-17,-12,4,4,1),(17,13,4,4,0),(-5,17,4,4,2),(6,-15,4,4,1)):
        cabin(v,cx,cz,4,rx,rz,style)
        # a porch and actual route to the closest boardwalk axis
        v.box(cx-1,4,cz+rz,cx+1,4,cz+rz+2,WOOD)
        a,b=sorted((0,cx));zz=cz+rz+2
        v.box(a,4,zz-1,b,4,zz+1,WOOD)
        for x in range(a,b+1,4):
            v.box(x,0,zz,x,3,zz,LOG)
        v.box(cx-1,5,cz+rz-1,cx+1,7,cz+rz+2,AIR)
    # Central covered market gazebo and communal dining area.
    v.disk(0,0,4,4,7,CUT)
    for x,z in ((-5,-5),(-5,5),(5,-5),(5,5)):
        pillar(v,x,z,5,13,LOG,IVORY)
    for y,r in ((14,7),(15,6),(16,5),(17,4),(18,3),(19,2)):
        v.disk(0,0,y,y,r,TEAL,max(1,r-2))
    v.column(0,0,4,20,LOG);finial(v,0,0,20,GOLD)
    for x in (-3,3):
        for z in (-3,3):
            v.box(x-1,5,z-1,x+1,5,z+1,WOOD)
            v.set(x,6,z,SAND)
    # Water gardens and small reed beds. Planter tubs stand above water,
    # decorative leaves remain actual connected geometry.
    for cx,cz in ((-25,-5),(23,5),(-8,-22),(10,22),(-24,17),(24,-17)):
        v.box(cx-1,0,cz-1,cx+1,1,cz+1,STONE)
        v.box(cx-2,2,cz-2,cx+2,2,cz+2,CUT)
        v.box(cx-1,3,cz-1,cx+1,3,cz+1,GARDEN)
        v.set(cx,4,cz,LEAF2);v.set(cx+1,4,cz,FLOWER)
    # Secret shrine beneath north village bank, reached from a dry island
    # at the end of the boardwalk, not via a fictitious swim shortcut.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    # water-safe contained masonry approach under the boardwalk
    v.box(-3,-8,14,3,3,25,STONE)
    for z in range(25,14,-1):
        y=z-21
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    mosaic(v,0,9,-6,4,CUT,PRISM)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,COLUMN,TEAL)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Direct weaver-side boardwalk is a functional side porch, preserving
    # the main cabin door and crossing around the southern cottage.
    v.box(-15,4,6,0,4,8,WOOD)
    v.box(-15,5,6,-11,7,8,AIR)
    for x in (-12,-8,-4):v.box(x,0,7,x,3,7,LOG)
    # Functional fish drying deck beside the eastern cabin: open racks
    # and covered shed, visibly different from the enclosed homes.
    v.box(21,4,0,27,4,7,WOOD)
    for x in (22,26):
        for z in (1,6):pillar(v,x,z,5,10,LOG,CUT)
    for z in range(0,8):
        y=11+round(2*(1-((z-3)/4)**2))
        v.box(21,y-1,z,27,y,z,COPPER if z%3 else CUT)
    for z in (2,5):
        v.box(23,5,z,25,5,z,WOOD);v.set(24,6,z,SAND)
    # Natural willow silhouette marking the village edge, shaped branch
    # arches and uneven crowns rather than generic spherical tree props.
    for cx,cz in ((-24,-8),(23,-11)):
        v.column(cx,cz,0,12,LOG)
        for side in (-1,1):
            for i in range(5):
                x=cx+side*i;y=9+min(i,3)
                v.box(x,y-1,cz,x,y,cz,LOG)
            v.disk(cx+side*4,cz,11,12,3,LEAF)
            for x in (cx+side*3,cx+side*5):
                v.column(x,cz,8,11,LEAF2)
        v.disk(cx,cz,13,14,4,LEAF)
        v.disk(cx,cz,15,15,2,LEAF2)
    # Second visual pass: organically shaped moss banks and irregular
    # sediment shelves break the original perfectly straight octagonal edge.
    # No existing water cell is allowed to lose its lateral/bottom lining.
    for cx,cz,r in ((-25,-16,6),(-16,-25,5),(21,-24,7),(27,12,5),(15,26,6),(-24,22,6)):
        for y in range(-2,2):
            rr=max(2,r-(y+2)//2)
            v.disk(cx,cz,y,y,rr,STONE if y<0 else MOSS)
        v.disk(cx,cz,1,1,max(2,r-2),GARDEN)
        for i in range(-2,3):
            xx=cx+i;zz=cz+round(2*math.sin(i+cx))
            v.set(xx,2,zz,MOSS if i%2 else LEAF)
            if i%2==0:v.set(xx,3,zz,FLOWER)
        # willow-like low boughs and layered shoreline plants
        v.column(cx,cz,2,7,LOG)
        for sign in (-1,1):
            for i in range(3):
                x=cx+sign*i;y=5+i
                v.box(x,y-1,cz,x,y,cz,LOG)
            v.disk(cx+sign*2,cz,7,8,2,LEAF)
            v.column(cx+sign*3,cz,5,7,LEAF2)
        v.disk(cx,cz,9,9,2,LEAF2)
    # Smaller shallow stone/moss islands inside the water create natural
    # reed clusters and leave navigation lanes unobstructed.
    for cx,cz in ((-9,-8),(9,-8),(-9,9),(10,9),(-21,-1),(20,1),(-1,-21),(2,20)):
        v.disk(cx,cz,0,0,2,STONE)
        v.disk(cx,cz,1,1,1,GARDEN)
        v.set(cx,2,cz,LEAF2)
        v.set(cx+1,1,cz,LEAF)
        v.set(cx,3,cz,FLOWER)
    # Individually carved stilt-house facades: weaver comes with deep trim
    # and cloth-like coloured glass, while fisher has slatted shutters.
    for cx,cz,rx,rz,style in ((-18,7,5,4,0),(18,-4,5,4,2),(-17,-12,4,4,1),(17,13,4,4,0),(-5,17,4,4,2),(6,-15,4,4,1)):
        z=cz-rz
        for dx in (-2,2):
            x=cx+dx
            v.box(x-1,7,z-1,x+1,8,z,CUT)
            v.box(x,7,z-2,x,8,z-1,PURPLE if style==0 else ICE)
            v.box(x-1,6,z-2,x+1,6,z,CUT)
            v.box(x-1,9,z-2,x+1,9,z,COPPER if style==2 else LOG)
            v.set(x,10,z-1,GOLD)
        for x in (cx-rx,cx+rx):
            v.box(x,5,z-1,x,9,z-1,LOG)
            v.box(x-1,10,z-2,x+1,10,z,CUT)
        # porch rail with decorative support caps; actual central door stays clear.
        for x in (cx-2,cx+2):
            v.box(x,4,cz+rz,x,5,cz+rz+1,WOOD)
            v.set(x,6,cz+rz+1,GOLD)
    # Original side entrances/boardwalks retained.
    # Low, uneven marsh spits along the remaining straight banks: mixed
    # sediment, damp moss and asymmetric stepping rocks. These shelves
    # reach out from the artificial platform rather than merely repaint it.
    for cx,cz,r in ((-28,-5,6),(-30,9,4),(-10,28,5),(25,-4,4),(30,5,4),(7,29,5),(15,-27,5)):
        for y in range(-3,1):
            rr=max(2,r-(y+3)//2)
            v.disk(cx,cz,y,y,rr,STONE if y<-1 else MOSS)
        for x,z in ((cx-2,cz-1),(cx+1,cz+2),(cx,cz)):
            v.set(x,1,z,GARDEN)
            v.set(x,2,z,LEAF2 if (x+z)%2 else FLOWER)
    # Raised willow-root boatwright's workshop, distinct low curved hull roof,
    # open working jetty and a small real skiff mooring. Landings follow local banks.
    v.box(-32,4,3,-23,4,12,WOOD)
    for x,z in ((-31,4),(-24,4),(-31,11),(-24,11)):
        v.box(x-1,0,z-1,x+1,3,z+1,LOG)
        pillar(v,x,z,5,10,LOG,WOOD)
    for z in range(2,14):
        y=10+round(3*(1-((z-7.5)/6)**2))
        v.box(-33,y-1,z,-23,y,z,'spruce_planks')
        v.set(-33,y,z,LOG);v.set(-23,y,z,LOG)
    v.box(-31,5,5,-29,5,10,WOOD)
    v.box(-26,5,9,-25,5,10,BOOK)
    for x in (-31,-29,-27,-25):
        v.set(x,5,5,WOOD);v.set(x,6,5,LANTERN)
    v.box(-25,4,4,-18,4,6,WOOD)
    for x in (-24,-20):v.box(x,0,5,x,3,5,LOG)
    v.box(-18,4,5,-18,4,7,WOOD)
    # Water-edge landing with a curved boat-shaped sculpture resting on real posts.
    v.box(-31,0,13,-29,3,14,LOG);v.box(-24,0,13,-22,3,14,LOG)
    for x in range(-32,-22):
        half=1 if x in (-32,-23) else 2
        v.box(x,3,15-half,x,3,15+half,'spruce_planks')
        v.set(x,4,15-half,LOG);v.set(x,4,15+half,LOG)
    v.box(-30,3,13,-30,3,15,WOOD);v.box(-23,3,13,-23,3,15,WOOD)
    # Replace generic roofs with distinguished eaves and side-facing timber tracery,
    # porch seating, lantern hooks and lower storage balconies.
    for cx,cz,rx,rz,style in ((-18,7,5,4,0),(18,-4,5,4,2),(-17,-12,4,4,1),(17,13,4,4,0),(-5,17,4,4,2),(6,-15,4,4,1)):
        for side in (-1,1):
            x=cx+side*rx
            for z in (cz-2,cz+2):
                v.box(x,6,z-1,x+side,8,z+1,LOG)
                v.box(x+side,7,z,x+side,8,z,GLASS)
                v.box(x+side,6,z-1,x+2*side,6,z+1,WOOD)
                v.box(x+side,9,z-1,x+2*side,9,z+1,CUT)
            v.box(x,10,cz-rz-1,x+side,10,cz+rz+1,WOOD)
            for z in range(cz-rz,cz+rz+1,2):v.set(x+side,9,z,LOG)
        # Individual muted roofs with pronounced edge rafters.
        if style==0:
            for x in range(cx-rx-1,cx+rx+2):
                y=10+max(0,rx+1-abs(x-cx))
                v.box(x,y-1,cz-rz-1,x,y,cz+rz+1,'spruce_planks' if cz<10 else 'mangrove_planks')
                v.set(x,y,cz-rz-2,LOG);v.set(x,y,cz+rz+2,LOG)
        elif style==2:
            for z in range(cz-rz-1,cz+rz+2):
                y=10+round(4*(1-((z-cz)/(rz+1))**2))
                v.box(cx-rx-1,y-1,z,cx+rx+1,y,z,COPPER if z%3 else WOOD)
        # Habitable different interiors at the edge, with the old doors intact.
        v.box(cx+rx-2,5,cz-1,cx+rx-2,5,cz+1,WOOD)
        v.set(cx+rx-2,6,cz,LIGHT)
    # Irregular reed beds and root masses cover the broad exposed water rim.
    for cx,cz in ((-21,-25),(26,-10),(-27,-2),(24,17),(5,30),(-13,26)):
        for i in range(-3,4):
            x=cx+i;z=cz+round(2*math.sin(i+cx))
            v.box(x,-2,z,x,0,z,MOSS)
            v.box(min(x,cx),-3,min(z,cz),max(x,cx),-3,max(z,cz),STONE)
            v.box(cx,-3,cz,cx,-2,cz,MOSS)
            v.set(x,1,z,GARDEN);v.set(x,2,z,LEAF if i%2 else LEAF2)
    for label,x,y,z in [('Marsh road',0,1,-34),('Main boardwalk',0,5,-8),('Market',2,5,0),('Weaver cottage',-18,5,9),('Fisher cottage',18,5,-2),('Herbalist cottage',-17,5,-10),('South dwelling',17,5,15),('North dwelling',6,5,-13),('Offering descent',0,5,25),('Buried rain shrine',0,-5,10)]:
        v.goal(label,x,y,z)
    v.goal('Boatwright workshop',-27,5,7)
    # Accessible boatwright chart bench and spare oar rack on raised jetty.
    v.box(-30,5,8,-29,5,10,WOOD);v.set(-29,6,9,LIGHT)
    v.box(-28,5,10,-25,5,10,BOOK)
    v.box(-29,4,7,-26,4,9,WOOD);v.box(-28,5,7,-26,7,9,AIR)
    v.goal('boatwright chart and repair alcove',-28,5,8)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
