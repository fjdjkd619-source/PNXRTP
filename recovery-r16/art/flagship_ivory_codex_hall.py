"""Ivory Codex Hall: a monumental open-book-shaped archive, with sculpted
fanned pages, carved script-like roof ribs, connected reading wings and vault."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_ivory_codex_hall'
CHESTS={
 (-26,1,-7):('Ivory codex calligrapher stock',[(4,'paper',5),(13,'book',3),(22,'enchanted_book',1)]),
 (26,1,-7):('The cartographer archive',[(4,'paper',5),(13,'gold_ingot',3),(22,'spyglass',1)]),
 (0,15,4):('The living codex chapter',[(4,'amethyst_shard',4),(13,'emerald',3),(22,'enchanted_book',1)]),
 (4,-7,-13):('The forbidden leaf',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def ivory_codex_hall():
    v=Voxels(radius=61,low=-10,high=50)
    # Large book shape: two raised page stacks on separate deep support
    # floors, central gold spine, curving pages lifted at the outside edges.
    for side in (-1,1):
        cx=side*25
        v.box(cx-23,-2,-23,cx+23,0,23,DARK)
        v.box(cx-22,1,-22,cx+22,18,22,IVORY)
        v.box(cx-21,1,-21,cx+21,17,21,AIR)
        v.box(min(side*2,cx),1,-5,max(side*2,cx),6,5,AIR)
        for z in (-18,-9,0,9,18):
            x=side*46
            pillar(v,x,z,1,18,COLUMN,TEAL)
            v.box(x-1,5,z-2,x+1,11,z+2,AMETHYST)
            v.box(x-2,4,z-3,x+2,4,z+3,GOLD)
        for z in (-23,23):
            for x in range(cx-18,cx+19,9):
                arch(v,x,1,z,3,10,2,CUT,GOLD)
                v.box(x-1,2,z-1,x+1,8,z+1,ICE)
            v.box(cx-23,13,z,cx+23,14,z,CUT)
        # Actual open-book silhouette, terraced page ridges and dark purple
        # incised lettering-style geometric motifs (not copied writing).
        for d in range(2,50):
            x=side*d;y=18+round(13*(d/49)**1.5)
            v.box(x,y,-25,x,y+2,25,IVORY)
            if d%4==0:v.box(x,y+3,-24,x,y+3,24,CUT)
            if d in (4,46):v.box(x,y+3,-24,x,y+3,24,GOLD)
            for z in (-16,-8,0,8,16):
                if (d//3+z//8)%4!=0:v.box(x,y+3,z-1,x,y+3,z+1,PURPLE)
        # Regional distinct themed furnishings: calligrapher versus atlas.
        for z in (-16,-8,0,8,16):
            x=side*35;v.box(x-3,1,z-1,x+3,1,z+1,WOOD)
            v.set(x,2,z,BOOK if side<0 else AMETHYST)
            v.box(side*42-1,1,z-1,side*42+1,7,z+1,BOOK)
        for x in (side*15,side*28):
            for z in (-17,0,17):pillar(v,x,z,1,17,COLUMN,TEAL)
    v.box(-4,0,-26,4,0,35,CUT)
    v.box(-3,1,-24,3,13,24,AIR)
    v.box(-5,18,-26,5,21,26,GOLD)
    for z in (-20,-10,0,10,20):
        v.box(-6,21,z-1,6,22,z+1,COPPER);v.set(0,23,z,AMETHYST)
    # Two gold-capped quill finials extend from the side bindings.
    for side in (-1,1):
        x=side*42
        v.line((x,30,-18),(x+side*5,42,-20),COLUMN,1)
        v.line((x+side*5,42,-20),(x+side*8,46,-22),GOLD,1)
    # Elevated central reading bridge, stair and shelves on both wings.
    v.box(-18,14,-10,18,14,12,CUT)
    supported_stair(v,-14,18,-14,0,0,14,3,IVORY)
    for x in (-9,9):
        v.box(x-2,15,-8,x+2,15,-6,WOOD);v.set(x,16,-7,BOOK)
    for x in range(-16,17,4):v.set(x,15,11,GOLD)
    arch(v,0,1,25,6,13,2,IVORY,GOLD);v.box(-4,1,23,4,8,35,AIR)
    # Book binding has layered raised relief and tiny carved side ledges,
    # contrasting the bright page surface with dark red/bronze edges.
    for side in (-1,1):
        for y in (3,7,12,16):
            v.box(side*48-1,y,-22,side*48+1,y,22,COPPER if y%2 else CUT)
        for z in (-17,-6,6,17):
            v.box(side*48-2,0,z-2,side*48+2,0,z+2,CUT)
            pillar(v,side*48,z,1,14,COLUMN,GOLD)
    for x in (-7,7):
        pillar(v,x,26,1,17,COLUMN,TEAL);v.box(x-2,16,24,x+2,17,28,GOLD)
    v.box(-8,18,24,8,19,28,CUT)
    for x in range(-7,8,3):v.set(x,20,27,AMETHYST)
    # Hidden vault chamber below the spine, actual stair and archive cases.
    v.box(-11,-9,-21,11,-1,-5,SLATE);v.box(-10,-7,-20,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-19,x+1,-4,-17,BOOK);v.box(x-1,-7,-11,x+1,-7,-10,WOOD)
    v.box(-18,14,-10,18,14,12,CUT);v.box(-18,15,-10,18,18,12,AIR)
    supported_stair(v,-14,18,-14,0,0,14,3,IVORY)
    v.box(-13,14,-2,-10,14,2,CUT);v.box(-13,15,-2,-10,18,2,AIR)
    v.goal('codex main entrance',0,1,34);v.goal('calligraphy reading room',-26,1,-4);v.goal('cartography reading room',26,1,-4);v.goal('upper reading bridge',0,15,2);v.goal('forbidden vault',0,-7,-11)
    # Separate raised reading galleries inside both page volumes, filled
    # with themed furniture and stacks. A central bridge still joins the wings.
    for side in (-1,1):
        cx=side*31
        v.box(cx-13,10,-19,cx+13,10,19,CUT)
        v.box(cx-12,11,-18,cx+12,16,18,AIR)
        for z in (-16,-10,-4,4,10,16):
            outer=cx+side*10
            v.box(outer-1,11,z-1,outer+1,15,z+1,BOOK)
            v.set(outer,16,z,LANTERN)
            inner=cx-side*5
            v.box(inner-2,11,z-1,inner+2,11,z+1,WOOD)
            v.box(inner-2,11,z+3,inner+2,11,z+3,WOOD)
            v.box(inner-2,12,z+3,inner+2,12,z+3,LOG)
            v.set(inner,12,z,BOOK if side<0 else AMETHYST)
        for z in (-18,18):
            for x in (cx-9,cx,cx+9):pillar(v,x,z,11,16,COLUMN,TEAL)
        mosaic(v,cx,0,10,4,CUT,PURPLE)
        supported_stair(v,cx-8,17,cx-8,4,0,10,3,CUT)
        v.goal('calligraphy illuminated folios loft' if side<0 else 'cartography globe hall loft',cx,11,1)
    # Central bridge to elevated auxiliary gallery, exact sloping approach.
    supported_stair(v,18,8,24,8,14,10,3,CUT)
    v.box(23,10,7,26,10,9,CUT);v.box(23,11,7,26,13,9,AIR)
    v.goal('east reading bridge lower landing',23,11,8)
    # Large framed tracery inset on all four book cover faces, not a row
    # of identical flat color stripes. Each corner has projecting stone ribs.
    for side in (-1,1):
        for z in (-18,-9,0,9,18):
            x=side*46
            for y in (5,12):
                v.box(x+side,y-1,z-3,x+side*3,y-1,z+3,COPPER)
                for dz in (-3,3):pillar(v,x+side*2,z+dz,y,y+4,COLUMN,TEAL)
                v.box(x+side*2,y+5,z-2,x+side*3,y+5,z+2,CUT)
                v.set(x+side*3,y+6,z,GOLD)
        for z in (-23,23):
            zz=1 if z>0 else -1
            for x in range(side*25-16,side*25+17,8):
                for dx in (-3,3):pillar(v,x+dx,z+zz,2,14,COLUMN,GOLD)
                arch(v,x,3,z+zz*2,3,10,1,IVORY,TEAL)
                v.box(x-4,13,z+zz*2,x+4,14,z+zz*2,CUT)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
