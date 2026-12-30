"""The Hollow Star: distinct subterranean flagship, not a rescaled ordinary dungeon.

An immense vaulted resonator cathedral breaches a cavern floor. Two descending
exploration levels wrap around an ancient crystal engine, with separate armory,
archives, guardian crypts and concealed treasury. Actual native chest/spawner
intents are serialized by the separate composition recipe.
"""
from architecture import *
from architecture_study03 import supported_stair

CHESTS = {
    (-30,1,7): ("Cartographer's Cache", [(2,"compass",1),(10,"torch",12),(22,"bread",3)]),
    (30,1,7): ("Astronomer's Archive", [(4,"book",2),(12,"spyglass",1),(21,"amethyst_shard",3)]),
    (-28,-15,7): ("Echo Armory", [(3,"iron_ingot",4),(12,"arrow",12),(22,"gold_ingot",2)]),
    (28,-15,7): ("Silent Crypt", [(6,"bone",6),(13,"experience_bottle",2),(19,"echo_shard",1)]),
    (-20,-31,9): ("Heart of the Hollow Star", [(5,"echo_shard",3),(14,"diamond",1),(23,"amethyst_shard",5)]),
    (20,-31,9): ("Sealed Relic Vault", [(1,"ender_pearl",2),(10,"emerald",3),(22,"gold_ingot",4)]),
}
SPAWNERS={(-20,-15,11):"minecraft:skeleton",(20,-15,11):"minecraft:stray"}

def ring_floor(v, y, radius):
    v.octagon(0,0,y-1,y,radius,SLATE)
    # Inlaid circuits on stone, with an axial star mosaic.
    v.octagon(0,0,y,y,radius-1,CUT,radius-3)
    v.disk(0,0,y,y,radius-6,TEAL,radius-8)
    mosaic(v,0,0,y,10,IVORY,AMETHYST)
    v.box(-2,y,-radius+3,2,y,radius-3,IVORY)
    v.box(-radius+3,y,-2,radius-3,y,2,IVORY)

def chamber(v, cx, cz, floor, radius, height, accent, entry_side=1):
    """Octagonal functional room with shaped vault, an entrance, niches and altar."""
    v.octagon(cx,cz,floor,floor,radius,CUT)
    v.octagon(cx,cz,floor+1,floor+height,radius,SLATE)
    v.octagon(cx,cz,floor+1,floor+height-1,radius-2,AIR)
    door_z=cz-entry_side*radius
    v.box(cx-3,floor+1,door_z-2,cx+3,floor+4,door_z+2,AIR)
    for dz in (-radius+3,radius-3):
        for dx in (-radius+3,radius-3):
            pillar(v,cx+dx,cz+dz,floor+1,floor+height-1,COLUMN,accent)
    for i in range(1,4):
        rr=radius-i*2
        if rr>0:v.octagon(cx,cz,floor+height+i,floor+height+i,rr,accent)
    v.set(cx,floor+height+3,cz,LIGHT)
    for sign in (-1,1):
        v.box(cx+sign*(radius-1),floor+3,cz-2,cx+sign*(radius-1),floor+5,cz+2,accent)

