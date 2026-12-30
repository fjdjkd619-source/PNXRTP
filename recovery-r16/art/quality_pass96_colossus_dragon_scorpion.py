"""P96: mechanical shoulder galleries, dragon gate wing structure, claw bastions."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
OBSIDIAN='crying_obsidian';RUBY='red_stained_glass'

def colossus(v):
    p=protected_routes(v)
    # The colossal automaton receives two genuinely occupied shoulder
    # stations, projecting on the rear quarters. Its giant articulated
    # arms and original heart, guardians, legs and crown remain intact.
    for cx,cz,r,h in ((-26,-11,7,92),(26,-11,6,89)):
        v.octagon(cx,cz,76,76,r,CUT);v.octagon(cx,cz,77,82,r-2,AIR)
        for t in range(0,360,45):
            a=t*math.tau/360;x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,65,z+4),(x,76,z),COLUMN,1)
            pillar(v,x,z,77,83,COLUMN,TEAL)
        for y in range(84,h+1):
            rr=max(1,round(r*((h+1-y)/(h-83))**(.65 if cx<0 else 1.15)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else PURPLE,max(1,rr-2))
        v.column(cx,cz,83,h+1,COLUMN)
        v.box(cx-3,77,cz-3,cx+3,77,cz-2,WOOD);v.set(cx,78,cz-3,BOOK)
        v.box(min(cx,0),76,cz-1,max(cx,0),76,cz+1,CUT);v.box(min(cx,0),77,cz-1,max(cx,0),79,cz+1,AIR)
        v.goal('West shoulder optics technician gallery' if cx<0 else 'East shoulder signal relay station',cx,77,cz)
    # Distinct sculptural facial nose and jaw planes, broad clear
    # contrasting face rather than a visually anonymous octagonal head.
    v.box(-2,91,14,2,98,17,IVORY);v.box(-3,91,17,3,93,18,CUT)
    v.box(-5,87,14,5,89,17,SLATE);v.box(-4,88,17,4,89,18,TEAL)
    for side in (-1,1):
        for i in range(9):
            x=side*(4+i);y=86+round(i*.6);z=15+round(2*math.sin(i*math.pi/8))
            v.box(x-1,y,z-1,x+1,y+1,z+1,IVORY)
            v.set(x,y+2,z+1,GOLD)
        # Strong exposed armor plate bevels and recessed crystal inserts
        # around shoulders and upper outer chest, visible at distance.
        for i in range(12):
            x=side*(19+i);y=72+round(4*math.sin(i*math.pi/11));z=12-round(i*.2)
            v.box(x-1,y-2,z-1,x+1,y+2,z+1,CUT)
            v.set(x,y,z+2,AMETHYST if i%3 else LIGHT)
    restore(v,p)

def dragon(v):
    p=protected_routes(v)
    # Enlarge the dragon face and add raised contrasting eye sockets,
    # nasal bridge, teeth, swept horns and fully volumetric wing relief.
    # The existing road and crown chamber below remain traversable.
    v.box(-5,26,17,5,30,20,OBSIDIAN)
    v.box(-3,27,20,3,29,22,COPPER)
    for x in (-2,2):v.box(x-1,28,21,x+1,29,22,DARK)
    for side in (-1,1):
        for i in range(8):
            x=side*(4+i);y=34+round(5*(i/7));z=17-round(i*.6)
            v.box(x-1,y-1,z-1,x+1,y+1,z+1,IVORY if i%3 else COPPER)
        for i in range(12):
            x=side*(14+i);y=39+round(10*math.sin(i*math.pi/22));z=14-round(i*.6)
            v.line((x,y,z),(x,y-3,z),IVORY,1)
        # Bat-wing-shaped silhouette sweeps far up and outward, with
        # bronze raised spars and dark translucent membranes. Curved
        # trailing scallops are intentionally asymmetric between towers.
        for i in range(28):
            t=i/27;x=side*round(14+28*t);y=34+round((13 if side<0 else 10)*math.sin(t*math.pi*.71));z=13-round(8*t)
            bottom=y-3-round(8*abs(math.sin(t*3*math.pi)))
            v.box(x-1,bottom,z,x+1,y,z+1,SLATE if i%3 else OBSIDIAN)
            v.box(x-1,y,z-1,x+1,y+1,z+1,COPPER)
            if i%7==0:v.line((side*14,28,12),(x,y,z),IVORY,1)
    # Occupied high watch balconies projecting from dark front tower
    # faces, with broad deep traceried arches and actual internal stair.
    for cx,cz,deck in ((-26,15,22),(26,15,24)):
        v.box(cx-5,deck,cz-3,cx+5,deck,cz+5,CUT)
        v.box(cx-4,deck+1,cz-3,cx+4,deck+5,cz+4,AIR)
        for x in (cx-5,cx+5):
            v.line((x,deck-9,cz-2),(x,deck,cz+5),COLUMN,1)
            for z in (cz-3,cz+5):pillar(v,x,z,deck+1,deck+7,COLUMN,COPPER)
        arch(v,cx,deck+1,cz+5,4,7,2,IVORY,GOLD)
        v.box(cx-5,deck+8,cz-3,cx+5,deck+8,cz+5,COPPER)
        v.box(cx-2,deck+1,cz+2,cx+2,deck+1,cz+3,WOOD);v.set(cx,deck+2,cz+2,BOOK)
        end=2+deck-15
        supported_stair(v,cx+4,2,cx+4,end,15,deck,1,CUT)
        v.box(cx,deck,end,cx+4,deck,15,CUT);v.box(cx,deck+1,end,cx+4,deck+3,15,AIR)
        v.goal('West dragon wing watch loggia' if cx<0 else 'East dragon horn signal loggia',cx,deck+1,cz)
    restore(v,p)

def scorpion(v):
    p=protected_routes(v)
    # Each giant claw becomes a recognizably split sculpted bastion with
    # real upper inspection gallery, not a row of ornamental small blocks.
    for side in (-1,1):
        cx=side*24;cz=-30;deck=20 if side<0 else 22
        v.octagon(cx,cz,deck,deck,5,CUT);v.octagon(cx,cz,deck+1,deck+5,4,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(5*math.cos(a));z=cz+round(5*math.sin(a))
            v.line((x,deck-7,z+3),(x,deck,z),COLUMN,1)
            pillar(v,x,z,deck+1,deck+6,COLUMN,COPPER)
        for y in range(deck+7,deck+13):
            rr=max(1,6-(y-deck-7));v.octagon(cx,cz,y,y,rr,SLATE if side<0 else DARK,max(1,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,COPPER,rr)
        v.column(cx,cz,deck+6,deck+13,COLUMN)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West claw armorer high gallery' if side<0 else 'East pincer signal gallery',cx,deck+1,cz)
        # Massive split articulated claws shine with warm contrast,
        # their thick tapering edges and separated space read from afar.
        for direction in (-1,1):
            prev=(cx,deck+2,cz)
            for i in range(10):
                t=i/9;x=cx+direction*round(7*math.sin(t*math.pi*.65));z=cz-round(10*t);y=deck+3+round(3*t)
                cur=(x,y,z);v.line(prev,cur,CUT,2 if i<5 else 1);v.set(x,y+2,z,GOLD if i%3==0 else COPPER);prev=cur
        # Curve a genuine walkable bridge from the pre-existing high
        # carapace archive (deck19) to each claw's observation station.
        v.box(min(0,side*6),19,-6,max(0,side*6),19,-4,CUT);v.box(min(0,side*6),20,-6,max(0,side*6),22,-4,AIR)
        for i in range(25):
            t=i/24;x=side*round(5+19*t);z=round(-5+(cz+5)*t);y=19+round((deck-19)*t)
            v.box(x-1,y,z-1,x+1,y,z+1,CUT);v.box(x-1,y+1,z-1,x+1,y+3,z+1,AIR)
            for dz in (-2,2):
                v.set(x,y+1,z+dz,IVORY)
                if i%4==0:
                    v.line((x,y-7,z+dz),(x,y,z+dz),COLUMN,1)
                    pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
        # Independent actual ground access inside the plated claw pillar;
        # the upper connecting arm remains as a second elevated route.
        v.octagon(cx,cz,0,deck,4,DARK,2)
        v.octagon(cx,cz,1,deck-1,2,AIR)
        v.box(cx-1,1,cz+3,cx+1,4,cz+5,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-1,0,cz+4,cx+1,0,-18,CUT);v.box(cx-1,1,cz+4,cx+1,3,-18,AIR)
    restore(v,p)
    # The curved approach and tapered claw tips leave specific detached
    # copper/gold ornamental fragments after carving. Remove only those
    # known fragments, never the main authored support or route cells.
    for pos in ((-31,28,-39),(-30,27,-36),(-30,28,-40),(-18,27,-36),(-18,28,-40),(-17,22,-25),(-17,28,-39),(-8,21,-12),(-7,21,-12),(-7,21,-11),(-7,21,-10),(-5,21,-8),(-4,21,-8),(-4,21,-7),(-4,21,-6),(4,21,-8),(4,21,-7),(4,21,-6),(5,21,-8),(7,21,-12),(7,21,-11),(7,21,-10),(8,21,-12),(17,23,-25),(17,30,-39),(18,28,-34),(18,29,-36),(18,30,-40),(30,28,-34),(30,29,-36),(30,30,-40),(31,30,-39)):
        if v.names[v.at(*pos)] in (COPPER,GOLD):v.set(*pos,AIR)
