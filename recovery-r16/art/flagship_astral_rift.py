"""Flagship draft: original fantasy architecture, not a reskin of Astral Gate.
Dominant interlocked celestial rings, two inhabited elevated islands and hidden vault.
Loot is a separately verified native-actor extension, not counted as present in this geometry."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from terrain_clearance import clear_supported_paths

# Each chest has an authored native Bedrock item inventory; fixed location and
# slots avoid accidental loot duplication on retry. Actual holder persistence
# must be proven separately before inclusion in active content.
CHESTS={
 (-17,-10,12):("Rift Reliquary",[(4,"echo_shard",2),(13,"amethyst_shard",5),(20,"diamond",1)]),
 (17,-10,12):("Guardian Cache",[(3,"ender_pearl",3),(9,"gold_ingot",4),(18,"experience_bottle",2)]),
 (-80,61,15):("West Sky Archive",[(2,"compass",1),(11,"book",3),(21,"emerald",2)]),
 (80,61,15):("East Sky Archive",[(4,"spyglass",1),(12,"amethyst_shard",4),(19,"gold_ingot",2)]),
 (-41,95,5):("North Star Reward",[(8,"ender_eye",1),(15,"diamond",1),(22,"echo_shard",1)]),
 (41,95,5):("Moonstar Reward",[(5,"ender_pearl",2),(13,"amethyst_shard",6),(23,"emerald",3)]),
}
SPAWNERS={(-11,-10,10):"minecraft:skeleton",(11,-10,10):"minecraft:stray"}

def astral_rift():
    v=Voxels(radius=105,low=-18,high=145)
    # Deep carved star-shaped base and multilayer processional stairs.
    v.octagon(0,0,-12,-8,40,DARK);v.octagon(0,0,-7,-4,45,SLATE)
    v.octagon(0,0,-3,0,49,STONE);v.octagon(0,0,1,1,47,WHITE)
    v.octagon(0,0,1,1,44,DARK,37);mosaic(v,0,-20,1,16,IVORY,PURPLE)
    v.box(-6,-5,-69,6,0,-45,PRISM);v.box(-6,1,-69,6,1,-45,IVORY)
    for x in (-7,7):
        for z in range(-65,-45,6):pillar(v,x,z,2,12,COLUMN,TEAL);v.set(x,13,z,LIGHT)
    # Hidden undercroft, real entrance descending from the plaza, branching chambers.
    v.box(-24,-10,-20,24,-2,18,AIR);v.box(-24,-11,-20,24,-11,18,SLATE)
    v.box(-24,-10,-20,-20,-2,18,DARK);v.box(20,-10,-20,24,-2,18,DARK)
    for x in (-13,13):
        v.box(x-5,-10,8,x+5,-2,17,PRISM);v.box(x-4,-10,9,x+4,-3,16,AIR)
        v.box(x-2,-10,7,x+2,-6,9,AIR)
        for t in (-3,3):v.column(x+t,15,-10,-6,AMETHYST)
    supported_stair(v,0,-38,0,-20,1,-11,7,CUT)
    v.box(-3,-10,-20,3,-7,7,AIR);v.box(-3,-11,-20,3,-11,7,CUT)
    # Huge upright portal-ring: double toroid, crystalline inset and multidimensional ribs.
    for z in range(-5,6):
        for x in range(-43,44):
            for y in range(3,90):
                r2=x*x+(y-46)*(y-46)
                if 34*34<=r2<=42*42:
                    material=IVORY if r2>=40*40 or r2<=35*35 else TEAL
                    if abs(z)>=4 and 36*36<=r2<=39*39:material=AMETHYST if (x+y)%5 else GOLD
                    v.set(x,y,z,material)
    for k in range(16):
        t=k*math.tau/16;cx=round(40*math.cos(t));cy=46+round(40*math.sin(t))
        v.box(cx-2,cy-2,-7,cx+2,cy+2,7,CUT)
        v.box(cx-1,cy-1,-8,cx+1,cy+1,-7,LIGHT);v.box(cx-1,cy-1,7,cx+1,cy+1,8,LIGHT)
        if k%2==0:
            end=(round(47*math.cos(t)),46+round(47*math.sin(t)),0)
            v.line((cx,cy,0),end,AMETHYST,1)
    # Pylon towers at ±39: accessible vertical circulation connects plazas to
    # living sky gardens. Elaborate buttresses and nested stained-glass windows.
    for side in (-1,1):
        cx=side*39
        v.octagon(cx,0,2,60,11,DARK,9);v.octagon(cx,0,1,1,12,CUT)
        v.box(cx-3,2,-12,cx+3,8,-9,AIR)
        v.box(cx-3,1,-27,cx+3,1,-10,IVORY)
        for z in (-8,8):
            for x in (cx-8,cx+8):
                v.column(x,z,2,58,IVORY)
        for y in (11,23,35,47,59):
            v.octagon(cx,0,y,y,12,CUT,9)
            v.octagon(cx,0,y+1,y+1,12,TEAL,10)
            for x in (-5,5):
                v.box(cx+x-1,y+2,-11,cx+x+1,y+7,-11,ICE)
                v.box(cx+x-1,y+2,11,cx+x+1,y+7,11,BLUE)
        # Real spiral stair within shell, leave route to the elevated west/east wing.
        v.octagon(cx,0,60,60,11,IVORY,5)
        ex,ez=supported_spiral(v,cx,0,2,60,8)
        v.set(ex,60,ez,STONE);v.box(ex-1,61,ez-1,ex+1,63,ez+1,AIR)
        v.box(min(cx+side*9,cx+side*13),61,-4,max(cx+side*9,cx+side*13),67,4,AIR)
        v.box(min(cx+side*7,cx+side*13),60,-4,max(cx+side*7,cx+side*13),60,4,PRISM)
        # Ribbed upper pinnacles outline a grand silhouette.
        for y in range(67,100):
            r=max(1,round(10*(1-(y-67)/34)**.73))
            for z in (-r,r):
                v.box(cx-1,y,z-1,cx+1,y,z+1,IVORY)
            for x in (cx-r,cx+r):
                v.box(x-1,y,-1,x+1,y,1,PURPLE)
        v.column(cx,0,65,101,AMETHYST);v.set(cx,102,0,LIGHT);finial(v,cx,0,103,GOLD)
        v.goal(('west' if side<0 else 'east')+' main tower gallery',ex,61,ez)
    # Orbital lower ring and radial walkways, connected to both pylon galleries.
    v.disk(0,0,60,60,54,TEAL,48);v.disk(0,0,60,60,53,IVORY,51)
    for x,z in circle_points(0,0,54)[::4]:
        v.box(x-1,59,z-1,x+1,59,z+1,CUT);v.set(x,60,z,CUT);v.set(x,61,z,PRISM)
    for side in (-1,1):
        v.box(min(side*37,side*76),60,-4,max(side*37,side*76),60,4,PRISM)
        for n in range(43,74,6):
            x=side*n
            v.box(x-1,59,-5,x+1,59,5,CUT);v.set(x,61,-5,LIGHT);v.set(x,61,5,LIGHT)
        # Suspended inhabited district, jagged taper below, terraced natural surface.
        cx=side*75
        for y in range(33,59):
            r=max(1,round(21*((y-32)/26)**.65))
            v.disk(cx,0,y,y,r,SLATE if y%5 else AMETHYST)
        v.octagon(cx,0,58,60,22,STONE);v.octagon(cx,0,60,60,21,GARDEN)
        v.box(cx-4,60,-21,cx+4,60,21,IVORY);v.box(cx-21,60,-4,cx+21,60,4,IVORY)
        # Open arcades and accessible library/trophy room on side island.
        for sx in (-1,1):
            for zz in (-14,-6,6,14):
                pillar(v,cx+sx*14,zz,61,76,IVORY,CUT)
                v.box(cx+sx*13,76,zz-2,cx+sx*15,77,zz+2,TEAL)
            v.box(cx+sx*13,77,-15,cx+sx*15,77,15,CUT)
        v.box(cx-9,60,9,cx+9,60,18,CUT)
        v.box(cx-9,61,9,cx+9,72,18,WHITE);v.box(cx-8,61,10,cx+8,71,17,AIR)
        v.box(cx-2,61,8,cx+2,66,10,AIR)
        for off in (-5,5):
            v.box(cx+off-1,64,18,cx+off+1,69,18,CYAN)
            v.box(cx+off-2,63,18,cx+off+2,63,19,CUT)
        for x in (cx-7,cx+7):
            v.box(x,61,12,x,67,16,BOOK)
        for y in range(73,83):
            half=max(1,10-(y-73));v.box(cx-half,y,8,cx+half,y,19,PURPLE if y%3 else CUT)
        # Stone bridges back into main ring, catwalks and gardens.
        v.box(min(cx,side*52),60,-3,max(cx,side*52),60,3,IVORY)
        for zz in (-12,12):
            garden(v,cx-7,zz,60,3);garden(v,cx+7,zz,60,3)
        v.goal(('west' if side<0 else 'east')+' floating district',cx,61,0)
        v.goal(('west' if side<0 else 'east')+' hidden archive',cx,61,14)
    # Second orbital ring high above the first. Its curved chains are fused to
    # the upright rift and main tower ribs, so it is a designed monumental object.
    v.disk(0,0,94,94,40,TEAL,35);v.disk(0,0,95,95,40,IVORY,39)
    for k in range(8):
        t=k*math.tau/8;x=round(40*math.cos(t));z=round(40*math.sin(t))
        bx=round(52*math.cos(t));bz=round(52*math.sin(t))
        points=[]
        for j in range(35):
            q=j/34;y=60+j;rr=(1-q)*52+q*40+7*math.sin(math.pi*q)
            points.append((round(rr*math.cos(t)),y,round(rr*math.sin(t))))
        for a,b in zip(points,points[1:]):v.line(a,b,CUT,1)
        v.box(x-1,94,z-1,x+1,96,z+1,PRISM);v.set(x,97,z,LIGHT)
    # Upper observation loop is actually reachable rather than exclusive flying decoration.
    for side in (-1,1):
        cx=side*39
        v.octagon(cx,0,61,94,8,PRISM,6)
        for y in (70,80,90):v.octagon(cx,0,y,y,9,CUT,7)
        for x,z in ((cx-7,-3),(cx+7,-3),(cx-7,3),(cx+7,3)):
            v.box(x,66,z,x,88,z,ICE)
        v.box(cx-3,61,-9,cx+3,66,-6,AIR)
        v.box(cx-10,61,-3,cx+10,65,3,AIR)
        v.box(cx-10,60,-3,cx+10,60,3,IVORY)
        v.octagon(cx,0,94,94,9,CUT,3)
        sx,sz=supported_spiral(v,cx,0,61,94,5)
        v.set(sx,94,sz,STONE);v.box(sx-1,95,sz-1,sx+1,97,sz+1,AIR)
        v.box(cx-8,95,-3,cx+8,99,3,AIR)
        v.box(cx-8,94,-3,cx+8,94,3,IVORY)
        v.column(cx,0,95,103,AMETHYST)
        sx,sz=supported_spiral(v,cx,0,61,94,5)
        v.set(sx,94,sz,STONE);v.box(sx-1,95,sz-1,sx+1,97,sz+1,AIR)
        # Reopen the last lower stair treads after adding the upper deck;
        # lower floor edges must not block their two-block headroom.
        lx,lz=supported_spiral(v,cx,0,2,60,8)
        v.set(lx,60,lz,STONE);v.box(lx-1,61,lz-1,lx+1,63,lz+1,AIR)
        v.goal(('west' if side<0 else 'east')+' upper observatory',sx,95,sz)
    # Rich ground-side star courts, expressive ribbed obelisks and coloured
    # floor patterns at human scale rather than an empty giant slab.
    for side in (-1,1):
        for zz in (-24,24):
            cx=side*26
            mosaic(v,cx,zz,1,7,IVORY,TEAL)
            for x,z in ((cx-5,zz-5),(cx+5,zz-5),(cx-5,zz+5),(cx+5,zz+5)):
                pillar(v,x,z,2,12,COLUMN,CUT)
                v.box(x-1,12,z-1,x+1,13,z+1,TEAL);v.set(x,14,z,LIGHT)
            for y in range(13,20):
                rad=max(1,7-(y-13));v.octagon(cx,zz,y,y,rad,PURPLE if y%2 else IVORY,max(0,rad-2))
            v.column(cx,zz,2,9,AMETHYST);v.set(cx,10,zz,LIGHT)
            for x in (cx-3,cx+3):
                garden(v,x,zz-8,1,2)
        for z in range(-39,40,9):
            x=side*43
            if (abs(x)+abs(z))<=70:
                v.box(x-1,1,z-1,x+1,1,z+1,DARK)
                v.column(x,z,2,7,AMETHYST);v.set(x,8,z,LIGHT)
    # Accessible hidden crypt and monumental plaza anchors.
    for g in [('processional quay',0,2,-67),('rift court',8,2,-34),('portal crossing',0,2,-12),
              ('vault descending landing',0,-10,-20),('west relic chamber',-13,-10,14),('east relic chamber',13,-10,14),
              ('south sky ring',0,61,-50),('north sky ring',0,61,50)]:
        v.goal(*g)
    for x,y,z in CHESTS:
        assert v.at(x,y-1,z)>1 and v.at(x,y,z)<=1 and v.at(x,y+1,z)<=1
        v.set(x,y,z,'chest')
    for x,y,z in SPAWNERS:
        assert v.at(x,y-1,z)>1 and v.at(x,y,z)<=1
        v.set(x,y,z,'mob_spawner')
    v.goals.sort(key=lambda g:(g[0]!='processional quay',g[0]))
    return v

if __name__=='__main__':
    from preview import route_audit,render
    from compose_natural_draft import check_geometry
    from pathlib import Path
    v=astral_rift()
    # Draft only: explicitly report incomplete paths instead of hiding them.
    print('geometry',metrics(v));print('routes',route_audit(v))
    print('clearance',clear_supported_paths(v))
    render(v,Path('/workspace/scratch/b80cb01a06ab/r16-perf/astral-rift-first.png'))
    print(check_geometry(v))
