"""The Stormglass Orrery: volcanic observatory and clockwork cathedral.
A full-size walkable nave, four suspended belfries, two research wings,
interlocking gear galleries, a towering tilted telescope, and crypt labyrinth.
Original voxel architecture; the moving celestial mechanism is decorative
until a server gameplay controller is implemented.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_ashen_sky_observatory'
BRONZE='cut_copper';ORANGE='orange_stained_glass';RED='red_stained_glass';BLACK='polished_blackstone_bricks'
CHESTS={
    (-18,-8,18):('The Buried Clockmaker',[(4,'diamond_pickaxe',1),(13,'echo_shard',4),(22,'copper_ingot',12)]),
    (20,-8,-19):('Sealed Ember Vault',[(4,'diamond_sword',1),(13,'blaze_rod',3),(22,'gold_ingot',6)]),
    (-43,19,-18):('Cartographer of the Ashen Sky',[(4,'spyglass',1),(13,'paper',8),(22,'lapis_lazuli',5)]),
    (43,19,-18):('Alchemist of the Stormglass',[(4,'brewing_stand',1),(13,'amethyst_shard',6),(22,'gold_ingot',5)]),
    (17,45,-36):('The Great Meridian',[(4,'clock',1),(13,'ender_pearl',3),(22,'diamond',2)]),
    (-17,45,22):('The Constellation Key',[(4,'bow',1),(13,'echo_shard',5),(22,'emerald',7)])
}
SPAWNERS={(-21,-8,9):'minecraft:skeleton',(20,-8,-10):'minecraft:stray'}

def gear(v,cx,cy,cz,r,depth=2,phase=0):
    """Thick toothed metal rim, stepped rim inlay, 8 tapered spokes and a hub."""
    for z in range(cz-depth,cz+depth+1):
        for dy in range(-r-3,r+4):
            for dx in range(-r-3,r+4):
                d=math.hypot(dx,dy);a=math.atan2(dy,dx)
                tooth=math.cos((a+phase)*18)>0.20
                if r-4<=d<=r or (r<d<=r+2.6 and tooth):
                    m=BRONZE if abs(z-cz)<depth else (GOLD if d>r-1 else BLACK)
                    v.set(cx+dx,cy+dy,z,m)
                elif d<4.2:v.set(cx+dx,cy+dy,z,GOLD if d<2 else BLACK)
                elif d<r-2 and abs(math.sin((a+phase)*4))*d<2.8:
                    v.set(cx+dx,cy+dy,z,BRONZE if abs(z-cz)<depth else GOLD)
                if z==cz+depth and r-3.1<d<r-1.6 and math.cos((a+phase)*18)<-.77:
                    v.set(cx+dx,cy+dy,z,LIGHT)

def telescope(v):
    # A true hollow angled bore and deep lens face, not a tower of disks.
    # Axis rises 3/5 toward the north; cross-section perpendicular in yz.
    # Raster signed distances to avoid disconnected diagonal voxel segments.
    norm=math.sqrt(34);uy,uz=3/norm,-5/norm;vy,vz=5/norm,3/norm
    for z in range(-73,35):
        for y in range(44,119):
            dy=y-64;dz=z-15;t=dy*uy+dz*uz
            if t < -15 or t>88:continue
            pp=dy*vy+dz*vz
            rad=6 if t<15 else 8 if t<50 else 11 if t<68 else 15
            # Exact colored optical front, concentric bevels and lens grid.
            for x in range(-rad-2,rad+3):
                d=math.hypot(x,pp)
                if d>rad+1:continue
                collar=any(abs(t-k)<1.9 for k in (-13,13,35,51,67,84))
                if d>=rad-2.6:
                    m=(GOLD if collar else BRONZE if int(t//9)%2==0 else BLACK)
                    if abs(x)<1.1 and d>=rad-1.3:m=IVORY
                    v.set(x,y,z,m)
                elif t>83.5:
                    if d<rad-3:
                        m=CYAN if d>7 else ICE if d>4 else LIGHT
                        if abs(x)<.8 or abs(pp)<.8:m=IVORY
                        v.set(x,y,z,m)
                elif -14<t<83:v.set(x,y,z,AIR)

def radial_window(v,x,z,base,front=True):
    # Tall gothic stained-glass lancet with a recessed patterned surround.
    for y in range(base,base+17):
        half=3 if y<base+11 else max(0,3-(y-base-10)//2)
        for k in range(-half,half+1):
            m=ORANGE if abs(k)==half else RED if (y+k)%5==0 else PURPLE
            if front:v.set(x+k,y,z,m)
            else:v.set(x,y,z+k,m)
        for k in (-half-1,half+1):
            if front:v.set(x+k,y,z,CUT)
            else:v.set(x,y,z+k,CUT)

def observatory():
    v=Voxels(radius=82,low=-13,high=127)
    # Truncated octagonal rock podium, recessed plinth courses, broad front
    # court and true undercroft instead of a solid terraformed foundation.
    v.octagon(0,0,-12,-11,28,BLACK);v.octagon(0,0,-10,-1,31,SLATE)
    v.octagon(0,0,-9,-2,28,AIR)
    v.octagon(0,0,-1,0,42,BLACK);v.octagon(0,0,0,0,41,CUT,38)
    v.box(-11,-1,36,11,0,65,BLACK);v.box(-8,0,36,8,0,65,IVORY)
    for z in (43,48,55,59,63):
        v.box(-8,0,z,8,0,z,BRONZE)
        for x in (-10,10):pillar(v,x,z,1,7,COLUMN,GOLD);v.set(x,8,z,LIGHT)
    # Structural triangular ribs under the flaring platform, tied to the base.
    for sx in (-1,1):
        for sz in (-1,1):
            for k in range(0,17):
                xx=sx*(25+k);zz=sz*(10+k)
                yy=-10+round(9*k/16)
                v.box(xx-1,yy,zz-1,xx+1,0,zz+1,BLACK if k%4 else CUT)
    # Cathedralesque 100-block long nave; paired pointed masonry arches,
    # recessed windows, fluted columns, decorated aisle floors and ribs.
    v.box(-22,0,-47,22,0,44,SLATE)
    v.box(-6,0,-47,6,0,44,CUT)
    for z in range(-42,45,9):
        v.box(-6,0,z,6,0,z,BRONZE)
        for x in (-21,-12,12,21):
            pillar(v,x,z,1,33,COLUMN,BLACK)
            v.set(x,34,z,LIGHT)
        arch(v,0,1,z,11,32,1,IVORY,BRONZE)
        for sx in (-1,1):
            # Layered flying buttress, open below; rib catches the roof thrust.
            for n in range(0,18):
                x=sx*(21+n);yy=31-round(20*(n/17)**1.45)
                v.box(x-1,yy-1,z-1,x+1,yy+1,z+1,CUT)
                v.set(x,yy+2,z,BRONZE)
            v.box(sx*37-2,0,z-2,sx*37+2,11,z+2,BLACK)
            v.box(sx*37-3,11,z-3,sx*37+3,12,z+3,CUT)
            finial(v,sx*37,z,13,AMETHYST)
    for sx in (-1,1):
        x=sx*22;v.box(x,1,-46,x,31,43,BLACK)
        for z in range(-37,39,9):radial_window(v,x,z,10,False)
        for y in (1,5,23,31):v.box(x, y,-47,x,y,44,BRONZE if y==23 else CUT)
    for z in (-47,44):
        v.box(-22,1,z,22,33,z,BLACK)
        for x in (-15,15):radial_window(v,x,z,8)
        arch(v,0,1,z,7,18,2,IVORY,BRONZE)
        # 17-block rosette, split into radial colored panels.
        for dy in range(-9,10):
            for x in range(-9,10):
                d=math.hypot(x,dy);a=math.atan2(dy,x)
                if d<=9:
                    m=CUT if d>7.5 or abs(math.sin(4*a))*d<.72 else ORANGE if d>4 else PURPLE if d>1 else LIGHT
                    v.set(x,25+dy,z,m)
    # The roof parts around the observatory: a ribbed Gothic silhouette,
    # narrow side galleries and a broad open meridian deck.
    for dy in range(0,15):
        r=21-dy
        for sx in (-1,1):
            x=sx*r;v.box(x-1,33+dy,-47,x+1,33+dy,44,BLACK if dy%4 else BRONZE)
    v.box(-7,46,-47,7,46,44,SLATE)
    for z in range(-45,45,9):
        for sx in (-1,1):v.box(sx*8-1,44,z-1,sx*8+1,46,z+1,GOLD)
    # Side wings are suspended instrument galleries. Broad arches and
    # actual stairs make their interior platforms reachable.
    for sx in (-1,1):
        cx=sx*43
        v.box(cx-17,16,-32,cx+17,18,6,BLACK)
        v.box(cx-16,18,-31,cx+16,18,5,IVORY)
        for z in (-30,4):
            for x in range(cx-14,cx+15,7):pillar(v,x,z,19,33,COLUMN,BRONZE)
            v.box(cx-16,19,z,cx+16,29,z,BLACK)
            for x in range(cx-12,cx+13,8):radial_window(v,x,z,21)
            v.box(cx-17,33,z-1,cx+17,34,z+1,CUT)
        for x in (cx-16,cx+16):
            v.box(x,19,-30,x,33,4,BLACK)
            for z in (-21,-11,-1):radial_window(v,x,z,21,False)
        for dy in range(0,12):
            width=max(4,17-dy)
            for s in (-1,1):v.box(cx+s*width-1,34+dy,-32,cx+s*width+1,34+dy,6,BRONZE if dy%3 else CUT)
        v.box(cx-6,45,-32,cx+6,45,6,BLACK)
        for z in (-29,-10,5):
            v.box(cx-16,17,z-1,cx+16,17,z+1,GOLD)
            # Deep stone supporting strut down into the central plinth.
            v.line((sx*25,-2,z),(cx,15,z),BLACK,2)
            v.line((sx*26,0,z),(cx,17,z),CUT,1)
        # Usable central aisle and shelves; leave the east-west arterial opening.
        for x in (cx-11,cx+11):
            v.box(x-1,19,-25,x+1,22,-23,BOOK)
            v.box(x-1,19,-13,x+1,22,-11,BOOK)
            v.box(x-2,19,-5,x+2,19,-2,WOOD)
        v.box(cx-4,19,-26,cx+4,19,-24,BRONZE)
        v.box(cx-3,20,-25,cx+3,20,-25,AMETHYST)
        # Side stair rises along the length of the cathedral, integrated into
        # its flying buttress arcade; landing meets the galley through bridge.
        x=sx*27
        supported_stair(v,x,35,x,10,0,18,5,CUT)
        for z in range(10,36):v.column(x+sx*2,z,-1,round(18*(35-z)/25)-1,BLACK)
        v.box(min(x,cx),17,-3,max(x,cx),18,10,BLACK)
        v.box(min(x,cx),18,-1,max(x,cx),18,7,CUT)
        v.box(min(x,cx),19,-1,max(x,cx),22,7,AIR)
        v.box(x-3,-1,35,x+3,0,42,IVORY)
        v.box(-28,0,38,28,0,43,CUT)
        # Glazed entrance and side access to the metal-frame observation ledge.
        v.box(cx-3,19,4,cx+3,25,7,AIR)
        v.box(cx-7,18,5,cx+7,18,11,CUT)
        v.box(cx-7,19,11,cx+7,19,11,BRONZE)
    # Open meridian deck at y44: accessible from a two-stage internal staircase.
    v.box(-21,43,-42,21,44,29,BLACK);v.box(-19,44,-40,19,44,27,IVORY)
    v.box(-9,44,-42,9,44,29,CUT)
    for x in (-20,20):
        v.box(x,45,-42,x,45,29,BRONZE)
        for z in range(-40,30,7):pillar(v,x,z,45,49,COLUMN,GOLD)
    # Two runs with a 90 degree turn, explicit air on actual staircase routes.
    supported_stair(v,-8,37,-8,10,0,22,5,CUT)
    v.box(-10,22,6,10,22,10,IVORY);v.box(-10,23,6,10,26,10,AIR)
    supported_stair(v,8,10,8,-20,22,44,5,CUT)
    v.box(5,44,-24,11,44,-19,IVORY);v.box(5,45,-24,11,48,-19,AIR)
    # Pair of immense exposed interlocked clockwork gears. Toothed disks
    # are anchored on colossal stone yokes, axles through all four planes.
    for z in (-9,13):
        for cx,cy,r in ((-16,67,17),(15,77,14)):
            v.box(cx-4,44,z-3,cx+4,cy,z+3,BLACK)
            v.box(cx-5,46,z-4,cx+5,48,z+4,CUT)
            v.line((cx-10,46,z),(cx,cy-5,z),BRONZE,2)
            v.line((cx+10,46,z),(cx,cy-5,z),BRONZE,2)
            gear(v,cx,cy,z,r,2,.07 if cx>0 else 0)
    # Axles, transmission bridge, tilted 100-block observatory telescope.
    v.box(-18,65,-13,-14,69,17,BLACK)
    v.box(13,75,-13,17,79,17,BLACK)
    for z in (-15,5,23):
        v.box(-7,45,z-3,7,53,z+3,BLACK)
        arch(v,0,45,z,5,9,2,IVORY,BRONZE)
        v.box(-4,54,z-2,4,62,z+2,BLACK)
    telescope(v)
    v.box(-1,54,25,1,55,26,CUT)
    # Four slender monumental belfries with tiered spires and copper ribs.
    for sx in (-1,1):
        for sz in (-1,1):
            cx,cz=sx*29,sz*44
            v.octagon(cx,cz,0,2,8,BLACK)
            v.octagon(cx,cz,3,44,7,BLACK,5)
            v.octagon(cx,cz,3,43,5,AIR)
            for y in (7,19,33,44):v.octagon(cx,cz,y,y,8,CUT,6)
            for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
                for y in (11,23,35):
                    if dx:radial_window(v,cx+dx,cz,y-4,False)
                    else:radial_window(v,cx,cz+dz,y-4)
            for y in range(45,69):
                r=max(1,round(9*(1-(y-45)/24)**.68))
                v.octagon(cx,cz,y,y,r,BRONZE if y%4 else CUT,max(0,r-2))
            finial(v,cx,cz,69,AMETHYST)
            # Cathedral end wall and narrow elevated bridge support each belfry.
            v.box(min(cx,sx*19),0,cz-3,max(cx,sx*19),2,cz+3,BLACK)
            v.line((sx*20,30,cz),(cx,41,cz),CUT,1)
    # Deep carved ornament on the two wing facades. Stone panels have
    # actual projecting frames and sill brackets, rather than painted stripes.
    for sx in (-1,1):
        cx=sx*43;x=cx+sx*16
        for z in (-25,-15,-5):
            for dz in (-3,3):
                v.column(x+sx,z+dz,20,32,COLUMN)
                v.box(x,20,z+dz-1,x+sx,20,z+dz+1,BRONZE)
                v.box(x,32,z+dz-1,x+sx,33,z+dz+1,CUT)
            for y in range(22,31):
                half=max(1,3-(y-26)//2) if y>26 else 3
                for d in (-half,half):v.set(x+sx,y,z+d,CUT)
            v.box(x,19,z-4,x+sx*2,19,z+4,BRONZE)
            for dz in (-2,2):v.column(x+sx,z+dz,17,18,CUT)
        # Roof parapet, suspended platform and a bridge to the central deck.
        v.box(cx-11,45,-28,cx+11,46,0,BLACK)
        v.box(cx-10,46,-27,cx+10,46,-1,CUT)
        v.box(cx-9,46,-26,cx+9,46,-2,SLATE)
        for z in (-27,-1):
            v.box(cx-10,47,z,cx+10,47,z,BRONZE)
            for xx in range(cx-9,cx+10,4):v.column(xx,z,47,49,COLUMN);v.set(xx,50,z,LIGHT)
        for xx in (cx-10,cx+10):
            v.box(xx,47,-27,xx,47,-1,BRONZE)
            for z in (-26,-19,-14,-9,-4):v.column(xx,z,47,49,COLUMN);v.set(xx,50,z,LIGHT)
        supported_stair(v,sx*15,-22,cx,-22,44,46,5,CUT)
        for t in range(19,abs(cx)-5,3):
            xx=sx*t;y=44+round(2*(t-15)/28)
            for z in (-25,-19):v.box(xx-1,y-2,z,xx+1,y,z,BLACK)
        v.box(cx-3,47,-25,cx+3,50,-19,AIR)
        # Relieve the minor arch below the deck, and crown the buttress.
        for z in (-25,-15,-5):
            v.line((cx+sx*13,34,z),(cx+sx*9,45,z),CUT,1)
    # A true asymmetry: west rooftop celestial orrery with a sphere inside
    # three intersecting static rings; east rooftop herbarium with an
    # open stained-glass ribbed canopy above the planted alchemy court.
    cx=-43;cz=-11;cy=62;r=10
    v.box(cx-3,47,cz-3,cx+3,50,cz+3,BLACK)
    v.column(cx,cz,51,cy,GOLD)
    for dx in range(-12,13):
        for dy in range(-12,13):
            for dz in range(-12,13):
                d=math.sqrt(dx*dx+dy*dy+dz*dz)
                if d<=3.4:
                    v.set(cx+dx,cy+dy,cz+dz,LIGHT if d<2 else AMETHYST)
                elif abs(d-r)<1.1 and (abs(dz)<1.1 or abs(dx)<1.1 or abs(dy+dz*.6)<1.4):
                    v.set(cx+dx,cy+dy,cz+dz,GOLD if d>r else BRONZE)
    v.line((cx,50,cz),(cx,cy-10,cz),CUT,1)
    for dx,dz in ((8,0),(-8,0),(0,8),(0,-8)):
        v.column(cx+dx,cz+dz,47,51,BLACK)
        v.line((cx+dx,51,cz+dz),(cx+round(dx*.65),cy-7,cz+round(dz*.65)),BRONZE,1)
        v.set(cx+dx,52,cz+dz,LIGHT)
    # Eastern greenhouse: open path, terraced beds and a glass barrel vault.
    cx=43
    for z in (-15,-7):
        for xx in (cx-7,cx+7):
            v.box(xx-2,47,z-2,xx+2,47,z+2,BRONZE)
            v.box(xx-1,48,z-1,xx+1,48,z+1,GARDEN)
            v.column(xx,z,49,51,LOG);v.disk(xx,z,52,53,2,LEAF2)
    for z in range(-19,0,6):
        for x in range(-10,11):
            yy=49+round(10*math.sqrt(max(0,1-(x/10)**2)))
            v.box(cx+x,yy-1,z,cx+x,yy+1,z,CUT)
            if abs(x)<10:
                for zz in range(z,min(-1,z+5)+1):v.set(cx+x,yy,zz,ICE if x%3 else CYAN)
            else:v.column(cx+x,z,47,49,COLUMN)
        v.set(cx,60,z,LIGHT);v.set(cx,61,z,AMETHYST)
    # Front transverse promenade, with a proper arcade bored through each
    # belfry base. Both research stairs have explicit support and headroom.
    v.box(-29,-1,50,29,0,54,BLACK)
    v.box(-28,0,51,28,0,53,IVORY)
    v.box(-28,1,51,28,3,53,AIR)
    for sx in (-1,1):
        x=sx*27
        v.box(x-2,-1,35,x+2,0,53,BLACK)
        v.box(x-1,0,35,x+1,0,53,IVORY)
        v.box(x-1,1,35,x+1,4,53,AIR)
        for z in (49,44,39):
            for xx in (x-2,x+2):v.column(xx,z,1,5,COLUMN)
    # Undercroft and inhabited vault: two actual routes around sealed
    # partitions, a lower guarded reliquary and a secret side treasury.
    v.box(-25,-9,-24,25,-9,24,BLACK)
    v.box(-24,-8,-23,24,-2,23,AIR)
    for z in (-23,-8,8,23):
        v.box(-24,-8,z,24,-2,z,SLATE)
        for x in (-17,0,17):
            v.box(x-2,-8,z,x+2,-4,z,AIR)
            v.box(x-3,-3,z,x+3,-2,z,CUT)
    for x in (-24,-8,8,24):
        v.box(x,-8,-23,x,-2,23,BLACK)
        for z in (-18,0,18):v.box(x,-8,z-2,x,-5,z+2,AIR)
    # Concealed dogleg through the west panel, not a fake painted door.
    v.box(-23,-8,14,-20,-5,18,AIR);v.box(-20,-8,17,-17,-5,18,AIR)
    for x,z in ((-18,18),(20,-19),(-21,9),(20,-10)):
        v.box(x-1,-9,z-1,x+1,-9,z+1,BRONZE)
    for x,z in ((-18,14),(20,-16),(-18,-4),(18,4),(0,-18),(0,18)):
        v.set(x,-2,z,LIGHT)
    # Native walkable descent through the south end of the podium.
    v.box(-7,-9,23,7,-9,31,BLACK);v.box(-6,-8,23,6,-5,31,AIR)
    supported_stair(v,0,42,0,23,0,-9,5,IVORY)
    v.box(-3,-8,19,3,-5,25,AIR)
    # Preserve headroom at the separate nave entrance and stair intersections.
    v.box(-4,1,44,4,6,48,AIR)
    v.box(-4,1,49,4,3,65,AIR)
    # The stair cuts through one copper decorative band; remove its isolated remnant.
    v.set(-9,23,14,AIR)
    # Clockmakers' monumental entrance: stepped arch archivolts with
    # carved keystone, and a raised brass zodiac relief on the rosette.
    for depth in (1,2,3):
        z=44+depth
        for x in range(-10,11):
            rise=round(14*math.sqrt(max(0,1-(x/10)**2)))
            v.box(x,9+rise,z,x,11+rise,z,IVORY if depth==1 else BRONZE if depth==2 else CUT)
        for side in (-1,1):
            v.box(side*10,1,z,side*10,11,z,COLUMN)
            v.box(side*10-1,4,z,side*10+1,5,z,GOLD)
    for k in range(12):
        t=k*math.tau/12
        x=round(8*math.cos(t));y=25+round(8*math.sin(t))
        v.box(x,y,45,x,y,46,GOLD)
        v.set(x,y,47,AMETHYST if k%3 else LIGHT)
    for side in (-1,1):
        x=side*17
        v.box(x-2,1,45,x+2,3,47,BLACK)
        v.box(x-1,4,45,x+1,17,47,COLUMN)
        for y in (5,11,17):v.box(x-2,y,45,x+2,y,47,CUT)
        v.box(x-2,18,45,x+2,19,47,BRONZE)
        v.box(x-1,20,45,x+1,22,47,BLACK);v.set(x,23,46,GOLD)
    # Distinct research furniture on the two galleries: west astronomical
    # instrument wall and east alchemist's terraced workbench. Keep central
    # routes and all existing relic/actor coordinates unobstructed.
    for z in (-27,-24):
        v.box(-56,19,z,-54,19,z+1,BOOK);v.set(-55,20,z,LIGHT)
        v.box(54,19,z,56,19,z+1,CUT);v.set(55,20,z,AMETHYST)
    v.box(-53,19,-29,-48,19,-28,WOOD)
    v.box(-51,20,-29,-50,21,-29,GOLD)
    v.box(48,19,-29,53,19,-28,BRONZE)
    v.set(49,20,-29,CYAN);v.set(52,20,-29,AMETHYST)
    # All loot and guard positions are actual native actor intents.
    for x,y,z in CHESTS:
        v.set(x,y-1,z,GOLD);v.set(x,y,z,'chest')
    for x,y,z in SPAWNERS:
        v.set(x,y-1,z,BLACK);v.set(x,y,z,'mob_spawner')
    for goal in [('southern processional court',0,1,62),('nave entrance',0,1,46),
        ('central nave',4,1,2),('west crypt stair',0,-8,22),('hidden clockmaker',-18,-8,17),
        ('guarded ember vault',20,-8,-18),('west research stair',-27,19,10),
        ('west archive',-43,19,-17),('east research stair',27,19,10),
        ('east alchemy gallery',43,19,-17),('first gear landing',0,23,8),
        ('meridian deck',8,45,-20),('great meridian cache',17,45,-35),
        ('constellation key',-17,45,21),('telescope foot',-14,45,-25),('orrery terrace',-43,47,-22),('herbarium terrace',43,47,-22)]:
        v.goal(*goal)
    return v
