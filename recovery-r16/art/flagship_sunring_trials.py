"""Sunring Trials: ceremonial arena with walkable galleries and service tunnels.
The arena is static Minecraft architecture; no combat mod, boss AI or event logic.
"""
from architecture import *
ROOT="fantasy_sunring_trials"
CHESTS={
    (-17,1,1):("Sunring Apprentice's Trophy",[(4,"iron_ingot",2),(13,"bread",2),(22,"gold_ingot",1)]),
    (16,8,2):("Sunring Grandstand Patron",[(4,"book",2),(13,"emerald",2),(22,"amethyst_shard",2)]),
    (0,-5,9):("Sunring Champion's Hidden Cache",[(4,"diamond_sword",1),(13,"gold_ingot",2),(22,"diamond",1)]),
}
SPAWNERS={}

def sunring_trials():
    v=Voxels(radius=56,low=-15,high=60)
    # stepped natural arena hill, cut stone retaining tiers and terraces
    for yy,r in ((-12,27),(-9,30),(-6,33)):
        v.octagon(0,0,yy,yy+2,r,BASALT if yy<-6 else STONE)
    v.octagon(0,0,-3,0,32,SAND)
    v.box(-4,-2,-36,4,0,-27,CUT)
    for cx,cz,h,r in ((-26,-25,2,7),(26,-25,2,7),(-30,18,3,7),(30,18,3,7)):
        for y in range(-6,h+1):v.octagon(cx,cz,y,y,max(2,r-(y+6)//2),MOSS if y==h else STONE)
        v.column(cx,cz,h+1,h+6,LOG);v.disk(cx,cz,h+6,h+7,3,LEAF2)
    # Elliptical open arena; layered seating rows form a genuine amphitheater.
    for y in range(1,9):
        r=17+y
        v.disk(0,0,y,y,r,CUT,r-2)
        v.disk(0,0,y-1,y-1,r,STONE,r-3)
    v.disk(0,0,0,0,17,SAND)
    mosaic(v,0,0,0,14,SAND,COPPER)
    # Inner and outer ring walkways. Outer retaining wall is perforated
    # by deep archways and decorative buttresses.
    v.disk(0,0,8,8,27,IVORY,24)
    v.disk(0,0,9,13,27,CUT,25)
    for dx,dz in ((27,0),(-27,0),(0,27),(0,-27),(19,19),(-19,19),(19,-19),(-19,-19)):
        pillar(v,dx,dz,1,14,COLUMN,TEAL)
        v.box(dx-2,14,dz-2,dx+2,15,dz+2,IVORY)
        v.set(dx,16,dz,GOLD)
    for t in range(0,360,15):
        ang=t*math.pi/180;x=round(26*math.cos(ang));z=round(26*math.sin(ang))
        v.column(x,z,10,12,TEAL)
        v.box(x-1,13,z-1,x+1,13,z+1,IVORY)
    # Cut a broad accessible entrance on south, and a real second gated
    # return axis for spectators at north.
    for z in range(-29,-15):
        v.box(-3,1,z,3,11,z,AIR);v.box(-3,0,z,3,0,z,CUT)
    for z in range(15,30):
        v.box(-3,1,z,3,11,z,AIR);v.box(-3,0,z,3,0,z,CUT)
    for z in (-27,27):arch(v,0,1,z,4,9,2,IVORY,GOLD)
    # Seating stairs at four intercardinal locations. Straight sample
    # tracks have one rise per horizontal step and explicit headroom.
    for side in (-1,1):
        for x in range(14,26):
            y=round((x-14)*8/11)
            xx=side*x
            zz=4 if side>0 else 8
            v.box(xx,0,zz,xx,y,zz+2,STONE)
            v.box(xx,y+1,zz,xx,y+3,zz+2,AIR)
        zz=4 if side>0 else 8
        v.box(side*25,8,zz,side*27,8,zz+2,CUT)
        v.box(side*25,9,zz,side*27,11,zz+2,AIR)
    # Raised eastern royal loggia replaces a part of upper wall. Distinct
    # carved arches, deep curved roof, and a floor connected to ring.
    v.box(13,7,-5,25,7,5,CUT)
    v.box(13,8,-5,25,11,5,AIR)
    for x in (14,19,24):
        for z in (-5,5):pillar(v,x,z,8,15,COLUMN,GOLD)
    for x in range(13,26):
        y=16+round(5*(1-((x-19)/6)**2))
        v.box(x,y-2,-6,x,y,6,'red_terracotta' if x%3 else SAND)
        v.box(x,y,-7,x,y,-6,GOLD)
    for z in (-5,5):arch(v,19,8,z,4,6,1,IVORY,COPPER)
    v.box(19,8,-2,22,8,2,WOOD);v.set(21,9,0,AMETHYST)
    # West training wing is lower: shaded practice room, bench and trophy shelf.
    v.box(-26,0,-6,-13,0,6,CUT)
    v.box(-26,1,-6,-13,7,6,STONE)
    v.box(-24,1,-4,-15,6,4,AIR)
    v.box(-15,1,-2,-12,4,2,AIR)
    for x in (-25,-14):
        for z in (-6,6):pillar(v,x,z,1,8,COLUMN,COPPER)
    for z in range(-7,8):
        y=8+round(5*(1-(abs(z)/7)**2))
        v.box(-27,y-1,z,-12,y,z,COPPER if z%3 else IVORY)
    v.box(-25,13,-1,-13,13,1,GOLD)
    v.box(-23,1,-3,-21,3,3,BOOK)
    v.box(-20,1,-3,-18,1,-1,WOOD)
    # Monumental south facade with paired asymmetrical tower needles,
    # performance-banner relief and actually open central entrance.
    for x,h in ((-8,20),(8,24)):
        v.octagon(x,-26,1,h,5,CUT,3)
        v.octagon(x,-26,2,h-2,3,AIR)
        for y in (5,10,15,h):v.octagon(x,-26,y,y,6,IVORY,4)
        for y in range(h+1,h+15):
            r=max(1,round(5*(1-(y-h-1)/14)**.75));v.octagon(x,-26,y,y,r,'red_terracotta',max(1,r-2))
            if y%4==0:v.octagon(x,-26,y,y,r+1,COPPER,r)
        v.column(x,-26,1,h+15,CUT);finial(v,x,-26,h+16,GOLD)
        for z in (-31,-21):
            v.box(x-1,7,z,x+1,12,z,ICE)
            v.box(x-2,6,z-1,x+2,6,z+1,COPPER)
    arch(v,0,1,-30,5,11,2,IVORY,GOLD)
    v.box(-5,13,-30,5,14,-27,CUT)
    for x in range(-4,5):v.set(x,15,-29,AMETHYST if x%2 else GOLD)
    # Concealed under-arena passage, real service corridor and trophy room.
    v.box(-10,-8,3,10,-4,18,DARK)
    v.box(-8,-5,5,8,-2,16,AIR)
    v.box(-8,-6,5,8,-6,16,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    for x in (-6,6):
        for z in (7,14):pillar(v,x,z,-5,-2,COLUMN,TEAL)
        v.box(x-1,-5,9,x+1,-4,11,BOOK)
    mosaic(v,0,9,-6,5,CUT,AMETHYST)
    # North ceremonial tribune and six distinct open spectator bays.
    # Raised canopies, banners and vertical trim make the seating bowl
    # read as architecture; the existing concourse remains open.
    for theta in (45,75,105,135,225,315):
        ang=theta*math.pi/180;x=round(25*math.cos(ang));z=round(25*math.sin(ang))
        v.box(x-1,8,z-1,x+1,8,z+1,CUT)
        pillar(v,x,z,9,16,COLUMN,TEAL)
        v.box(x-2,17,z-2,x+2,17,z+2,IVORY)
        v.box(x-1,18,z-1,x+1,18,z+1,TEAL)
        v.set(x,19,z,GOLD)
        # a suspended stone-banner relief anchored to the column cap
        if abs(x)>=abs(z):
            dx=1 if x>0 else -1
            v.box(x+dx,14,z-1,x+dx,16,z+1,COPPER)
            v.set(x+2*dx,15,z,GOLD)
        else:
            dz=1 if z>0 else -1
            v.box(x-1,14,z+dz,x+1,16,z+dz,COPPER)
            v.set(x,15,z+2*dz,GOLD)
    for x in (-7,7):
        v.box(x-2,1,25,x+2,3,28,STONE)
        v.box(x-1,4,26,x+1,5,27,CUT)
        v.set(x,6,26,GOLD)
    # massive three-tier outer arcade, deep individual arches and buttresses
    # ring floor joins the existing spectator level at y=8
    v.disk(0,0,8,8,33,CUT,25)
    for y,r in ((0,34),(1,33),(7,34),(8,34),(14,34),(15,33),(21,34),(22,33)):
        v.disk(0,0,y,y,r,BRICK if y in (1,15) else SAND,r-2)
    for t in range(0,360,15):
        a=math.radians(t);x=round(32*math.cos(a));z=round(32*math.sin(a))
        if abs(x)<=5 and abs(z)>25:continue
        pillar(v,x,z,1,7,SAND,BRICK)
        pillar(v,x,z,9,14,COLUMN,BRICK)
        pillar(v,x,z,16,21,SAND,BRICK)
        v.box(x-2,7,z-2,x+2,8,z+2,CUT)
        v.box(x-2,14,z-2,x+2,15,z+2,CUT)
        v.box(x-2,21,z-2,x+2,22,z+2,CUT)
        v.column(x,z,23,25,COPPER);v.set(x,26,z,GOLD)
    # radial arches between columns, precisely stepped in tangent orientation
    for t in range(0,360,15):
        a=math.radians(t);b=math.radians(t+15)
        x0=round(32*math.cos(a));z0=round(32*math.sin(a));x1=round(32*math.cos(b));z1=round(32*math.sin(b))
        if (abs(x0)<6 or abs(x1)<6) and abs(z0)>25:continue
        dist=max(abs(x1-x0),abs(z1-z0))
        for level,h in ((1,6),(9,5),(16,5)):
            prev=None
            for i in range(dist+1):
                x=round(x0+(x1-x0)*i/dist);z=round(z0+(z1-z0)*i/dist)
                yy=level+round(h*math.sin(math.pi*i/dist))
                v.box(x-1,yy,z-1,x+1,yy+1,z+1,SAND)
                if prev:
                    px,py,pz=prev
                    v.box(min(px,x),min(py,yy),min(pz,z),max(px,x),max(py,yy),max(pz,z),BRICK)
                prev=(x,yy,z)
    # distinct northern ceremonial rotunda, adjacent practice halls and trophy displays
    for cx in (-12,12):
        cz=29
        v.octagon(cx,cz,0,1,7,SAND)
        v.octagon(cx,cz,2,12,6,BRICK,4);v.octagon(cx,cz,2,11,4,AIR)
        v.box(cx-2,2,cz-6,cx+2,6,cz-4,AIR)
        for dx,dz in ((6,0),(-6,0),(0,6),(0,-6)):pillar(v,cx+dx,cz+dz,2,13,COLUMN,BRICK)
        for y in range(13,23):
            rr=max(2,round(7*math.sqrt(max(.035,1-((y-13)/10)**2))))
            v.disk(cx,cz,y,y,rr,'red_terracotta',max(1,rr-2))
        v.disk(cx,cz,21,23,4,COPPER);v.column(cx,cz,24,27,GOLD)
        v.box(cx-3,2,cz+2,cx+3,3,cz+3,BOOK);v.set(cx,2,cz+1,LANTERN)
        v.goal('north trophy pavilion '+str(cx),cx,2,cz)
    # accessible outer ring and high-canopied spectator aisle, no covered battle floor
    for side in (-1,1):
        for z in (-12,12):
            cx=side*28
            v.box(cx-3,8,z-5,cx+3,8,z+5,WOOD)
            for x in (cx-3,cx+3):
                for zz in (z-4,z+4):pillar(v,x,zz,9,15,LOG,BRICK)
            for zz in range(z-5,z+6):
                yy=16+round(4*(1-((zz-z)/5)**2))
                v.box(cx-4,yy-1,zz,cx+4,yy,zz,'red_terracotta')
            v.box(cx-4,21,z-1,cx+4,21,z+1,COPPER)
            v.box(cx-1,9,z-2,cx+1,9,z-1,WOOD);v.set(cx,10,z-1,LANTERN)
            v.goal('upper spectator shelter '+str(side)+str(z),cx,9,z+1)
    # open both axial entrances through new radius, carved ground approach
    v.box(-3,1,-37,3,11,-26,AIR);v.box(-3,1,27,3,11,36,AIR)
    v.box(-4,0,-37,4,0,-26,CUT);v.box(-4,0,27,4,0,36,CUT)
    for x in (-7,7):
        pillar(v,x,-36,1,17,COLUMN,BRICK)
        v.box(x-2,17,-38,x+2,18,-34,COPPER)
        v.column(x,-36,19,24,GOLD)
    arch(v,0,1,-36,5,14,2,SAND,BRICK)
    # physical sculptural emblem above arena triple arch
    v.box(-7,18,-36,7,19,-34,SAND)
    for y in range(19,27):
        for x in range(-7,8):
            d=x*x+(y-22)*(y-22)
            if 12<=d<=25:v.box(x,y,-36,x,y,-35,COPPER)
    v.box(-1,21,-37,1,23,-34,GOLD)
    # retain the original stair exits and pierce the old outer wall into the new concourse
    v.box(24,8,4,33,8,6,CUT);v.box(24,9,4,33,11,6,AIR)
    v.box(-33,8,8,-24,8,10,CUT);v.box(-33,9,8,-24,11,10,AIR)
    for label,x,y,z in [('South road',0,1,-35),('Arena center',0,1,0),('West training room',-17,1,0),('East seating stair',14,1,5),('East loggia',16,8,1),('West balcony',-26,9,9),('North concourse',2,1,20),('Hidden descent',0,1,21),('Champion vault',0,-5,10)]:
        v.goal(label,x,y,z)
    # Functional judges' and athletes' preparation rooms inside the north rotunda.
    v.box(-16,2,27,-15,4,30,BOOK);v.box(-15,2,26,-13,2,27,WOOD)
    v.set(-14,3,26,LIGHT)
    v.box(15,2,27,16,3,30,WOOD);v.set(15,4,29,GOLD)
    v.box(13,1,25,15,1,28,CUT);v.box(13,2,25,15,4,27,AIR)
    v.goal('north judges records alcove',-14,2,28)
    v.goal('north athletes preparation alcove',14,2,26)
    # Actual third spectator level: an elevated outer ring with two independent
    # graded stairs from the current concourse. Supports remain in the outer wall.
    from architecture_study03 import supported_stair
    v.disk(0,0,15,15,31,CUT,25)
    for side in (-1,1):
        cx=side*28
        v.box(cx-2,8,2,cx+2,8,13,CUT);v.box(cx-2,9,2,cx+2,11,13,AIR)
        supported_stair(v,cx,9,cx,1,8,15,3,CUT)
        v.box(cx-1,15,0,cx+1,15,2,CUT);v.box(cx-1,16,0,cx+1,18,2,AIR)
        for z in (-8,-3,6,10):
            x=side*29
            v.box(x-1,16,z-1,x+1,16,z,WOOD)
            v.box(x-1,16,z+1,x+1,17,z+1,BRICK)
            v.set(x,18,z+1,GOLD)
        for z in (-11,11):
            x=side*28
            pillar(v,x,z,16,21,COLUMN,TEAL);v.set(x,22,z,LIGHT)
        v.box(cx-1,15,-1,cx+1,15,1,CUT);v.box(cx-1,16,-1,cx+1,18,1,AIR)
        supported_stair(v,cx,9,cx,1,8,15,3,CUT)
        v.goal('upper grandstand spectator balcony '+str(side),side*28,16,0)
    # North rotunda judges' upper records and athlete preparation gallery
    # each receive furniture, floor mosaic and distinct accessible stair.
    for cx in (-12,12):
        v.octagon(cx,29,7,7,4,CUT)
        v.octagon(cx,29,8,11,4,AIR)
        supported_stair(v,cx-3,32,cx-3,26,1,7,1,CUT)
        v.box(cx-3,7,26,cx-1,7,27,CUT);v.box(cx-3,8,26,cx-1,10,27,AIR)
        v.box(cx+1,8,30,cx+3,10,31,BOOK);v.set(cx+2,11,31,LIGHT)
        v.box(cx-1,8,28,cx+1,8,29,WOOD);v.set(cx,9,29,LANTERN)
        v.box(cx-3,1,29,cx,1,32,CUT);v.box(cx-3,2,29,cx,4,32,AIR)
        v.box(cx-3,7,26,cx,7,26,CUT);v.box(cx-3,8,26,cx,10,26,AIR)
        supported_stair(v,cx-3,32,cx-3,26,1,7,1,CUT)
        v.goal('north upper records gallery' if cx<0 else 'north upper preparation gallery',cx,8,27)
    # Layered niches on exterior rotundas and four differently furnished arena seats.
    for cx in (-12,12):
        for z in (23,35):
            for x in (cx-3,cx+3):
                pillar(v,x,z,3,11,COLUMN,BRICK)
                v.box(x-1,7,z-1,x+1,9,z+1,COPPER)
                v.box(x-2,10,z-1,x+2,10,z+1,IVORY)
                v.set(x,11,z,GOLD)
    for side in (-1,1):
        for z in (-12,-8,-4):
            x=side*9
            v.box(x-2,1,z,x+2,1,z,WOOD);v.box(x-2,1,z-1,x+2,2,z-1,BRICK)
    for cx in (-12,12):
        v.box(cx-2,0,19,cx+2,0,21,CUT);v.box(cx-2,1,19,cx+2,4,21,AIR)
        v.box(cx-2,1,22,cx+2,1,26,CUT);v.box(cx-2,2,22,cx+2,5,26,AIR)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
