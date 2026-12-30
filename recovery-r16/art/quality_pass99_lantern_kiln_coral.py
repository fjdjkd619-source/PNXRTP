"""P99: festival lantern avenues, pottery flue galleries, pearl-shell promenades."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
GLOW='yellow_stained_glass';RED='red_terracotta';PINK='pink_terracotta';PEARL='smooth_quartz';ROSE='pink_terracotta';PETAL='pink_stained_glass'

def duskpetal(v):
    p=protected_routes(v)
    # The festival's famous lantern towers become the destination of a
    # coherent night street: three large ornamental timber arches with
    # deep curved eaves, suspension lanterns, and real upper artisan walks.
    for z,h in ((0,16),(10,15),(20,13)):
        for side in (-1,1):
            x=side*9
            v.box(x-1,0,z-2,x+1,3,z+2,STONE)
            pillar(v,x,z,1,h-3,LOG,IVORY)
            v.box(x-1,h-4,z-1,x+1,h-3,z+1,RED)
        for x in range(-10,11):
            y=h-round(4*(abs(x)/10)**1.5)
            v.box(x,y-1,z-1,x,y,z+1,'dark_oak_planks')
            v.set(x,y+1,z,RED if x%4 else GOLD)
        for x in (-5,0,5):
            y=h-round(4*(abs(x)/10)**1.5)
            v.column(x,z,y-3,y-1,LOG)
            v.box(x-1,y-6,z-1,x+1,y-4,z+1,GLOW)
            v.box(x-1,y-7,z-1,x+1,y-7,z+1,RED);v.set(x,y-6,z,LIGHT)
    # Real upper artisan stations are linked to the existing festival
    # bridge on both sides, with an asymmetrical pair of open lantern
    # balconies instead of a second generic house row.
    for side in (-1,1):
        x=side*15;cz=15;deck=9
        for z in range(-9,16):
            v.box(x-2,deck,z,x+2,deck,z,WOOD);v.box(x-2,deck+1,z,x+2,deck+3,z,AIR)
            for dx in (-3,3):
                v.set(x+dx,deck+1,z,IVORY)
                if z%4==0:
                    v.line((x+dx,deck-6,z),(x+dx,deck,z),COLUMN,1)
                    pillar(v,x+dx,z,deck+2,deck+5,LOG,RED)
            if z%2==0:v.box(x-3,15,z,x+3,15,z+1,'dark_oak_planks' if side<0 else PINK)
        v.octagon(x,cz,deck,deck,4,CUT);v.octagon(x,cz,deck+1,deck+4,3,AIR)
        for dx,dz in ((-3,-3),(3,-3),(-3,3),(3,3)):pillar(v,x+dx,cz+dz,10,15,LOG,IVORY)
        for y in range(16,21 if side<0 else 19):
            rr=max(1,5-(y-16));v.octagon(x,cz,y,y,rr,RED if side<0 else PINK,max(1,rr-2))
        v.column(x,cz,15,21 if side<0 else 19,LOG)
        v.box(x-2,10,cz-2,x+2,10,cz-1,WOOD);v.set(x,11,cz-2,BOOK)
        v.goal('West festival lantern painting balcony' if side<0 else 'East festival silk canopy exchange',x,10,cz)
    restore(v,p)

def sunstone(v):
    p=protected_routes(v)
    # The amphora city gains two true upper industrial firing stacks.
    # Their expanded cylindrical flues and terracotta ribbing are
    # integral to the existing kilns; distinct heights, smoke vents and
    # service galleries retain the central amphora's dominant silhouette.
    for cx,cz,deck,h,r in ((-19,-19,25,39,5),(19,-19,28,44,6)):
        v.octagon(cx,cz,12,h-5,r,BRICK,r-2);v.octagon(cx,cz,13,h-6,r-2,AIR)
        v.octagon(cx,cz,deck,deck,r-1,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            pillar(v,x,z,12,h-4,COLUMN,COPPER)
            for y in (18,25,32):
                if y+3<h-4:v.box(x-1,y,z-1,x+1,y+3,z+1,TEAL)
        # Dramatic hollow throat and stepped projecting smoke flue collar.
        for y in range(h-4,h+1):
            rr=max(3,round(r+(y-h+4)/3));v.octagon(cx,cz,y,y,rr,COPPER if y%2 else BRICK,rr-2)
        ex,ez=supported_spiral(v,cx,cz,1,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West glazed flue inspection gallery' if cx<0 else 'East firing temperature ledger gallery',cx,deck+1,cz)
    # Curved transverse service catwalk provides realistic upper
    # access and contrasts dark teal roof bands against red clay.
    for x in range(-19,20):
        y=25+round((x+19)*3/38);z=-19+round(5*(1-(x/19)**2))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%4==0:
                v.line((x,y-8,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL)
    for cx,deck in ((-19,25),(19,28)):
        ex,ez=supported_spiral(v,cx,-19,1,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    v.goal('Upper pottery firing service catwalk',0,28,-14)
    restore(v,p)

def coralwake(v):
    p=protected_routes(v)
    # The shell-shaped archive extends into two differently curved
    # pearl balconies around the outer tide garden. The enclosed rooms
    # and all exact original diagnostic-water cells stay intact.
    for cx,cz,deck,r,h in ((-17,12,10,5,21),(17,12,11,5,23)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,deck-5,z),(x,deck,z),PEARL,1)
            pillar(v,x,z,deck+1,deck+5,COLUMN,ROSE)
        for y in range(deck+6,h+1):
            rr=max(1,round(r*((h+1-y)/(h-deck-5))**(.55 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,PETAL if cx<0 else PEARL,max(1,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,PEARL,rr)
        v.column(cx,cz,deck+5,h+1,COLUMN)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West upper pearl manuscript terrace' if cx<0 else 'East shell tide-reading terrace',cx,deck+1,cz)
        # A graded path from the previous upper archive galleries.
        x0=-25 if cx<0 else 21;z0=3 if cx<0 else -4;y0=8 if cx<0 else 9
        for i in range(19):
            t=i/18;x=round(x0+(cx-x0)*t);z=round(z0+(cz-z0)*t);y=y0+round((deck-y0)*t)
            v.box(x-1,y,z-1,x+1,y,z+1,CUT);v.box(x-1,y+1,z-1,x+1,y+3,z+1,AIR)
            if i%4==0:
                for dx in (-2,2):v.line((x+dx,max(1,y-4),z),(x+dx,y,z),PEARL,1)
    # Open coral-rib gallery bridges the two pearl balconies in front of
    # the shell vault, with a scalloped rose canopy and luminous lamps.
    for x in range(-17,18):
        y=10+round((x+17)/34);z=12+round(5*(1-(x/17)**2))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,PEARL)
            if x%4==0:
                v.line((x,y-5,z+dz),(x,y,z+dz),PEARL,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,ROSE)
        v.box(x,y+6,z-3,x,y+6,z+3,PETAL)
    v.goal('Pearlfront curved tide promenade',0,11,17)
    restore(v,p)
