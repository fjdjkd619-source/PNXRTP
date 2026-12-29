"""Astral Rift: a proper suspended citadel, with an inhabited inverted island.
The original monumental double rings are preserved. A new ascent spire links
an actual ground gate, a crystal trial chamber inside the suspended island, and
the existing double crypt and upper districts. No external assets.
"""
from architecture import *
from architecture_study08 import supported_spiral
from flagship_astral_rift import astral_rift,CHESTS as OLD_CHESTS,SPAWNERS as OLD_SPAWNERS
from terrain_clearance import clear_supported_paths
ROOT='fantasy_astral_gate'
LIFT=64
CHESTS={(x,y+LIFT,z):(name, ([(4,'enchanted_book',1),(13,'amethyst_shard',5),(20,'diamond',1)] if name=='Rift Reliquary' else
    [(4,'diamond_sword',1),(9,'gold_ingot',4),(18,'experience_bottle',2)] if name=='Guardian Cache' else
    [(4,'compass',1),(11,'book',3),(21,'emerald',2)] if name=='West Sky Archive' else
    [(4,'spyglass',1),(12,'amethyst_shard',4),(19,'gold_ingot',2)] if name=='East Sky Archive' else
    [(4,'diamond_pickaxe',1),(15,'diamond',1),(22,'echo_shard',1)] if name=='North Star Reward' else
    [(4,'diamond_helmet',1),(13,'amethyst_shard',6),(23,'emerald',3)])) for (x,y,z),(name,_) in OLD_CHESTS.items()}
CHESTS[(18,39,0)]=('Heart of the Rift',[(4,'diamond_chestplate',1),(13,'echo_shard',5),(22,'gold_ingot',8)])
SPAWNERS={(x,y+LIFT,z):entity for (x,y,z),entity in OLD_SPAWNERS.items()}
TRIAL=(-15,39,0);VAULT=(0,39,10)
ENTRY=13

