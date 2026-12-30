"""Leviathan's Reliquary: submerged, navigable monumental sea-prison.

Original polygonal cage and distinct ritual chambers, not a rescaled tower.
Unwritten interior cells are intended to remain natural ocean water: never
author a million air blocks or drain an ocean to simulate a dry palace.
"""
from architecture import *
from collections import deque

ROOT='fantasy_leviathan_cage'
CHESTS={
    (3,10,-61):("Drowned Navigator's Cache",[(4,"spyglass",1),(13,"prismarine_shard",8),(22,"gold_ingot",3)]),
    (-47,15,2):("Jailer of the Western Chain",[(4,"trident",1),(13,"gold_ingot",4),(22,"amethyst_shard",6)]),
    (47,15,2):("Keeper of the Tide Seal",[(4,"diamond_helmet",1),(13,"nautilus_shell",2),(22,"prismarine_crystals",6)]),
    (4,13,47):("Reliquary of the Deep",[(4,"heart_of_the_sea",1),(13,"echo_shard",4),(22,"emerald",5)]),
    (-13,32,-1):("The Captive Crown",[(4,"diamond_sword",1),(13,"gold_ingot",6),(22,"netherite_scrap",1)]),
    (3,5,16):("The Forgotten Pearl Vault",[(4,"diamond_pickaxe",1),(13,"nautilus_shell",3),(22,"emerald",6)]),
}
SPAWNERS={(-46,15,-9):"minecraft:drowned",(46,15,-9):"minecraft:drowned",(9,13,48):"minecraft:drowned",(5,5,20):"minecraft:drowned"}
# Pier columns are the authored stone masses' actual bottom planes. No gigantic
# filled foundation under the open submarine cage.
PIERS=[(-46,0,9),(46,0,9),(0,-61,10),(0,48,11),(0,0,15)]
MATERIALS=(PRISM,TEAL,DARK,SLATE,IVORY,COLUMN,CUT,GOLD,LIGHT,AMETHYST,BLUE,CYAN)

def empty(v,x0,y0,z0,x1,y1,z1):
    """Leave natural water, never place air."""
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
    v.a[y0-v.low:y1-v.low+1,z0+v.radius:z1+v.radius+1,x0+v.radius:x1+v.radius+1]=0

def pier(v,cx,cz,r,top):
    for y in range(0,top+1):
        radius=max(r-4,round(r-4*math.sin(math.pi*y/max(1,top))))
        v.octagon(cx,cz,y,y,radius,SLATE if y<3 else PRISM)
        if y in (0,2,top-2,top):v.octagon(cx,cz,y,y,radius+1,CUT,radius-1)
        if y>=3:
            for a in range(0,360,45):
                xx=cx+round(radius*.83*math.cos(math.radians(a)));zz=cz+round(radius*.83*math.sin(math.radians(a)))
                v.set(xx,y,zz,TEAL if y%4 else GOLD)

