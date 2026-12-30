"""Boreal Crown: giant glacial heart suspended over a labyrinth-city,
with walkable tiered terraces, radial gateways and a buried challenge vault.
Original authored voxel geometry; no animated magic or encounter claim.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_snow_labyrinth'
FROST='packed_ice';DEEP='blue_ice';WHITE='calcite';SILVER='iron_block';CRYSTAL='amethyst_block'
CHESTS={
 (-26,-12,-25):('The Exiled Frostwright',[(4,'diamond_pickaxe',1),(13,'packed_ice',16),(22,'echo_shard',4)]),
 (26,-12,-25):('Winter Kings Secret',[(4,'diamond_helmet',1),(13,'gold_ingot',8),(22,'diamond',2)]),
 (-42,1,-17):('Keeper of the Frozen Gardens',[(4,'enchanted_book',1),(13,'amethyst_shard',5),(22,'emerald',6)]),
 (42,1,-17):('The White Sentinel',[(4,'diamond_sword',1),(13,'ice',12),(22,'gold_ingot',4)]),
 (-19,21,0):('Aurora Chamber',[(4,'spyglass',1),(13,'quartz',12),(22,'lapis_lazuli',8)]),
 (19,21,0):('The Heart of the Winter Crown',[(4,'bow',1),(13,'echo_shard',6),(22,'diamond',3)]),
}
SPAWNER=(-15,-12,16)
TRIAL=(15,-12,16)
VAULT=(23,-12,9)

def facet(v,cx,cy,cz,height,r,material=FROST):
    """Octahedral crystal with explicit caustic ribs and flat inward faces."""
    for dy in range(-height,height+1):
        radius=max(0,round(r*(1-abs(dy)/height)))
        v.octagon(cx,cz,cy+dy,cy+dy,radius,material)
        if radius>1:
            v.octagon(cx,cz,cy+dy,cy+dy,radius,ICE,max(1,radius-1))
            for dx,dz in ((radius,0),(-radius,0),(0,radius),(0,-radius)):
                v.set(cx+dx,cy+dy,cz+dz,LIGHT if dy%7==0 else WHITE)

def winter_spire(v,cx,cz,base,height,r):
    # A chamfered streaked quartz/ice tower with a vaulted lower porch.
    roof=base+height
    v.octagon(cx,cz,base-1,base,r+2,DARK)
    for y in range(base+1,roof+1):
        t=(y-base)/height
        rr=max(1,round(r*(1-t)**.60))
        v.octagon(cx,cz,y,y,rr,IVORY,max(0,rr-2))
        if rr>3:
            v.octagon(cx,cz,y,y,rr-2,AIR)
            if y%6 in (2,3,4):
                for dx,dz in ((rr,0),(-rr,0),(0,rr),(0,-rr)):v.set(cx+dx,y,cz+dz,ICE)
            if y%7==0:v.octagon(cx,cz,y,y,rr+1,DEEP,rr)
        if y%11==0 and rr>2:
            for sx in (-1,1):
                for sz in (-1,1):v.box(cx+sx*(rr//2)-1,y,cz+sz*(rr//2)-1,cx+sx*(rr//2)+1,y+1,cz+sz*(rr//2)+1,CUT)
    v.set(cx,roof+1,cz,LIGHT);v.set(cx,roof+2,cz,SILVER)

def boreal_crown():
    v=Voxels(radius=94,low=-19,high=113)
    # Faceted foundation contains a subterranean palace, not a solid cube.
    v.octagon(0,0,-15,-14,40,DARK)
    v.octagon(0,0,-13,-2,40,SLATE,37)
    v.octagon(0,0,-13,-2,37,AIR)
    v.octagon(0,0,-1,0,45,CUT)
    v.octagon(0,0,0,0,44,IVORY,39)
    mosaic(v,0,0,0,34,IVORY,DEEP)
    # Massive forecourt and stepped carved entrance with paired tall spires.
    v.box(-15,-1,40,15,0,69,DARK)
    v.box(-13,0,40,13,0,67,IVORY)
    for z in range(44,68,6):
        v.box(-13,0,z,13,0,z,DEEP)
        for x in (-14,14):
            pillar(v,x,z,1,7,COLUMN,SILVER);v.set(x,8,z,LIGHT)
    for x in (-22,22):
        winter_spire(v,x,42,0,62,10)
        v.box(x-4,1,34,x+4,7,43,AIR)
    for z in (38,45):
        arch(v,0,1,z,10,26,2,IVORY,DEEP)
        for x in (-13,13):
            v.box(x-2,1,z-2,x+2,24,z+2,CUT)
            finial(v,x,z,25,DEEP)
    # Double tier open ring of ninety-block diameter: alternating halls,
    # window walls and wide cardinal gaps for a continuous circulation loop.
    for y in (0,20):
        v.octagon(0,0,y,y,40,IVORY,29)
        v.octagon(0,0,y,y,41,DEEP,39)
    for k in range(16):
        a=k*math.tau/16;x=round(37*math.cos(a));z=round(37*math.sin(a))
        pillar(v,x,z,1,19,COLUMN,DEEP)
        pillar(v,x,z,21,39,COLUMN,DEEP);v.set(x,40,z,LIGHT)
        if k%2:
            # Tall inward flying buttresses carry a crown of glass and stone.
            v.line((x,39,z),(round(x*.67),55,round(z*.67)),IVORY,1)
            v.line((x,40,z),(round(x*.67),56,round(z*.67)),DEEP,1)
        else:
            v.box(x-2,19,z-2,x+2,21,z+2,SILVER)
            finial(v,x,z,41,CRYSTAL)
    # Sculpted two-tier open arcade: 16 chordal pointed arches on both
    # levels, deep alternating voussoirs, carved bases and a suspended lamp.
    # Ring facets are individually supported by the exact pillars.
    points=[(round(37*math.cos(k*math.tau/16)),round(37*math.sin(k*math.tau/16))) for k in range(16)]
    for k,(x,z) in enumerate(points):
        ex,ez=points[(k+1)%16]
        for base in (1,21):
            for t in range(19):
                f=t/18;xx=round(x+(ex-x)*f);zz=round(z+(ez-z)*f)
                yy=base+6+round(10*(1-abs(2*f-1))**.75)
                v.box(xx-1,yy-1,zz-1,xx+1,yy+1,zz+1,CUT)
                v.set(xx,yy+2,zz,DEEP if t%3==0 else IVORY)
            xx=round((x+ex)/2);zz=round((z+ez)/2)
            v.column(xx,zz,base+12,base+15,SILVER);v.set(xx,base+11,zz,LIGHT)
            for yy in (base+4,base+11):
                v.box(x-1,yy,z-1,x+1,yy,z+1,DEEP)
            # Raised fluted gallery capitals, not flat supporting posts.
            for yy,r in ((base+16,1),(base+17,2),(base+18,2)):
                v.box(x-r,yy,z-r,x+r,yy,z+r,IVORY if yy%2 else DEEP)
    # Balustrades with carved diamond inserts and alternating gold/ice tips.
    for k,(x,z) in enumerate(circle_points(0,0,40)):
        if abs(x)<=6 or abs(z)<=6:continue
        v.set(x,21,z,DEEP if k%4 else SILVER)
        if k%4==0:v.set(x,22,z,LIGHT)
    # Staggered snow-ice crown, eight enormous crystalline blades and a
    # radial upper circlet. All blades are rooted in the ring at y=40.
    v.octagon(0,0,39,41,38,IVORY,35)
    v.octagon(0,0,41,41,39,DEEP,36)
    for k in range(8):
        a=(k+.5)*math.tau/8;x=round(34*math.cos(a));z=round(34*math.sin(a))
        for y in range(41,81+(k%2)*8):
            t=(y-41)/(40+(k%2)*8);xx=round(x*(1-.18*t));zz=round(z*(1-.18*t))
            r=max(0,round(6*(1-t)**.75))
            v.octagon(xx,zz,y,y,r,IVORY)
            if r>=2:v.octagon(xx,zz,y,y,r,ICE,r-1)
            v.set(xx,y,zz,LIGHT if y%9==0 else DEEP)
        v.line((x,40,z),(round(x*.91),61,round(z*.91)),SILVER,1)
    # Central suspended magical heart: crystal suspended on a sculptural
    # dais, a true spherical cage of two inclined rings, not a plain tower.
    v.disk(0,0,0,0,15,DARK);mosaic(v,0,0,0,14,IVORY,DEEP)
    v.octagon(0,0,1,5,9,CUT,6);v.octagon(0,0,1,5,6,AIR)
    for k in range(8):
        a=k*math.tau/8;x=round(8*math.cos(a));z=round(8*math.sin(a))
        v.line((x,4,z),(round(x*.5),36,round(z*.5)),COLUMN,1)
    facet(v,0,56,0,24,17,DEEP)
    for y in range(30,83):
        # two intersecting orbit arcs, deliberately glazed between silver rims
        for z in range(-27,28):
            for x in range(-27,28):
                dy=y-56;d=math.sqrt(x*x+dy*dy+z*z)
                if 24<=d<=26 and (abs(z+.38*dy)<1.5 or abs(x-.45*dy)<1.5):
                    v.set(x,y,z,SILVER if d<25 else LIGHT)
    for k in range(8):
        a=k*math.tau/8;x=round(23*math.cos(a));z=round(23*math.sin(a))
        v.line((round(x*1.5),39,round(z*1.5)),(x,51,z),IVORY,1)
    # Elevated crossing through the crown: open circular gallery at y20.
    v.box(-40,20,-5,40,20,5,IVORY)
    v.box(-5,20,-40,5,20,40,CUT)
    v.box(-5,20,-5,5,20,5,DEEP)
    for x in (-18,18):
        v.box(x-4,20,-6,x+4,20,6,DARK)
        for z in (-6,6):
            pillar(v,x,z,21,29,COLUMN,DEEP)
            v.set(x,30,z,LIGHT)
    # Side wings: outdoor aurora courts with layered terraces and frozen
    # basins, and asymmetrical high towers ending in crystal petals.
    for sx in (-1,1):
        cx=sx*56
        v.octagon(cx,0,-1,0,23,DARK)
        v.octagon(cx,0,0,0,22,IVORY)
        v.box(min(sx*36,cx),-1,-7,max(sx*36,cx),0,7,CUT)
        for k in range(10):
            a=k*math.tau/10;x=cx+round(20*math.cos(a));z=round(20*math.sin(a))
            pillar(v,x,z,1,13,COLUMN,DEEP);v.set(x,14,z,LIGHT)
        v.octagon(cx,0,13,14,22,IVORY,20)
        v.octagon(cx,0,14,14,23,DEEP,21)
        mosaic(v,cx,0,0,17,IVORY,ICE)
        for dz in (-11,11):
            v.disk(cx,dz,1,1,6,DEEP);v.disk(cx,dz,2,2,5,ICE)
            v.disk(cx,dz,2,2,6,IVORY,5);v.set(cx,3,dz,LIGHT)
        winter_spire(v,cx+sx*9,-12,0,86 if sx<0 else 76,11)
        # Exposed arcade and secret chest niches.
        v.box(cx-6,1,-21,cx+6,7,-18,CUT)
        v.box(cx-4,1,-20,cx+4,5,-18,AIR)
    # West ice conservatory: a tall branching frozen willow, four fluted
    # stem supports and a floor ring. This is a sculptural garden, not
    # another tower. North/south openings remain navigable.
    for cx in (-64,):
        v.disk(cx,7,0,0,8,DEEP);v.disk(cx,7,0,0,6,IVORY)
        v.box(cx-1,1,6,cx+1,20,8,COLUMN)
        for k in range(8):
            a=k*math.tau/8;xx=cx+round(11*math.cos(a));zz=7+round(11*math.sin(a))
            v.line((cx,14,7),(cx+round(6*math.cos(a)),22,7+round(6*math.sin(a))),IVORY,1)
            v.line((cx+round(6*math.cos(a)),22,7+round(6*math.sin(a))),(xx,15,zz),FROST,1)
            v.column(xx,zz,12,15,ICE);v.set(xx,11,zz,LIGHT)
            v.line((cx,20,7),(cx+round(6*math.cos(a)),27,7+round(6*math.sin(a))),DEEP,1)
        v.column(cx,7,21,27,DEEP);v.set(cx,28,7,LIGHT)
    # Eastern sentinel arcade: a separate gabled pavilion, relief ribs,
    # patterned glass wall and a short accessible dais.
    cx=61
    v.box(cx-8,0,-1,cx+8,0,13,CUT)
    for x in (cx-8,cx+8):
        for z in (0,6,12):
            pillar(v,x,z,1,12,COLUMN,DEEP)
            v.set(x,13,z,LIGHT)
    for dy in range(0,10):
        w=8-dy if dy<8 else 1
        for sign in (-1,1):
            v.box(cx+sign*w-1,13+dy,-1,cx+sign*w+1,13+dy,13,DEEP if dy%3 else IVORY)
    v.box(cx-1,23,-1,cx+1,23,13,IVORY)
    for z in (0,12):arch(v,cx,1,z,5,11,1,IVORY,SILVER)
    for z in (3,9):
        v.box(cx-7,1,z,cx-7,10,z,ICE);v.box(cx+7,1,z,cx+7,10,z,ICE)
    finial(v,cx,0,24,CRYSTAL);finial(v,cx,12,24,CRYSTAL)
    # Royal labyrinth below: two layers, structural walls and explicit
    # air passages. Four chambers joined by curved, two-bend corridors.
    v.octagon(0,0,-13,-13,36,IVORY)
    for x0,x1,z0,z1 in ((-34,-6,-34,-6),(6,34,-34,-6),(-34,-6,6,34),(6,34,6,34)):
        # Corner chamber rectangles extend past the octagon's chamfer.
        # Give each a complete structural subfloor, never fill interior air
        # with terrain-dependent support. This covers all forty red columns.
        v.box(x0,-15,z0,x1,-14,z1,DARK)
        v.box(x0,-13,z0,x1,-13,z1,IVORY)
        v.box(x0,-12,z0,x1,-6,z1,DARK)
        v.box(x0+2,-12,z0+2,x1-2,-7,z1-2,AIR)
        v.box(x0,-6,z0,x1,-6,z1,CUT)
        # Place spaced inner columns with glowing upper trim and inset ribs.
        for x in (x0+5,x1-5):
            for z in (z0+5,z1-5):
                pillar(v,x,z,-12,-7,COLUMN,DEEP);v.set(x,-7,z,LIGHT)
    # Cross-shaped corridors and four offset gates; leave central vestibule
    # and access to every chamber, not a maze with unreachable loot.
    v.box(-5,-12,-34,5,-7,34,AIR)
    v.box(-34,-12,-5,34,-7,5,AIR)
    for sx in (-1,1):
        for sz in (-1,1):
            x=sx*20;z=sz*8
            v.box(x-2,-12,min(0,z),x+2,-8,max(0,z),AIR)
            v.box(min(0,sx*8),-12,sz*20-2,max(0,sx*8),-8,sz*20+2,AIR)
    # Zigzag inner dividers, offset passages for exploration.
    for sx in (-1,1):
        for sz in (-1,1):
            v.box(sx*11,-12,sz*10,sx*11,-8,sz*24,SLATE)
            v.box(sx*11,-12,sz*27,sx*24,-8,sz*27,CUT)
            v.box(sx*24,-12,sz*15,sx*24,-8,sz*24,SLATE)
    # Secret undercroft at the north: hidden through the bent rear corridor,
    # with a luminous sarcophagus room and separate challenge vault.
    v.box(-6,-12,-36,6,-6,-31,CUT);v.box(-3,-12,-35,3,-7,-31,AIR)
    v.box(-2,-13,-35,2,-13,-31,DEEP);v.set(0,-7,-34,LIGHT)
    # Accessible stairs from forecourt to underground and up to both galleries.
    supported_stair(v,-8,36,-8,8,0,-13,5,IVORY)
    v.box(-10,-13,4,-6,-13,8,IVORY);v.box(-10,-12,4,-6,-8,8,AIR)
    v.box(-8,-12,4,0,-8,6,AIR)
    supported_stair(v,9,36,9,12,0,20,5,IVORY)
    v.box(6,20,6,12,20,12,CUT);v.box(6,21,6,12,24,12,AIR)
    # Deliberate route clearance after all roof/column/arch work.
    v.box(-5,1,41,5,4,68,AIR)
    v.box(-3,1,8,3,5,42,AIR)
    v.box(-9,1,34,5,4,39,AIR)
    # Re-cut supported upper stair after the forecourt entrance clearance.
    supported_stair(v,9,36,9,12,0,20,5,IVORY)
    for x in (-18,18):
        v.box(x-3,21,-4,x+3,24,4,AIR)
    # Four small audience alcoves are built into the outer half of the
    # upper arcade. Each combines a frost-mosaic floor, a low reading bench,
    # an inset archive wall and a suspended lamp; the four cardinal routes and
    # the central heart remain unobstructed.
    for k in (1,3,5,7):
        a=k*math.tau/8
        cx,cz=round(34*math.cos(a)),round(34*math.sin(a))
        tx,tz=round(-math.sin(a)),round(math.cos(a))
        for t in range(-2,3):
            x,z=cx+tx*t,cz+tz*t
            v.set(x,20,z,DEEP if t in (-2,2) else IVORY)
            v.set(x,21,z,CUT if t in (-2,2) else WOOD)
        # Backed seat, arm rests, and a distinct book niche.
        for t in (-2,2):
            x,z=cx+tx*t,cz+tz*t
            v.box(x-1,22,z-1,x+1,23,z+1,IVORY)
            v.set(x,24,z,CRYSTAL)
        for t in (-1,0,1):
            x,z=cx+tx*t,cz+tz*t
            v.set(x,22,z,WOOD)
        bx,bz=cx-tx*3,cz-tz*3
        v.box(bx-1,21,bz-1,bx+1,24,bz+1,BOOK)
        v.box(bx-2,21,bz-2,bx+2,21,bz+2,CUT)
        v.set(bx,25,bz,LIGHT)
        # A visible, small compass seal differs per quadrant.
        v.set(cx,20,cz,AMETHYST if k in (1,5) else GOLD)
    # Forecourt frostweaver portal: carved branching ribs spiral out of the
    # established gate mass, with a layered diadem and dark blue insets.
    for side in (-1,1):
        for y in range(1,24):
            x=side*17
            v.box(x-1,y,43,x+1,y,45,IVORY if y%6 else DEEP)
        for k in range(13):
            x=side*(17-k//2);y=23+k;z=44-k//4
            v.box(x-1,y,z-1,x+1,y,z+1,SILVER if k%4==0 else CUT)
            v.set(x,y+1,z,ICE)
        for z in (42,46):
            v.box(side*15-1,4,z,side*15+1,8,z,CUT)
            v.box(side*15-1,9,z,side*15+1,11,z,DEEP)
            v.set(side*15,12,z,LIGHT)
    # Underground memorial gallery reads as a different room from the maze:
    # carved wall bays and a frozen sarcophagus with a genuine open approach.
    for z in (-32,-28):
        v.box(-31,-12,z,-29,-9,z,WHITE)
        v.box(-30,-9,z-1,-30,-8,z+1,DEEP)
    v.box(-30,-12,-30,-27,-12,-29,CUT)
    v.box(-30,-11,-30,-29,-11,-29,SILVER)
    v.set(-30,-10,-30,CRYSTAL)
    # Opposite vault is a frostwright's workshop instead of a duplicate tomb.
    for z in (-31,-29):
        v.box(28,-12,z,31,-12,z,WOOD);v.set(30,-11,z,CRYSTAL)
    v.box(31,-12,-32,31,-9,-28,BOOK)
    v.box(29,-9,-32,31,-9,-28,IVORY)
    # Loot and encounters: actual native actors are embedded by the composer.
    for p in CHESTS:v.set(*p,'chest')
    v.set(*SPAWNER,'mob_spawner');v.set(*TRIAL,'trial_spawner');v.set(*VAULT,'vault')
    # Goals adjacent to actors, upper gallery and both side courts.
    for name,p in [('arrival',(0,1,66)),('gate',(0,1,43)),('heart_threshold',(0,1,18)),
                   ('west_court',(-53,1,1)),('east_court',(57,1,1)),
                   ('west_archive',(-42,1,-16)),('east_archive',(42,1,-16)),
                   ('upper_meridian',(9,21,9)),('west_aurora',(-19,21,1)),('east_aurora',(19,21,1)),
                   ('north_gallery',(0,21,-33)),('south_gallery',(0,21,32)),
                   ('under_entry',(-8,-12,6)),('crossroads',(0,-12,0)),
                   ('exiled_frostwright',(-26,-12,-24)),('winter_secret',(26,-12,-24)),
                   ('guardian',(-15,-12,17)),('trial',(15,-12,17)),('vault',(23,-12,10)),
                   ('north_tomb',(0,-12,-34)),('south_passage',(0,-12,28))]:
        v.goal(name,*p)
    return v