def sky_citadel():
    old=astral_rift();assert clear_supported_paths(old)['applied']
    v=Voxels(radius=105,low=-9,high=182)
    # Genuine volumetric inverted terrain: tapered underside, geological bands,
    # crystal fissures and a continuous rim to the existing palace foundation.
    for y in range(22,52):
        t=(y-21)/30
        radius=max(4,round(46*t**.68))
        for z in range(-radius-2,radius+3):
            for x in range(-radius-2,radius+3):
                theta=math.atan2(z,x);r=math.hypot(x,z)
                outline=radius+1.6*math.sin(5*theta)+1.4*math.cos(9*theta+y*.13)
                if r>outline:continue
                if y>=49:mat=STONE if y%2 else SLATE
                elif r>outline-2:mat=AMETHYST if (x+y+2*z)%13<3 and y<44 else DARK if y%6<3 else BASALT
                else:mat=SLATE if y%7<3 else DARK
                v.set(x,y,z,mat)
    # Hanging clusters emerge from the actual island body, not loose decorations.
    for k in range(8):
        a=(k+.5)*math.tau/8;x=round(23*math.cos(a));z=round(23*math.sin(a))
        for y in range(27,39):
            r=max(1,round((y-26)*.28));v.disk(x,z,y,y,r,AMETHYST if y<35 else DARK)
        v.set(x,26,z,LIGHT)
        v.line((x,38,z),(round(x*.8),43,round(z*.8)),AMETHYST,1)
    # The previously authored architecture, including all of its walkable paths,
    # is transplanted above the mass. Existing named loot positions track the lift.
    for x,y,z,m in old.entries():v.set(x,y+LIFT,z,m)
    # The portal is no longer an empty frame: an enormous faceted astral
    # crystal hangs in its centre inside a gold-and-prismarine orrery. Exact
    # block faces, intersecting support ribs, and a radiant core.
    cy=LIFT+46
    for y in range(cy-18,cy+19):
        r=max(1,round(10*(1-abs(y-cy)/19)))
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                d=abs(x)+abs(z)
                if d>r:continue
                mat=LIGHT if d<=max(1,r-4) and abs(y-cy)<=5 else AMETHYST if d>=r-1 else CYAN if (x+y+z)%5<3 else PURPLE
                v.set(x,y,z,mat)
    v.disk(0,0,cy,cy,15,TEAL,13);v.disk(0,0,cy+1,cy+1,15,IVORY,14)
    for k in range(12):
        a=k*math.tau/12;x=round(14*math.cos(a));z=round(14*math.sin(a))
        v.set(x,cy+1,z,GOLD);v.set(x,cy-1,z,CUT)
        if k%3==0:v.set(x,cy+2,z,LIGHT)
    for side in (-1,1):
        for n in range(14,36):
            y=cy+round(4*math.sin((n-14)*math.pi/21))
            v.box(side*n,y-1,-1,side*n,y,1,CUT if n%4 else GOLD)
            if n%4==0:v.set(side*n,y+1,0,LIGHT)
    v.line((0,cy+18,0),(0,cy+35,0),AMETHYST,1)
    v.line((0,cy-18,0),(0,cy-35,0),AMETHYST,1)
    # Layered geometric paving, not a featureless flat slab. Only real existing
    # floor cells are decorated; stairs and original openings are untouched.
    for x in range(-46,47):
        for z in range(-44,45):
            if v.at(x,LIFT+1,z)<=1:continue
            r=math.hypot(x,z)
            if r>45:continue
            arms=(abs(x-z),abs(x+z),abs(x),abs(z))
            if min(arms)<=1 or abs(r-27)<.7 or abs(r-37)<.6:v.set(x,LIFT+1,z,TEAL)
            elif abs(r-28)<.7 or abs(r-38)<.6:v.set(x,LIFT+1,z,GOLD if (x+z)%7==0 else CUT)
            elif min(arms)<=3 and (abs(x)+abs(z))%5==0:v.set(x,LIFT+1,z,AMETHYST)
    # Recessed lower tower windows, carved ribs and finials on the existing
    # outer wall only. New relief elements always touch an existing solid.
    for side in (-1,1):
        cx=side*39
        for y in range(LIFT+4,LIFT+59):
            for dx,dz in ((11,0),(-11,0),(0,11),(0,-11),(8,8),(-8,8),(8,-8),(-8,-8)):
                x,z=cx+dx,dz
                if v.at(x,y,z)<=1:continue
                ax=0 if dx==0 else (1 if dx>0 else -1);az=0 if dz==0 else (1 if dz>0 else -1)
                if abs(dx)==abs(dz):ax=0 if y%2 else ax;az=0 if ax else az
                if v.at(x+ax,y,z+az)==0:v.set(x+ax,y,z+az,IVORY if y%12 not in (0,1,2) else GOLD if y%12==1 else CUT)
        # Four individual suspended stone bracket arches below the main ring.
        for k in range(4):
            theta=(k+.5)*math.pi/2
            x=cx+round(10*math.cos(theta));z=round(10*math.sin(theta))
            for d in range(5):
                xx=cx+round((10+d)*math.cos(theta));zz=round((10+d)*math.sin(theta));yy=LIFT+56+d
                if v.at(xx,yy,zz)==0 and any(v.at(xx+ox,yy,zz+oz)>1 for ox,oz in ((1,0),(-1,0),(0,1),(0,-1))):v.set(xx,yy,zz,CUT)
    # Accessible central ascending spire: lower monumental gate, narrow column
    # of carved stone and luminous inner stair, connected into the crypt.
    v.octagon(0,0,-1,0,9,DARK);v.octagon(0,0,0,0,8,CUT)
    v.box(-2,-1,6,2,0,ENTRY,CUT)
    v.box(-3,1,6,3,5,ENTRY,AIR)
    arch(v,0,1,7,5,9,1,IVORY,TEAL)
    for x in (-5,5):pillar(v,x,9,1,10,COLUMN,TEAL);v.set(x,11,9,LIGHT)
    for y in range(1,54):
        v.octagon(0,0,y,y,7,DARK,5)
        v.octagon(0,0,y,y,5,AIR)
        if y%9 in (0,1):v.octagon(0,0,y,y,8,CUT,6)
        if y<=23 and y%8 in range(2,7):
            for x,z in ((0,-7),(7,0),(0,7),(-7,0)):v.set(x,y,z,CYAN)
        for x,z in ((-5,-5),(5,-5),(-5,5),(5,5)):v.set(x,y,z,COLUMN if y%6 else TEAL)
    v.box(-2,1,5,2,5,ENTRY,AIR)
    # A full crystal gauntlet carved INSIDE the actual suspended mass; two
    # branching halls and a native Trial Spawner / trial-key vault.
    v.box(-22,38,-8,22,38,12,PRISM)
    v.box(-22,39,-8,22,45,12,DARK)
    v.box(-21,39,-7,21,44,11,AIR)
    for x in (-18,-10,10,18):
        for z in (-6,6):pillar(v,x,z,39,44,COLUMN,AMETHYST)
    for x in (-20,20):
        for z in (-3,3,9):v.box(x,39,z-1,x,44,z+1,AMETHYST)
    mosaic(v,-15,0,38,4,PRISM,AMETHYST);mosaic(v,18,0,38,3,IVORY,TEAL)
    v.box(-3,39,6,3,43,11,AIR)
    for x in (-4,4):v.column(x,10,39,43,CUT);v.set(x,44,10,LIGHT)
    # The shaft's uninterrupted steps are applied last so room floor/ceiling
    # cannot cut the actual connecting stair. Upper exit meets the old crypt.
    sx,sz=supported_spiral(v,0,0,1,LIFT-11,4)
    v.set(sx,LIFT-11,sz,STONE);v.box(sx-1,LIFT-10,sz-1,sx+1,LIFT-8,sz+1,AIR)
    v.box(-3,LIFT-10,-3,3,LIFT-7,5,AIR)
    # The landing at the trial floor opens from the bounding stair at y=38.
    v.box(-3,39,-3,3,42,3,AIR);v.box(-3,38,-3,3,38,3,PRISM)
    # Preserve step headroom after the trial deck is carved.
    sx,sz=supported_spiral(v,0,0,1,LIFT-11,4)
    v.set(sx,LIFT-11,sz,STONE);v.box(sx-1,LIFT-10,sz-1,sx+1,LIFT-8,sz+1,AIR)
    # Deliberate top landing into the original crypt via a ring corridor
    # outside the stair shaft (do not lay a floor over the lower steps).
    for x0,z0,x1,z1 in ((-1,5,1,9),(0,7,9,9),(7,-18,9,9),(0,-19,9,-17)):
        v.box(x0,LIFT-11,z0,x1,LIFT-11,z1,PRISM)
        v.box(x0,LIFT-10,z0,x1,LIFT-7,z1,AIR)
    # Sculpt the underground astral hall into two distinct chambers:
    # west guardian gallery has an opaque stepped memorial and a north
    # row of carved recesses; east relic chamber hosts the star-chart desk.
    # No extra light sources near the existing hostile guardian.
    for x in (-19,-15):
        v.box(x-1,39,-6,x+1,41,-5,CUT)
        v.box(x-1,42,-7,x+1,42,-5,DARK)
        v.set(x,43,-6,AMETHYST)
    v.box(-18,39,8,-15,39,9,PRISM)
    v.box(-17,40,9,-16,41,9,DARK)
    v.box(15,39,-6,19,39,-5,CUT)
    v.box(16,40,-6,18,40,-6,GOLD)
    v.set(17,41,-6,AMETHYST)
    for x in (12,19):
        v.column(x,-7,39,44,COLUMN)
        v.box(x-1,43,-7,x+1,44,-7,CUT)
    v.box(15,39,8,19,39,9,WOOD)
    v.set(16,40,9,BOOK);v.set(18,40,9,AMETHYST)
    # Groundward ascent spire receives a tiered stone collar and fluted
    # entrance shoulders; ornaments are tied to the shaft shell.
    for side in (-1,1):
        x=side*7
        v.box(x-1,1,7,x+1,3,9,CUT)
        v.column(x,8,4,12,COLUMN)
        v.box(x-1,12,7,x+1,13,9,IVORY)
        v.box(x-1,14,7,x+1,16,8,TEAL)
        v.box(x-1,17,7,x+1,17,8,GOLD)
        v.box(x,17,5,x,17,7,CUT)
    # The five-wide natural entrance extension reserves its own three air rows.
    v.a[1-v.low:4-v.low,ENTRY+v.radius,-2+v.radius:3+v.radius]=0
    v.goal('ground gate',0,1,12)
    for g,x,y,z in old.goals:v.goal(g,x,y+LIFT,z)
    v.goal('ascent spire top',sx,LIFT-10,sz)
    for name,x,z in [('heart trial west',-12,0),('heart relic east',15,0),('trial key vault',0,8)]:v.goal(name,x,39,z)
    for pos in CHESTS:
        x,y,z=pos
        assert v.at(x,y-1,z)>1 and v.at(x,y,z)<=1 or pos in [(a,b+LIFT,c) for a,b,c in OLD_CHESTS],pos
        v.set(x,y,z,'chest')
    for pos in SPAWNERS:v.set(*pos,'mob_spawner')
    for pos,mat in ((TRIAL,'trial_spawner'),(VAULT,'vault')):
        x,y,z=pos;assert v.at(x,y-1,z)>1 and v.at(x,y,z)<=1,pos;v.set(x,y,z,mat)
    return v
