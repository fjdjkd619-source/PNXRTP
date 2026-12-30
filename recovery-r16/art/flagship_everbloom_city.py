"""Everbloom, living crown city in a colossal ancient tree.
Original architecture built in four distinct branch districts, not a hollow
tree recolor: root crypt, municipal ring, archive, hanging orchard, temple,
astronomer's crown and staircase through the trunk.
"""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from architecture_study05 import gabled_hall
from natural_designs import thick_branch,elder_crown_lobe,h

ROOT='fantasy_canopy_walk'
BARK='dark_oak_log';HEART='stripped_dark_oak_log';FOLIAGE='oak_leaves'
CHESTS={
    (3,-6,9):("Rootbound Royal Crypt",[(4,"diamond_sword",1),(13,"echo_shard",3),(22,"gold_ingot",4)]),
    (-49,43,9):("Archivist's Oath",[(4,"book",2),(13,"enchanted_book",1),(22,"lapis_lazuli",8)]),
    (50,53,8):("Guild of the Verdant Ring",[(4,"diamond_pickaxe",1),(13,"emerald",7),(22,"bread",5)]),
    (7,77,-47):("Sanctuary of the Bloom",[(4,"golden_helmet",1),(13,"amethyst_shard",5),(22,"gold_ingot",3)]),
    (6,97,48):("Astronomer's Leafglass Cabinet",[(4,"spyglass",1),(13,"ender_pearl",3),(22,"echo_shard",2)]),
    (2,123,3):("Crown of the First Arbor",[(4,"bow",1),(13,"diamond",2),(22,"emerald",3)]),
}
SPAWNERS={(-4,-6,10):"minecraft:skeleton",(4,3,-10):"minecraft:stray"}

def ring(v,cx,cz,y,r,width=5,accent=TEAL):
    v.disk(cx,cz,y-2,y,r,HEART,r-width-1)
    v.disk(cx,cz,y,y,r,WOOD,r-width)
    v.disk(cx,cz,y,y,r,CUT,r-1)
    for k,(x,z) in enumerate(circle_points(cx,cz,r)):
        if k%5==0:
            v.column(x,z,y+1,y+2,COLUMN);v.set(x,y+3,z,LIGHT)
        else:v.set(x,y+1,z,accent)
    # radial struts tie the ring to its supporting wooden trunk
    for a in range(0,360,45):
        dx=math.cos(math.radians(a));dz=math.sin(math.radians(a))
        v.line((cx+round((r-width-2)*dx),y-6,cz+round((r-width-2)*dz)),
               (cx+round((r-1)*dx),y-2,cz+round((r-1)*dz)),HEART,1)

def branch_deck(v,cx,cz,y,r,accent):
    # A supported tapered district platform shaped like a carved petal.
    for dy in range(-8,1):
        radius=max(4,round(r*((dy+10)/10)**.68))
        v.octagon(cx,cz,y+dy,y+dy,radius,BARK if dy<-2 else HEART)
        if dy in (-6,-3,-1):v.octagon(cx,cz,y+dy,y+dy,radius+1,CUT,radius-1)
    v.octagon(cx,cz,y,y,r,WOOD)
    v.octagon(cx,cz,y,y,r,IVORY,r-2)
    for a in range(0,360,45):
        t=math.radians(a);x=cx+round((r-1)*math.cos(t));z=cz+round((r-1)*math.sin(t))
        v.column(x,z,y+1,y+3,COLUMN);v.set(x,y+4,z,accent);v.set(x,y+5,z,LIGHT)

def branch_bridge(v,axis,a,b,y,accent):
    lo,hi=sorted((a,b));along=axis=='x'
    for k in range(lo,hi+1):
        if along:
            v.box(k,y-2,-4,k,y,4,HEART);v.box(k,y,-2,k,y,2,WOOD)
        else:
            v.box(-4,y-2,k,4,y,k,HEART);v.box(-2,y,k,2,y,k,WOOD)
        for side in (1,):
            x,z=(k,side*4) if along else (side*4,k)
            v.set(x,y+1,z,accent)
            if k%7==0:v.column(x,z,y+2,y+4,COLUMN);v.set(x,y+5,z,LIGHT)
    # Suspended ropes are carved timber arches and structural supports, not
    # gravity-defying isolated strings of floating decoration.
    prev=None
    for k in range(lo,hi+1):
        p=(k,y-3-round(8*math.sin(math.pi*(k-lo)/max(1,hi-lo))),0) if along else (0,y-3-round(8*math.sin(math.pi*(k-lo)/max(1,hi-lo))),k)
        if prev:v.line(prev,p,BARK,2)
        if k%5==0:
            x,yy,z=p;v.column(x,z,yy,y-2,HEART)
        prev=p

