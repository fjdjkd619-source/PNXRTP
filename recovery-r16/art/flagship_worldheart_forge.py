"""Worldheart Forge: a fantasy industrial cathedral, not a rescaled workshop.
A suspended glowing crucible, four monumental tusk-shaped flying supports,
ore rails and foundry galleries, deep guardian vaults. No uncontrolled lava.
"""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral

BLACK='blackstone'; EMBER='orange_stained_glass'; RED='red_stained_glass'; IRON='iron_block'; GLOW='glowstone'; MAGMA='magma_block'
CHESTS={
 (-37,1,-17):('Ore survey cache',[(2,'iron_ingot',4),(11,'coal',8),(20,'bread',3)]),
 (37,1,18):('Master smith supply',[(3,'copper_ingot',8),(13,'iron_ingot',3),(23,'gold_ingot',2)]),
 (-20,-15,12):('Cinder guardian treasury',[(5,'gold_ingot',4),(14,'magma_cream',2),(22,'diamond',1)]),
 (20,-15,12):('Worldheart relic',[(4,'echo_shard',2),(12,'amethyst_shard',4),(20,'emerald',3)]),
 (-42,37,4):('Crane master cache',[(7,'iron_ingot',4),(16,'compass',1),(24,'experience_bottle',2)]),
 (42,37,4):('High altar of embers',[(1,'blaze_powder',3),(10,'gold_ingot',3),(19,'diamond',1)]),
}
SPAWNERS={(-14,-15,9):'minecraft:skeleton',(14,-15,9):'minecraft:stray'}

