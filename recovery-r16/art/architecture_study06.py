"""Five independent regional civic/industrial landmarks, original voxel studies."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study05 import gabled_hall
from architecture_study04 import pointed_span


def windmill():
    """Zephyr's Mill: stone taper, grain loft, timber annexe and four sail wings."""
    v=Voxels(radius=42,low=-4,high=69)
    v.box(-25,-2,-23,25,0,23,STONE)
    v.box(-23,1,-21,23,1,21,ANDESITE)
    # A mill house with a circular stone tower and separate grain handling wing.
    for y in range(2,34):
        r=10 if y<12 else 9 if y<23 else 8
        v.octagon(0,4,y,y,r,STONE,r-2)
    for y in (5,13,23,34):
        r=11 if y<12 else 10 if y<23 else 9
        v.octagon(0,4,y,y,r,CUT,r-3)
    v.octagon(0,4,34,34,9,WOOD)
    v.box(-3,2,-7,3,7,-4,AIR)
    # Stairs rise through the grain loft to a real upper landing (roof is decorative).
    v.octagon(0,4,12,12,8,WOOD)
    v.box(-7,12,-2,-3,12,6,AIR)
    supported_stair(v,-5,9,-5,-1,1,11,3,WOOD)
    v.box(-3,12,-2,-1,12,-1,WOOD);v.box(-4,13,-2,-1,16,-1,AIR)
    for x in (-7,7):
        for z in (0,8):
            v.box(x-1,16,z-1,x+1,20,z+1,ICE)
    for y in range(35,47):
        r=max(1,round(10*(1-(y-35)/12)**.7))
        v.octagon(0,4,y,y,r,TEAL,max(0,r-2))
    finial(v,0,4,47,GOLD)
    # The axle and broad four tapered lattice sails are attached to the front of the mill.
    v.box(-2,27,-10,2,31,0,DARK)
    v.box(-3,26,-11,3,32,-10,WOOD)
    for sign in (-1,1):
        for t in range(2,25):
            w=1 if t<6 else 3 if t<18 else 2
            # Vertical and horizontal blades have a continuous timber spine and pale sailcloth.
            v.box(-1,29+sign*t,-11,1,29+sign*t,-10,WOOD)
            v.box(sign*t,28,-11,sign*t,30,-10,WOOD)
            if t>=6:
                v.box(2,29+sign*t,-11,2+w,29+sign*t,-11,"white_wool" if t%5 else WOOD)
                v.box(sign*t,31,-11,sign*t,31+w,-11,"white_wool" if t%5 else WOOD)
    # Grain receiving annexe with a covered loading court and storerooms.
    gabled_hall(v,12,22,-9,16,1,12,21,SAND,BRICK)
    v.box(12,2,-2,14,7,2,AIR);v.box(16,2,-10,19,6,-8,AIR)
    for z in (-5,3,11):
        v.box(19,2,z,21,4,z+2,WOOD);v.set(20,5,z+1,BOOK)
    for x in (-20,-15,15,20):
        v.column(x,-17,2,6,LOG);v.box(x-1,7,-18,x+1,7,-16,WOOD);v.set(x,8,-17,LIGHT)
    for label,x,y,z in [('mill approach',0,2,-20),('mill door',0,2,-6),('grinding floor',0,2,4),('grain loft',-1,13,0),('grain annexe',17,2,-5),('receiving court',15,2,-15)]:v.goal(label,x,y,z)
    return v


