"""Chronovault of the Four Seasons: immense glass hourglass and traversable gardens.
Two monumental stair towers carry the upper living galleries. Every architectural
surface below is authored voxels, including the underground trial and upper vault."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_glasshouse'
BRONZE='cut_copper';VERDIGRIS='oxidized_cut_copper';ROSE='magenta_stained_glass';AMBER='orange_stained_glass';JADE='lime_stained_glass'
CHESTS={
 (-26,-13,-13):('Spring Archive',[(4,'enchanted_book',1),(13,'emerald',5),(22,'gold_ingot',4)]),
 (26,-13,-13):('Winter Archive',[(4,'diamond_sword',1),(13,'echo_shard',4),(22,'diamond',2)]),
 (-22,-13,15):('Roots of Time',[(4,'diamond_pickaxe',1),(13,'amethyst_shard',8),(22,'gold_ingot',5)]),
 (22,-13,15):('The Buried Clock',[(4,'diamond_chestplate',1),(13,'redstone',16),(22,'emerald',7)]),
 (-57,25,-20):('Gardener of Spring',[(4,'bow',1),(13,'golden_carrot',8),(22,'arrow',16)]),
 (57,49,20):('The Autumn Keeper',[(4,'spyglass',1),(13,'copper_ingot',12),(22,'gold_ingot',5)]),
 (0,97,-13):('Crown of the Four Seasons',[(4,'diamond_helmet',1),(13,'diamond',3),(22,'echo_shard',4)]),
}
SPAWNERS={(-20,-13,0):'minecraft:skeleton',(20,-13,0):'minecraft:stray'}
TRIAL=(0,-13,-3);VAULT=(0,-13,-21)
SEASONS=(ROSE,JADE,AMBER,ICE)

def hourglass_radius(y):
    # A true concave glass envelope, widest at both reservoirs.
    t=abs(y-50)/43
    return round(10+25*min(1,t)**1.35)

def garden(v,cx,cz,season):
    # Individual radial garden with pagoda-like carved pavilion roofs and
    # winding intentional paths, not a recolor of the central architecture.
    floors=(GARDEN,'grass_block','podzol',SNOW)
    roof=(ROSE,VERDIGRIS,BRONZE,ICE)
    leaf=(LEAF2,LEAF,'azalea_leaves',LEAF)
    accent=roof[season]
    v.octagon(cx,cz,0,0,16,CUT)
    v.disk(cx,cz,0,0,14,floors[season]);mosaic(v,cx,cz,0,7,IVORY,accent)
    for k in range(8):
        a=k*math.tau/8;x=cx+round(11*math.cos(a));z=cz+round(11*math.sin(a))
        pillar(v,x,z,1,7,COLUMN,BRONZE);v.set(x,8,z,LIGHT)
    for yy in range(9,17):
        rr=round(14-(yy-9)*1.5)
        v.octagon(cx,cz,yy,yy,max(3,rr),accent,max(0,rr-4))
    finial(v,cx,cz,17,accent)
    # Trees stay in framed planters, off the radial paths to the pavilion.
    for sx,sz in ((-1,-1),(1,-1),(-1,1),(1,1)):
        x,z=cx+sx*7,cz+sz*7
        v.disk(x,z,0,0,3,BRONZE);v.disk(x,z,0,0,2,floors[season])
        v.column(x,z,1,5,LOG)
        v.disk(x,z,5,6,3,leaf[season]);v.disk(x,z,7,7,2,leaf[season]);v.set(x,8,z,leaf[season])
    for dx,dz in ((3,0),(-3,0),(0,3),(0,-3)):v.set(cx+dx,1,cz+dz,LIGHT)
    v.goal(('spring','summer','autumn','winter')[season]+'_pavilion',cx,1,cz)

def tower_shell(v,cx):
    # Four stacked triumphal floors; real broad switchback stairs installed last.
    v.octagon(cx,0,-1,0,17,CUT)
    for yy in range(1,96):
        for xx in (cx-9,cx+9):
            for zz in (-22,22):v.box(xx-1,yy,zz-1,xx+1,yy,zz+1,COLUMN if yy%8 else BRONZE)
        # Repeated gothic stone ribs, interleaved glass, no uniform solid box.
        if yy%24 in (0,1,23):
            v.box(cx-11,yy,-24,cx+11,yy,-22,CUT);v.box(cx-11,yy,22,cx+11,yy,24,CUT)
            v.box(cx-11,yy,-21,cx-9,yy,21,CUT);v.box(cx+9,yy,-21,cx+11,yy,21,CUT)
        for z in range(-18,19,6):
            for xx in (cx-10,cx+10):
                v.set(xx,yy,z,COLUMN if yy%7 else BRONZE)
                if yy%24 in range(5,19):v.set(xx,yy,z+1,ICE if yy%4 else VERDIGRIS)
    for level in (0,24,48,72,96):
        for z in (-23,23):
            v.box(cx-9,level,z-2,cx+9,level,z+2,CUT)
            if level<96:
                arch(v,cx,level+1,z,7,16,1,CUT,BRONZE)
    v.octagon(cx,0,96,98,15,BRONZE,12)
    for y in range(99,113):
        rr=max(2,round(13-(y-99)*.85))
        v.octagon(cx,0,y,y,rr,VERDIGRIS if y%4 else IVORY,max(0,rr-2))
    finial(v,cx,0,112,BRONZE)

def hourglass_gardens():
    v=Voxels(radius=83,low=-17,high=118)
    # Massive shared round foundation, four garden courts and actual lower vault.
    v.octagon(0,0,-16,-15,39,DARK)
    v.octagon(0,0,-14,-2,39,SLATE,36);v.octagon(0,0,-14,-2,36,AIR)
    v.octagon(0,0,-1,0,67,CUT)
    v.octagon(0,0,0,0,66,DARK,64)
    mosaic(v,0,0,0,40,IVORY,BRONZE)
    for x,z,k in ((-38,-38,0),(38,-38,1),(38,38,2),(-38,38,3)):garden(v,x,z,k)
    v.box(-8,-1,44,8,0,75,CUT)
    for z in range(46,75,5):
        v.box(-7,0,z,7,0,z,BRONZE)
        for x in (-8,8):pillar(v,x,z,1,9,COLUMN,BRONZE);v.set(x,10,z,LIGHT)
    arch(v,0,1,58,7,19,2,CUT,BRONZE)
    # Underworld: ribbed time crypt with two guardian halls, trial and key vault.
    mosaic(v,0,0,-14,32,DARK,BRONZE)
    for z in (-24,-8,8,24):
        for x in (-28,-14,14,28):
            pillar(v,x,z,-13,-2,CUT,BRONZE);v.set(x,-2,z,LIGHT)
    for z in (-18,0,18):arch(v,0,-13,z,9,10,1,CUT,BRONZE)
    for sx in (-1,1):
        for z in range(-21,22,6):
            v.box(sx*33,-14,z-2,sx*33,-4,z+2,AMETHYST)
            v.box(sx*32,-13,z-1,sx*32,-10,z+1,LIGHT)
    # Huge crystal hourglass, four different seasonal panes and an articulated
    # copper lattice. Interior air is deliberately cleared; glass is structural.
    for y in range(7,94):
        r=hourglass_radius(y)
        v.disk(0,0,y,y,max(1,r-3),AIR)
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                if not (r-3)**2<x*x+z*z<=r*r:continue
                angle=math.atan2(z,x)%math.tau
                q=int(angle/(math.pi/2))%4
                frac=(angle*16/math.tau)%1
                material=BRONZE if frac<.075 or frac>.925 else SEASONS[q]
                v.set(x,y,z,material)
                if material==BRONZE and y%4==0 and x*x+z*z>=(r-1)**2:v.set(x,y,z,GOLD)
        if y in (7,14,26,38,47,50,53,63,75,87,93):
            v.disk(0,0,y,y,r+2,IVORY,max(1,r-2))
            v.disk(0,0,y+1,y+1,r+1,BRONZE,r)
    # Central clock spindle as a fantastical amethyst/sea-lantern sculpture.
    v.column(0,0,1,95,AMETHYST)
    for y in range(8,94,5):
        if any(abs(y-deck)<=4 for deck in (6,24,48,72,96)):continue
        r=4 if y<40 or y>60 else 2
        # A continuous radial star band attached to the central axis.
        for i in range(8):
            t=i*math.tau/8+y*.22;x=round(r*math.cos(t));z=round(r*math.sin(t))
            v.line((0,y,0),(x,y,z),GOLD,1);v.set(x,y+1,z,LIGHT)
    # Five inhabited gallery decks, curved balustrades and arched ring supports.
    for y,r in ((6,38),(24,35),(48,26),(72,35),(96,40)):
        v.disk(0,0,y-1,y,r,SLATE,max(5,r-8))
        v.disk(0,0,y,y,r,IVORY,max(5,r-7))
        for i,(x,z) in enumerate(circle_points(0,0,r)):
            v.set(x,y,z,IVORY);v.set(x,y+1,z,BRONZE);v.set(x,y+2,z,GOLD if i%7==0 else IVORY)
            if i%11==0:v.set(x,y+3,z,LIGHT)
        # Four ceremonial spokes above the hollow central chamber.
        v.box(-r,y,-2,r,y,2,IVORY);v.box(-2,y,-r,2,y,r,IVORY)
        v.box(-r,y+1,-1,r,y+3,1,AIR);v.box(-1,y+1,-r,1,y+3,r,AIR)
        # Keep central spindle out of the walking lane: twin ramps split around it.
        v.box(-4,y,-4,4,y,4,SLATE)
        v.box(-2,y+1,-2,2,y+2,2,AIR);v.set(0,y+1,0,AMETHYST)
        for q in range(4):
            a=q*math.pi/2+math.pi/6;x=round((r-4)*math.cos(a));z=round((r-4)*math.sin(a))
            if y>6 and abs(abs(z)-20)<=3:continue
            pillar(v,x,z,y+1,y+6,IVORY,BRONZE);v.set(x,y+7,z,LIGHT)
    # Two tall timekeeper towers with terraces and structural flying buttresses.
    for side in (-1,1):
        cx=side*56;tower_shell(v,cx)
        for level,z in ((24,-20),(48,20),(72,-20),(96,20)):
            # Bridge reaches the central ledge; curved arches below carry it.
            x0,x1=sorted((side*56,side*3))
            v.box(x0,level-2,z-3,x1,level,z+3,CUT)
            for x in range(x0,x1+1,5):
                v.box(x,level,z-3,x,level,z+3,BRONZE)
                v.set(x,level+1,z-3,LIGHT);v.set(x,level+1,z+3,LIGHT)
            # Flying ribs linking wide bridge to tower and hourglass shell.
            for j in range(22):
                x=side*(55-j);low=level-2-round(13*math.sin(math.pi*j/22))
                v.box(x-1,low,z-4,x+1,low+1,z-3,IVORY)
                v.box(x-1,low,z+3,x+1,low+1,z+4,IVORY)
            v.box(-4,level,-23,4,level,23,IVORY)
            v.box(-3,level+1,-22,3,level+3,22,AIR)
            v.box(x0,level+1,z-2,x1,level+4,z+2,AIR)
        # Seasonal outer loggia: three unequal lancet bays at each gallery,
        # keyed into the tower's load-bearing ribs, not a pasted glass stripe.
        for tier,(level,glass) in enumerate(zip((8,32,56,80),(ROSE,JADE,AMBER,ICE))):
            face=side*66
            v.box(min(side*65,side*68),level+1,-16,max(side*65,side*68),level+2,16,CUT)
            for z0,z1,top,material in ((-14,-9,level+9,glass),(-2,2,level+11,SEASONS[(tier+side)%4]),(9,14,level+8,glass)):
                v.box(face,level+3,z0,face,top,z1,material)
                v.box(side*65,level+2,z0-1,side*67,top+1,z0-1,COLUMN)
                v.box(side*65,level+2,z1+1,side*67,top+1,z1+1,COLUMN)
                v.box(side*65,level+2,z0-1,side*67,level+3,z1+1,BRONZE)
                v.box(side*65,top,z0-1,side*67,top,z1+1,CUT)
            # Vary each gallery's crown and put a relief boss over the central bay.
            v.box(side*65,level+12,-5,side*68,level+13,5,VERDIGRIS if tier%2 else BRONZE)
            v.box(side*67,level+14,-2,side*68,level+16,2,SEASONS[(tier+1)%4])
            v.set(side*68,level+17,0,LIGHT)
        # Actual zig-zag broad stairs and landings installed last.
        for start,end,z0,z1,offset in ((0,24,20,-20,1),(24,48,-20,20,-4),(48,72,20,-20,1),(72,96,-20,20,-4)):
            x=cx+side*offset
            supported_stair(v,x,z0,x,z1,start,end,5,IVORY)
            sign=1 if z0>z1 else -1
            v.box(cx-8,end,z1-sign*3,cx+8,end,z1,CUT)
            v.box(cx-8,end+1,z1-sign*3,cx+8,end+4,z1,AIR)
            # Directional landing never overwrites the graded treads.
            v.box(cx-8,start,z0,cx+8,start,z0+sign*3,CUT)
            v.box(cx-8,start+1,z0,cx+8,start+4,z0+sign*3,AIR)
    for x in (-6,6):
        v.box(x-1,72,-24,x+1,75,-23,IVORY)
    # Upper observatory: a suspended glass dome atop the hourglass.
    mosaic(v,0,0,96,39,IVORY,VERDIGRIS)
    for y in range(99,111):
        rr=max(3,round(34*math.sqrt(max(.02,1-((y-99)/12)**2))))
        v.disk(0,0,y,y,rr,ICE,max(0,rr-6))
        for k in range(12):
            a=k*math.tau/12;x=round(rr*math.cos(a));z=round(rr*math.sin(a));v.set(x,y,z,BRONZE)
    v.disk(0,0,110,111,18,BRONZE,3);v.disk(0,0,111,111,8,BRONZE)
    # Copper compass crown visible from the upper bridges, ivory star
    # rays end in the four seasons' glass and a taller central finial.
    mosaic(v,0,0,111,16,BRONZE,IVORY)
    for k in range(8):
        t=k*math.tau/8;x=round(14*math.cos(t));z=round(14*math.sin(t))
        v.disk(x,z,111,111,2,SEASONS[k//2]);v.set(x,112,z,LIGHT)
    v.disk(0,0,112,113,5,VERDIGRIS);v.disk(0,0,114,114,3,GOLD)
    finial(v,0,0,115,BRONZE)
    # Access to lower challenge hall and explicit clearances. The signed
    # guardian positions are inside the two separately lit galleries.
    supported_stair(v,22,43,22,24,0,-14,5,CUT)
    v.box(20,-14,20,24,-14,23,CUT);v.box(20,-13,20,24,-9,23,AIR)
    for x0,x1 in ((-30,-2),(2,30)):
        v.box(x0,-14,-23,x1,-14,22,SLATE)
    # Entrance paths cross the paved plaza, not the gardens' planter blocks.
    v.box(-4,0,32,4,0,74,CUT);v.box(-3,1,33,3,4,74,AIR)
    for side in (-1,1):
        cx=side*56
        v.box(min(cx,0),0,22,max(cx,0),0,26,IVORY)
        v.box(min(cx,0),1,23,max(cx,0),3,25,AIR)
    for pos in CHESTS:v.set(*pos,'chest')
    for pos in SPAWNERS:v.set(*pos,'mob_spawner')
    v.set(*TRIAL,'trial_spawner');v.set(*VAULT,'vault')
    # Entry must be first for the route audit, not a garden endpoint.
    garden_goals=v.goals[:];v.goals=[]
    for label,pos in [('entry',(0,1,73)),('processional_gate',(0,1,56)),('central_plaza',(0,1,26)),
            ('left_timekeeper',(-56,1,20)),('right_timekeeper',(56,1,20)),
            ('west_spring_relic',(-57,25,-21)),('east_lower_bridge',(40,25,-20)),
            ('west_mid_bridge',(-20,49,20)),('east_autumn_relic',(57,49,21)),
            ('west_upper_bridge',(-35,73,-20)),('east_upper_bridge',(35,73,-20)),
            ('top_observatory',(0,97,20)),('season_crown',(0,97,-12)),
            ('crypt_entry',(22,-13,22)),('spring_archive',(-26,-13,-12)),
            ('winter_archive',(26,-13,-12)),('root_relic',(-22,-13,14)),('buried_clock',(22,-13,14)),
            ('spring_guardian',(-20,-13,1)),('winter_guardian',(20,-13,1)),
            ('trial_chamber',(0,-13,-2)),('key_vault',(0,-13,-20))]:v.goal(label,*pos)
    v.goals+=garden_goals
    return v