def hollow_star():
    v=Voxels(radius=65,low=-35,high=40)
    # Three independently sized octagonal decks, sealed from surrounding rock.
    # Air is explicitly authored, not assumed in the underground cavities.
    for floor,r,ceiling in ((-32,38,-21),(-16,47,-5),(0,54,10)):
        v.octagon(0,0,floor+1,ceiling,r,AIR)
        v.octagon(0,0,floor+1,ceiling,r,SLATE,r-2)
        ring_floor(v,floor,r)
        v.octagon(0,0,ceiling+1,ceiling+1,r-2,CUT)
        for t in range(12):
            q=t*math.tau/12
            cx=round((r-5)*math.cos(q));cz=round((r-5)*math.sin(q))
            pillar(v,cx,cz,floor+1,ceiling,COLUMN,AMETHYST if floor==-32 else TEAL)
    # Massive Gothic upper shell, faceted crystalline lantern and split roof ribs.
    # Above the floor it reads like a giant ancient mechanism in the cavern.
    previous_radius=52
    for y in range(12,33):
        q=(y-12)/21
        r=max(3,round(51*(1-q)**.64))
        v.octagon(0,0,y,y,r,CUT if y%4==0 else DARK,max(0,r-2))
        if y%3==0:
            v.octagon(0,0,y,y,r+1,TEAL,r)
        for t in range(8):
            a=t*math.tau/8
            x=round(r*math.cos(a));z=round(r*math.sin(a))
            # Diagonal on the octagonal face rather than an isolated protrusion.
            if t%2:x=round(r*.75)* (1 if x>0 else -1);z=round(r*.75)*(1 if z>0 else -1)
            v.box(x-1,y,z-1,x+1,y,z+1,AMETHYST if y%4 else GOLD)
            # Horizontal stepped masonry connects every narrowing course to
            # the directly preceding course, including the sharply tapered tip.
            if t%2:
                px=round(previous_radius*.75)*(1 if x>0 else -1)
                pz=round(previous_radius*.75)*(1 if z>0 else -1)
            else:
                px=round(previous_radius*math.cos(a))
                pz=round(previous_radius*math.sin(a))
            v.line((px,y,pz),(x,y,z),CUT,1)
        previous_radius=r
    v.octagon(0,0,33,33,previous_radius,GOLD)
    v.octagon(0,0,33,34,5,GOLD);v.column(0,0,35,38,AMETHYST);v.set(0,39,0,LIGHT)
    # Eight flying buttress ribs follow the stepped octagonal shell. Their
    # feet terminate in flared carved pedestals, and each tier has its own
    # gold/quartz stringcourse and illuminated crystal boss.
    for t in range(8):
        a=t*math.tau/8
        dx,dz=math.cos(a),math.sin(a)
        # Diagonal faces of the octagon are at about .75*radius per axis.
        def face(r):
            if t%2:return round(r*.75)*(1 if dx>0 else -1),round(r*.75)*(1 if dz>0 else -1)
            return round(r*dx),round(r*dz)
        # Do not place a pedestal across the southern processional entrance.
        if t==6:continue
        bx,bz=face(58)
        v.box(bx-3,0,bz-3,bx+3,0,bz+3,SLATE)
        fx,fz=face(53)
        v.line((fx,0,fz),(bx,0,bz),SLATE,1)
        pillar(v,bx,bz,1,13,COLUMN,TEAL)
        v.octagon(bx,bz,14,15,3,CUT);v.set(bx,16,bz,LIGHT)
        prev=(bx,13,bz)
        for y in range(14,32):
            q=(y-12)/21
            r=max(3,round(51*(1-q)**.64))+1
            r+=round(7*math.sin(math.pi*(y-13)/19))
            x,z=face(r)
            v.line(prev,(x,y,z),IVORY,1)
            if y%4==0:
                v.box(x-2,y,z-2,x+2,y,z+2,CUT)
                v.box(x-1,y+1,z-1,x+1,y+1,z+1,TEAL)
                v.set(x,y+2,z,LIGHT)
            # Structural tie into the main roof at selected heights.
            if y in (18,23,28,31):
                rr=max(3,round(51*(1-q)**.64));tx,tz=face(rr)
                v.line((x,y,z),(tx,y,tz),CUT,1)
            prev=(x,y,z)
    # Tall inset lancet glazing and carved pediment stripes on clear axial faces.
    for sign in (-1,1):
        for lateral in (-18,-9,9,18):
            for y in range(3,10):
                width=2 if y<7 else max(0,9-y)
                for d in range(-width,width+1):
                    # Only replace an existing wall block, never open the sealed crypt.
                    p=(sign*54,y,lateral+d)
                    if v.at(*p)>1:v.set(*p,PURPLE if (d+y)%3 else CYAN)
                    p=(lateral+d,y,sign*54)
                    if v.at(*p)>1:v.set(*p,CYAN if (d+y)%3 else BLUE)
            v.box(sign*55,2,lateral-2,sign*55,2,lateral+2,GOLD)
            v.box(lateral-2,2,sign*55,lateral+2,2,sign*55,GOLD)
    # Clear the upper level's central roof to show the colossal suspended
    # resonator, a ribbed lantern reached from the entry court, not a solid cube.
    v.disk(0,0,11,11,18,AIR)
    for t in range(8):
        a=t*math.tau/8; x=round(14*math.cos(a));z=round(14*math.sin(a))
        v.line((x,1,z),(x,10,z),COLUMN,1)
        v.line((x,10,z),(round(x*.55),20,round(z*.55)),CUT,1)
        v.line((round(x*.55),20,round(z*.55)),(0,25,0),AMETHYST,1)
    for y in range(4,23):
        r=max(1,round(5*(1-abs(y-13)/10)))
        v.disk(0,0,y,y,r,AMETHYST if y%3 else PURPLE)
    v.set(0,23,0,LIGHT)
    # Cavern-facing entry: two monumental pointed arch gates, basalt stairs
    # and tapering shard obelisks. Front corridor connects directly to the court.
    v.box(-5,-1,-59,5,0,-43,CUT)
    v.box(-4,1,-58,4,8,-41,AIR)
    arch(v,0,1,-52,5,12,2,CUT,GOLD)
    for sx in (-1,1):
        for y in range(1,18):
            r=max(1,round(4*(1-(y-1)/18)))
            v.octagon(sx*12,-46,y,y,r,AMETHYST if y%4 else SLATE)
        v.set(sx*12,18,-46,LIGHT)
    # Top level: two distinct chambers, reading niches and an observation loggia.
    chamber(v,-30,10,0,9,7,TEAL,1)
    chamber(v,30,10,0,9,7,PURPLE,1)
    for z in range(5,15,2):
        v.box(-36,1,z,-36,4,z,BOOK)
        v.box(36,1,z,36,4,z,BOOK)
    v.box(-31,1,14,-29,1,15,WOOD)
    v.box(28,1,14,32,1,15,CUT)
    # Midlevel: combat corridors and guarded crypt chambers, alcoves rather than
    # one open floor. Leave both a main route and alternative side route.
    for sx in (-1,1):
        chamber(v,sx*28,10,-16,10,8,AMETHYST if sx>0 else TEAL,1)
        v.box(sx*28-3,-15,14,sx*28+3,-15,16,DARK)
        for z in (-12,0,17,28):
            x=sx*13
            pillar(v,x,z,-15,-6,COLUMN,TEAL)
            if z in (0,17):
                v.box(x-2,-15,z-1,x+2,-12,z+1,SLATE)
    # Lower court: an ancient star engine and twin concealed vaults. The
    # secondary entrance to the eastern vault lies behind a book-screen.
    for s in (-1,1):
        chamber(v,s*20,13,-32,9,8,GOLD if s<0 else AMETHYST,1)
        for x in range(s*20-4,s*20+5,2):
            v.box(x,-31,19,x,-28,19,BOOK if s>0 else CUT)
        v.box(s*20-2,-31,15,s*20+2,-31,16,PRISM)
    v.box(14,-31,4,26,-27,4,SLATE)
    v.box(23,-31,3,25,-28,5,AIR)
    v.box(19,-31,5,25,-29,6,AIR)
    # True branching labyrinth: alternating decagonal corridors on the
    # crypt level. Gaps are deliberately staggered across each ring. Columns
    # and contrasting carved lintels make navigation readable from inside.
    for r,openings in ((10,((0,-10),(10,0),(-10,0))),
                       (19,((-19,-6),(19,6),(0,19))),
                       (37,((0,-37),(-37,14),(37,-14),(0,37)))):
        v.octagon(0,0,-15,-10,r,DARK,r-2)
        v.octagon(0,0,-10,-10,r,CUT,r-2)
        for x,z in openings:
            if abs(x)==r:
                v.box(x-2,-15,z-3,x+2,-12,z+3,AIR)
                for side in (-1,1):
                    pillar(v,x,z+side*4,-15,-10,COLUMN,TEAL)
            else:
                v.box(x-3,-15,z-2,x+3,-12,z+2,AIR)
                for side in (-1,1):
                    pillar(v,x+side*4,z,-15,-10,COLUMN,TEAL)
            v.set(x,-10,z,LIGHT)
    # Guarded side passages form a second decision layer between armories.
    for z,openx in ((-12,-5),(3,5),(21,-6)):
        v.box(-8,-15,z,8,-11,z,SLATE)
        v.box(openx-2,-15,z,openx+2,-12,z,AIR)
        v.box(openx-3,-11,z,openx+3,-11,z,CUT)
        v.set(openx,-10,z,LIGHT)
    # Lowest tier deliberately has a different topology: staggered
    # labyrinth walls, hidden treasury, ring of iron reliquaries and alcoves.
    for z,holes in ((-23,(-20,17)),(-14,(-10,25)),(-3,(-24,12)),(21,(-27,27))):
        xlimit= min(34, 55-abs(z))
        v.box(-xlimit,-31,z,xlimit,-26,z,DARK)
        for x in holes:
            v.box(x-2,-31,z,x+2,-28,z,AIR)
            v.box(x-3,-27,z,x+3,-27,z,GOLD)
            for sx in (-1,1):
                pillar(v,x+sx*4,z,-31,-26,COLUMN,AMETHYST)
    # Upper processional colonnade, mosaic constellation panels, tiered
    # galleries and carved crystalline sculptures along the inner circuit.
    for t in range(12):
        a=t*math.tau/12
        x=round(37*math.cos(a));z=round(37*math.sin(a))
        if abs(x)<8 and z<0:continue
        if abs(x)>22 and 2<z<20:continue
        v.octagon(x,z,0,0,3,CUT)
        pillar(v,x,z,1,7,COLUMN,TEAL)
        v.box(x-2,7,z-2,x+2,7,z+2,CUT)
        v.octagon(x,z,8,9,2,AMETHYST);v.set(x,10,z,LIGHT)
    for sx in (-1,1):
        for zz in (-20,22):
            mosaic(v,sx*20,zz,0,6,IVORY,TEAL)
            for off in (-4,4):
                v.column(sx*20+off,zz,1,4,SLATE)
                v.box(sx*20+off-1,4,zz-1,sx*20+off+1,4,zz+1,CUT)
                v.set(sx*20+off,5,zz,LIGHT)
    # Deep central sculptural engine: tiered disks and eight radiating conduits.
    for y,r in ((-31,7),(-30,6),(-29,4),(-28,3),(-27,4),(-26,5),(-25,3)):
        v.disk(0,0,y,y,r,AMETHYST if y%2 else TEAL)
    for t in range(8):
        a=t*math.tau/8; x=round(10*math.cos(a));z=round(10*math.sin(a))
        v.line((round(x*.5),-30,round(z*.5)),(x,-30,z),GOLD)
        v.column(x,z,-31,-28,CUT);v.set(x,-27,z,LIGHT)
    for x in range(-10,11):
        for z in range(-10,11):
            if v.at(x,-30,z)==v.idx(GOLD) and v.at(x,-31,z)<=1:
                v.set(x,-31,z,CUT)
    # Final, broad real descending stairwells. They are cut after ceilings,
    # floors, walls and details, with supported risers and three-block headroom.
    supported_stair(v,-24,-27,0,-27,0,-16,5,CUT)
    supported_stair(v,24,23,0,23,-16,-32,5,CUT)
    # Explicitly open the cavern-side outer gate after the ring and arch.
    v.box(-3,1,-57,3,5,-49,AIR)
    # The roof ribs/obelisks connect to the shell/floor; no disjoint floating decoration.
    for sx in (-1,1):
        v.box(sx*12-3,0,-48,sx*12+3,0,-44,SLATE)
        v.box(sx*12-1,18,-46,sx*12+1,18,-46,CUT)
        v.set(sx*12,19,-46,LIGHT)
    # East guardian alcove has a genuine side doorway into the ring.
    v.box(19,-15,8,21,-12,11,AIR)
    for p in CHESTS:
        x,y,z=p
        assert v.at(x,y-1,z)>1 and v.at(x,y,z)<=1 and v.at(x,y+1,z)<=1,(p,v.names[v.at(x,y,z)])
        v.set(x,y,z,'chest')
    for p in SPAWNERS:
        x,y,z=p
        assert v.at(x,y-1,z)>1 and v.at(x,y,z)<=1 and v.at(x,y+1,z)<=1,(p,v.names[v.at(x,y,z)])
        v.set(x,y,z,'mob_spawner')
    for goal in (
        ('cavern entrance',0,1,-57),('resonator nave',0,1,-18),
        ('cartographer archive',-30,1,8),('astronomer archive',30,1,8),
        ('first stair top',-24,1,-27),('first descent',0,-15,-27),
        ('echo armory',-28,-15,8),('silent crypt',28,-15,8),
        ('west guardian gallery',-20,-15,10),('east guardian gallery',20,-15,10),
        ('second stair top',24,-15,23),('deep descent',0,-31,23),
        ('star engine',0,-31,-13),('hollow star reward',-20,-31,10),
        ('secret vault passage',24,-31,4),('sealed eastern treasury',20,-31,10),
    ):v.goal(*goal)
    return v