def forge():
    """Emberwright's works: open smithing yard, flue tower, covered workshops and ore store."""
    v=Voxels(radius=46,low=-5,high=53)
    v.box(-33,-3,-26,33,0,26,DARK);v.box(-31,1,-24,31,1,24,STONE)
    # A tall open-sided smithy with massive stone firing arches.
    v.box(-25,2,-12,7,14,22,BRICK);v.box(-23,2,-10,5,13,20,AIR)
    v.box(-19,2,-13,1,10,-10,AIR)
    for x in (-25,-9,7):
        pillar(v,x,-12,2,14,DARK,STONE)
    for x in (-17,-1):
        pointed_span(v,-12,x,9,6,6,STONE)
    v.box(-22,2,-14,4,8,-11,AIR)
    for z in (-12,22):
        for x in (-25,-17,-9,-1,7):v.box(x-1,13,z-2,x+1,15,z+2,CUT)
    for x in (-22,-15,-7,0,5):
        v.box(x-1,2,22,x+1,13,23,DARK);v.box(x-1,5,21,x+1,9,23,STONE);v.box(x,6,21,x,8,23,ICE)
        v.box(x-2,2,23,x+2,3,24,STONE)
    for z in (-8,-1,6,13,20):
        v.box(-26,2,z-1,-25,13,z+1,STONE);v.box(-26,6,z-1,-25,10,z+1,ICE)
        v.set(-27,5,z,LIGHT)
    for x in range(-27,10):
        y=15+round(10*(1-abs(x+9)/18))
        v.box(x,y-1,-14,x,y,24,SLATE if x%4 else STONE)
    # Brick chimney, internal hearth, quench trough and forging work surfaces.
    v.box(-22,2,13,-12,10,20,DARK)
    v.box(-19,3,12,-15,7,17,AIR);v.box(-18,3,14,-16,3,16,"magma_block")
    v.box(-22,10,13,-12,13,20,BRICK)
    v.box(-20,14,15,-14,36,19,BRICK);v.box(-18,14,16,-16,36,18,AIR)
    v.box(-21,36,14,-13,38,20,STONE);v.box(-18,37,16,-16,39,18,AIR)
    for z in (-5,3,9):
        v.box(-17,2,z,-14,2,z+2,DARK);v.box(-16,3,z+1,-15,3,z+1,ANDESITE)
    for z,item in ((-4,"anvil"),(4,"grindstone"),(10,"stonecutter")):
        v.set(-16,4,z,item)
    v.set(-8,2,16,"smithing_table")
    v.box(-5,2,14,2,4,19,STONE);v.box(-4,3,15,1,3,18,WATER);v.box(-4,4,15,1,4,18,AIR)
    # Separate raised charcoal/ore store and open timber unloading canopy.
    gabled_hall(v,14,29,-5,20,1,12,21,DARK,COPPER)
    v.box(13,2,0,15,7,5,AIR)
    for z in (8,14):v.box(24,2,z,28,5,z+3,DARK)
    for x in (-29,-20,-11,0,9,18,27):
        v.column(x,-22,2,8,LOG);v.box(x-1,8,-22,x+1,9,-21,WOOD)
    v.box(-30,9,-23,28,9,-16,WOOD)
    for x in range(-29,29,6):v.box(x,10,-23,x+1,10,-16,COPPER)
    for z in (-17,0,17):lantern(v,10,z,1)
    for label,x,y,z in [('works gate',0,2,-24),('unloading apron',0,2,-18),('smithy aisle',-9,2,-7),('hearth station',-10,2,14),('quench station',3,2,14),('ore store',20,2,3)]:v.goal(label,x,y,z)
    return v


def grain_market():
    """Sunwheat Exchange: octagonal market hall, raised ring arcade, shop aisles and grain court."""
    v=Voxels(radius=48,low=-4,high=44)
    v.octagon(0,0,-2,0,37,SAND)
    v.octagon(0,0,1,1,35,ANDESITE)
    v.box(-4,1,-39,4,1,34,IVORY);v.box(-34,1,-4,34,1,4,IVORY)
    # Radial ring piers with independent stall bays along cardinal sides.
    for x,z in [(x,z) for z in (-27,27) for x in (-19,-10,0,10,19)]+[(x,z) for x in (-27,27) for z in (-19,-10,0,10,19)]:
        pillar(v,x,z,2,14,SAND,STONE);v.box(x-2,14,z-2,x+2,15,z+2,CUT)
    for z in (-27,27):
        for x in range(-23,24,9):pointed_span(v,z,x,11,4,5,IVORY)
    # Long colonnaded galleries: open passages, patched cloth canopies and tiled cornices.
    for sign in (-1,1):
        for x in range(-20,21,10):
            v.box(x-4,9,sign*27-4,x+4,10,sign*27+4,BRICK)
            v.box(x-4,11,sign*27-3,x+4,11,sign*27+3,COPPER)
            v.box(x-3,2,sign*30-1,x+3,3,sign*30+1,WOOD)
            for q in (-2,2):v.set(x+q,4,sign*30,BOOK)
        for z in range(-20,21,10):
            v.box(sign*27-4,9,z-4,sign*27+4,10,z+4,WOOD)
            v.box(sign*27-3,11,z-4,sign*27+3,11,z+4,TEAL)
            v.box(sign*30-1,2,z-3,sign*30+1,3,z+3,WOOD)
    # Central exchange rotunda rooted in the plaza (not reused palace geometry).
    v.octagon(0,0,1,1,14,IVORY)
    for x,z in ((-10,-7),(0,-12),(10,-7),(-10,7),(0,12),(10,7),(-12,0),(12,0)):
        pillar(v,x,z,2,16,COLUMN,STONE)
    v.octagon(0,0,16,17,14,CUT,11)
    for y in range(18,30):
        r=max(3,round(14*math.sqrt(max(0,1-((y-18)/13)**2))))
        v.octagon(0,0,y,y,r,TEAL if y%3 else IVORY,max(0,r-2))
    v.octagon(0,0,28,29,8,CUT,5);v.octagon(0,0,30,30,7,CUT);finial(v,0,0,31,GOLD)
    mosaic(v,0,0,1,8,IVORY,GOLD)
    for s in (-1,1):
        v.box(s*5,2,-4,s*8,3,4,WOOD);v.set(s*6,4,0,LIGHT)
    # Corner grain weighing platforms; linked to paved market ring.
    for sx,sz in ((-1,-1),(1,-1),(-1,1),(1,1)):
        v.box(sx*22-4,1,sz*22-4,sx*22+4,1,sz*22+4,CUT)
        for x in (sx*22-3,sx*22+3):
            v.column(x,sz*22,2,7,LOG);v.set(x,8,sz*22,LIGHT)
        v.box(sx*22-3,7,sz*22,sx*22+3,7,sz*22,WOOD)
    for label,x,y,z in [('south entry',0,2,-38),('exchange center',0,2,0),('north entry',0,2,34),('western arcade',-24,2,4),('eastern arcade',24,2,4),('southwest weighing court',-22,2,-22),('northeast weighing court',22,2,22)]:v.goal(label,x,y,z)
    return v