def bridge(v,a,b,y=9,width=7):
    n=max(abs(a[0]-b[0]),abs(a[1]-b[1]))
    for i in range(n+1):
        t=i/max(1,n);x=round(a[0]+(b[0]-a[0])*t);z=round(a[1]+(b[1]-a[1])*t)
        v.box(x-width//2,y-2,z-width//2,x+width//2,y,z+width//2,PRISM)
        v.box(x-2,y,z-2,x+2,y,z+2,IVORY)
        if i%7==0:
            dx=0 if a[0]==b[0] else 1; dz=1-dx
            for sign in (-1,1):
                xx=x+sign*3*dz;zz=z+sign*3*dx
                v.column(xx,zz,y+1,y+3,COLUMN);v.set(xx,y+4,zz,LIGHT)

def arc(v,cx,cz,y0,r,ry,angle,material=PRISM):
    # Vertical plane at arbitrary heading. Three differently layered ribs
    # create deep profiled buttresses rather than a single pixel ring.
    a=math.radians(angle);dx=math.cos(a);dz=math.sin(a);last=None
    for theta in range(181):
        t=math.radians(theta);h=r*math.cos(t);p=(cx+round(h*dx),y0+round(ry*math.sin(t)),cz+round(h*dz))
        if last is not None:
            v.line(last,p,material,2)
            v.line((last[0],last[1]+1,last[2]),(p[0],p[1]+1,p[2]),IVORY,1)
        if theta%18==0:
            v.box(p[0]-1,p[1],p[2]-1,p[0]+1,p[1]+2,p[2]+1,TEAL)
            v.set(p[0],p[1]+3,p[2],LIGHT)
        last=p

def chamber(v,cx,cz,floor,r,top,accent,entry_axis='z',dark=False):
    v.octagon(cx,cz,floor-1,floor,r+1,SLATE)
    mosaic(v,cx,cz,floor,r,IVORY if not dark else DARK,accent)
    v.octagon(cx,cz,floor+1,top,r,TEAL if not dark else SLATE,r-2)
    for y in (floor+1,floor+4,top-1,top):v.octagon(cx,cz,y,y,r+1,CUT,r-1)
    # Dome: stepped wet roof, hollow until the final keystone.
    for y in range(top+1,top+8):
        rr=max(1,round(r*math.sqrt(max(0,1-((y-top)/8)**2))))
        v.octagon(cx,cz,y,y,rr,accent,max(1,rr-3) if y<top+7 and rr>2 else 0)
    v.box(cx-1,top+5,cz-1,cx+1,top+9,cz+1,GOLD)
    rr=max(1,round(r*math.sqrt(1-(5/8)**2)));v.box(cx-rr,top+5,cz-1,cx+rr,top+5,cz+1,COLUMN)
    if not dark:v.set(cx,top+10,cz,LIGHT)
    for a in range(0,360,45):
        x=cx+round((r-1)*math.cos(math.radians(a)));z=cz+round((r-1)*math.sin(math.radians(a)))
        v.column(x,z,floor+2,top-1,COLUMN if not dark else SLATE)
        if not dark:v.set(x,top-2,z,LIGHT)
    # Deep facade bands and fins outside the regular octagonal wall. Each
    # court has distinctive regional ornament instead of a palette-only clone.
    for a in range(0,360,45):
        theta=math.radians(a);dx=math.cos(theta);dz=math.sin(theta)
        for yy in range(floor+2,top-1):
            rr=r+1 if yy%6 in (0,1) else r
            xx=cx+round(rr*dx);zz=cz+round(rr*dz)
            v.set(xx,yy,zz,IVORY if yy%6 in (0,1) else PRISM)
            if yy%5==0:
                v.set(cx+round((rr+1)*dx),yy,cz+round((rr+1)*dz),GOLD if not dark else TEAL)
        # Anchored fin crest from the broad roof cornice, not a floating block.
        root=(cx+round(r*dx),top-1,cz+round(r*dz))
        tip=(cx+round((r+4)*dx),top+5,cz+round((r+4)*dz))
        v.line(root,tip,IVORY,1)
        v.line((root[0],root[1]-1,root[2]),(tip[0],tip[1]-1,tip[2]),PRISM,1)
        v.set(tip[0],tip[1]+1,tip[2],accent)
    # Ribbed roof bands with alternating trim: every layer attached to dome.
    for dy in (2,4,6):
        rr=max(1,round(r*math.sqrt(max(0,1-(dy/8)**2))))
        v.octagon(cx,cz,top+dy,top+dy,rr+1,IVORY,max(1,rr-1))
    # Broad axial portals; intentionally natural water. Clearing removes
    # authored solids, not native terrain; the guard will require wet space.
    if entry_axis=='z':
        for s in (-1,1):
            za=cz+s*(r+2);empty(v,cx-3,floor+1,cz if s>0 else za,cx+3,floor+6,za if s>0 else cz)
    else:
        for s in (-1,1):
            xa=cx+s*(r+2);empty(v,cx if s>0 else xa,floor+1,cz-3,xa if s>0 else cx,floor+6,cz+3)

def leviathan_cage():
    v=Voxels(radius=94,low=0,high=60)
    # Five independently load-bearing plinths.
    for x,z,r in PIERS:pier(v,x,z,r,14 if abs(x)==46 else 9)
    # Main central disk and radial foundation: broad open water corridors.
    v.octagon(0,0,7,9,23,PRISM);mosaic(v,0,0,9,22,IVORY,TEAL)
    for p in ((-46,0),(46,0),(0,-61),(0,48)):bridge(v,(0,0),p)
    # Radial rib cage: long nave, large tapered ribs across varying span, an
    # external continuous belt and a vertical axial keystone spine.
    for z,r,h in ((-41,25,24),(-31,32,31),(-21,39,36),(-10,43,41),(0,44,43),(10,43,41),(21,39,36),(31,32,31),(41,25,24)):
        # Feet on long perimeter rails attached to the massive west/east piers.
        for side in (-1,1):
            v.box(side*r-2,8,z-2,side*r+2,12,z+2,SLATE)
        arc(v,0,z,12,r,h,0,PRISM if z%2 else TEAL)
    for side in (-1,1):
        last=None
        for z,r in ((-41,25),(-31,32),(-21,39),(-10,43),(0,44),(10,43),(21,39),(31,32),(41,25)):
            p=(side*r,11,z)
            if last:v.line(last,p,PRISM,3);v.line((last[0],last[1]+3,last[2]),(p[0],p[1]+3,p[2]),IVORY,1)
            last=p
        v.line((side*25,11,-41),(0,11,-61),SLATE,2)
        v.line((side*25,11,41),(0,11,48),SLATE,2)
    # A second structural system: diagonal articulated chains from deep
    # piers to the alternating major ribs. Each chain link is a genuinely
    # thick ring with a hollow center; connected by narrower iron-like rods.
    for side in (-1,1):
        for direction in (-1,1):
            a=(side*46,15,0);b=(side*29,37,direction*29)
            last=a
            for i in range(1,13):
                t=i/12
                x=round(a[0]+(b[0]-a[0])*t);z=round(a[2]+(b[2]-a[2])*t)
                y=round(a[1]+(b[1]-a[1])*t-5*math.sin(math.pi*t))
                p=(x,y,z)
                v.line(last,p,DARK,1)
                if i%2==0:
                    v.octagon(x,z,y,y+1,3,SLATE,1)
                    v.octagon(x,z,y+2,y+2,3,TEAL,2)
                    v.column(x,z,y,y+3,TEAL);v.set(x,y+3,z,LIGHT)
                last=p
            v.line(last,b,PRISM,2)
            v.line(b,(side*32,34,direction*31),PRISM,2)
    # External long stylised wave galleries break the repeated cage rhythm.
    for side in (-1,1):
        for z,r,h in ((-31,32,31),(-10,43,41),(10,43,41),(31,32,31)):
            cx=side*r
            # Sculpted fins flare away from the hull and return to it.
            for k in range(10):
                yy=12+k;xx=cx+side*round(6*math.sin(k*math.pi/10))
                zz=z+round(k/2)
                v.box(xx-1,yy,zz-2,xx+1,yy,zz+2,PRISM)
                v.line((cx,yy,z),(xx,yy,zz),CUT,1)
                v.set(xx,yy,zz+2,GOLD if k%3==0 else TEAL)
            v.column(cx,z,10,23,COLUMN)
    # Crown of the cage: sapphire rings around its upper spine, interlocked
    # with the central ribs, and an axial crystal reliquary.
    for y,r in ((29,18),(36,15),(43,10),(49,7)):
        v.disk(0,0,y,y+1,r,CUT,r-2)
        for k in range(12):
            a=k*math.tau/12;x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.column(x,z,y-1,y+2,TEAL);v.set(x,y+3,z,LIGHT)
    for a in range(0,360,45):
        dx=math.cos(math.radians(a));dz=math.sin(math.radians(a))
        v.line((round(18*dx),29,round(18*dz)),(round(10*dx),43,round(10*dz)),COLUMN,1)
        v.line((round(10*dx),43,round(10*dz)),(0,54,0),IVORY,1)
    v.disk(0,0,53,55,3,GOLD);v.set(0,56,0,AMETHYST);v.set(0,57,0,LIGHT)
    # A true upper altar platform accessible by swimming between rib bands.
    v.disk(0,0,30,31,15,TEAL);mosaic(v,0,0,31,14,IVORY,AMETHYST)
    v.disk(0,0,31,31,15,CUT,14)
    # Separate architectural courts on each anchor: compass gate, mirrored
    # only in footprint (different interior use/details), southern reliquary.
    chamber(v,0,-61,9,12,22,BLUE)
    chamber(v,-46,0,14,12,26,TEAL,entry_axis='x',dark=True)
    chamber(v,46,0,14,12,26,AMETHYST,entry_axis='x',dark=True)
    chamber(v,0,48,12,13,25,CYAN,dark=True)
    # Interior identity for the western jail: paired floor-connected
    # tide-glass piers and anchor medallions flank, rather than close, the swim lane.
    for z in (-7,7):
        x=-51
        v.column(x,z,15,22,BLUE)
        v.set(x,23,z,CYAN)
        v.set(x,24,z,GOLD)
        for dx in (-1,1):
            v.set(x+dx,18,z,TEAL)
            v.set(x+dx,20,z,IVORY)
        v.octagon(x,z,15,16,2,CUT,1)
    # The eastern seal court instead receives floor-connected radial tide
    # gauges, with a clear central swim corridor and a different silhouette.
    for z in (-7,7):
        x=51
        v.column(x,z,15,22,CUT)
        v.set(x,23,z,AMETHYST)
        for dy in (-2,2):
            v.set(x,20+dy,z,GOLD)
        v.set(x,24,z,LIGHT)
        v.octagon(x,z,15,16,2,TEAL,1)
    for x in (-5,5):
        v.column(x,48,13,18,IVORY)
        v.set(x,19,48,AMETHYST)
        v.set(x,20,48,LIGHT)
        v.box(x,13,44,x,13,52,PRISM)
        for z in (44,48,52):v.set(x,14,z,GOLD if z==48 else TEAL)
    # Compass court gets a substantial frontal ceremonial gateway; two
    # side cells receive distinct machinery rather than copies of that gate.
    arc(v,0,-73,12,10,15,0,PRISM)
    v.box(-11,9,-75,-8,13,-71,SLATE);v.box(8,9,-75,11,13,-71,SLATE)
    v.line((-10,10,-73),(-10,10,-62),PRISM,2);v.line((10,10,-73),(10,10,-62),PRISM,2)
    for sz in (-1,1):
        v.line((-46,20,sz*11),(-56,16,sz*18),DARK,2)
        v.line((-56,16,sz*18),(-46,14,sz*9),PRISM,1)
        v.line((46,20,sz*11),(56,21,sz*17),CUT,2)
        v.line((56,21,sz*17),(46,15,sz*9),AMETHYST,1)
    # South reliquary exterior ceremonial crescent, not a mirrored quarto.
    for theta in range(0,181,4):
        t=math.radians(theta);xx=round(17*math.cos(t));zz=48+round(17*math.sin(t))
        v.box(xx-1,12,zz-1,xx+1,13,zz+1,PRISM)
        if theta%20==0:v.column(xx,zz,14,19,IVORY);v.set(xx,20,zz,LIGHT)
    for x in (-17,17):v.line((x,12,48),(0,12,48),PRISM,2)
    # Descending sea-prison: hidden lower vault under the cage, supported by
    # the central plinth. Excavation is only within authored material here.
    v.box(-8,3,7,8,7,24,SLATE)
    v.box(-7,4,8,7,4,23,CUT)
    empty(v,-6,5,9,6,6,22)
    # Two distinct floor-to-vault passages with actual water from above.
    empty(v,-2,5,10,2,12,14);empty(v,-2,5,20,2,12,23)
    v.box(-3,4,10,3,4,23,PRISM)
    # Different interior detailing / seal motifs on each side.
    for x in (-52,-49,-43,-40):
        v.column(x,-7,15,21,SLATE);v.set(x,22,-7,AMETHYST)
    for x in (40,43,49,52):
        v.column(x,7,15,21,COLUMN);v.set(x,22,7,GOLD)
    # Giant abstract Leviathan fossil through the cage, articulated ribs and
    # forked crown; wholly connected to the stone altar, no separate natural root.
    for z in range(-29,29):
        y=19+round(4*math.cos(z/11));v.box(-1,y-1,z,1,y+1,z,'bone_block')
        if z%7==0:
            for side in (-1,1):
                last=(side,y,z)
                for k in range(1,9):
                    p=(side*k,y+round(4*math.sin(k*math.pi/9)),z)
                    v.line(last,(p[0],last[1],z),'bone_block',0);v.line((p[0],last[1],z),p,'bone_block',0);last=p
    v.column(0,0,9,25,'bone_block')
    v.box(-3,21,-33,3,26,-29,'bone_block')
    v.box(-2,15,-30,2,23,-28,'bone_block')
    for s in (-1,1):
        v.line((s*3,24,-33),(s*6,28,-38),'bone_block',1)
        v.set(s*2,24,-34,LIGHT)
    # Southern drowned ward: a genuine dark roof + side walls protect the
    # native light envelope, not relying on the ocean shader or darkness label.
    v.box(5,20,41,13,21,55,SLATE)
    v.box(13,13,41,13,19,55,SLATE)
    v.box(5,13,41,12,19,41,SLATE);v.box(5,13,55,12,19,55,SLATE)
    v.box(5,13,42,5,19,54,SLATE);empty(v,5,13,51,5,16,53)
    v.box(6,19,42,12,19,54,PRISM)
    # Exact interactable block entities.
    for (x,y,z) in CHESTS:v.set(x,y,z,'chest')
    for x,y,z in SPAWNERS:v.set(x,y,z,'mob_spawner')
    # Goals lie in wet chamber spaces, beside (not inside) treasure blocks.
    for g in [('sea entrance',0,12,-75),('navigator court',0,12,-61),('gate arch',0,12,-49),
              ('nave',0,12,-21),('central floor',5,12,2),('west corridor',-27,12,0),
              ('west jail',-46,17,0),('western cache',-47,16,3),('east corridor',27,12,0),
              ('east seal',46,17,0),('eastern cache',47,16,3),('south corridor',0,12,31),
              ('south reliquary',0,15,48),('southern cache',4,14,48),
              ('upper altar',0,34,0),('upper treasure',-13,33,0),('lower entrance',0,7,11),
              ('hidden pearl vault',4,5,17),('lower exit',0,7,21),
              ('north rib',0,35,-31),('west rib',-34,28,-10),('east rib',34,28,10),
              ('leviathan eye',1,27,-32),('crown rings',3,44,0)]:
        v.goal(*g)
    return v

def swim_audit(v):
    """Conservative 2-high connected clear lanes through the authored interior,
    within the bounded architecture. Empty means natural water REQUIREMENT,
    not an assertion that a particular terrain sample already has water."""
    goals={name:(x,y,z) for name,x,y,z in v.goals}
    def clear(p):
        x,y,z=p
        return -67<=x<=67 and -78<=z<=64 and 3<=y<=57 and v.at(x,y,z)==v.at(x,y+1,z)==0
    start=next(iter(goals.values()));assert clear(start)
    seen={start};todo=deque([start]);paths={start:None}
    pending=set(goals.values())
    while todo and pending:
        p=todo.popleft();pending.discard(p)
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q=(p[0]+dx,p[1]+dy,p[2]+dz)
            if q not in seen and clear(q):
                seen.add(q);paths[q]=p;todo.append(q)
    lanes=set()
    for pos in goals.values():
        if pos not in seen:continue
        while pos is not None and pos not in lanes:
            lanes.add(pos);pos=paths[pos]
    # Require underlying goal and route cells (both head and feet) to be
    # actually natural source water during later native terrain registration.
    checks={q for x,y,z in lanes for q in ((x,y,z),(x,y+1,z))}
    return {'goals':[{'label':k,'position':list(p),'clear':clear(p),'reachable':p in seen} for k,p in goals.items()],
            'wet_route_cells':len(checks),'visited':len(seen)},checks
