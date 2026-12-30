"""Hollow Star's sealed fourth stratum: an enormous suspended resonator
over an obsidian abyss, with a walkable ring, ribbed bridges, guardian trial
and distinct relic vault. Additive redesign of the previous cavern dungeon.
"""
from architecture import *
from architecture_study03 import supported_stair
from flagship_echo_labyrinth import hollow_star,CHESTS as OLD_CHESTS,SPAWNERS as OLD_SPAWNERS

ROOT='fantasy_echo_labyrinth'
CHESTS={
    (-30,1,7):("Cartographer’s Cache",[(4,'compass',1),(10,'torch',12),(22,'bread',3)]),
    (30,1,7):("Astronomer’s Archive",[(4,'spyglass',1),(12,'book',3),(21,'amethyst_shard',4)]),
    (-28,-15,7):("Echo Armory",[(4,'diamond_sword',1),(12,'arrow',12),(22,'gold_ingot',2)]),
    (28,-15,7):("Silent Crypt",[(4,'bow',1),(13,'experience_bottle',4),(19,'echo_shard',2)]),
    (-20,-31,9):("Heart of the Hollow Star",[(4,'diamond_pickaxe',1),(14,'diamond',2),(23,'amethyst_shard',5)]),
    (20,-31,9):("Sealed Relic Vault",[(4,'diamond_helmet',1),(10,'emerald',3),(22,'gold_ingot',4)]),
    (0,-48,28):("The Last Resonance",[(4,'diamond_chestplate',1),(13,'echo_shard',6),(22,'gold_ingot',8)]),
}
assert set(OLD_CHESTS)<set(CHESTS)
SPAWNERS=dict(OLD_SPAWNERS)
TRIAL=(24,-48,0);VAULT=(-24,-48,0)
MAGMA='magma_block';OBSIDIAN='crying_obsidian';RUBY='red_stained_glass';BLACK='black_stained_glass'

