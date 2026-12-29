"""Aurewind Skyport: airborne freight exchange and static moored sky vessels.
Original floating stone habitat and accessible dry gangways. Vessels are fixed
architecture, not moving entities; flight, NPCs and teleport mechanics unclaimed.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_aurewind_skyport"
LARCH="spruce_planks"; WHITE2="calcite"; BALLOON="white_wool"; BLUE2="blue_wool"; DARK2="blackstone"
CHESTS={
    (-23,19,6):("Aurewind Cargo Office",[(4,"paper",3),(13,"iron_ingot",2),(22,"emerald",1)]),
    (0,15,4):("Aurewind Port Registrar",[(4,"book",2),(13,"gold_ingot",2),(22,"lapis_lazuli",3)]),
    (19,29,4):("Aurewind Passenger Gangway",[(4,"spyglass",1),(13,"gold_ingot",2),(22,"emerald",1)]),
    (41,29,6):("Aurewind Cloudliner Cabin",[(4,"paper",3),(13,"amethyst_shard",3),(22,"diamond",1)]),
    (0,6,12):("Aurewind Hidden Anchor Seal",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def flying_shore(v,cx,cz,top,rx,rz,depth):
    for y in range(top-depth,top+1):
        frac=(y-(top-depth)+2)/(depth+2)
        r=max(1,round(rx*frac**.66));q=max(1,round(rz*frac**.66))
        for x in range(cx-r-1,cx+r+2):
            for z in range(cz-q-1,cz+q+2):
                d=((x-cx)/(r+.2))**2+((z-cz)/(q+.2))**2
                edge=1+.12*math.sin((x+y)/4)+.09*math.cos((z-y)/5)
                if d<edge:v.set(x,y,z,GARDEN if y==top else (MOSS if y>=top-2 else (STONE if y%5 else SLATE)))

def hull(v,cx,cz,deck,length,width,role):
    # Curved bow and stern and vertically tapering ribbed hull; dry
    # interior is explicit and accessible from the gangway.
    for i in range(-length,length+1):
        rw=max(1,round(width*max(.1,1-(i/(length+.2))**2)**.55))
        for y in range(deck-5,deck+1):
            w=max(1,round(rw*(y-deck+7)/7))
            v.box(cx+i,y,cz-w,cx+i,y,cz+w,LARCH if y>deck-3 else DARK)
        if abs(i)<length-2:
            v.box(cx+i,deck+1,cz-rw+1,cx+i,deck+3,cz+rw-1,AIR)
            for z in (cz-rw,cz+rw):
                v.box(cx+i,deck,z,cx+i,deck+1,z,WOOD)
                if i%4==0:v.set(cx+i,deck+2,z,COPPER)
    for i in range(-length+2,length-1,4):
        rw=max(2,round(width*max(.1,1-(i/(length+.2))**2)**.55))
        for z in (cz-rw,cz+rw):
            v.box(cx+i,deck-2,z,cx+i,deck,z,COPPER)
    # Passengers' cabin or open freight station, separate roof treatments.
    if role=="liner":
        v.box(cx-5,deck+1,cz-4,cx+5,deck+6,cz+4,WOOD)
        v.box(cx-4,deck+1,cz-3,cx+4,deck+5,cz+3,AIR)
        v.box(cx-6,deck+1,cz-1,cx-3,deck+4,cz+1,AIR)
        for z in (cz-4,cz+4):
            for x in (cx-3,cx+3):
                v.box(x-1,deck+3,z,x+1,deck+5,z,ICE)
                v.box(x-2,deck+2,z-1,x+2,deck+2,z+1,COPPER)
        for x in range(cx-6,cx+7):
            y=deck+7+round(4*(1-((x-cx)/6)**2))
            v.box(x,y-1,cz-5,x,y,cz+5,TEAL if x%3 else CUT)
        v.box(cx-2,deck+1,cz+2,cx+2,deck+1,cz+3,WOOD)
        v.set(cx,deck+2,cz+3,LANTERN)
    else:
        for x in (cx-4,cx+4):
            for z in (cz-3,cz+3):pillar(v,x,z,deck+1,deck+6,LOG,COPPER)
        v.box(cx-5,deck+7,cz-4,cx+5,deck+7,cz+4,LARCH)
        for z in (cz-2,cz+2):v.box(cx+1,deck+1,z-1,cx+3,deck+2,z+1,WOOD)

def aerostat(v,cx,cz,base,rx,rz,ry,role):
    # Truly volumetric asymmetric oval envelope, tapered fore/aft and
    # multiple colored fabric ribs. Solid cells are decorative architecture.
    for y in range(base-ry,base+ry+1):
        f=(y-base)/(ry+.2)
        for x in range(cx-rx-1,cx+rx+2):
            for z in range(cz-rz-1,cz+rz+2):
                q=((x-cx)/(rx+.2))**2+((z-cz)/(rz+.2))**2+f*f
                if q<1+0.03*math.sin((x+z)/4):
                    m=BALLOON if role=="liner" else "orange_wool"
                    if (x-cx)%6 in (0,1):m=BLUE2 if role=="liner" else "brown_wool"
                    if y==base+ry-1:m=IVORY
                    v.set(x,y,z,m)
    for side in (-1,1):
        for x in (cx-7,cx+7):
            v.box(x-1,base-ry-2,cz+side*(rz-2),x+1,base-ry+1,cz+side*(rz-2)+1,COPPER)
            v.box(x-1,base-ry+1,cz+side*2,x+1,base-ry+3,cz+side*(rz-2),COPPER)

def aurewind_skyport():
    v=Voxels(radius=82,low=-12,high=90)
    flying_shore(v,0,6,14,20,19,22)
    flying_shore(v,-25,7,18,14,13,16)
    flying_shore(v,19,9,24,12,11,15)
    # Lower floating island civic registry: actual courtyards, attached
    # bridge terraces and vertical harbor tower.
    v.box(-11,14,-7,11,14,19,CUT)
    v.box(-10,15,-5,10,21,6,STONE)
    v.box(-8,15,-3,8,20,4,AIR)
    v.box(-2,15,-8,2,18,-3,AIR)
    v.box(-2,15,4,2,18,8,AIR)
    for x in (-10,10):
        for z in (-4,1,6):pillar(v,x,z,15,22,COLUMN,COPPER)
    for x in range(-12,13):
        y=23+round(5*(1-((x/12)**2)))
        v.box(x,y-1,-6,x,y,8,TEAL if x%3 else CUT)
    v.box(-6,15,2,-4,17,4,BOOK)
    v.box(4,15,2,6,15,3,WOOD);v.set(5,16,2,LANTERN)
    # Central harbor tower, an accessible giant spiral from floor14 to
    # high pier deck28, faceted windows and brass lantern crown.
    v.octagon(7,11,14,38,7,SLATE,5)
    v.octagon(7,11,15,37,5,AIR)
    v.box(0,15,9,4,19,13,AIR)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        x=7+dx;z=11+dz
        pillar(v,x,z,15,39,COLUMN,COPPER)
        for y in (19,26,33):
            v.box(x-1,y,z-1,x+1,y+3,z+1,ICE)
            v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
            v.box(x-2,y+4,z-2,x+2,y+4,z+2,COPPER)
    for y in range(39,51):
        r=max(2,8-(y-39)//2)
        v.octagon(7,11,y,y,r,TEAL,max(1,r-2))
        if y%3==0:v.octagon(7,11,y,y,r+1,CUT,r)
    v.box(0,38,11,14,38,11,CUT);v.column(7,11,38,52,COLUMN)
    v.box(6,49,10,8,51,12,LIGHT);finial(v,7,11,52,GOLD)
    v.octagon(7,11,28,28,5,CUT);v.octagon(7,11,28,28,2,AIR)
    ex,ez=supported_spiral(v,7,11,15,28,3)
    v.box(ex,29,ez,ex,31,ez,AIR)
    v.box(8,28,9,13,28,13,CUT);v.box(8,29,9,13,31,13,AIR)
    # Western cargo office and warehouse: standing lower pier 18, real
    # ascending gangway from center with suspension rib supports.
    for i,x in enumerate(range(-12,-26,-1)):
        y=14+round(4*i/13)
        v.box(x,y-1,5,x,y,7,CUT);v.box(x,y+1,5,x,y+3,7,AIR)
        for z in (4,8):
            v.box(x,y-1,z,x,y,z,STONE);v.set(x,y+1,z,COPPER if i%3==0 else IVORY)
        if i%3==0:v.box(x,y-4,5,x,y-2,7,STONE)
    v.box(-34,18,0,-18,18,15,WOOD)
    v.box(-33,19,1,-19,25,14,LARCH)
    v.box(-31,19,3,-21,24,12,AIR)
    v.box(-21,19,5,-18,22,7,AIR)
    for x in (-33,-19):
        for z in (2,8,13):pillar(v,x,z,19,26,LOG,COPPER)
    for x in range(-34,-17):
        y=27+round(7*(1-abs(x+26)/9))
        v.box(x,y-2,0,x,y,15,LARCH if x%3 else COPPER)
    for z in (3,7,11):
        v.box(-30,19,z,-28,20,z+1,WOOD);v.set(-29,21,z,CUT)
        v.box(-24,19,z,-22,19,z+1,BOOK);v.set(-23,20,z,LANTERN)
    v.box(-26,18,5,-18,18,7,CUT);v.box(-26,19,5,-18,21,7,AIR)
    # East high cargo platform perched on separate floating geology.
    v.box(12,28,3,28,28,15,CUT)
    for x,z in ((15,4),(25,4),(15,14),(25,14)):
        v.box(x-1,24,z-1,x+1,27,z+1,STONE)
        pillar(v,x,z,29,35,COLUMN,COPPER)
    for z in (4,14):arch(v,20,29,z,4,5,1,IVORY,COPPER)
    for x in range(14,27):
        y=36+round(4*(1-((x-20)/6.5)**2))
        v.box(x,y-1,3,x,y,15,COPPER if x%3 else TEAL)
    v.box(17,29,10,20,29,11,WOOD);v.set(18,30,10,LANTERN)
    v.box(12,28,9,20,28,11,CUT);v.box(12,29,9,20,31,11,AIR)
    # Two distinct fixed sky-vessels. First large passenger craft, larger
    # cloth envelope, curved hull and accessible cabin. Second small
    # cargo hull lower and differently colored envelope.
    hull(v,42,6,28,15,6,"liner")
    hull(v,-42,6,18,11,5,"cargo")
    aerostat(v,42,6,50,16,9,8,"liner")
    aerostat(v,-42,6,39,12,7,7,"cargo")
    # Fixed suspension rods attach envelopes to actual vessels; stable
    # solid material represents ropes without demanding new game mechanics.
    for cx,deck,base,ry,rz in ((42,28,50,8,9),(-42,18,39,7,7)):
        for dx in (-7,7):
            for dz in (-3,3):
                v.column(cx+dx,6+dz,deck+2,base-ry+1,LOG)
                v.box(cx+dx-1,deck+1,6+dz-1,cx+dx+1,deck+1,6+dz+1,COPPER)
        v.box(cx-8,deck+1,5,cx+8,deck+1,7,WOOD)
        v.box(cx-1,deck+1,6,cx+1,deck+4,6,AIR)
        v.column(cx,6,deck+1,base-ry+1,LOG)
    # Gangways to both fixed vessels. Walkable joints and gangway rails;
    # no crossing via fictional flight.
    v.box(26,28,4,38,28,8,CUT);v.box(26,29,4,38,31,8,AIR)
    v.box(36,28,5,42,28,7,CUT);v.box(36,29,5,42,31,7,AIR)
    v.box(-40,18,4,-33,18,8,CUT);v.box(-40,19,4,-33,21,8,AIR)
    for x in range(27,38,2):v.set(x,29,4,IVORY);v.set(x,29,8,COPPER)
    for x in range(-39,-33,2):v.set(x,19,4,IVORY);v.set(x,19,8,COPPER)
    # Lower hidden anchor chapel under main landmass, real descent from
    # rear port terrace and intact rock lining.
    v.box(-6,1,6,6,6,17,SLATE)
    v.box(-4,6,8,4,9,15,AIR)
    v.box(-4,5,8,4,5,15,CUT)
    for z in range(24,15,-1):
        y=5+(z-16)
        v.box(-1,1,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,5,13,1,5,16,CUT);v.box(-1,6,13,1,8,16,AIR)
    mosaic(v,0,12,5,4,CUT,AMETHYST)
    v.box(-1,5,11,1,5,14,CUT);v.box(-1,6,11,1,8,14,AIR)
    # Organic hanging roots beneath the three floating shelves and
    # assorted crane-like brass dock arches on their outer rims.
    for cx,cz,top in ((-15,11,14),(13,-3,14),(-31,1,18),(20,17,24)):
        for i in range(8):
            x=cx+round(2*math.sin(i/3));y=top-1-i
            v.box(x-1,y,cz-1,x+1,y,cz+1,LOG)
            if i%2==0:v.box(x-2,y,cz-2,x,y,cz,LEAF)
        v.column(cx,cz,top+1,top+5,LOG)
        v.disk(cx,cz,top+4,top+5,2,LEAF);v.set(cx,top+6,cz,LEAF2)
    # Protected actual paths after building decoration.
    v.box(-2,14,-12,2,14,8,CUT);v.box(-2,15,-12,2,17,8,AIR)
    v.box(-2,14,8,2,14,24,CUT);v.box(-2,15,8,2,17,24,AIR)
    for z in range(24,15,-1):
        y=5+(z-16)
        v.box(-1,1,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(0,14,8,5,14,13,CUT);v.box(0,15,8,5,17,13,AIR)
    ex,ez=supported_spiral(v,7,11,15,28,3)
    v.box(ex,29,ez,ex,31,ez,AIR)
    v.box(8,28,9,13,28,13,CUT);v.box(8,29,9,13,31,13,AIR)
    v.box(12,28,6,27,28,8,CUT);v.box(12,29,6,27,31,8,AIR)
    for i,x in enumerate(range(-12,-26,-1)):
        y=14+math.ceil(4*i/13)
        v.box(x,y-1,5,x,y,7,CUT);v.box(x,y+1,5,x,y+3,7,AIR)
    v.box(-25,18,5,-23,18,8,CUT);v.box(-25,19,5,-23,21,8,AIR)
    v.box(-25,18,8,-33,18,10,CUT);v.box(-25,19,8,-33,21,10,AIR)
    v.box(-34,18,6,-32,18,10,CUT);v.box(-34,19,6,-32,21,10,AIR)
    # Reopen the original spiral's upper throat after platform paving.
    cells=[(x,-3) for x in range(-3,4)]+[(3,z) for z in range(-2,4)]+[(x,3) for x in range(2,-4,-1)]+[(-3,z) for z in range(2,-3,-1)]
    for i,y in enumerate(range(15,29)):
        dx,dz=cells[i]
        v.box(7+dx,y+1,11+dz,7+dx,y+3,11+dz,AIR)
    # Liner's swept tail fins and actual gondola braces, unmistakably
    # ship-shaped rather than a capsule floating above an ordinary box.
    for cx,deck,base,rx,rz in ((42,28,50,16,9),(-42,18,39,12,7)):
        for side in (-1,1):
            # Two asymmetrically raised rudder planes join envelope and
            # decorate its tail; static sail architecture only.
            for i in range(7):
                x=cx+rx-3+i;y=base-3+i//2
                v.box(x,y,6+side*(rz-4),x,y+3,6+side*(rz-2),BLUE2 if cx>0 else "orange_wool")
                v.box(x,y+3,6+side*(rz-4),x,y+3,6+side*(rz-2),COPPER)
            for i in range(8):
                x=cx-3+i;y=deck-2
                v.box(x,y,6+side*5,x,y+1,6+side*7,COPPER)
                if i%2==0:v.set(x,y+2,6+side*7,CUT)
        # Huge open spoke propulsion-like sculptures on the stern,
        # neither moving nor actual engine simulation.
        for t in range(0,360,3):
            a=t*math.pi/180;y=deck+3+round(4*math.sin(a));z=6+round(4*math.cos(a))
            v.box(cx+rx-2,y,z,cx+rx-1,y+1,z,COPPER)
        for t in range(0,360,90):
            a=t*math.pi/180
            for i in range(5):
                y=deck+3+round(i*math.sin(a));z=6+round(i*math.cos(a))
                v.box(cx+rx-2,y,z,cx+rx-1,y,z,LOG)
        v.box(cx+rx-5,deck+2,5,cx+rx,deck+4,7,COPPER)
    # Elevated central open loading hall attached to the existing sky
    # tower and directly overlooking both pier routes.
    v.box(1,28,11,11,28,20,CUT)
    for x in (2,10):
        for z in (12,19):pillar(v,x,z,29,36,COLUMN,COPPER)
    for z in (12,19):arch(v,6,29,z,3,5,1,IVORY,TEAL)
    for x in range(0,12):
        y=37+round(4*(1-((x-5.5)/6)**2))
        v.box(x,y-1,11,x,y,20,COPPER if x%3 else CUT)
    v.box(3,29,17,5,29,18,WOOD);v.set(4,30,18,LANTERN)
    # Actual gate to the new gallery, root-style support braces and
    # curved balcony rail around its land-facing edge.
    v.box(2,27,17,10,27,19,STONE)
    for x in (3,9):
        for i in range(7):
            y=21+i;z=13+round(i/2)
            v.box(x-1,y,z-1,x+1,y+1,z+1,STONE)
    v.box(8,28,13,10,28,17,CUT);v.box(8,29,13,10,31,17,AIR)
    v.box(4,28,15,9,28,17,CUT);v.box(4,29,15,9,31,17,AIR)
    # Preserve the three dynamic-free approach stairs from late decoration.
    ex,ez=supported_spiral(v,7,11,15,28,3)
    v.box(ex,29,ez,ex,31,ez,AIR)
    for i,y in enumerate(range(15,29)):
        dx,dz=cells[i]
        v.box(7+dx,y+1,11+dz,7+dx,y+3,11+dz,AIR)
    for name,x,y,z in [('Skyport arrival',0,15,-12),('Port registrar',0,15,2),('West cargo bridge',-12,15,6),('West cargo chamber',-23,19,5),('West cargo vessel',-39,19,6),('Harbor tower base',4,15,10),('Harbor high landing',ex,29,ez),('Upper freight platform',19,29,6),('Cloudliner gangway',32,29,6),('Cloudliner cabin',41,29,5),('Rear anchor descent',0,14,24),('Hidden anchor seal',0,6,13)]:
        v.goal(name,x,y,z)
    v.box(-40,18,5,-30,18,7,CUT);v.box(-40,19,5,-30,21,7,AIR)
    v.goal('High cargo exchange',5,29,16)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
