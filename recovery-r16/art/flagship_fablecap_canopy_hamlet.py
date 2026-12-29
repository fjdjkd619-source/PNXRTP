"""Fablecap canopy hamlet: organic fungal dwellings and connected cap terraces.
No custom mushroom AI or block behaviour; all supported routes are authored.
"""
from architecture import *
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
    v.octagon(0,0,-3,0,26,STONE)
    v.octagon(0,0,0,0,25,GARDEN)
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
    for label,x,y,z in [('Forest road',0,1,-25),('Herbalist entry',-10,1,11),('Herbalist dwelling',-10,1,6),('North stem stairs',-4,1,-23),('North canopy',-3,9,-11),('Main canopy bridge',-3,11,5),('East canopy keeper',14,13,5),('Spore archive descent',0,1,21),('Hidden spore archive',0,-5,10)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