def abyss():
    previous=hollow_star()
    v=Voxels(radius=65,low=-58,high=40)
    for x,y,z,m in previous.entries():v.set(x,y,z,m)
    for goal in previous.goals:v.goal(*goal)
    # Fourth stratum opens onto a deep obsidian vessel, rather than adding
    # another ordinary rectangular room. All cavity/wall cells are explicit.
    v.octagon(0,0,-57,-33,37,SLATE)
    v.octagon(0,0,-56,-34,34,AIR)
    for y,r in ((-57,31),(-56,28),(-55,24)):
        v.octagon(0,0,y,y,r,DARK)
        v.octagon(0,0,y,y,r-2,OBSIDIAN,r-3)
    # Contrast a glowing fracture below the bridges with dark carved geology.
    for x in range(-23,24):
        for z in range(-23,24):
            if x*x+z*z>22*22:continue
            if min(abs(x-z),abs(x+z),abs(x),abs(z))<=1 and (x+3*z)%7!=0:
                v.set(x,-54,z,MAGMA)
            elif (x*x+z*z)%29<3:v.set(x,-54,z,AMETHYST)
    v.octagon(0,0,-50,-49,34,CUT,20)
    v.octagon(0,0,-49,-49,33,OBSIDIAN,32)
    v.octagon(0,0,-49,-49,28,TEAL,27)
    # Four connecting suspension bridges. The carved ribbed arch below each
    # walkway is attached to the chamber wall and central support, not floating.
    for k in range(4):
        angle=k*math.pi/2;dx=round(math.cos(angle));dz=round(math.sin(angle))
        for d in range(4,26):
            x,z=dx*d,dz*d;w=2 if d<19 else 3
            if dx:v.box(x,-49,z-w,x,-49,z+w,CUT if d%5 else GOLD)
            else:v.box(x-w,-49,z,x+w,-49,z,CUT if d%5 else GOLD)
            y=-54+round(4*math.sin(math.pi*(d-4)/21))
            for side in (-1,1):
                px,pz=x-dz*side*2,z+dx*side*2
                v.column(px,pz,y,-50,SLATE)
                v.set(px,-49,pz,TEAL)
                if d%5==0:v.set(px,-48,pz,LIGHT)
        for side in (-1,1):
            x,z=dx*26-dz*side*5,dz*26+dx*side*5
            pillar(v,x,z,-48,-36,COLUMN,AMETHYST)
            v.line((x,-36,z),(dx*18-dz*side*3,-33,dz*18+dx*side*3),CUT,1)
    # Suspended crystalline star hangs from roof chains and luminous struts.
    # Q-axis octahedral shell and faceted ruby/void star, not a hollow cube.
    for y in range(-48,-34):
        r=max(1,round(10*(1-abs(y+41)/8)))
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                d=abs(x)+abs(z)
                if d>r:continue
                mat=LIGHT if d<=max(1,r-4) and -44<=y<=-38 else AMETHYST if d>=r-1 else RUBY if (x+y+z)%4 else PURPLE
                v.set(x,y,z,mat)
    v.disk(0,0,-42,-42,15,TEAL,13);v.disk(0,0,-43,-43,15,GOLD,14)
    for k in range(8):
        a=k*math.tau/8;x=round(14*math.cos(a));z=round(14*math.sin(a))
        xx=round(26*math.cos(a));zz=round(26*math.sin(a))
        v.line((x,-42,z),(xx,-35,zz),CUT,1)
        v.line((xx,-35,zz),(xx,-33,zz),COLUMN,1)
        v.set(x,-41,z,LIGHT);v.set(x,-43,z,GOLD)
    v.column(0,0,-35,-33,AMETHYST)
    # Elaborate recessed arches and dark glass on the cavern wall.
    for k in range(12):
        a=k*math.tau/12;x=round(31*math.cos(a));z=round(31*math.sin(a))
        v.box(x-2,-49,z-2,x+2,-49,z+2,IVORY)
        pillar(v,x,z,-48,-35,COLUMN,OBSIDIAN)
        v.octagon(x,z,-36,-36,3,TEAL);v.octagon(x,z,-35,-35,3,TEAL,2)
        v.set(x,-34,z,LIGHT)
    # Between the twelve piers, inset dark-glass lancets carry garnet
    # tracery and suspended teal lights. They sit above the walking deck and
    # turn the abyss into a deliberate ceremonial interior, not a bare ring.
    for k in range(12):
        a=(k+.5)*math.tau/12
        x=round(31*math.cos(a));z=round(31*math.sin(a))
        v.box(x-2,-44,z-2,x+2,-44,z+2,IVORY)
        v.box(x-2,-43,z-2,x+2,-39,z+2,BLACK)
        v.box(x-1,-42,z-1,x+1,-40,z+1,RUBY)
        v.set(x,-41,z,AMETHYST if k%2 else TEAL)
        v.set(x,-38,z,GOLD if k%3==0 else LIGHT)
        for side in (-1,1):
            xx=x+side*2
            v.column(xx,z,-43,-40,OBSIDIAN)
            v.set(xx,-39,z,CUT)
            # tie every lancet back to both piers with a shallow carved
            # lintel; the glass never floats as a detached decoration.
            angle=a+side*math.pi/12
            ax=round(31*math.cos(angle));az=round(31*math.sin(angle))
            v.line((ax,-44,az),(x,-44,z),CUT,1)
    # A segmented aureole frames the suspended heart; offset gold and cyan
    # facets follow its circular housing rather than adding a flat halo.
    for k in range(24):
        a=k*math.tau/24
        x=round(16*math.cos(a));z=round(16*math.sin(a))
        v.set(x,-42,z,GOLD if k%6==0 else TEAL if k%2 else AMETHYST)
        if k%6==0:v.set(x,-41,z,LIGHT)
        nxt=(k+1)%24
        nx=round(16*math.cos(nxt*math.tau/24));nz=round(16*math.sin(nxt*math.tau/24))
        v.line((x,-42,z),(nx,-42,nz),GOLD if k%6==0 else TEAL,1)
        if k%6==0:
            ix=round(15*math.cos(a));iz=round(15*math.sin(a))
            v.line((x,-42,z),(ix,-42,iz),AMETHYST,1)
    # Trial platform, opposite key vault, and a hidden reliquary behind the
    # south broken wall. Each chamber remains reachable through the ring.
    for side in (-1,1):
        cx=side*24
        v.octagon(cx,0,-50,-49,6,CUT)
        v.octagon(cx,0,-49,-49,5,TEAL,4)
        for dz in (-5,5):
            pillar(v,cx,dz,-48,-42,COLUMN,AMETHYST)
        for d in range(-4,5):
            if abs(d)>2:v.set(cx,-47,d,BLACK)
            v.set(cx,-42,d,GOLD)
    v.box(-5,-49,23,5,-49,33,CUT)
    v.box(-5,-48,32,5,-41,32,SLATE)
    v.box(-5,-48,27,-5,-42,32,SLATE)
    v.box(5,-48,27,5,-42,32,SLATE)
    for d in (-4,4):
        pillar(v,d,27,-48,-42,COLUMN,OBSIDIAN)
    v.box(-5,-42,27,5,-42,32,CUT)
    v.box(-1,-48,25,1,-45,29,AIR)
    # The new descent is hidden behind the lower western labyrinth, carved
    # after final roofs. It cuts actual rock through the old floor and reaches
    # the annular trial deck via a supported, walkable staircase.
    supported_stair(v,-22,-25,-22,-5,-32,-49,5,CUT)
    # Observatory of the North Suspension Bridge: a floor-embedded
    # celestial map and one compact, walk-around lens mast. The atlas is a
    # navigable platform detail, not an obstruction in the bridge throat.
    mosaic(v,0,-29,-49,5,CUT,TEAL)
    for dx,dz in ((0,-4),(4,0),(0,4),(-4,0)):
        v.set(dx,-49,-29+dz,AMETHYST if dx==0 else GOLD)
    for side in (-1,1):
        x=side*6
        pillar(v,x,-29,-48,-42,COLUMN,AMETHYST if side<0 else TEAL)
        v.box(x-side,-41,-31,x-side,-41,-27,CUT)
        v.set(x-side,-40,-29,LIGHT)
    # The central lens is deliberately lower than a doorway; its ruby core
    # sits in a square quartz-and-teal gimbal with visible side access.
    v.box(-2,-48,-31,2,-48,-27,SLATE)
    v.column(0,-29,-47,-45,CUT)
    v.set(0,-44,-29,RUBY)
    v.set(0,-43,-29,LIGHT)
    v.box(-3,-48,-32,3,-48,-32,TEAL)
    v.box(-3,-48,-26,3,-48,-26,TEAL)
    v.box(-3,-48,-31,-3,-48,-27,GOLD)
    v.box(3,-48,-31,3,-48,-27,GOLD)
    # Distinct exposed cavern entrance: a deep Gothic fractured-star gate
    # with layered pylons and suspended ribs. Existing two approaches stay
    # open; this reads as a ruined sanctuary embedded in rock, not a flat disk.
    for side in (-1,1):
        x=side*14;z=-48
        v.box(x-4,0,z-4,x+4,0,z+4,SLATE)
        v.octagon(x,z,1,16,5,OBSIDIAN,3)
        v.octagon(x,z,1,15,2,AIR)
        for yy in (5,11,16):v.octagon(x,z,yy,yy,6,CUT,4)
        for yy in range(17,30+(side>0)*4):
            rr=max(1,round(5*(1-(yy-17)/(13+(side>0)*4))**.65))
            v.octagon(x,z,yy,yy,rr,TEAL if yy%3 else CUT,max(0,rr-2))
        finial(v,x,z,30+(side>0)*4,GOLD)
        # A rooted flying arch on each side connects adjacent dome ring.
        for k in range(12):
            yy=16+k;xx=side*(14+round(k*.6));zz=-48+round(k*1.6)
            v.box(xx-1,yy,zz-1,xx+1,yy,zz+1,CUT)
            if k%4==0:v.set(xx,yy+1,zz,AMETHYST)
        v.box(side*21-2,27,-30,side*21+2,28,-27,CUT)
    for z in (-49,-53):
        arch(v,0,1,z,7,17,2,IVORY,GOLD)
        v.box(-3,1,z-2,3,7,z+2,AIR)
    # Star-shaped raised tympanum and keystone is anchored to the gate.
    for x in range(-9,10):
        for dy in range(-7,8):
            d=math.hypot(x,dy)
            if d<=7 and (d>5 or min(abs(x),abs(dy),abs(x-dy),abs(x+dy))<=1):
                v.box(x,19+dy,-49,x,19+dy,-48,GOLD if d>4 else AMETHYST)
    v.box(-9,19,-49,9,20,-48,CUT)
    v.box(-2,17,-50,2,21,-49,AMETHYST);v.set(0,19,-51,LIGHT)
    # Middle archive floors receive separate alcoves and purpose-specific
    # furnishings; the lower maze passages and previous actor positions
    # are kept open. Dark memorial and armory remain distinct.
    for cx,cy,cz in ((-31,1,11),(31,1,11)):
        v.box(cx-2,cy,cz-1,cx+2,cy,cz+1,WOOD)
        v.set(cx,cy+1,cz,GOLD if cx<0 else AMETHYST)
        v.box(cx-2,cy,cz+2,cx+2,cy+3,cz+2,BOOK)
    for cx,cz in ((-30,18),(30,18)):
        v.box(cx-2,-15,cz-2,cx+2,-15,cz+2,CUT)
        for dx in (-2,2):pillar(v,cx+dx,cz,-14,-10,COLUMN,TEAL)
        v.box(cx-1,-14,cz-1,cx+1,-13,cz+1,SLATE if cx<0 else DARK)
        v.set(cx,-12,cz,GOLD if cx<0 else AMETHYST)
    # Four independently furnished maze recesses on the middle stratum.
    # No extra light sources near dark-mob chambers: the display materials
    # are inert. Each recess is a separate architectural purpose.
    v.box(-29,-16,-20,-21,-16,-13,CUT)
    v.box(-28,-15,-19,-25,-15,-18,WOOD)
    v.box(-23,-15,-19,-22,-12,-15,BOOK)
    v.box(-27,-15,-14,-24,-14,-14,SLATE);v.set(-25,-13,-14,AMETHYST)
    v.box(20,-16,-21,28,-16,-13,TEAL)
    for z in (-19,-15):
        pillar(v,26,z,-15,-10,COLUMN,OBSIDIAN)
        v.box(25,-12,z-1,27,-11,z+1,GOLD)
    v.box(21,-15,-19,23,-14,-17,CUT);v.set(22,-13,-18,RUBY)
    v.box(-29,-16,13,-21,-16,20,IVORY)
    v.box(-28,-15,15,-26,-13,18,SLATE)
    v.box(-27,-12,16,-26,-12,17,GOLD)
    v.box(-24,-15,15,-22,-15,18,WOOD)
    v.box(21,-16,13,29,-16,20,OBSIDIAN)
    v.box(22,-15,15,24,-15,17,IVORY)
    v.column(23,16,-14,-11,CUT);v.set(23,-10,16,AMETHYST)
    v.box(26,-15,16,28,-12,18,BOOK)
    # Elaborate floor inlay in the two outer corridors, marking turns
    # rather than changing the maze topology or widening paths.
    for z in (-26,26):
        for x in range(-19,20):
            v.set(x,-16,z,TEAL if x%4 else GOLD)
    # Preserve both original cave entrances and the actual walking route.
    v.box(-3,1,-57,3,6,-45,AIR)
    # A dramatic vertical north-east chasm reveals the upper three
    # subterranean strata as one architectural space. Explicit rock cuts,
    # rail-lined bridge decks and ribbed stone piers leave the fourth
    # trial/vault platform and all guarded chambers untouched.
    v.box(12,-31,-20,20,7,-10,AIR)
    v.box(11,-32,-21,21,-32,-9,CUT)
    for x in (11,21):
        for z in (-21,-9):
            pillar(v,x,z,-31,10,COLUMN,AMETHYST)
            for y in (-24,-17,-9,-1,6):
                v.box(x-1,y,z-1,x+1,y,z+1,SLATE)
                v.set(x,y+1,z,TEAL)
    for floor,z in ((0,-16),(-16,-13)):
        v.box(10,floor,z-1,22,floor,z+1,CUT)
        for x in (12,15,18,20):
            v.set(x,floor+1,z-1,TEAL);v.set(x,floor+1,z+1,OBSIDIAN)
        v.box(10,floor+1,z,22,floor+3,z,AIR)
        v.box(10,floor,-21,11,floor,-9,CUT);v.box(10,floor+1,-21,11,floor+3,-9,AIR)
        v.box(21,floor,-21,22,floor,-9,CUT);v.box(21,floor+1,-21,22,floor+3,-9,AIR)
    for z in (-21,-9):
        arch(v,16,-31,z,5,11,2,IVORY,OBSIDIAN)
        arch(v,16,-15,z,5,11,2,CUT,AMETHYST)
        for x in range(10,23):
            y=8+round(5*(1-abs(x-16)/6))
            v.box(x,y-2,z,x,y,z,SLATE)
    # Deep chasm floor ritual memorial, not a new active trap. It is
    # directly reachable from the original -32 floor.
    mosaic(v,16,-15,-32,4,CUT,AMETHYST)
    v.box(13,-31,-20,19,-30,-19,OBSIDIAN)
    v.box(15,-29,-20,17,-28,-19,RUBY)
    for x in (12,20):
        v.box(x,-31,-18,x,-29,-15,BOOK)
        v.box(x-1,-28,-19,x+1,-28,-14,CUT)
    v.box(14,-32,-11,18,-32,-7,CUT);v.box(14,-31,-11,18,-29,-7,AIR)
    # Existing main level connects to the skybridge directly, preserving
    # old archive and entrance routings. Reopen exact central lanes.
    v.box(9,0,-16,23,0,-16,CUT);v.box(9,1,-16,23,3,-16,AIR)
    v.box(9,-16,-13,23,-16,-13,CUT);v.box(9,-15,-13,23,-13,-13,AIR)
    v.box(12,-27,-24,14,-26,-24,AIR);v.box(15,4,-21,17,4,-21,AIR)
    v.goal('Upper north-east chasm bridge',16,1,-16)
    v.goal('Middle hollow star ritual balcony',16,-15,-13)
    v.goal('Deep memorial chasm floor',16,-31,-15)
    v.goal('north star-lens terrace',4,-48,-29)
    for pos,mat in ((TRIAL,'trial_spawner'),(VAULT,'vault'),((0,-48,28),'chest')):
        x,y,z=pos
        assert v.at(x,y-1,z)>1
        v.box(x-1,y,z-1,x+1,y+2,z+1,AIR);v.set(x,y,z,mat)
    for goal in (('fourth stratum stair top',-22,-31,-25),('abyss descent',-22,-48,-5),
                 ('west key vault',-24,-48,-1),('east breeze trial',24,-48,-1),
                 ('last resonance reliquary',0,-48,27),('south suspension bridge',0,-48,17),
                 ('north suspension bridge',0,-48,-17),('star prism overlook',0,-48,13)):
        v.goal(*goal)
    return v