def worldheart_forge():
    v=Voxels(radius=83,low=-20,high=100)
    # Forged iron causeway to a terraced cruciform base, patterned in copper.
    v.octagon(0,0,-4,0,49,BLACK);v.octagon(0,0,0,0,48,SLATE,43)
    v.disk(0,0,0,0,35,COPPER,33);v.disk(0,0,0,0,25,GOLD,24)
    v.box(-7,-3,-69,7,0,-43,BLACK);v.box(-5,0,-69,5,0,-43,CUT)
    for x in (-7,7):
        for z in range(-65,-42,7):pillar(v,x,z,1,9,BASALT,COPPER);v.set(x,10,z,GLOW)
    # Carved two-wing lower treasury; descending southern aisle, rooms and guard vaults.
    v.octagon(0,0,-17,-5,30,BLACK);v.octagon(0,0,-15,-6,28,AIR)
    v.octagon(0,0,-16,-16,28,SLATE)
    v.box(-3,-16,-32,3,-16,20,COPPER)
    supported_stair(v,0,-45,0,-25,0,-16,7,IRON)
    v.box(-3,-15,-25,3,-11,-20,AIR)
    for s in (-1,1):
        cx=s*20
        v.box(cx-6,-15,5,cx+6,-7,19,SLATE);v.box(cx-5,-15,6,cx+5,-8,18,AIR)
        v.box(cx-2,-15,3,cx+2,-10,6,AIR)
        for z in (8,16):pillar(v,cx+s*4,z,-15,-8,BASALT,COPPER)
        v.box(cx-4,-16,8,cx+4,-16,16,COPPER)
        v.goal(('West' if s<0 else 'East')+' relic crypt',cx,-15,11)
    # Central suspended vessel: an inverted teardrop, huge fluted bowl, neck and
    # convex ribs. Bright colored glass is a sealed ornamental heat effect, not lava.
    for y in range(10,73):
        if y<=42:r=round(8+23*math.sin(math.pi*(y-10)/64))
        else:r=round(31-23*((y-42)/30)**.85)
        r=max(7,r)
        v.disk(0,0,y,y,r,BLACK,max(0,r-3))
        if 19<=y<=55:v.disk(0,0,y,y,r-1,EMBER,max(0,r-3))
        # Eight enormous glowing lancets cut across the convex hull. They are
        # solid decorative glazing enclosed by continuous masonry, not liquid.
        if 19<=y<=58:
            width=max(.035,.15*(1-abs(y-38)/20)**.48)
            for z in range(-r,r+1):
                for x in range(-r,r+1):
                    rr=x*x+z*z
                    if (r-2)**2<=rr<=r*r:
                        angle=math.atan2(z,x)
                        d=abs((angle+math.pi/8)%(math.pi/4)-math.pi/8)
                        if d<width:v.set(x,y,z,EMBER if (x+y+z)%6 else GLOW)
        if y%5==0:v.disk(0,0,y,y,r+1,COPPER,r-1)
        if y in (22,30,38,46,54,62):v.disk(0,0,y,y,r+2,GOLD,r-1)
        for k in range(12):
            a=k*math.tau/12;x=round((r+1)*math.cos(a));z=round((r+1)*math.sin(a))
            v.box(x-1,y,z-1,x+1,y,z+1,BASALT if y%5 else GOLD)
            if 25<y<52 and k%2==0:v.set(round((r+2)*math.cos(a)),y,round((r+2)*math.sin(a)),GLOW if y%4==0 else RED)
    v.disk(0,0,9,10,9,IRON);v.disk(0,0,72,73,9,COPPER);v.disk(0,0,74,75,10,BLACK,6)
    # Crown of six tapering chimney horns; curved silhouette, not towers in a row.
    for k in range(6):
        a=k*math.tau/6;prev=(round(8*math.cos(a)),73,round(8*math.sin(a)))
        for y in range(74,94):
            rr=8+round(10*((y-73)/20)**1.4);p=(round(rr*math.cos(a)),y,round(rr*math.sin(a)))
            v.line(prev,p,BLACK,2 if y<87 else 1);v.set(p[0],y,p[2],COPPER);prev=p
        v.set(p[0],94,p[2],GLOW)
    # Four curved massive supporting tusks rise from pedestals and meet the pot neck.
    for sx,sz in ((-1,-1),(-1,1),(1,-1),(1,1)):
        bx,bz=sx*36,sz*31
        v.octagon(bx,bz,-3,3,7,BLACK);v.octagon(bx,bz,4,5,5,COPPER)
        prev=(bx,5,bz)
        for y in range(6,70):
            t=(y-5)/64
            x=round(sx*(36-25*t+10*math.sin(math.pi*t)));z=round(sz*(31-22*t+9*math.sin(math.pi*t)))
            v.line(prev,(x,y,z),SLATE,3 if y<40 else 2)
            v.line((prev[0]+sx,prev[1],prev[2]+sz),(x+sx,y,z+sz),COPPER,1)
            if y%7==0:v.box(x-3,y,z-3,x+3,y,z+3,BLACK);v.set(x+sx*4,y,z+sz*3,GLOW)
            prev=(x,y,z)
        v.line(prev,(sx*4,72,sz*4),COPPER,2)
    # Separate functional halls beneath the tusks. Large open portals and work benches.
    for s,zz in ((-1,-17),(1,18)):
        cx=s*37
        v.box(cx-8,0,zz-8,cx+8,0,zz+8,SLATE)
        v.box(cx-8,1,zz-8,cx+8,10,zz+8,BLACK);v.box(cx-7,1,zz-7,cx+7,9,zz+7,AIR)
        v.box(cx-s*9,1,zz-3,cx-s*6,7,zz+3,AIR)
        for z in (zz-5,zz+5):
            pillar(v,cx+s*6,z,1,10,BASALT,COPPER)
            v.box(cx-3,1,z,cx+3,1,z,IRON)
        for y in range(11,18):
            r=8-(y-11);v.box(cx-r,y,zz-8,cx+r,y,zz+8,BLACK if y%3 else COPPER)
        for z in range(zz-7,zz+8,4):v.set(cx,18,z,GLOW)
        v.goal(('Ore survey' if s<0 else 'Smith supply')+' hall',cx,1,zz-2)
    # Elevated maintenance deck on both flanks, stairs via twin service pilasters.
    for s in (-1,1):
        cx=s*42
        v.octagon(cx,0,-4,0,10,SLATE);v.octagon(cx,0,1,35,9,BLACK,7)
        v.box(cx-7,1,-10,cx+3,5,-5,AIR)
        for y in (6,15,24,33):v.octagon(cx,0,y,y,10,COPPER,8)
        for z in (-8,8):v.box(cx-1,8,z,cx+1,31,z,EMBER)
        v.octagon(cx,0,36,36,12,IRON)
        ex,ez=supported_spiral(v,cx,0,1,36,6)
        v.set(ex,36,ez,IRON);v.box(ex-1,37,ez-1,ex+1,39,ez+1,AIR)
        v.box(cx-6,36,-10,cx+6,36,10,COPPER)
        # Reopen the last stair steps after the maintenance deck is laid.
        ex,ez=supported_spiral(v,cx,0,1,36,6)
        v.set(ex,36,ez,IRON);v.box(ex-1,37,ez-1,ex+1,39,ez+1,AIR)
        v.box(cx-8,36,-11,cx+8,36,11,IRON)
        ex,ez=supported_spiral(v,cx,0,1,36,6)
        v.set(ex,36,ez,IRON);v.box(ex-1,37,ez-1,ex+1,39,ez+1,AIR)
        v.box(ex-3,36,ez-2,ex,36,ez+2,IRON)
        v.box(ex-3,37,ez-2,ex,39,ez+2,AIR)
        # Elevated gallery rail and overhead crane beam over the outer edge.
        for z in (-11,11):
            for x in range(cx-8,cx+9,4):v.column(x,z,37,40,BLACK);v.set(x,41,z,GLOW)
        v.column(cx,7,37,49,BASALT);v.line((cx,49,7),(s*20,49,7),COPPER,1)
        v.column(s*20,7,43,48,IRON);v.set(s*20,42,7,GOLD)
        v.goal(('West' if s<0 else 'East')+' service gallery',cx,37,-3)
        v.goal(('West' if s<0 else 'East')+' crane access',cx,37,3)
    # Unequal outer forge-house façades: projecting bronze ribs, dark mullioned windows and distinct kiln silhouettes.
    for side,cz in ((-1,-17),(1,18)):
        cx=side*37;face=side*45
        for z in (cz-6,cz+6):
            pillar(v,face,z,1,10,BASALT,COPPER)
            v.box(face,10,z-1,face,10,z+1,GOLD)
            v.set(face+side,10,z,GLOW)
        for z in (cz-3,cz+3):
            v.box(face,3,z,face,8,z,RED if side<0 else EMBER)
            v.box(face,2,z-1,face,9,z-1,COPPER);v.box(face,2,z+1,face,9,z+1,COPPER)
            v.set(face,5,z-1,GLOW)
        v.box(face,2,cz-1,face,9,cz+1,BLACK);v.box(face+side,1,cz-5,face+side,1,cz+5,COPPER)
        # A long foundry flue rises from the roof's loaded crown; the east
        # smith-spire gets shoulder rings and asymmetrical copper fins.
        for y in range(18,35):
            r=3 if y<24 else 2 if y<31 else 1
            v.octagon(cx,cz,y,y,r,BLACK,max(0,r-2))
            if y%4==0:v.octagon(cx,cz,y,y,r+1,COPPER,max(0,r-2))
            v.set(cx,y,cz,GLOW if (y+side)%3==0 else EMBER)
        for k in range(8):
            a=k*math.tau/8;px=cx+round(4*math.cos(a));pz=cz+round(4*math.sin(a));yy=22+(k%3)*3
            if side<0:
                v.line((cx,yy,cz),(px,yy+4,pz),COPPER,1);v.set(px,yy+5,pz,GLOW)
            else:
                pillar(v,px,pz,18,yy,BASALT,COPPER)
                v.set(px,yy+1,pz,ICE if k%2 else GOLD)
        v.octagon(cx,cz,35,35,4,IRON)
        v.set(cx,36,cz,GLOW if side<0 else GOLD)
    # Accessible interior of the suspended furnace: copper inspection bridges
    # pass through two deliberate maintenance portals to a safe circular gallery.
    v.disk(0,0,36,36,27,COPPER,17);v.disk(0,0,36,36,26,SLATE,19)
    for x,z in circle_points(0,0,17)[::3]:v.set(x,36,z,SLATE);v.set(x,37,z,IRON);v.set(x,38,z,GOLD)
    for sign in (-1,1):
        x0,x1=sorted((sign*23,sign*42))
        v.box(x0,36,-2,x1,36,2,IRON);v.box(x0,37,-2,x1,40,2,AIR)
        for x in range(x0+2,x1-1,4):v.set(x,37,-3,COPPER);v.set(x,37,3,COPPER)
        # Independent massive portal lintel and ribs, connected to the vessel.
        for z in (-4,4):v.box(sign*30,37,z,sign*30,42,z,BLACK)
        v.box(sign*30,41,-4,sign*30,42,4,BLACK)
        v.goal(('West' if sign<0 else 'East')+' hot-core inspection',sign*23,37,0)
    # Four operator consoles occupy diagonal recesses of the inspection
    # gallery. Their floor-embedded dials use distinct colour codes; controls
    # stay on the inner rail and leave both radial service bridges clear.
    for k in range(4):
        a=math.pi/4+k*math.pi/2
        cx,cz=round(22*math.cos(a)),round(22*math.sin(a))
        accent=(TEAL,AMETHYST,GOLD,EMBER)[k]
        v.octagon(cx,cz,36,36,4,BLACK,3)
        v.octagon(cx,cz,36,36,3,COPPER,2)
        for t in range(-2,3):
            x,z=cx+round(t*math.cos(a)),cz+round(t*math.sin(a))
            v.set(x,36,z,accent if t in (-2,0,2) else IRON)
        v.set(cx,37,cz,accent)
        v.set(cx,38,cz,GLOW)
        tx,tz=round(-math.sin(a)),round(math.cos(a))
        for side in (-1,1):
            x,z=cx+side*tx*3,cz+side*tz*3
            v.box(x-1,36,z-1,x+1,36,z+1,IRON)
            v.set(x,37,z,COPPER if k%2 else CUT)
            v.set(x,38,z,accent)
        v.goal(('West' if cx<0 else 'East')+' '+('north' if cz<0 else 'south')+' furnace console',cx-(1 if cx>0 else -1),37,cz)
    # The suspended heart is a solid, illuminated crystalline mass, not open
    # lava; octagonal bracing and distinct tapered internal ribs are visible
    # from the real player-scale inspection deck.
    for y in range(17,58):
        r=max(1,round(10*(1-abs(y-37)/21)**.72))
        v.disk(0,0,y,y,r,EMBER if y%4 else GLOW)
        for k in range(4):
            a=k*math.pi/2;v.set(round(r*math.cos(a)),y,round(r*math.sin(a)),GOLD)
    for k in range(4):
        a=(k+.5)*math.pi/2;x=round(19*math.cos(a));z=round(19*math.sin(a))
        v.line((x,36,z),(round(x*.35),55,round(z*.35)),COPPER,1)
        v.line((round(x*.35),55,round(z*.35)),(0,55,0),COPPER,1)
    # Deep hall details, side vault portals and crisscrossing forge racks.
    # Leave all original route goals and actual chest approach positions intact.
    for x in (-10,10):
        for z in (-16,-6,4,18):
            pillar(v,x,z,-15,-7,BASALT,COPPER);v.set(x,-6,z,GLOW)
        for z in (-16,-6,4):v.box(x-1,-7,z,x+1,-7,z+5,COPPER)
    for sx in (-1,1):
        cx=sx*17
        for z in (-18,-11,-4):
            v.box(cx-3,-15,z,cx+3,-15,z,IRON)
            v.box(cx-2,-14,z,cx+2,-12,z,BLACK)
            v.box(cx-3,-11,z,cx+3,-11,z,COPPER)
        for zz in (2,20):
            v.box(sx*21-5,-16,zz,sx*21+5,-16,zz,GOLD)
    # Ceremonial portal, sculpted fire shrines and immense twin intake conduits.
    # The portal frame is supported from the entry bridge rather than floating.
    for x in (-7,7):
        v.octagon(x,-53,0,2,3,BLACK);pillar(v,x,-53,3,18,BASALT,COPPER)
        v.octagon(x,-53,19,20,3,GOLD);v.set(x,21,-53,GLOW)
    arch(v,0,1,-53,7,24,2,BLACK,COPPER)
    for sx in (-1,1):
        prev=(sx*23,2,-27)
        v.octagon(sx*23,-27,0,2,5,BLACK)
        for y in range(3,19):
            t=(y-2)/17;p=(round(sx*(23-12*t)),y,round(-27+20*t))
            v.line(prev,p,BLACK,2);v.line((prev[0],prev[1]+1,prev[2]),(p[0],p[1]+1,p[2]),COPPER,1)
            prev=p
        v.set(prev[0],prev[1]+2,prev[2],GLOW)
        # Visible fire shrine, stepped copper ribs around a golden anvil.
        cx=sx*13;cz=-37
        v.octagon(cx,cz,0,1,5,SLATE);v.octagon(cx,cz,2,2,4,COPPER)
        v.box(cx-2,3,cz-1,cx+2,3,cz+1,BLACK);v.box(cx-1,4,cz,cx+1,5,cz,IRON)
        v.box(cx-3,6,cz-1,cx+3,6,cz+1,IRON)
        for dx in (-4,4):pillar(v,cx+dx,cz,2,10,BASALT,COPPER);v.set(cx+dx,11,cz,GLOW)
        v.line((cx-4,10,cz),(cx+4,10,cz),COPPER)
    # South-north access lanes, perimeter forge circuits, ceremonial hearth.
    mosaic(v,0,-24,0,12,SLATE,COPPER)
    for x in (-20,20):
        v.box(x-3,0,-36,x+3,0,30,CUT)
        for z in range(-32,30,8):v.set(x-4,1,z,GLOW);v.set(x+4,1,z,GLOW)
    # The formerly bare north foundry plaza becomes two purpose-specific
    # inhabited manufacturing quarters with different plans and silhouettes.
    # West ore crushing hall: long gabled stone nave, stepped side ribs,
    # loading portico, visible static crushing wheel and work benches.
    v.box(-36,0,21,-21,0,39,CUT)
    v.box(-35,1,22,-22,13,38,BLACK);v.box(-34,1,23,-23,12,37,AIR)
    v.box(-29,1,21,-25,6,23,AIR)
    for z in (23,30,37):
        for x in (-35,-22):pillar(v,x,z,1,13,BASALT,COPPER)
        v.box(-35,5,z-1,-35,9,z+1,EMBER)
        v.box(-36,4,z-2,-34,4,z+2,GOLD)
        v.box(-36,10,z-2,-34,10,z+2,COPPER)
    for y in range(14,24):
        rr=max(1,round(8*(1-(y-14)/10)**.7))
        v.box(-28-rr-1,y,21,-28-rr+1,y,39,BLACK if y%3 else COPPER)
        v.box(-28+rr-1,y,21,-28+rr+1,y,39,BLACK if y%3 else COPPER)
        if y%3==0:v.box(-28-rr-1,y,38,-28+rr+1,y,39,IRON)
    v.box(-31,24,21,-25,24,39,GOLD)
    v.box(-34,1,29,-31,1,33,IRON);v.box(-32,2,30,-31,4,32,BLACK)
    for dx in range(-4,5):
        for dy in range(-4,5):
            d=math.hypot(dx,dy)
            if 3<=d<=4.2 or abs(dx)<=1 or abs(dy)<=1:v.box(-28+dx,7+dy,36,-28+dx,7+dy,37,COPPER)
    v.box(-29,1,36,-27,4,38,BLACK)
    v.box(-25,1,29,-23,1,31,WOOD);v.set(-24,2,30,GOLD)
    # East: circular quench hall with deep radial glass bays, supported
    # domed roof and real bounded water vat separate from the hot heart.
    v.octagon(28,29,0,0,10,CUT)
    v.octagon(28,29,1,16,9,SLATE,7);v.octagon(28,29,1,15,6,AIR)
    v.box(20,1,27,23,6,31,AIR)
    for k in range(8):
        a=k*math.tau/8;x=28+round(9*math.cos(a));z=29+round(9*math.sin(a))
        if x<23:continue
        pillar(v,x,z,1,16,BASALT,COPPER)
        v.box(x-1,6,z-1,x+1,11,z+1,ICE)
        v.box(x-2,5,z-2,x+2,5,z+2,IRON)
    for yy in range(17,29):
        rr=max(1,round(10*math.sqrt(max(.01,1-((yy-17)/12)**2))))
        v.disk(28,29,yy,yy,rr,COPPER,max(0,rr-3))
        if yy%3==0:v.disk(28,29,yy,yy,rr+1,IRON,rr)
    v.disk(28,29,29,29,5,BLACK);finial(v,28,29,30,GLOW)
    v.disk(28,29,0,0,4,IRON);v.disk(28,29,1,1,4,BLACK)
    v.disk(28,29,1,1,2,WATER);v.disk(28,29,2,2,2,AIR)
    v.disk(28,29,2,2,4,COPPER,3)
    v.box(32,1,25,34,1,27,WOOD);v.set(33,2,26,GOLD)
    # Three projecting chimney shoulder ribs and ore transport posts
    # animate the factory skyline and frame the north courtyard.
    for x,z,top in ((-32,26,38),(-32,35,34),(33,35,33)):
        v.octagon(x,z,24,24,4,BLACK)
        for yy in range(25,top):
            rr=max(1,3-(yy-25)//5);v.octagon(x,z,yy,yy,rr,BLACK)
            if yy%4==0:v.octagon(x,z,yy,yy,rr+1,COPPER,rr)
        v.set(x,top,z,GLOW)
    # Deeply layered courtyard facade and freestanding carved gates.
    for x in (-11,11):
        pillar(v,x,38,1,12,BASALT,COPPER);v.set(x,13,38,GLOW)
        v.box(x-2,12,36,x+2,13,40,IRON)
    arch(v,0,1,38,7,10,1,BLACK,COPPER)
    v.box(-4,1,36,4,6,40,AIR)
    # Preserve the old gallery goals, all six chest positions, and add two
    # explicit walking destinations beside the new production work areas.
    v.box(-29,0,21,-25,0,23,CUT);v.box(-29,1,21,-25,6,23,AIR)
    v.box(18,0,27,23,0,31,CUT);v.box(18,1,27,23,6,31,AIR)
    v.goal('West ore crushing hall',-28,1,26)
    v.goal('East quench gallery',28,1,24)
    v.goal('Approach bridge',0,1,-67);v.goal('Ceremonial hearth',0,1,-33);v.goal('North foundry court',0,1,35)
    v.goal('Lower stair landing',0,-15,-25);v.goal('Lower guardian aisle',0,-15,10)
    # All actual native holders are on supported positions with reachable adjacent aisles.
    for x,y,z in CHESTS:
        v.set(x,y-1,z,IRON);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest')
        v.goal(CHESTS[(x,y,z)][0]+' approach',x,y,z-1)
    for x,y,z in SPAWNERS:
        v.set(x,y-1,z,SLATE);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'mob_spawner')
    v.goals.sort(key=lambda g:(g[0]!='Approach bridge',g[0]))
    return v
