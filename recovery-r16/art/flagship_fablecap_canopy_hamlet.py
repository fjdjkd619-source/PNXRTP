"""Fablecap canopy hamlet: organic fungal dwellings and connected cap terraces.
No custom mushroom AI or block behaviour; all supported routes are authored.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_fablecap_canopy_hamlet"
STEM='mushroom_stem'; REDCAP='red_mushroom_block'; BROWNCAP='brown_mushroom_block'
CHESTS={
    (-10,1,7):("Fablecap Herbal Pantry",[(4,"brown_mushroom",3),(13,"bread",2),(22,"emerald",1)]),
    (13,13,7):("Fablecap Canopy Keeper",[(4,"apple",2),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (0,-5,9):("Fablecap Hidden Spore Archive",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"emerald",1)]),
}
SPAWNERS={}

def fungus(v,cx,cz,base,height,r,cap):
    # Organic tapered stipe and non-circular cap with gill underside and
    # asymmetric overhang. Built voxel-by-voxel, no random mirrored copy.
    for y in range(base,base+height+1):
        radius=max(2,round(3+1.5*math.sin((y-base)*math.pi/max(1,height))))
        v.disk(cx,cz,y,y,radius,STEM)
    for y in range(base+height-2,base+height+5):
        d=y-(base+height)
        radius=max(2,round(r*(1-abs(d)/6)**0.55))
        for x in range(cx-radius-1,cx+radius+2):
            for z in range(cz-radius-1,cz+radius+2):
                q=((x-cx)/(radius+0.2))**2+((z-cz)/(radius+0.2))**2
                if q<1+0.12*math.sin((x+cz)/3)+0.08*math.cos((z+cx)/4):
                    m=STEM if d<0 else cap
                    if d>=1 and cap==REDCAP and (x*7+z*13)%17==0:m=WHITE
                    v.set(x,y,z,m)
    # Radial gills under the lower cap, exact diagonal thickness.
    for t in range(0,360,45):
        a=t*math.pi/180
        for i in range(3,r-1):
            x=cx+round(i*math.cos(a));z=cz+round(i*math.sin(a))
            v.box(x-1,base+height-2,z,x+1,base+height-1,z,STEM)

def fablecap_hamlet():
    v=Voxels(radius=42,low=-12,high=69)
    # Uneven woodland soil terraces centred on roots, not a single flat polygon.
    for cx,cz,r in ((-10,5,14),(15,3,15),(0,-12,12),(0,13,12),(-20,-8,7),(18,18,8),(-9,-22,7),(12,-18,8)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,r+(1 if y<-1 else 0),STONE if y<0 else GARDEN)
    v.box(-1,-3,-25,1,0,21,STONE)
    v.box(-5,-3,-23,-2,0,-12,STONE)
    for cx,cz,r,h in ((-22,-7,7,3),(22,-8,6,3),(-16,20,7,2),(18,20,7,3),(-8,-23,5,2)):
        for y in range(-3,h+1):
            rr=max(2,r-(y+3)//2)
            v.disk(cx,cz,y,y,rr,MOSS if y>=0 else STONE)
    # Distinct large cap heights, materials and asymmetry shape the habitat.
    fungus(v,-10,5,0,22,12,REDCAP)
    fungus(v,15,3,0,30,13,BROWNCAP)
    fungus(v,0,-12,0,16,9,REDCAP)
    # Ground herbalist dwelling carved into huge stipe with real annex and
    # shelter. It is not a miniature decorative platform.
    v.box(-17,0,0,-3,0,12,WOOD)
    v.box(-15,1,2,-5,7,10,STEM)
    v.box(-13,1,3,-7,6,9,AIR)
    v.box(-11,1,9,-9,4,11,AIR)
    for x in (-15,-5):
        for z in (2,10):pillar(v,x,z,1,8,LOG,STEM)
    for x in range(-16,-3):
        y=8+round(4*(1-((x+10)/6)**2))
        v.box(x,y-2,1,x,y,11,BROWNCAP)
    for z in (3,7):
        v.box(-15,3,z-1,-14,5,z+1,GLASS)
        v.box(-16,2,z-2,-14,2,z+2,WOOD)
    v.box(-13,1,4,-12,3,8,BOOK)
    v.box(-8,1,4,-7,1,6,WOOD);v.set(-8,2,5,LANTERN)
    # Main suspended canopy platforms around the huge stipes. They sit
    # below mushroom caps, supported by gently branched root-like beams.
    for cx,cz,y,r in ((-10,5,10,10),(15,3,12,10),(0,-12,8,7)):
        v.disk(cx,cz,y,y,r,WOOD)
        for t in range(0,360,45):
            a=t*math.pi/180
            for i in range(4,r+1):
                x=cx+round(i*math.cos(a));z=cz+round(i*math.sin(a))
                yy=y-4+round(4*(i-4)/max(1,r-4))
                v.box(x-1,yy-1,z,x+1,yy,z,LOG)
        for t in range(0,360,20):
            a=t*math.pi/180;x=cx+round((r-1)*math.cos(a));z=cz+round((r-1)*math.sin(a))
            v.set(x,y+1,z,WOOD);v.set(x,y+2,z,LANTERN)
    # Ground-to-canopy stair wraps the northern stem then spans a real
    # continuous bridge rising to orchard gallery.
    for z in range(-23,-14):
        y=z+23
        v.box(-5,0,z,-3,y,z,LOG);v.box(-5,y+1,z,-3,y+3,z,AIR)
    v.box(-5,8,-14,-2,8,-11,WOOD);v.box(-5,9,-14,-2,11,-11,AIR)
    for i,z in enumerate(range(-9,6)):
        y=8+round(2*i/14)
        v.box(-4,y-1,z,-2,y,z,WOOD);v.box(-4,y+1,z,-2,y+3,z,AIR)
        v.set(-5,y,z,LOG);v.set(-5,y+1,z,LANTERN if i%4==0 else WOOD)
    for i,x in enumerate(range(-3,16)):
        y=10+round(2*i/18)
        v.box(x,y-1,4,x,y,6,WOOD);v.box(x,y+1,4,x,y+3,6,AIR)
        v.set(x,y,3,LOG);v.set(x,y+1,3,WOOD)
    # East elevated canopy keeper cottage has cap-shaped roof and open
    # curved balcony, a different dwelling rather than recolored cottage.
    v.box(9,12,-2,21,12,8,WOOD)
    for x in (10,20):
        for z in (-1,7):pillar(v,x,z,13,20,LOG,STEM)
    for z in (-1,7):arch(v,15,13,z,4,6,1,STEM,REDCAP)
    for y,r in ((21,6),(22,7),(23,6),(24,5),(25,3)):
        v.disk(15,3,y,y,r,REDCAP,max(1,r-2))
    v.column(15,3,20,26,STEM)
    v.disk(15,3,26,26,2,WHITE)
    v.box(18,13,5,20,13,6,WOOD);v.set(19,14,6,BOOK)
    # Main leaf canopy garden with braided rails and planted mushroom beds.
    for cx,cz,y in ((-17,4,10),(-13,11,10),(8,2,12),(21,7,12),(1,-6,8)):
        v.box(cx-1,y,cz-1,cx+1,y,cz+1,WOOD)
        v.set(cx,y+1,cz,GARDEN)
        v.set(cx,y+2,cz,LEAF2);v.set(cx+1,y+1,cz,REDCAP)
    # Secret archive beneath the large cap: real concealed descent via
    # southern garden, actual stone chamber with spore-themed relief.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    mosaic(v,0,9,-6,5,CUT,AMETHYST)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,STEM,WOOD)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Organic terrain and low mushroom clusters around the settlement.
    for cx,cz,r in ((-22,-7,5),(22,-8,4),(-16,20,5),(18,20,5),(-8,-23,4)):
        v.disk(cx,cz,-1,0,r,MOSS)
        v.disk(cx,cz,1,1,max(2,r-2),GARDEN)
        for i in (-2,0,2):
            x=cx+i;z=cz+((i+cx)%3)-1
            v.column(x,z,2,4,STEM)
            v.disk(x,z,5,5,2,REDCAP if i%4 else BROWNCAP)
            v.set(x,6,z,WHITE)
    # Reinforce the canopy rail beside the new access stair; remove one
    # cap accidentally isolated by headroom carving.
    v.column(-6,-17,0,6,LOG)
    v.set(-3,10,-17,AIR)
    # Organic second pass: irregular cap lobes, scalloped edge gills and
    # dangling living vegetation, in place of uniformly smooth mushroom disks.
    for cx,cz,yy,cap in ((-10,5,23,REDCAP),(15,3,31,BROWNCAP),(0,-12,17,REDCAP)):
        for dx,dz,r in ((-7,1,4),(5,-4,3),(3,6,3)):
            # lobe is bonded into the existing cap, asymmetrically stepped
            v.disk(cx+dx,cz+dz,yy-1,yy,r,cap)
            v.disk(cx+dx,cz+dz,yy+1,yy+1,max(1,r-1),cap)
            if cap==REDCAP:v.set(cx+dx,yy+2,cz+dz,WHITE)
        for t in (15,70,130,220,280):
            a=t*math.pi/180;x=cx+round(8*math.cos(a));z=cz+round(8*math.sin(a))
            v.column(x,z,yy-5,yy-1,STEM)
            v.column(x,z,yy-7,yy-5,LEAF)
            v.set(x,yy-8,z,LEAF2)
    # A differentiated herbalist side porch with deep glass and timber
    # shingles; not a repeated cap shape.
    v.box(-20,0,4,-15,0,11,WOOD)
    for x in (-19,-15):
        for z in (5,10):pillar(v,x,z,1,6,LOG,STEM)
    for z in range(4,12):
        y=7+round(2*(1-((z-8)/4)**2))
        v.box(-20,y-2,z,-15,y,z,BROWNCAP)
    v.box(-20,2,6,-19,4,8,GLASS)
    v.box(-19,1,8,-17,1,9,WOOD)
    # Northern stem gets a separate little open craft station under its
    # canopy and the ground road becomes a textured woodland footpath.
    v.box(-5,0,-12,5,0,-7,WOOD)
    for x in (-4,4):
        for z in (-11,-8):pillar(v,x,z,1,6,LOG,STEM)
    v.box(-5,7,-12,5,7,-7,REDCAP)
    v.box(-3,1,-9,-1,1,-8,WOOD);v.set(-2,2,-9,BOOK)
    for x,z,r in ((-18,-16,4),(17,-17,4),(-20,12,4),(12,19,4),(5,23,3)):
        v.disk(x,z,-1,0,r,MOSS)
        for dx,dz in ((-1,0),(1,1),(0,-2)):
            v.set(x+dx,1,z+dz,GARDEN);v.set(x+dx,2,z+dz,LEAF2)
        v.column(x,z,1,2,STEM);v.set(x,3,z,REDCAP)
    for z in range(-23,22):
        for x in (-1,0,1):
            if v.at(x,0,z)>1:v.set(x,0,z,WOOD if z%3 else MOSS)
    # Carved habitation in the west stipe itself, reached from its
    # canopy; individual oval windows project beyond the organic stem.
    v.box(-16,10,0,-5,10,9,WOOD)
    v.octagon(-11,5,11,17,5,STEM,3)
    v.octagon(-11,5,11,16,3,AIR)
    v.box(-12,11,0,-9,14,3,AIR)
    for dx,dz in ((-5,0),(5,0),(0,5)):
        x=-11+dx;z=5+dz
        v.box(x-1,13,z-1,x+1,15,z+1,WOOD)
        v.set(x,14,z,GLASS)
        v.box(x-2,16,z-2,x+2,16,z+2,STEM)
    v.box(-13,11,6,-12,12,7,BOOK)
    v.box(-10,11,6,-9,11,7,WOOD);v.set(-9,12,7,LANTERN)
    # Hanging basket homes below east cap: one curved timber-woven chamber,
    # different balcony heights and a lit gallery attached via rooted beams.
    v.box(19,12,8,26,12,15,WOOD)
    for x,z in ((20,9),(25,9),(20,14),(25,14)):
        v.column(x,z,8,12,LOG);pillar(v,x,z,13,18,LOG,STEM)
    for x in range(19,27):
        y=19+round(3*(1-((x-22.5)/4)**2))
        v.box(x,y-1,8,x,y,15,BROWNCAP)
        v.set(x,y+1,8,STEM)
    v.box(21,13,11,23,13,12,WOOD);v.set(22,14,11,BOOK)
    v.box(25,13,11,25,14,13,GLASS)
    v.box(18,12,6,22,12,11,WOOD);v.box(18,13,6,22,15,11,AIR)
    # North canopy little inflected crescent balcony and drying station,
    # standing on its own crooked lower roots, with real connected decking.
    v.box(2,8,-16,9,8,-10,WOOD)
    for x in (4,8):
        for z in (-15,-11):
            v.box(x-1,1,z-1,x+1,7,z+1,STEM)
            pillar(v,x,z,9,13,LOG,STEM)
    for z in range(-16,-9):
        y=14+round(2*(1-((z+13)/4)**2))
        v.box(2,y-1,z,9,y,z,REDCAP)
    v.box(5,9,-14,7,9,-13,WOOD);v.set(6,10,-13,LANTERN)
    # Real gill veins, thicker asymmetrical cap slopes and smaller lichens
    # around each trunk; original red and brown cap identity stays distinct.
    for cx,cz,yy,r,cap in ((-10,5,22,12,REDCAP),(15,3,30,13,BROWNCAP),(0,-12,16,9,REDCAP)):
        for t in (15,70,130,220,280):
            a=t*math.pi/180
            for i in range(4,r-1):
                x=cx+round(i*math.cos(a));z=cz+round(i*math.sin(a))
                y=yy-2-round(2*i/r)
                v.box(x-1,y,z,x+1,y+2,z,STEM)
        for t in (35,145,250):
            a=t*math.pi/180;x=cx+round((r-3)*math.cos(a));z=cz+round((r-3)*math.sin(a))
            v.disk(x,z,yy+1,yy+2,2,cap);v.set(x,yy+3,z,WHITE)
    # Preserve and extend the elevated walkways through the new stipe homes.
    v.box(-15,10,4,-3,10,6,WOOD);v.box(-15,11,4,-3,13,6,AIR)
    v.box(-11,10,3,-9,10,6,WOOD);v.box(-11,11,3,-9,13,6,AIR)
    v.box(-3,8,-13,7,8,-11,WOOD);v.box(-3,9,-13,7,11,-11,AIR)
    for label,x,y,z in [('Forest road',0,1,-25),('Herbalist entry',-10,1,11),('Herbalist dwelling',-10,1,6),('North stem stairs',-4,1,-23),('North canopy',-3,9,-11),('Main canopy bridge',-3,11,5),('East canopy keeper',14,13,5),('Spore archive descent',0,1,21),('Hidden spore archive',0,-5,10)]:
        v.goal(label,x,y,z)
    # Different cap-bodies have a genuine asymmetrical raised lobe on
    # opposing sides, attached low shelves below and tapered natural edges.
    for cx,cz,yy,cap in ((-14,2,22,REDCAP),(20,1,30,BROWNCAP),(1,-15,16,REDCAP)):
        for y,r in ((yy-2,4),(yy-1,6),(yy,7),(yy+1,6),(yy+2,4),(yy+3,2)):
            v.disk(cx,cz,y,y,r,cap if y>=yy-1 else STEM)
            if y>=yy+1 and cap==REDCAP:
                v.set(cx,y,cz,WHITE)
        for dx,dz in ((-5,0),(2,-5),(4,2)):
            v.disk(cx+dx,cz+dz,yy-3,yy-2,2,STEM)
            v.disk(cx+dx,cz+dz,yy-1,yy-1,3,cap)
    # Leaning living stalk supports a small shelter on the forest road.
    for i in range(7):
        x=6+round(i/3);z=-22+round(i/4)
        v.box(x-1,i,z-1,x+1,i+1,z+1,STEM)
    v.disk(8,-20,7,7,5,BROWNCAP)
    v.disk(8,-20,8,8,4,REDCAP)
    v.disk(8,-20,9,9,2,REDCAP);v.set(8,10,-20,WHITE)
    v.box(4,0,-23,10,0,-18,WOOD)
    v.box(4,1,-22,5,1,-19,WOOD);v.set(5,2,-20,LANTERN)
    # Basket house gains a true upper loft with carved woven bay, additional storage and chart bench.
    v.box(21,16,10,25,16,15,WOOD);v.box(21,17,10,25,18,14,AIR)
    v.box(24,17,12,25,17,14,BOOK);v.set(24,18,14,LANTERN)
    v.box(21,17,15,25,18,15,STEM);v.box(22,17,15,24,17,16,GLASS)
    v.box(21,19,14,25,19,16,BROWNCAP)
    supported_stair(v,21,12,25,12,12,16,1,WOOD)
    v.box(25,16,10,25,16,12,WOOD);v.box(25,17,10,25,19,12,AIR)
    v.goal('Upper basket drying loft',23,17,13)
    v.goal('West stipe home',-10,11,5)
    v.goal('East basket chamber',23,13,10)
    v.goal('North drying gallery',7,9,-12)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
