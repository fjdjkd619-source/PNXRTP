"""P101: Worldheart transfer court, royal lunar promenade, inhabited vine arbors."""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
BLACK='polished_blackstone';IRON='iron_block';GLOW='shroomlight';VINE='azalea_leaves';PURPLEW='purple_terracotta'

def worldheart(v):
    p=protected_routes(v)
    from flagship_worldheart_forge import CHESTS,SPAWNERS
    for x,y,z in set(CHESTS)|set(SPAWNERS):
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):q=(x+dx,y+dy,z+dz);p[q]=v.at(*q)
    # A full processional ore-transfer court rises over the already
    # inhabited northern foundry plaza. Large exposed bronze trusses,
    # tapered stone piers and a real elevated maintenance crossing
    # differentiate it from the art-only suspended version's lower lodges.
    for cx,cz,deck,h in ((-13,37,17,36),(13,37,19,32)):
        v.octagon(cx,cz,0,0,5,CUT)
        for dx in (-4,4):
            for dz in (-4,4):
                x=cx+dx;z=cz+dz;v.box(x-1,0,z-1,x+1,3,z+1,BLACK)
                v.line((x,3,z),(x,h-5,z),COLUMN,1)
                v.line((x,5,z),(cx-dx,h-6,cz-dz),COPPER,1)
        v.box(cx-5,deck,cz-5,cx+5,deck,cz+5,IRON);v.box(cx-4,deck+1,cz-4,cx+4,deck+5,cz+4,AIR)
        for z in (cz-5,cz+5):arch(v,cx,deck+1,z,4,7,2,IRON,COPPER)
        v.box(cx-5,deck+8,cz-5,cx+5,deck+8,cz+5,BLACK)
        for y in range(deck+9,h+1):
            rr=max(1,6-(y-deck-9)//2);v.octagon(cx,cz,y,y,rr,COPPER,max(1,rr-2))
        v.column(cx,cz,deck+8,h+1,COLUMN)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        v.goal('West ore-transfer dispatch gallery' if cx<0 else 'East foundry weighing station',cx,deck+1,cz)
    for x in range(-13,14):
        y=17+round((x+13)*2/26);z=37
        v.box(x,y,z-2,x,y,z+2,IRON);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,COPPER)
            if x%4==0:
                v.line((x,y-8,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
        v.box(x,y+6,z-3,x,y+6,z+3,BLACK)
    # Suspended industrial load, static and visibly attached overhead.
    for x in (-3,3):v.column(x,37,14,17,IRON)
    v.box(-3,12,35,3,13,39,BLACK);v.box(-2,14,36,2,14,38,COPPER)
    for cx,deck in ((-13,17),(13,19)):
        ex,ez=supported_spiral(v,cx,37,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    v.goal('Foundry north upper transfer crossing',0,19,37)
    restore(v,p)

def crescent(v):
    p=protected_routes(v)
    # The elegant crescent now has a high open inner royal promenade
    # following the lunar curve. The eastern music room and western
    # delegation chambers gain separate viewing galleries inside the
    # existing tip towers; real spiral stair access from the ground.
    for side in (-1,1):
        cx=side*29;cz=7;deck=14
        v.octagon(cx,cz,deck,deck,8,CUT);v.octagon(cx,cz,deck+1,deck+5,7,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(8*math.cos(a));z=cz+round(8*math.sin(a))
            pillar(v,x,z,deck+1,deck+5,COLUMN,TEAL)
        v.box(cx-3,deck+1,cz-3,cx+3,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.goal('West moon delegation upper gallery' if side<0 else 'East moon musicians upper gallery',cx,deck+1,cz)
    # Curved high bridge between the two towers, with bright pilasters
    # rising from stone brackets and open sightlines across the gardens.
    for i in range(-90,91):
        t=(i+90)/180;x=round(-29+58*t);z=7+round(9*math.sin(t*math.pi));y=14+round(2*math.sin(t*math.pi))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if i%12==0:
                v.line((x,y-8,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,TEAL)
        # Open central lunar axis, roofed outer arc only.
        if abs(x)>9:v.box(x,y+6,z-3,x,y+6,z+3,BLUE)
    v.goal('Curved high lunar garden promenade',0,17,16)
    for cx in (-29,29):
        ex,ez=supported_spiral(v,cx,7,0,14,3);v.box(ex,15,ez,ex,17,ez,AIR)
    restore(v,p)

def starvine(v):
    p=protected_routes(v)
    # Distinct vine-covered bridges retain the three land masses and
    # previous slopes, but become living architectural promenades rather
    # than bare plank strips. Trellis vines and carved lanterns follow
    # actual walking headroom and supported steps.
    for x in range(-19,-8):
        y=round((x+19)*8/10)
        if x%3==0:
            for z in (1,5):v.line((x,y,z),(x,y+5,z),LOG,1)
        v.box(x,y+6,1,x,y+6,5,WOOD)
        v.box(x,y+7,1,x,y+7,5,VINE)
        if x%3==0:v.set(x,y+5,3,LIGHT)
    for x in range(8,20):
        y=8+round((x-8)*4/11)
        if x%3==0:
            for z in (1,5):v.line((x,y,z),(x,y+5,z),LOG,1)
        v.box(x,y+6,1,x,y+6,5,WOOD)
        v.box(x,y+7,1,x,y+7,5,VINE)
        if x%3==0:v.set(x,y+5,3,LIGHT)
    # Upper vintners' working lofts are intentionally small and cozy,
    # one open grape drying studio, one sheltered cellar ledger room.
    for cx,cz,ground,deck,r,h in ((-31,-7,0,10,5,20),(31,-6,12,22,5,33)):
        v.octagon(cx,cz,deck,deck,r,WOOD);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        for dx,dz in ((-4,-4),(4,-4),(-4,4),(4,4)):
            x=cx+dx;z=cz+dz;v.line((x,ground+3,z),(x,deck,z),LOG,1);pillar(v,x,z,deck+1,deck+6,LOG,IVORY)
        for x in range(cx-6,cx+7):
            y=deck+6+round((4 if cx<0 else 5)*(1-abs(x-cx)/6))
            v.box(x,y-1,cz-5,x,y,cz+5,PURPLEW if cx<0 else WOOD)
            v.box(x,y+1,cz+4,x,y+1,cz+5,VINE)
        v.box(cx-5,deck,-7,cx,deck,-5,WOOD);v.box(cx-5,deck+1,-7,cx,deck+3,-5,AIR)
        supported_stair(v,cx-5,4,cx-5,-6,ground,deck,1,WOOD)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West hanging grape drying loft' if cx<0 else 'East high vineyard cellar ledger',cx,deck+1,cz)
    restore(v,p)
