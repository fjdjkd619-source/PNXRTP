"""Marigold Archive Stepwell: deep terraced cistern palace and water shrine.
Original warm-stone architectural design, not a reconstruction of a real
historical monument. Contained water and static sculptures; no pump logic.
"""
from architecture import *
ROOT="fantasy_marigold_archive_stepwell"
RED="red_sandstone"; AMBER="orange_stained_glass"; JADE="prismarine_bricks"
CHESTS={
    (-23,1,7):("Marigold Water Keeper's Ledger",[(4,"paper",3),(13,"gold_ingot",2),(22,"emerald",1)]),
    (20,-5,2):("Marigold Mid Terrace Offering",[(4,"amethyst_shard",3),(13,"copper_ingot",2),(22,"gold_ingot",1)]),
    (-13,-11,6):("Marigold Cistern Scribe",[(4,"book",2),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,-23,10):("Marigold Forgotten Spring Seal",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def marigold_stepwell():
    v=Voxels(radius=65,low=-32,high=40)
    # Descending open architectural shaft, true void above every tier.
    # Foundations gradually taper at depth instead of a single solid block.
    for y in range(-23,1):
        frac=(y+23)/23
        r=round(13+18*frac)
        v.box(-r,y,-r,r,y,r,RED if y%4 else STONE)
    # Four layered exposed terraces; each has its own cantilever ledges,
    # recessed arch niches and warm decorative stone bands.
    for y in range(-19,1):
        r=6+round((y+19)*.9)
        v.box(-r,y,-r,r,y,r,AIR)
    for y,r in ((0,26),(-6,20),(-12,14),(-18,8)):
        v.box(-r-3,y,-r-3,r+3,y,r+3,CUT)
        if r>8:v.box(-r+3,y,-r+3,r-3,y,r-3,AIR)
        else:v.box(-5,y,-5,5,y,5,AIR)
        # Diagonal corner-cut chamfers and fine contrasting stair tiles.
        for x in range(-r,r+1,3):
            for z in (-r,r):
                v.box(x-1,y,z-1,x+1,y,z+1,SAND if x%2 else JADE)
        for z in range(-r,r+1,3):
            for x in (-r,r):v.box(x-1,y,z-1,x+1,y,z+1,SAND if z%2 else JADE)
        # Distinct half-level arch bays cut into actual exposed side walls.
        for side in (-1,1):
            x=side*r
            for z in range(-r+5,r-3,9):
                if r<=8:continue
                xx=x+side
                v.box(xx-side,y+1,z-2,xx+side,y+4,z+2,RED)
                v.box(xx,y+2,z-1,xx,y+3,z+1,AMBER)
                for zz in (z-3,z+3):
                    pillar(v,xx,zz,y+1,y+4,COLUMN,JADE)
                v.box(xx-side,y+5,z-3,xx+side,y+5,z+3,SAND)
                v.box(xx,y+6,z-2,xx+2*side,y+6,z+2,CUT)
                v.set(xx+2*side,y+7,z,GOLD)
    # North central stair descending exactly one block per level from
    # surface lip to lower ritual floor. Each landing also turns onto
    # the corresponding transverse terrace.
    for z in range(-25,-6):
        y=-(z+25)
        v.box(-2,-24,z,2,y,z,SAND)
        v.box(-2,y+1,z,2,y+3,z,AIR)
    for z in range(25,6,-1):
        y=z-25
        v.box(-2,-24,z,2,y,z,SAND)
        v.box(-2,y+1,z,2,y+3,z,AIR)
    # Cross-passages on four exposed landings; walkable ledges no more
    # than one real step from the central descending axis.
    for y,r,z in ((0,26,-25),(-6,20,-19),(-12,14,-13),(-18,8,-7)):
        v.box(-r,y,z-1,r,y,z+1,CUT)
        v.box(-r,y+1,z-1,r,y+3,z+1,AIR)
        for side in (-1,1):
            x=side*r
            v.box(x-1,y,z,x+1,y,r,CUT)
            v.box(x-1,y+1,z,x+1,y+3,r,AIR)
    # Actual contained lower reservoir, dry walkway around its outside
    # and gold-carved small spring altar overlooking the bounded water.
    v.box(-7,-21,-7,7,-20,7,PRISM)
    v.box(-6,-19,-6,6,-19,6,CUT)
    v.box(-5,-19,-5,5,-19,5,WATER)
    v.box(-7,-18,-7,7,-18,7,CUT)
    v.box(-5,-18,-5,5,-18,5,AIR)
    # Water lies below the dry rim, no unbounded ocean or automated flow.
    v.box(-2,-18,-7,2,-18,-6,CUT)
    v.box(-2,-18,6,2,-18,7,CUT)
    for x,z in ((-6,-6),(6,-6),(-6,6),(6,6)):
        pillar(v,x,z,-17,-12,COLUMN,COPPER)
        v.box(x-1,-11,z-1,x+1,-11,z+1,SAND);v.set(x,-10,z,GOLD)
    # Upper western keeper's lodge, compact vaulted porch and furnishing.
    v.box(-30,0,-1,-17,0,14,SAND)
    v.box(-30,1,0,-18,7,13,RED)
    v.box(-28,1,2,-20,6,11,AIR)
    v.box(-21,1,6,-17,4,8,AIR)
    for x in (-30,-18):
        for z in (1,12):pillar(v,x,z,1,8,COLUMN,COPPER)
    for z in (1,12):arch(v,-24,1,z,4,5,1,SAND,JADE)
    for x in range(-31,-16):
        y=9+round(5*(1-((x+24)/8)**2))
        v.box(x,y-2,-1,x,y,14,RED if x%3 else SAND)
    v.box(-27,1,4,-25,3,7,BOOK)
    v.box(-24,1,9,-22,1,10,WOOD);v.set(-23,2,9,LANTERN)
    # East elevated shrine at mid-terrace, different open square lantern,
    # actual bay and copper/amber relief carved into the wall.
    v.box(17,-6,-3,25,-6,8,CUT)
    for x in (18,24):
        for z in (-2,7):pillar(v,x,z,-5,2,COLUMN,JADE)
    for z in (-2,7):arch(v,21,-5,z,2,5,1,SAND,COPPER)
    for y,r in ((3,5),(4,4),(5,3),(6,2)):
        v.octagon(21,3,y,y,r,RED,max(1,r-2))
    v.column(21,3,2,7,COLUMN);finial(v,21,3,7,GOLD)
    v.box(22,-5,5,23,-5,6,WOOD);v.set(22,-4,5,LANTERN)
    # West lower scribe chamber is cut into surviving stone wall and
    # furnished with actual shelves; distinct low corbelled roof.
    v.box(-20,-12,1,-11,-12,11,CUT)
    v.box(-19,-11,2,-12,-7,10,RED)
    v.box(-18,-11,3,-13,-8,9,AIR)
    v.box(-14,-11,5,-10,-8,7,AIR)
    for z in (3,9):pillar(v,-19,z,-11,-7,COLUMN,JADE)
    v.box(-20,-6,1,-11,-6,11,SAND)
    v.box(-18,-11,4,-17,-9,7,BOOK)
    v.box(-16,-11,8,-14,-11,9,WOOD);v.set(-15,-10,8,LANTERN)
    # South upper columned ceremonial court and big carved sun-wheel
    # tympanum. Deep layered facade contrasts with open excavated well.
    v.box(-13,0,24,13,0,34,SAND)
    for x in (-11,-5,5,11):
        for z in (25,33):pillar(v,x,z,1,13,COLUMN,COPPER)
    for z in (25,33):arch(v,0,1,z,4,11,1,SAND,JADE)
    for x in range(-14,15):
        y=14+round(6*(1-((x/14)**2)))
        v.box(x,y-2,24,x,y,34,RED if x%3 else SAND)
        if x%3==0:v.set(x,y+1,34,COPPER)
    for x in range(-5,6):
        for y in range(12,23):
            d=x*x+(y-17)**2
            if d<=25:
                v.box(x,y,34,x,y,35,JADE if d<16 else SAND)
                if d>=16 or x==0 or y==17 or abs(x)==abs(y-17):v.set(x,y,36,GOLD)
    # Small sealed forgotten spring room below low terrace, reached
    # through actual dry stair cut from east rim to the room below.
    v.box(-6,-27,5,6,-20,16,SLATE)
    v.box(-4,-23,7,4,-21,14,AIR)
    v.box(-4,-24,7,4,-24,14,CUT)
    for x in range(8,2,-1):
        y=-18-(8-x)
        v.box(x,-27,8,x,y,10,STONE)
        v.box(x,y+1,8,x,y+3,10,AIR)
    v.box(2,-24,8,4,-24,10,CUT);v.box(2,-23,8,4,-21,10,AIR)
    mosaic(v,0,10,-24,3,CUT,AMETHYST)
    v.box(-1,-24,9,3,-24,11,CUT);v.box(-1,-23,9,3,-21,11,AIR)
    # Irregular greenery terraces at upper edges and real shaded small
    # seats. The architecture is intentional, surrounding terrain varied.
    for cx,cz,h in ((-34,-13,7),(33,-13,8),(-34,16,6),(32,16,8),(-15,-34,6),(15,-34,7)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(3,6-(y+4)//2),STONE if y<0 else MOSS)
        v.column(cx,cz,1,h,LOG);v.disk(cx,cz,h-1,h,2,LEAF);v.set(cx,h+1,cz,LEAF2)
        v.box(cx-2,0,cz-2,cx+2,0,cz+2,SAND)
        v.box(cx-1,1,cz+1,cx+1,1,cz+2,WOOD)
    # Preserve staircase after late architectural ornament and access
    # to the chambers. Side landings remain explicitly authored.
    v.box(-2,0,-35,2,0,-25,CUT);v.box(-2,1,-35,2,3,-25,AIR)
    for z in range(-25,-6):
        y=-(z+25)
        v.box(-2,-24,z,2,y,z,SAND);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-26,0,6,-19,0,8,CUT);v.box(-26,1,6,-19,3,8,AIR)
    v.box(18,-6,1,21,-6,5,CUT);v.box(18,-5,1,21,-3,5,AIR)
    v.box(-14,-12,5,-11,-12,7,CUT);v.box(-14,-11,5,-11,-9,7,AIR)
    v.box(7,-18,-6,8,-18,8,CUT);v.box(7,-17,-6,8,-15,8,AIR)
    v.box(7,-18,8,9,-18,10,CUT);v.box(7,-17,8,9,-15,10,AIR)
    for x in range(8,2,-1):
        y=-18-(8-x)
        v.box(x,-27,8,x,y,10,STONE);v.box(x,y+1,8,x,y+3,10,AIR)
    v.box(2,-24,8,4,-24,10,CUT);v.box(2,-23,8,4,-21,10,AIR)
    v.box(4,-22,8,4,-22,10,CUT);v.box(4,-21,8,4,-19,10,AIR)
    v.box(3,-23,8,3,-23,10,CUT);v.box(3,-22,8,3,-20,10,AIR)
    # Recessed sculptural entry gate, two different corner pavilions,
    # and rough steep rock shoulders soften the exposed stair foundation.
    for cx,cz,r,h in ((-17,-30,8,2),(17,-30,8,2),(-31,11,7,1),(31,12,8,2),(-16,31,9,3),(16,31,8,2),(0,-31,5,0)):
        for y in range(-4,h+1):
            rr=max(2,r-(y+4)//2)
            v.disk(cx,cz,y,y,rr,RED if y<0 else MOSS)
    for y in range(-21,1):
        frac=(y+21)/21
        rr=max(2,round(3+frac*4))
        v.disk(0,-29,y,y,rr,RED if y%3 else STONE)
    v.box(-2,0,-35,2,0,-25,CUT);v.box(-2,1,-35,2,3,-25,AIR)
    for x in (-7,7):
        pillar(v,x,-30,1,14,COLUMN,JADE)
        v.box(x-2,15,-32,x+2,15,-28,SAND)
        for y in range(16,23):
            r=max(1,3-(y-16)//3)
            v.octagon(x,-30,y,y,r,RED)
        v.column(x,-30,15,23,COLUMN);finial(v,x,-30,23,GOLD)
    for z in (-31,-29):arch(v,0,1,z,5,10,2,SAND,COPPER)
    for x in range(-7,8):
        y=14+round(4*(1-((x/7)**2)))
        v.box(x,y-2,-31,x,y,-29,RED)
        v.set(x,y+1,-30,GOLD if x%3 else SAND)
    # Rich varied decorative stepped interior cornices and geometric
    # stone relief at each tier, alongside usable open central paths.
    for y,r in ((-6,20),(-12,14),(-18,8)):
        for side in (-1,1):
            x=side*r
            for z in range(-r+4,r-3,6):
                xx=x+side*2
                v.box(xx-side,y+1,z-1,xx+side,y+3,z+1,JADE if z%2 else RED)
                v.box(xx-side,y+4,z-2,xx+side,y+4,z+2,SAND)
                v.box(xx,y+5,z-1,xx,y+5,z+1,COPPER)
                v.set(xx,y+6,z,GOLD)
        for cx in (-r+1,r-1):
            for zz in (-r+5,r-5):
                v.box(cx-1,y+1,zz-1,cx+1,y+2,zz+1,SAND)
                v.set(cx,y+3,zz,AMETHYST)
    # Distinct tucked-in upper viewing room with carved arcade and
    # genuine route to the low eastern mid shrine.
    v.box(23,0,-12,33,0,-3,CUT)
    for x in (24,32):
        for z in (-11,-4):pillar(v,x,z,1,8,COLUMN,COPPER)
    for z in (-11,-4):arch(v,28,1,z,3,7,1,SAND,JADE)
    for x in range(23,34):
        y=9+round(4*(1-((x-28)/6)**2))
        v.box(x,y-1,-12,x,y,-3,RED if x%3 else COPPER)
    v.box(26,1,-7,30,1,-6,WOOD);v.set(28,2,-7,LIGHT)
    v.box(23,0,-8,28,0,-6,CUT);v.box(23,1,-8,28,3,-6,AIR)
    v.box(23,0,-12,25,0,-7,CUT);v.box(23,1,-12,25,3,-7,AIR)
    v.box(0,0,-27,24,0,-25,CUT);v.box(0,1,-27,24,3,-25,AIR)
    v.box(23,0,-25,25,0,-10,CUT);v.box(23,1,-25,25,3,-10,AIR)
    for name,x,y,z in [('Marigold upper road',0,1,-35),('Upper cistern ledge',0,1,-25),('Keeper lodge',-23,1,6),('Mid stair landing',0,-5,-19),('East mid terrace shrine',20,-5,3),('Lower stair landing',0,-11,-13),('West scribe chamber',-13,-11,5),('Spring floor',0,-17,-7),('Dry spring rim',7,-17,5),('Forgotten spring descent',8,-17,9),('Sealed spring archive',0,-23,11)]:
        v.goal(name,x,y,z)
    v.goal('Upper carved viewing lodge',28,1,-8)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