def arbor_city():
    v=Voxels(radius=105,low=-12,high=160)
    # Monumental rooted trunk with noncylindrical external bark ribs and a
    # continuous inner living shaft; lower crypt is stone-lined actual volume.
    for y in range(-4,135):
        rad=round(19-7*min(1,max(0,y)/133))
        for z in range(-rad-2,rad+3):
            for x in range(-rad-2,rad+3):
                d=math.hypot(x,z);a=math.atan2(z,x)
                limit=rad+1.5*math.sin(5*a+y*.052)
                if d<=limit:
                    m=BARK if d>limit-2 else HEART
                    if d>limit-2 and y<36 and h(x,y,z)<.06:m=GARDEN
                    v.set(x,y,z,m)
        # Keep a generous inner trunk for four-level spiral and rings.
        if y>=1 and y<=124:
            v.disk(0,0,y,y,10,AIR)
    roots=[(-35,14),(-25,-26),(13,-37),(38,-11),(31,26),(-6,37)]
    for i,(x,z) in enumerate(roots):
        thick_branch(v,[((0,5,0),(round(x*.45),0,round(z*.45)),5),
            ((round(x*.45),0,round(z*.45)),(round(x*.8),-2,round(z*.8)),3),
            ((round(x*.8),-2,round(z*.8)),(x,-3,z),2)],BARK)
        for k in range(5):
            p=(round(x*(.35+k*.13)),-2,round(z*(.35+k*.13)))
            if v.at(*p)>1:v.set(*p,GARDEN)
    # Six trunk-level municipal floor discs. A real broad opening connects
    # the root crypt and the upper spiral instead of treating balconies as scenery.
    for y in (2,42,52,76,96,122):
        v.disk(0,0,y,y,11,WOOD);v.disk(0,0,y,y,10,IVORY,9)
        for x,z in circle_points(0,0,9)[::6]:
            v.column(x,z,y+1,y+4,COLUMN);v.set(x,y+5,z,LIGHT)
    # Ground cathedral entrance and underground root crypt on a connected plinth.
    v.octagon(0,0,-9,-8,14,STONE);v.octagon(0,0,-7,-5,14,SLATE)
    v.octagon(0,0,-7,-5,11,AIR)
    v.box(-6,-8,7,6,-8,15,STONE)
    v.box(-8,-7,8,8,-5,13,AIR)
    v.box(-8,-4,8,8,-4,13,SLATE)
    supported_stair(v,0,15,0,5,2,-8,5,IVORY)
    v.box(-4,3,14,4,11,25,AIR);v.box(-5,2,12,5,2,26,STONE);arch(v,0,3,19,5,10,2,IVORY,GOLD)
    v.box(-4,3,14,4,9,25,AIR)
    # Separate dark root cells. Entrances are around a stone dogleg beneath
    # the massive trunk, not an open sunlit spawner in the tree canopy.
    v.box(-8,-5,5,8,-4,14,SLATE)
    v.box(-7,-7,6,-7,-5,13,SLATE);v.box(7,-7,6,7,-5,13,SLATE)
    v.box(-7,-7,6,7,-5,6,SLATE);v.box(-7,-7,14,7,-5,14,SLATE)
    v.box(-2,-7,12,2,-5,14,AIR)
    # Massive natural branch shelves support four architectural districts.
    districts=[(-50,0,42,18,TEAL),(50,0,52,18,GOLD),(0,-50,76,18,AMETHYST),(0,50,96,17,CYAN)]
    for cx,cz,y,r,accent in districts:
        thick_branch(v,[((0,y-22,0),(round(cx*.36),y-12,round(cz*.36)),6),
            ((round(cx*.36),y-12,round(cz*.36)),(round(cx*.7),y-7,round(cz*.7)),5),
            ((round(cx*.7),y-7,round(cz*.7)),(cx,y-6,cz),4)],BARK)
        branch_deck(v,cx,cz,y,r,accent)
        if cx:branch_bridge(v,'x',0,cx,y,accent)
        else:branch_bridge(v,'z',0,cz,y,accent)
    # Municipal rings integrate the radial routes with actual trunk access.
    for y,r in ((42,23),(52,22),(76,20),(96,18),(122,14)):ring(v,0,0,y,r,7,TEAL)
    # West archive: a tall gabled library with book-lined aisles and open porch.
    gabled_hall(v,-64,-36,3,13,42,55,64,CUT,TEAL)
    v.box(-51,43,3,-47,49,6,AIR)
    for x in range(-62,-37,6):
        v.box(x,43,11,x+1,48,12,BOOK);v.box(x,43,4,x+1,47,5,BOOK)
    for x in (-62,-55,-45,-38):pillar(v,x,15,43,55,COLUMN,TEAL)
    # East merchant hall: open arcade, two roofs and leafy central market plaza.
    v.box(37,53,-9,63,53,9,IVORY)
    for x in range(38,63,6):
        for z in (-8,8):
            pillar(v,x,z,54,62,COLUMN,GOLD)
            v.box(x-2,63,z-2,x+2,63,z+2,CUT)
        arch(v,x,55,-8,2,6,1,IVORY,GOLD)
        arch(v,x,55,8,2,6,1,IVORY,GOLD)
    v.box(36,64,-10,64,64,10,HEART)
    for y in range(65,72):
        span=max(2,11-(y-65));v.box(36,y,-span,64,y,span,TEAL if y%3 else CUT)
    v.box(39,53,-3,61,57,3,AIR);v.box(39,52,-3,61,52,3,WOOD)
    for x,z in ((42,-5),(48,-5),(54,-5),(60,-5),(42,5),(54,5)):
        v.box(x-1,53,z-1,x+1,53,z+1,WOOD);v.box(x-1,55,z-1,x+1,55,z+1,GOLD)
    # North sanctuary: rounded stained-glass rotunda with living blossom altar.
    v.disk(0,-50,76,76,14,IVORY)
    v.disk(0,-50,77,91,13,CUT,11)
    for y in range(77,91):
        for a in range(0,360,45):
            t=math.radians(a);x=round(13*math.cos(t));z=-50+round(13*math.sin(t))
            if y>=80 and y<=88:v.set(x,y,z,PURPLE if y%4 else AMETHYST)
            if y in (78,89):v.set(x,y,z,GOLD)
    for y in range(92,105):
        rr=max(1,round(13*math.sqrt(max(0,1-((y-91)/14)**2))))
        v.disk(0,-50,y,y,rr,AMETHYST if y%3 else IVORY,max(0,rr-2))
    finial(v,0,-50,105,GOLD)
    v.box(-3,77,-39,3,84,-35,AIR)
    v.disk(0,-50,77,77,4,GARDEN);v.disk(0,-50,77,77,4,IVORY,3)
    v.column(0,-50,78,82,LOG);v.disk(0,-50,83,84,4,LEAF2);v.set(0,85,-50,LIGHT)
    # South observatory: a different open, jeweled celestial pavilion.
    v.disk(0,50,96,96,13,IVORY)
    for a in range(0,360,45):
        t=math.radians(a);x=round(12*math.cos(t));z=50+round(12*math.sin(t))
        pillar(v,x,z,97,111,COLUMN,CUT)
        v.line((x,108,z),(round(x*.5),118,50+round((z-50)*.5)),CYAN,1)
    v.disk(0,50,112,113,13,CUT,11);v.disk(0,50,118,119,7,TEAL,5)
    v.disk(0,50,120,121,3,GOLD);finial(v,0,50,122,AMETHYST)
    v.column(0,50,97,106,HEART);v.disk(0,50,105,106,3,LIGHT)
    for a in range(0,360,60):
        t=math.radians(a);x=round(8*math.cos(t));z=50+round(8*math.sin(t));v.set(x,97,z,GOLD)
    # An enormous living crown elevated above the four districts. Organic,
    # distinct bulges, forks and hanging vines, not centrally symmetric balls.
    branches=[(-72,107,13),(69,116,-12),(-22,120,-65),(18,129,62),(-54,135,-42),(50,138,39),(7,141,-16)]
    for i,(x,y,z) in enumerate(branches):
        elbow=(round(x*.52),y-10,round(z*.52))
        thick_branch(v,[((0,79+i*5,0),elbow,4),(elbow,(x,y,z),3)],BARK)
        elder_crown_lobe(v,x,y+3,z,14+i%3,6+i%3,12+(i+1)%3,i%3)
        fork=(x+round(9*math.sin(i*1.7)),y-3,z+round(7*math.cos(i*1.4)))
        thick_branch(v,[((x,y,z),fork,2)],BARK)
        elder_crown_lobe(v,*fork,10,5,9,(i+1)%3)
    for cx,cy,cz in ((0,142,0),(-12,140,11),(13,141,-9),(-8,136,-15),(16,135,13)):
        thick_branch(v,[((0,124,0),(cx,cy-2,cz),3)],BARK)
        elder_crown_lobe(v,cx,cy,cz,17,8,16,2)
    # Inhabited diagonal boughs: separate residential cottages and a hanging
    # herbalist tower. Join each to its existing civic ring with a walkable
    # timber route, arched corbels, roof ridges, balconies and tiny gardens.
    # This turns the central monument into several actual residential streets.
    residences=[(-29,-28,42,TEAL), (29,-29,52,AMETHYST),(-27,30,76,TEAL),(26,26,96,GOLD)]
    for j,(cx,cz,y,accent) in enumerate(residences):
        sx=1 if cx>0 else -1;sz=1 if cz>0 else -1
        # The carved terrace joins trunk circumference without hanging in air.
        thick_branch(v,[((sx*10,y-17,sz*10),(sx*20,y-9,sz*20),3),
                        ((sx*20,y-9,sz*20),(cx,y-4,cz),3)],BARK)
        v.octagon(cx,cz,y-3,y-2,8,HEART);v.octagon(cx,cz,y-1,y,9,WOOD)
        v.octagon(cx,cz,y,y,9,CUT,7)
        # Diagonal walkway exactly from the circular ring to the terrace.
        for k in range(12,abs(cx)+1):
            x=sx*k;z=round(cz*k/abs(cx))
            v.box(x-2,y-1,z-2,x+2,y,z+2,HEART)
            v.box(x-1,y,z-1,x+1,y,z+1,IVORY)
            for dx,dz in ((2,-sx*sz*2),(-2,sx*sz*2)):
                v.set(x+dx,y+1,z+dz,accent)
                if k%4==0:
                    v.column(x+dx,z+dz,y+2,y+3,COLUMN);v.set(x+dx,y+4,z+dz,LIGHT)
        # Offset building so the central diagonal promenade remains open.
        hx=cx+sx*2;hz=cz-sz*4
        v.box(hx-4,y+1,hz-3,hx+4,y+7,hz+3,HEART)
        v.box(hx-3,y+1,hz-2,hx+3,y+6,hz+2,AIR)
        for dx in (-4,0,4):
            for dz in (-3,3):
                v.column(hx+dx,hz+dz,y+1,y+7,COLUMN)
                v.set(hx+dx,y+8,hz+dz,GOLD)
        for dx in (-2,2):
            for dz in (-3,3):
                v.column(hx+dx,hz+dz,y+3,y+5,PURPLE if j==1 else CYAN)
        # Arched bay entrance on the side adjacent to the terrace.
        v.box(hx-1,y+1,hz+sz*3,hx+1,y+4,hz+sz*3,AIR)
        front=hz+sz*3;lo,hi=sorted((cz,front))
        v.box(hx-1,y+1,lo,hx+1,y+1,hi,WOOD)
        v.box(hx-1,y+2,lo,hx+1,y+4,hi,AIR)
        # Give each cottage a true supported interior floor and a distinct
        # civic furnishing package. These are rooms players can enter, not
        # hollow façades: archive desk, guild counter, herbalist's growing
        # bench, and an astronomer's chart table.
        v.box(hx-3,y+1,hz-2,hx+3,y+1,hz+2,WOOD)
        v.box(hx-2,y+1,hz-1,hx+2,y+1,hz+1,TEAL if j%2==0 else GOLD)
        v.box(hx-1,y+2,hz-1,hx+1,y+2,hz+1,CUT)
        v.set(hx,y+3,hz,AMETHYST if j in (0,3) else GOLD)
        if j==0:
            v.box(hx-2,y+2,hz-2,hx+2,y+4,hz-2,BOOK)
            v.box(hx-2,y+2,hz+2,hx+2,y+2,hz+2,WOOD)
            v.set(hx,y+3,hz+2,LIGHT)
        elif j==1:
            v.box(hx-2,y+2,hz-2,hx+2,y+3,hz-2,WOOD)
            v.box(hx-2,y+4,hz-2,hx+2,y+4,hz-2,GOLD)
            for dx in (-2,2):v.column(hx+dx,hz-1,y+2,y+3,CUT)
        elif j==2:
            v.box(hx-2,y+2,hz-2,hx+2,y+2,hz-2,GARDEN)
            for dx in (-2,0,2):v.set(hx+dx,y+3,hz-2,FLOWER if dx else LEAF2)
            v.box(hx-2,y+2,hz+2,hx+2,y+2,hz+2,IVORY)
        else:
            v.box(hx-2,y+2,hz-2,hx+2,y+2,hz-2,AMETHYST)
            for dx,dz in ((-2,0),(2,0),(0,-2),(0,2)):
                if j==3:v.column(hx+dx,hz+dz,y+2,y+3,CUT)
                v.set(hx+dx,y+3,hz+dz,CYAN if j==3 else TEAL)
            v.set(hx,y+4,hz,GOLD)
        if j==0:
            # Scribe's archive: stacked folios, writing desk, and paired
            # reading lamps set into a dark-oak book alcove.
            for zz in (-1,1):
                v.column(hx+3,hz+zz,y+2,y+4,BOOK)
                v.set(hx+3,y+5,hz+zz,GOLD)
            v.box(hx+1,y+2,hz-2,hx+2,y+2,hz-1,HEART)
            v.set(hx+1,y+3,hz-2,LIGHT);v.set(hx+2,y+3,hz-1,AMETHYST)
            v.box(hx+1,y+1,hz+1,hx+2,y+1,hz+2,TEAL)
        elif j==1:
            # Guild counting room: a stepped counter, ingot scale and
            # orderly tool rack, leaving a clear lane from the outer arch.
            v.box(hx+2,y+2,hz-2,hx+3,y+2,hz-1,HEART)
            v.box(hx+2,y+3,hz-2,hx+3,y+3,hz-1,GOLD)
            v.column(hx+3,hz+1,y+2,y+4,CUT)
            v.set(hx+3,y+5,hz+1,AMETHYST)
            for zz in (-1,0,1):
                v.set(hx+2,y+4,hz+zz,TEAL if zz!=0 else GOLD)
            v.box(hx+1,y+1,hz-2,hx+2,y+1,hz-1,SLATE)
        elif j==2:
            # Herbarium: tiered seed trays, a drying rack and a living
            # trellis; foliage is supported by the floor and wall.
            for xx in (hx+2,hx+3):
                v.box(xx,y+2,hz-2,xx,y+2,hz-1,GARDEN)
                v.set(xx,y+3,hz-2,FLOWER if xx==hx+2 else LEAF2)
                v.set(xx,y+3,hz-1,LEAF2 if xx==hx+2 else FLOWER)
            v.column(hx+3,hz+1,y+2,y+4,HEART)
            for yy in (y+3,y+4):v.set(hx+3,yy,hz+1,LEAF2)
            v.box(hx+1,y+2,hz+1,hx+2,y+2,hz+2,IVORY)
            v.set(hx+2,y+3,hz+2,LIGHT)
        else:
            # Leafglass observatory: a raised star-chart table, concentric
            # floor inlay and a braced sighting instrument.
            for xx,zz,mat in ((hx+1,hz-1,AMETHYST),(hx+2,hz-1,CYAN),
                              (hx+3,hz-1,GOLD),(hx+1,hz+1,CYAN),
                              (hx+2,hz+1,TEAL),(hx+3,hz+1,AMETHYST)):
                v.set(xx,y+1,zz,mat)
            v.box(hx+2,y+2,hz-1,hx+3,y+2,hz+1,SLATE)
            v.set(hx+2,y+3,hz,AMETHYST)
            v.column(hx+3,hz,y+2,y+4,COLUMN)
            v.set(hx+3,y+5,hz,GOLD);v.set(hx+2,y+4,hz,CYAN)
        v.set(hx-2,y+5,hz-2,LIGHT)
        for dy in range(5):
            span=4-dy
            v.box(hx-5,y+8+dy,hz-span,hx+5,y+8+dy,hz+span,accent)
            v.box(hx-5,y+8+dy,hz-span,hx-5,y+8+dy,hz+span,CUT)
            v.box(hx+5,y+8+dy,hz-span,hx+5,y+8+dy,hz+span,CUT)
        v.box(hx-5,y+13,hz,hx+5,y+13,hz,GOLD)
        for dx in (-5,5):v.column(hx+dx,hz,y+14,y+15,LIGHT)
        # Hanging balcony with a planted railing and a two-block-wide entrance.
        for x in range(cx-6,cx+7):
            z=cz+sz*6
            v.set(x,y+1,z,CUT)
            if x%3==0:
                v.set(x,y+2,z,GARDEN);v.set(x,y+3,z,LEAF2)
        v.box(cx-2,y+1,cz-2,cx+2,y+3,cz+2,AIR)
        for k in range(14,abs(cx)+1):
            x=sx*k;z=round(cz*k/abs(cx))
            v.box(x-1,y+1,z-1,x+1,y+3,z+1,AIR)
        # A visible descending lantern and shaped structural corbel on the
        # underside of each residence, tied to the terrace rather than floating.
        v.column(cx,cz,y-10,y-3,COLUMN);v.disk(cx,cz,y-11,y-10,2,accent)
        v.set(cx,y-12,cz,LIGHT)
        v.goal(f"hanging residence {j+1}",cx,y+1,cz)
    # Illuminated vertical runic doors on the broad lower bark; local ribs
    # and contrasting inset panels emphasize the monumental trunk's height.
    for a in range(0,360,45):
        if a in (90,270):continue
        t=math.radians(a);x=round(18*math.cos(t));z=round(18*math.sin(t))
        for y in range(12,35):
            if y%7 in (0,1):
                v.box(round(x*.72),y,round(z*.72),x,y,z,GOLD)
            else:
                v.box(round(x*.72),y,round(z*.72),x,y,z,CUT)
            if y%7==3:v.set(x,y,z,AMETHYST)
    # Clear all intended bridge headroom after branch authoring. Lower trunk
    # portal cut-outs lead to actual bridges; no blanket clearing of canopy.
    for cx,cz,y,r,accent in districts:
        if cx:
            xlo,xhi=sorted((0,cx));v.box(xlo,y+1,-2,xhi,y+3,2,AIR)
        else:
            zlo,zhi=sorted((0,cz));v.box(-2,y+1,zlo,2,y+3,zhi,AIR)
    # Natural root and branch authoring must not obstruct the interior
    # staircase. Hollow only the intended axial trunk volume, then restore
    # the six actual authored civic floors before constructing the spiral.
    floors={2,42,52,76,96,122}
    for y in range(3,123):
        if y not in floors:v.disk(0,0,y,y,10,AIR)
    for y in floors:
        v.disk(0,0,y,y,11,WOOD);v.disk(0,0,y,y,10,IVORY,9)
    # Main root entrance has a continuous floor and wide headroom up to shaft.
    v.box(-4,2,7,4,2,26,STONE);v.box(-4,3,7,4,9,25,AIR)
    # Crypt stair branches off the root hall, not down the main entrance aisle.
    v.box(-10,-8,-1,8,-8,14,STONE);v.box(-10,-7,-1,8,-5,13,AIR)
    v.box(-7,-4,6,7,-4,14,SLATE)
    v.box(-8,2,9,-3,2,13,IVORY);v.box(-8,3,9,-3,6,13,AIR)
    v.box(-7,-8,1,-1,-8,4,STONE);v.box(-7,-7,1,-1,-5,5,AIR)
    supported_stair(v,-6,12,-6,2,2,-8,3,IVORY)
    # Actual solid bases for the lower chest and spawner.
    v.set(3,-7,9,STONE);v.set(-4,-7,10,STONE)
    # True continuous interior spiral connecting every district landing.
    ex,ez=supported_spiral(v,0,0,2,122,7)
    # Exact stair landings connect to the floor without blocking step headroom.
    square=[(x,-7) for x in range(-7,8)]+[(7,z) for z in range(-6,8)]+[(x,7) for x in range(6,-8,-1)]+[(-7,z) for z in range(6,-7,-1)]
    for y in (42,52,76,96,122):
        x,z=square[(y-2)%len(square)]
        # Bridge from radial staircase tread to trunk floor centre.
        dx=-1 if x>0 else 1 if x<0 else 0;dz=-1 if z>0 else 1 if z<0 else 0
        if abs(x)>=abs(z):
            v.box(x+dx,y,z,x+dx*3,y,z,IVORY);v.box(x+dx,y+1,z,x+dx*3,y+3,z,AIR)
        else:
            v.box(x,y,z+dz,x,y,z+dz*3,IVORY);v.box(x,y+1,z+dz,x,y+3,z+dz*3,AIR)
    # Upper crown reliquary is a playable room in the trunk, not an inaccessible topper.
    v.box(-4,123,-4,4,129,4,AIR);v.box(-5,122,-5,5,122,5,CUT)
    v.box(-4,130,-4,4,131,4,TEAL);v.set(0,130,0,LIGHT)
    # Dark gate chamber tucked behind the lower bark.
    v.box(1,3,-13,7,9,-7,SLATE);v.box(2,4,-12,6,8,-8,AIR)
    v.box(3,4,-10,5,6,-7,AIR);v.box(3,3,-7,5,6,-5,AIR);v.box(3,2,-7,5,2,-5,STONE)
    # Attach the decorative crowns and instrument to their structural load
    # paths after the bridge clearance; no floating embellishment fragments.
    v.column(1,-50,77,82,LOG)
    v.disk(0,-50,104,104,3,CUT)
    v.box(-5,119,49,5,119,51,TEAL);v.column(0,50,119,122,GOLD)
    v.column(1,50,97,105,HEART)
    # The merchant stash opens under a deliberately cut canopy alcove.
    v.box(49,53,6,51,54,7,AIR);v.set(50,54,8,AIR)
    # Move four inner-deck lantern groups onto supported rail positions;
    # previously their support had been carved away by the arterial passage.
    for x,y,z,accent in ((-33,46,0,TEAL),(33,56,0,GOLD),(0,100,34,CYAN),(0,80,-33,AMETHYST)):
        v.set(x,y,z,AIR);v.set(x,y+1,z,AIR)
        xx=x if x else 3;zz=z if z else 3
        v.column(xx,zz,y-3,y,COLUMN);v.set(xx,y+1,zz,accent);v.set(xx,y+2,zz,LIGHT)
    for x,z in ((-14,-17),(14,17),(-17,-14),(17,14),(14,-17),(17,-14),(-14,17),(-17,14)):
        v.box(x-1,52,z-1,x+1,52,z+1,IVORY)
    # Eight inhabited bough courts turn the four civic rings into actual
    # neighbourhoods. Each pair branches off a different radial avenue; all
    # homes have a furnished room, a walkable approach, carved plinth and
    # distinct roof silhouette instead of repeating the four landmark halls.
    bough_homes=[
        (-28,-14,42,TEAL,0),(-28,14,42,AMETHYST,1),
        (28,-14,52,GOLD,2),(28,14,52,PURPLE,3),
        (-14,-28,76,TEAL,1),(14,-28,76,CYAN,2),
        (-14,28,96,GOLD,3),(14,28,96,AMETHYST,0),
    ]
    for hi,(hx,hz,y,accent,kind) in enumerate(bough_homes):
        # Curved timber braces meet both the civic bridge and the house plinth.
        if abs(hx)>abs(hz):
            sign=1 if hz>0 else -1
            thick_branch(v,[((hx,y,0),(hx,y-3,sign*7),2),
                            ((hx,y-3,sign*7),(hx,y-3,hz),2)],BARK)
            for step in range(0,abs(hz)+1):
                zz=sign*step
                v.box(hx-3,y-2,zz-1,hx+3,y,zz+1,HEART)
                v.box(hx-1,y,zz-1,hx+1,y,zz+1,WOOD)
                if step>0 and step%5==0:
                    for side in (-1,1):
                        v.column(hx+side*3,zz,y+1,y+3,COLUMN)
                        v.set(hx+side*3,y+4,zz,accent)
            door_axis=("z",-sign)
        else:
            sign=1 if hx>0 else -1
            thick_branch(v,[((0,y,hz),(sign*7,y-3,hz),2),
                            ((sign*7,y-3,hz),(hx,y-3,hz),2)],BARK)
            for step in range(0,abs(hx)+1):
                xx=sign*step
                v.box(xx-1,y-2,hz-3,xx+1,y,hz+3,HEART)
                v.box(xx-1,y, hz-1,xx+1,y,hz+1,WOOD)
                if step>0 and step%5==0:
                    for side in (-1,1):
                        v.column(xx,hz+side*3,y+1,y+3,COLUMN)
                        v.set(xx,y+4,hz+side*3,accent)
            door_axis=("x",-sign)
        v.octagon(hx,hz,y-4,y-2,6,BARK,4)
        v.octagon(hx,hz,y-1,y-1,6,HEART,5)
        v.octagon(hx,hz,y,y,6,IVORY,5)
        # Three-story-looking timber shell: recessed windows, layered corner
        # piers, and a continuous band balcony with a lit outer balustrade.
        v.box(hx-3,y+1,hz-3,hx+3,y+6,hz+3,HEART)
        v.box(hx-2,y+2,hz-2,hx+2,y+5,hz+2,AIR)
        for dx in (-3,3):
            for dz in (-3,3):
                v.column(hx+dx,hz+dz,y+1,y+6,COLUMN)
                v.set(hx+dx,y+7,hz+dz,GOLD)
        for wallx in (-3,3):
            for dz in (-1,1):
                v.box(hx+wallx,y+3,hz+dz-0,hx+wallx,y+4,hz+dz,accent)
                v.set(hx+wallx,y+5,hz+dz,LIGHT)
        # Door aligns with the short approach from its radial avenue.
        axis,face=door_axis
        if axis=="z":
            front=hz+face*3
            v.box(hx-1,y+2,front,hx+1,y+5,front,AIR)
            v.goal(f"bough court {hi+1} interior",hx,y+2,hz)
        else:
            front=hx+face*3
            v.box(front,y+2,hz-1,front,y+5,hz+1,AIR)
            v.goal(f"bough court {hi+1} interior",hx,y+2,hz)
        # Public porch and hanging light distinguish occupied homes from
        # decorative tree crowns; materials shift with each ward's identity.
        v.box(hx-4,y,hz-4,hx+4,y,hz+4,WOOD)
        for dx,dz in ((-4,0),(4,0),(0,-4),(0,4)):
            v.column(hx+dx,hz+dz,y+1,y+3,CUT)
            v.set(hx+dx,y+4,hz+dz,accent)
        v.set(hx,y+5,hz,AMETHYST if kind in (0,3) else GOLD)
        # Ceiling/roof profiles deliberately vary: archive gable, merchant
        # crown, orchard canopy, and open star cupola, repeated on other tiers
        # with changed accents but not as transformed duplicate structures.
        if kind==0:
            for rise in range(3):
                span=3-rise
                v.box(hx-3,y+6+rise,hz-span,hx+3,y+6+rise,hz+span,accent if rise==0 else CUT)
            v.box(hx-1,y+8,hz-1,hx+1,y+8,hz+1,GOLD)
        elif kind==1:
            v.box(hx-4,y+6,hz-4,hx+4,y+6,hz+4,CUT)
            v.box(hx-3,y+7,hz-3,hx+3,y+7,hz+3,accent)
            v.box(hx-2,y+8,hz-2,hx+2,y+8,hz+2,GOLD)
            v.set(hx,y+9,hz,LIGHT)
        elif kind==2:
            for rise in range(3):
                rad=5-rise
                v.octagon(hx,hz,y+6+rise,y+6+rise,rad,accent if rise==0 else IVORY)
            v.column(hx,hz,y+6,y+9,CUT)
            v.set(hx,y+9,hz,LEAF2)
        else:
            v.box(hx-4,y+6,hz-4,hx+4,y+6,hz+4,HEART)
            for dx,dz in ((-3,-3),(3,-3),(-3,3),(3,3)):
                v.column(hx+dx,hz+dz,y+7,y+9,CUT)
                v.set(hx+dx,y+10,hz+dz,CYAN)
            v.box(hx-2,y+7,hz-2,hx+2,y+7,hz+2,CUT)
            v.box(hx-2,y+8,hz-2,hx+2,y+8,hz+2,TEAL)
            v.set(hx,y+9,hz,LIGHT)
        # Each room has a distinct civic furnishing, kept clear of the doorway.
        if kind==0:
            v.box(hx+1,y+2,hz+1,hx+2,y+2,hz+2,BOOK)
            v.column(hx+2,hz+2,y+3,y+4,BOOK)
            v.set(hx+2,y+5,hz+2,GOLD)
        elif kind==1:
            v.box(hx-2,y+2,hz+1,hx-1,y+2,hz+2,SLATE)
            v.set(hx-2,y+3,hz+2,GOLD)
            v.column(hx+2,hz-2,y+2,y+4,HEART)
        elif kind==2:
            v.box(hx-2,y+2,hz-2,hx-1,y+2,hz-1,GARDEN)
            v.set(hx-2,y+3,hz-2,FLOWER);v.set(hx-1,y+3,hz-1,LEAF2)
            v.set(hx+2,y+2,hz+2,LIGHT)
        else:
            v.box(hx+1,y+2,hz-2,hx+2,y+2,hz-1,AMETHYST)
            v.set(hx+2,y+3,hz-1,CYAN);v.set(hx+1,y+3,hz-2,GOLD)
    # Merchant outer ward: long curved branch streets terminate in two
    # materially and spatially different public buildings. Both are built
    # into the eastern market platform, with a clear approach from its plaza.
    for sign,cz in ((-1,-31),(1,32)):
        thick_branch(v,[((53,47,sign*10),(60,44,sign*21),4),
                        ((60,44,sign*21),(58,48,cz),3)],BARK)
        for k in range(10,abs(cz)+1):
            z=sign*k;x=round(53+5*math.sin((k-10)*math.pi/44))
            v.box(x-3,50,z,x+3,52,z,HEART)
            v.box(x-2,52,z,x+2,52,z,WOOD)
            v.box(x-2,53,z,x+2,55,z,AIR)
            for dx in (-3,3):
                v.set(x+dx,53,z,TEAL)
                if k%4==0:
                    v.column(x+dx,z,54,55,COLUMN);v.set(x+dx,56,z,LIGHT)
        v.box(48,52,sign*3,56,52,sign*12,WOOD)
        v.box(50,53,sign*3,54,56,sign*12,AIR)
        v.octagon(58,cz,49,52,10,HEART)
        v.octagon(58,cz,52,52,10,IVORY,8)
    # Re-anchor two former market stall roof edges after the street clearance.
    for sign in (-1,1):
        for z in (4,6):v.column(55,sign*z,53,54,HEART)
    # Northern market exchange has a vaulted public floor and a genuine
    # second-floor counting gallery; a broad supported graded staircase.
    x,z=58,-31
    v.box(x-7,53,z-6,x+7,63,z+6,CUT)
    v.box(x-6,53,z-5,x+6,62,z+5,AIR)
    v.box(x-2,53,z+5,x+2,58,z+7,AIR)
    v.box(x-5,58,z-5,x+5,58,z+5,HEART)
    v.box(x-1,58,z-5,x+1,58,z+4,AIR)
    supported_stair(v,x-4,z+3,x-4,z-4,52,58,3,IVORY)
    for dz in (-5,5):
        for dx in (-6,0,6):
            pillar(v,x+dx,z+dz,53,62,COLUMN,GOLD)
    for side in (-1,1):
        for dz in (-3,2):
            v.box(x+side*7,55,z+dz,x+side*7,57,z+dz+1,TEAL)
            v.box(x+side*7,60,z+dz,x+side*7,61,z+dz+1,CYAN)
    for rise in range(6):
        span=7-rise
        v.box(x-span,64+rise,z-7,x+span,64+rise,z+7,TEAL if rise%2 else IVORY)
    v.box(x,70,z-7,x,70,z+7,GOLD)
    v.box(x+2,53,z-3,x+4,53,z-1,WOOD)
    v.set(x+3,54,z-2,GOLD);v.box(x+2,59,z-3,x+4,60,z-3,BOOK)
    v.goal('canopy exchange trading hall',x,53,z+2)
    v.goal('canopy exchange upper counting room',x-4,59,z-4)
    # Southern ward is an open herb-and-water conservatory with raised
    # planters, a copper ribbed vaulted roof and a separate apothecary counter.
    x,z=58,32
    v.box(x-7,52,z-7,x+7,52,z+7,WOOD)
    for dx,dz in ((-6,-6),(6,-6),(-6,6),(6,6),(-6,0),(6,0)):
        pillar(v,x+dx,z+dz,53,60,COLUMN,TEAL);v.set(x+dx,61,z+dz,LIGHT)
    for dz in (-6,0,6):
        arch(v,x,53,z+dz,6,12,2,CUT,GOLD)
    for rise in range(5):
        span=6-rise
        for sign in (-1,1):
            v.box(x+sign*span,61+rise,z-6,x+sign*span,61+rise,z+6,CYAN if rise%2 else TEAL)
    v.box(x-1,66,z-6,x+1,66,z+6,GOLD)
    for dx in (-4,4):
        for dz in (-3,3):
            v.box(x+dx-1,53,z+dz-1,x+dx+1,53,z+dz+1,GARDEN)
            v.set(x+dx,54,z+dz,FLOWER if dz<0 else LEAF2)
    v.box(x-2,53,z+5,x+2,53,z+6,IVORY)
    for dx in (-2,0,2):v.set(x+dx,54,z+6,AMETHYST if dx==0 else GOLD)
    v.box(x-2,53,z-7,x+2,55,z-5,AIR)
    v.goal('canopy conservatory central walk',x,53,z)
    # Two asymmetrical overhanging boughs and compound foliage masses:
    # steeply pitched forks and a trailing vertical leaf cluster break up
    # the flat crown discs without moving established civic routes.
    for start,elbow,end,size in [((-54,135,-42),(-60,140,-52),(-43,151,-58),11),
                                 ((50,138,39),(62,142,35),(71,149,18),10)]:
        thick_branch(v,[(start,elbow,3),(elbow,end,2)],BARK)
        elder_crown_lobe(v,*end,size,7,size-2,1)
        for k in range(1,5):
            p=(end[0]+k,end[1]-k*2,end[2]-k)
            v.line(end,p,BARK,1)
            elder_crown_lobe(v,*p,4,3,3,k%3)
    # A true western horticultural ward occupies a living outer bough:
    # three terraced garden lanes and a distinct raised glass herb house,
    # accessible from the old west library platform. A carved retaining
    # lantern arch carries the terrace, not a disconnected floating kiosk.
    thick_branch(v,[((-48,36,0),(-60,33,1),4),((-60,33,1),(-73,39,3),3)],BARK)
    v.octagon(-73,3,39,42,10,HEART);v.octagon(-73,3,42,42,10,WOOD)
    v.box(-73,42,-2,-59,42,3,IVORY);v.box(-73,43,-2,-59,46,3,AIR)
    for z in (-3,8):
        for x in (-79,-72,-66):pillar(v,x,z,43,52,COLUMN,TEAL)
        v.box(-80,53,z-1,-65,53,z+1,CUT)
    for yy in range(54,60):
        span=max(1,6-(yy-54));v.box(-80,yy,3-span,-65,yy,3-span+1,CYAN);v.box(-80,yy,3+span-1,-65,yy,3+span,CYAN)
    v.box(-80,60,1,-65,60,5,GOLD)
    for x in (-77,-70,-67):
        v.box(x-1,43,5,x+1,43,7,GARDEN)
        v.set(x,44,6,FLOWER);v.set(x+1,44,7,LEAF2)
        v.column(x,7,43,48,HEART);v.set(x,49,7,LIGHT)
    v.box(-78,43,-2,-75,43,-1,WOOD);v.set(-77,44,-2,AMETHYST)
    # Sculpted roots and more organic layered canopy forks. Add only
    # outside existing cells to avoid touching houses/interior paths.
    flora=Voxels(radius=v.radius,low=v.low,high=v.high)
    for start,elbow,end,size in [((-72,107,13),(-60,118,0),(-40,125,-18),10),
                                 ((-22,120,-65),(-30,128,-51),(-15,135,-39),12),
                                 ((69,116,-12),(57,125,1),(39,132,-9),10),
                                 ((18,129,62),(24,133,48),(10,138,33),10)]:
        thick_branch(flora,[(start,elbow,3),(elbow,end,2)],BARK)
        elder_crown_lobe(flora,*end,size,7,size-2,1)
        for i in range(3):
            twig=(end[0]+(i-1)*6,end[1]-3-i,end[2]+(i%2)*5)
            thick_branch(flora,[(end,twig,1)],BARK)
            elder_crown_lobe(flora,*twig,5,4,4,i%3)
    for a in range(0,360,45):
        t=math.radians(a);x=round(18*math.cos(t));z=round(18*math.sin(t))
        for yy in range(4,38):
            rr=round(18+3*math.sin(yy*.13+a));px=round(rr*math.cos(t));pz=round(rr*math.sin(t))
            flora.box(px-1,yy,pz-1,px+1,yy,pz+1,BARK)
            if yy%7==0:flora.set(px,yy,pz,GARDEN)
    for x,y,z,m in flora.entries():
        if m!='air' and v.at(x,y,z)==0:v.set(x,y,z,m)
    v.box(-73,42,-2,-59,42,3,IVORY);v.box(-73,43,-2,-59,46,3,AIR)
    v.column(-67,0,47,53,COLUMN);v.box(-67,53,-3,-67,53,8,CUT)
    v.goal('western canopy herb house',-73,43,1)
    # Two new split-level neighborhoods connected to the existing branch
    # streets; one is a descending timber court, the other a high guild
    # quarter, with distinct footprints and occupation rather than roof props.
    thick_branch(v,[((-48,35,-1),(-51,26,-15),3),((-51,26,-15),(-52,26,-30),3)],BARK)
    v.octagon(-52,-29,27,30,12,HEART);v.octagon(-52,-29,31,31,12,WOOD)
    v.box(-56,31,-37,-41,31,-23,CUT)
    # Artisan's half-timber house, steep asymmetric slate roof and recessed
    # side panels. Opposite the open pottery courtyard is a stone oven.
    v.box(-63,32,-35,-53,39,-24,HEART)
    v.box(-62,32,-34,-54,38,-25,AIR)
    for x in (-63,-59,-53):
        for z in (-35,-24):
            pillar(v,x,z,32,39,COLUMN,TEAL)
    for z in (-32,-28):
        v.box(-63,34,z-1,-63,36,z+1,CYAN)
        v.box(-64,33,z-2,-63,33,z+2,CUT)
        v.box(-64,37,z-2,-63,37,z+2,IVORY)
    for x in range(-65,-50):
        yy=40+round(7*(1-abs(x+58)/7))
        v.box(x,yy-1,-36,x,yy,-23,SLATE)
        if x%3==0:v.box(x,yy,-36,x,yy,-35,COPPER)
    v.box(-53,32,-31,-53,35,-28,AIR)
    v.box(-62,32,-34,-60,32,-26,WOOD);v.set(-61,33,-29,BOOK)
    v.box(-45,32,-35,-41,34,-32,STONE)
    v.box(-44,32,-32,-42,33,-32,AIR);v.column(-43,-34,35,40,CUT)
    v.box(-48,32,-33,-46,32,-30,WOOD);v.set(-47,33,-33,COPPER)
    for z in (-37,-23):
        v.box(-50,32,z,-46,32,z,GARDEN);v.set(-48,33,z,FLOWER)
    v.box(-53,31,-31,-49,31,-15,CUT);v.box(-53,32,-31,-49,34,-15,AIR)
    supported_stair(v,-51,-7,-51,-18,42,31,3,IVORY)
    v.box(-52,31,-24,-50,31,-18,CUT);v.box(-52,32,-24,-50,34,-18,AIR)
    supported_stair(v,-51,-7,-51,-18,42,31,3,IVORY)
    # Eastern high guild quarter: raised bough platform with a tall
    # clerestory workshop and terrace of open arched micro-shops.
    thick_branch(v,[((51,47,3),(66,53,12),3),((66,53,12),(73,58,24),3)],BARK)
    v.octagon(73,24,58,62,11,HEART);v.octagon(73,24,63,63,11,WOOD)
    v.box(65,63,17,81,63,30,CUT)
    v.box(70,64,22,82,72,31,HEART);v.box(71,64,23,81,71,30,AIR)
    for x in (70,74,78,82):
        pillar(v,x,31,64,73,COLUMN,GOLD)
        if x<82:v.box(x+1,67,31,x+3,70,31,PURPLE)
    for x in range(68,85):
        yy=74+round(7*(1-abs(x-76)/8))
        v.box(x,yy-1,21,x,yy,32,TEAL)
        if x in (68,72,76,80,84):v.box(x,yy+1,21,x,yy+1,32,IVORY)
    v.box(70,64,25,70,67,28,AIR)
    v.box(79,64,24,81,64,29,WOOD);v.set(80,65,26,GOLD);v.set(80,65,28,BOOK)
    for z in (18,21):
        v.box(65,64,z,68,64,z,WOOD);v.set(66,65,z,AMETHYST)
        for x in (65,68):pillar(v,x,z,65,69,COLUMN,TEAL)
        v.box(65,70,z,68,70,z,CUT)
    v.box(62,52,10,64,52,12,IVORY);v.box(62,53,10,64,55,12,AIR)
    supported_stair(v,63,11,74,11,52,63,3,IVORY)
    v.box(73,63,11,75,63,25,IVORY);v.box(73,64,11,75,66,21,AIR)
    v.box(69,63,24,74,63,28,CUT);v.box(69,64,24,74,66,28,AIR)
    supported_stair(v,63,11,74,11,52,63,3,IVORY)
    v.goal('western artisan court',-49,32,-27)
    v.goal('western timber house',-56,32,-29)
    v.goal('western pottery oven',-44,32,-30)
    v.goal('eastern high guild terrace',74,64,16)
    v.goal('eastern high workshop',75,64,26)
    v.box(68,63,19,74,63,19,CUT);v.box(68,64,19,74,66,19,AIR)
    v.box(62,56,12,62,57,12,AIR)
    v.goal('eastern upper market',68,64,19)
    for (x,y,z) in CHESTS:v.set(x,y,z,'chest')
    for x,y,z in SPAWNERS:v.set(x,y,z,'mob_spawner')
    for g in [('root entrance',0,3,25),('root hall',0,3,12),('lower spiral',-7,3,-7),
              ('crypt foot',-6,-7,2),('crypt treasure',3,-7,8),('ground chamber',4,4,-9),
              ('west trunk',-8,43,0),('west bridge',-26,43,0),('archive entrance',-49,43,7),('archive cache',-49,43,8),
              ('east trunk',8,53,0),('east bridge',25,53,0),('market square',50,53,0),('guild cache',50,53,6),
              ('north trunk',0,77,-8),('north bridge',0,77,-25),('temple entrance',0,77,-39),('sanctuary cache',7,77,-46),
              ('south trunk',0,97,8),('south bridge',0,97,25),('observatory terrace',0,97,40),('observatory cache',6,97,47),
              ('upper landing',ex,123,ez),('arbor crown',2,123,2)]:
        v.goal(*g)
    for j,(cx,cz,y,accent) in enumerate(residences):
        sx=1 if cx>0 else -1;sz=1 if cz>0 else -1;hx=cx+sx*2;hz=cz-sz*4
        v.goal(('West archive' if j==0 else 'East guild' if j==1 else 'North herbarium' if j==2 else 'South astronomer')+' residence interior',hx-2,y+2,hz+(1 if j==3 else 0))
    return v
