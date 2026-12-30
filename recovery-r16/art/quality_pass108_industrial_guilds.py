"""P108: casting galleries, monumental forge hall, mint loggia and assay bridge."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
PATINA='oxidized_copper';BRONZE='cut_copper';RUBY='red_stained_glass';ONYX='polished_blackstone_bricks'
def foundry(v):
    import flagship_ashenbell_foundry as m
    p=keep(v,m)
    # Upper foreman's observation gallery overlooking western casting beds.
    v.box(-28,7,-4,-12,7,6,WOOD);v.box(-27,8,-3,-12,11,5,AIR)
    for x in (-27,-23,-19,-15):
        pillar(v,x,-4,1,7,COLUMN,COPPER);v.line((x,4,-4),(x,7,-1),CUT,1)
        v.box(x-1,8,-4,x+1,8,-4,IVORY)
    supported_stair(v,-23,-2,-23,5,0,7,1,CUT)
    v.box(-23,7,3,-19,7,5,WOOD);v.box(-23,8,3,-19,10,5,AIR)
    v.box(-25,7,-3,-18,7,-2,WOOD);v.box(-25,8,-3,-18,10,-2,AIR)
    v.box(-15,8,2,-13,8,4,WOOD);v.set(-14,9,3,BOOK)
    supported_stair(v,-23,-2,-23,5,0,7,1,CUT)
    v.goal('West casting foreman upper observation gallery',-19,8,-2)
    # Upper belfry frame should be a crafted monumental machine; use
    # copper-clad diagonal trusses to support the original bell roof.
    for side in (-1,1):
        x=side*12
        for z in (-4,4):
            v.line((x,28,z),(side*8,40,z),COLUMN,1)
            v.line((side*8,40,z),(x,49,z),COPPER,1)
        v.box(x-1,36,-5,x+1,37,5,IVORY)
    # A separate east casting ladle canopy, roof visible beyond chimney.
    for x in range(13,27):
        y=21+round(5*(1-((x-20)/7)**2));v.box(x,y-1,-5,x,y,1,PATINA)
        if x%3==0:v.set(x,y+1,-5,IVORY)
    for x in (13,26):v.column(x,-4,13,22,COLUMN)
    restore(v,p)

def dawnforge(v):
    import flagship_dawnforge_anvil_guild as m
    p=keep(v,m)
    # The upper anvil itself becomes occupied as a tall assembly hall with
    # real stairs from pattern gallery, rows of tool stands and apertures.
    v.box(-25,23,-10,28,23,10,CUT);v.box(-24,24,-10,27,28,10,AIR)
    supported_stair(v,5,-4,5,5,14,23,1,CUT)
    v.box(5,23,4,12,23,5,CUT);v.box(5,24,4,12,26,5,AIR)
    v.box(5,23,-1,12,23,0,CUT);v.box(5,24,-1,12,26,0,AIR)
    for x in (-20,-10,18,24):
        for z in (-9,9):
            pillar(v,x,z,24,29,COLUMN,BRONZE)
            v.box(x-2,24,z+(1 if z<0 else -2),x+2,24,z+(2 if z<0 else -1),WOOD)
            v.set(x,25,z+(2 if z<0 else -2),COPPER if x<0 else GOLD)
    supported_stair(v,5,-4,5,5,14,23,1,CUT)
    v.goal('Upper anvil grand tool assembly aisle',18,24,0)
    # Expressive carved crucible vents make the front and rear of the
    # broad anvil distinct, rather than a long uniform rectangle.
    for z in (-14,14):
        side=1 if z>0 else -1
        for x,h in ((-21,6),(-11,5),(11,5),(24,7)):
            for dx in range(-3,4):
                y=23+h-round(abs(dx)*1.25);v.box(x+dx,y,z,x+dx,y+1,z+side,IVORY)
            v.box(x-1,24,z,x+1,27,z+side,RUBY)
            for xx in (x-4,x+4):v.line((xx,21,z),(xx,29,z),BRONZE,1)
            v.box(x-4,22,z+side,x+4,22,z+side,SLATE)
    restore(v,p)

def mint(v):
    import flagship_copperleaf_royal_mint as m
    p=keep(v,m)
    # Second-level royal counting gallery becomes a deep public loggia
    # flanked by side balconies and actual seating/checking niches.
    v.box(-11,9,-10,11,9,-3,CUT);v.box(-10,10,-10,10,14,-3,AIR)
    for x in (-10,-5,5,10):
        pillar(v,x,-3,1,15,COLUMN,BRONZE)
        v.line((x,6,-5),(x,9,-3),CUT,1)
    for x in range(-11,12):
        y=15+round(4*(1-((x)/11)**2));v.box(x,y-1,-5,x,y,-2,PATINA)
        if x%3==0:v.set(x,y+1,-2,BRONZE)
    for x in (-8,8):
        v.box(x-2,10,-5,x+2,10,-4,WOOD);v.set(x,11,-4,BOOK)
    v.box(-3,9,-13,3,9,-8,CUT);v.box(-3,10,-13,3,12,-8,AIR)
    v.goal('Royal mint upper public reckoning loggia',-6,10,-7)
    # Unequal roof lantern over each workshop (the west's goldsmith
    # furnace ridge is low, assay chamber roof gains a polygonal crown).
    for cx,base,h in ((-23,13,19),(23,19,29)):
        v.octagon(cx,8,base,base,4,BRONZE)
        for t in range(0,360,90):
            a=math.radians(t);x=cx+round(3*math.cos(a));z=8+round(3*math.sin(a));pillar(v,x,z,base+1,h-3,COLUMN,PATINA)
        for y in range(h-2,h+1):v.octagon(cx,8,y,y,max(1,h-y+2),PATINA if cx>0 else ONYX)
        v.column(cx,8,base,h,COLUMN)
    restore(v,p)

def deepglass(v):
    import flagship_deepglass_mine_exchange as m
    p=keep(v,m)
    # Covered elevated assay footbridge, deliberately routed beside the
    # central hoist rather than closing the excavation shaft below.
    for x in range(-26,28):
        y=8+round(3*(x+26)/53);z=-8
        v.box(x,y,z-1,x,y,z+1,CUT);v.box(x,y+1,z-1,x,y+3,z+1,AIR)
        if x%5==0:
            for dz in (-2,2):
                v.line((x,y,z+dz),(x,y+6,z+dz),COLUMN,1)
                if abs(x)>=16:v.line((x,y,z+dz),(x,y-6,z+dz),LOG,1)
        v.box(x,y+7,z-2,x,y+7,z+2,TEAL if x%3 else BRONZE)
    v.box(-26,8,-8,-24,8,0,CUT);v.box(-26,9,-8,-24,11,0,AIR)
    v.box(25,11,-10,27,11,-7,CUT);v.box(25,12,-10,27,14,-7,AIR)
    v.goal('Upper mine assay covered bridge',-2,10,-8)
    # Excavated cross-section has real level depth: exposed opposite wall
    # receives cut-stone retaining piers and ore niches (no bedrock change
    # or uncontained liquid, and no secret/chest overwritten).
    for x in (-33,-24,-15,15,24,33):
        v.box(x-1,-34,29,x+1,-1,31,SLATE)
        for y in (-30,-20,-10):
            v.box(x-2,y,30,x+2,y+2,31,IVORY)
            v.set(x,y+1,31,AMETHYST if x<0 else PRISM)
    for y in (-33,-22,-12,-1):
        v.box(-36,y,30,36,y,31,COPPER)
    restore(v,p)