def hanging_garden():
    """Verdigris terraces: monumental hillside garden with three botanical terraces and pools."""
    v=Voxels(radius=47,low=-12,high=65)
    v.box(-34,-6,-32,34,0,32,MOSS);v.box(-32,1,-30,32,1,30,CUT)
    # Three staged platforms: rising from the entry along an axial ceremonial stair.
    for y,z0,z1,w in [(1,-30,-12,32),(9,-9,10,29),(18,13,30,25)]:
        v.box(-w,2,z0,w,y,z1,STONE) if y>1 else None
        v.box(-w,y,z0,w,y,z1,IVORY)
        for x in (-w,w):
            v.box(x-1,y+1,z0,x+1,y+3,z1,MOSS)
            for z in range(z0+4,z1,6):pillar(v,x,z,y+1,y+8,CUT,MOSS)
        if y>1:
            for x in range(-w+4,w-2,7):
                if abs(x)<=6:continue
                v.box(x-1,2,z0-1,x+1,y-1,z0,STONE)
                v.box(x-2,2,z0-2,x+2,3,z0-1,MOSS)
                for yy in range(5,y,4):
                    v.box(x-2,yy,z0-1,x+2,yy,z0,CUT)
                    v.set(x,yy+1,z0-1,GARDEN)
            for sx in (-1,1):
                for z in range(z0+4,z1-2,6):
                    v.box(sx*w-1,2,z-1,sx*w+1,y,z+1,STONE)
                    v.box(sx*w-2,y-2,z-2,sx*w+2,y-1,z+2,CUT)
        for sx in (-1,1):
            cx=sx*(w-10);cz=(z0+z1)//2
            v.disk(cx,cz,y,y,6,STONE);v.disk(cx,cz,y,y,5,GARDEN)
            for dx,dz in ((-4,-4),(4,-4),(-4,4),(4,4)):
                v.box(cx+dx-1,y,cz+dz-1,cx+dx+1,y,cz+dz+1,STONE)
                v.set(cx+dx,y+1,cz+dz,LOG);v.set(cx+dx,y+2,cz+dz,LOG)
                v.disk(cx+dx,cz+dz,y+3,y+3,1,LEAF2);v.set(cx+dx,y+4,cz+dz,LEAF)
            # Small contained pools: solid floor and four walls, explicit air only above.
            v.box(cx-3,y+1,cz-3,cx+3,y+3,cz+3,STONE)
            v.box(cx-2,y+2,cz-2,cx+2,y+2,cz+2,WATER)
            v.box(cx-2,y+3,cz-2,cx+2,y+3,cz+2,AIR)
    supported_stair(v,0,-17,0,-7,1,9,7,CUT)
    supported_stair(v,0,5,0,16,9,18,7,CUT)
    # Elevated belvedere, planted pergolas and tiered columns.
    v.box(-12,18,21,12,18,30,CUT)
    for x in (-11,-4,4,11):
        for z in (21,29):pillar(v,x,z,19,33,COLUMN,STONE)
    v.box(-13,34,20,13,35,30,TEAL)
    for z in range(20,31,3):v.box(-12,36,z,12,36,z,CUT)
    v.octagon(0,25,36,42,6,PRISM,4);v.octagon(0,25,43,43,5,CUT)
    finial(v,0,25,44,AMETHYST)
    for label,x,y,z in [('entry',0,2,-29),('lower promenade',0,2,-20),('middle landing',0,10,-6),('middle gallery',0,10,0),('upper landing',0,19,17),('belvedere',0,19,25)]:v.goal(label,x,y,z)
    return v


def ruined_watchtower():
    """Raven's Remnant: asymmetric collapsed watchtower, fortified approach and usable lookout."""
    v=Voxels(radius=35,low=-7,high=47)
    v.box(-22,-4,-20,22,0,20,MOSS)
    v.box(-20,1,-18,20,1,18,ANDESITE)
    # L-shaped ruined defensive wall with irregular surviving buttresses.
    for x in range(-19,20):
        h=5+((x*13) % 6)
        if -4<=x<=5:continue
        v.column(x,-17,2,h,MOSS if x%4 else "cracked_stone_bricks")
        if x%5==0:v.box(x-1,2,-18,x+1,h-1,-16,STONE)
    for z in range(-16,17):
        h=6+((z*7)%7)
        v.column(-20,z,2,h,MOSS if z%3 else STONE)
    # Partly preserved massive square tower with a collapsed diagonal east face.
    v.box(-9,2,0,9,29,17,STONE);v.box(-7,2,2,7,28,15,AIR)
    v.box(-3,2,-1,3,7,2,AIR)
    for y in range(15,30):
        v.box(7,y,3+(y-15)//3,9,y,13+(y-15)//4,AIR)
    for z in (2,15):
        for y in (9,18,26):
            v.box(-1,y,z-2,1,y+3,z+1,AIR)
    for y in (5,11,17,23,28):
        v.box(-10,y,0,-9,y,17,ANDESITE)
        v.box(-9,y,16,6 if y>17 else 9,y,18,MOSS)
        for x in (-8,-5,4,7):
            if y>17 and x>4:continue
            v.box(x,y,-1,x+1,y,0,DARK)
    for x,z in ((-9,0),(-9,17),(9,17)):
        height=27 if x<0 else 14
        v.box(x-1,2,z-1,x+1,height,z+1,MOSS)
        v.box(x-2,2,z-2,x+2,4,z+2,STONE)
        for yy in range(8,height,7):v.box(x-2,yy,z-2,x+2,yy+1,z+2,ANDESITE)
    for z in (4,10,14):
        v.box(-9,13,z,-8,17,z,ICE);v.box(-11,12,z-1,-10,12,z+1,STONE)
        v.column(-10,z,4,7,GARDEN)
    for y in (7,14,20):
        v.box(-10,y,-1,-9,y,18,MOSS);v.box(-10,y,-1,8,y,0,STONE)
    # Stable surviving inner stairs to the 12-block lookout; second storey remains ruined.
    v.box(-7,12,2,7,12,15,WOOD)
    v.box(-7,12,3,-3,12,13,AIR)
    supported_stair(v,-5,3,-5,14,1,12,3,STONE)
    v.box(-6,12,14,6,12,15,WOOD);v.box(6,13,14,7,15,15,STONE)
    # Fallen masonry with moss and a broken signal platform, no unsupported debris.
    for x,z,h in ((12,3,2),(15,5,4),(14,9,3),(18,10,2),(-14,9,3),(-13,-6,2)):
        v.box(x-1,2,z-1,x+1,h+1,z+1,MOSS);v.set(x,h+2,z,STONE)
    for x,z in ((-17,-14),(12,-12),(-13,13),(17,16)):
        v.box(x-1,2,z-1,x+1,2,z+1,GARDEN)
    v.box(-3,29,11,3,30,17,SLATE)
    v.column(0,14,31,37,LOG);v.box(0,35,14,4,37,14,TEAL)
    for label,x,y,z in [('ruin approach',0,2,-18),('broken gateway',0,2,-16),('yard',0,2,-7),('tower entrance',0,2,0),('watch room',0,2,7),('lookout',0,13,14)]:v.goal(label,x,y,z)
    return v


STUDY06={'fantasy_windmill':windmill,'fantasy_forge':forge,'fantasy_grain_market':grain_market,
         'fantasy_hanging_garden':hanging_garden,'fantasy_ruined_watchtower':ruined_watchtower}
