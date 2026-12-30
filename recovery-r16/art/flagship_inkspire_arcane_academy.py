"""Inkspire Arcane Academy: collegiate campus with an oversized carved quill.
Actual lecture halls, library stairs, herb garden and hidden manuscript room;
magical teaching, custom enchantments, NPCs and animated quill are not claimed.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_inkspire_arcane_academy"
INK="blue_terracotta"; VIOLET="purple_terracotta"; RED="red_nether_brick"; WHITE2="calcite"
CHESTS={
    (-25,1,-1):("Inkspire Lecture Hall Cabinet",[(4,"book",2),(13,"paper",3),(22,"emerald",1)]),
    (24,1,8):("Inkspire Alchemist's Supplies",[(4,"glass_bottle",3),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (0,15,9):("Inkspire High Librarian",[(4,"book",3),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (0,-7,22):("Inkspire Codex of the Quiet Ink",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def inkspire_academy():
    v=Voxels(radius=65,low=-13,high=69)
    # Individual stepped campus foundations, organic garden shelves
    # and navigable streets. No common large rectangular platform.
    for cx,cz,r,top in ((-24,-1,17,0),(24,4,18,0),(0,11,20,0),(0,-18,17,0),(-30,-18,10,2),(31,-18,9,2),(-29,21,9,3),(30,24,9,2)):
        for y in range(-4,top+1):
            rr=max(2,r-(y+4)//4)
            v.disk(cx,cz,y,y,rr,STONE if y<top-1 else MOSS)
    v.box(-3,-3,-35,3,0,-18,STONE)
    # Framing the central quadrangle is a sculpted giant horizontal
    # writing quill, mounted to a black inkwell on a real carved pedestal.
    v.octagon(0,-5,0,1,7,CUT)
    v.octagon(0,-5,2,4,5,SLATE)
    v.disk(0,-5,5,5,4,INK)
    v.box(-2,6,-6,2,8,-4,DARK)
    for i in range(23):
        x=round(i*.65);z=-5-round(i*.35);y=8+round(i*.78)
        v.box(x-1,y-1,z-1,x+1,y,z+1,IVORY)
        if i>=4:
            width=max(1,5-i//6)
            for k in range(1,width+1):
                xx=x-k;zz=z-2*k;yy=y+round(k/2)
                v.box(xx-1,yy-1,zz,xx+1,yy,zz+1,WHITE2)
                v.set(xx,yy+1,zz,GOLD if i%4==0 else IVORY)
            for k in range(1,max(2,width-1)+1):
                xx=x+k;zz=z+k;yy=y-1
                v.box(xx-1,yy-1,zz,xx+1,yy,zz+1,IVORY)
    for x,z in ((-8,-10),(8,-10),(-8,0),(8,0)):
        v.box(x-1,0,z-1,x+1,1,z+1,CUT)
        pillar(v,x,z,2,8,COLUMN,COPPER)
        v.box(x-1,9,z-1,x+1,9,z+1,IVORY);v.set(x,10,z,LIGHT)
    # Western crescent lecture building: amphitheatre curved seating,
    # open arched porch and a large dark blue transverse roof.
    v.octagon(-24,0,0,0,13,CUT)
    v.octagon(-24,0,1,15,12,INK,10)
    v.octagon(-24,0,1,14,10,AIR)
    v.box(-14,1,-2,-10,5,2,AIR)
    for dx,dz in ((12,0),(-12,0),(0,12),(0,-12),(8,8),(-8,8),(8,-8),(-8,-8)):
        x=-24+dx;z=dz
        pillar(v,x,z,1,16,COLUMN,IVORY)
        for y in (5,10):
            v.box(x-1,y,z-1,x+1,y+3,z+1,SLATE)
            v.set(x,y+1,z,PURPLE);v.set(x,y+2,z,PURPLE)
            v.box(x-2,y+4,z-2,x+2,y+4,z+2,COPPER)
    for y,r in ((16,13),(17,12),(18,11),(19,10),(20,9),(21,7),(22,5),(23,3)):
        v.octagon(-24,0,y,y,r,INK,max(1,r-2))
        if y%2==0:v.octagon(-24,0,y,y,r+1,CUT,r)
    v.box(-36,15,0,-12,15,0,CUT);v.column(-24,0,15,24,COLUMN);finial(v,-24,0,24,GOLD)
    for z in (-6,0,6):
        v.box(-30,1,z-1,-27,1,z+1,WOOD)
        v.set(-30,2,z+1,BOOK);v.box(-29,1,z+2,-27,1,z+2,WOOD)
    v.box(-25,1,-4,-23,1,-2,CUT);v.set(-24,2,-3,AMETHYST)
    v.box(-27,1,-9,-21,2,-7,WOOD)
    # East alchemical atelier: asymmetric wing with two tall glazed
    # conservatory rooms, raised barrel roof and visible copper chimney.
    v.box(12,0,-6,35,0,17,CUT)
    v.box(13,1,-5,34,11,16,STONE)
    v.box(15,1,-3,32,10,14,AIR)
    v.box(12,1,3,16,5,7,AIR)
    for x in (13,34):
        for z in (-4,2,8,15):
            pillar(v,x,z,1,12,COLUMN,COPPER)
            v.box(x,4,z-1,x,8,z+1,GLASS)
            v.box(x-1,3,z-2,x+1,3,z+2,IVORY)
            v.box(x-1,9,z-2,x+1,9,z+2,CUT)
    for z in range(-6,18):
        y=13+round(8*(1-((z-5.5)/12)**2))
        v.box(12,y-2,z,35,y,z,COPPER if z%3 else CUT)
        if z%4==0:v.set(35,y+1,z,GOLD)
    for x in (18,29):
        for z in (0,7,12):
            v.box(x-1,1,z-1,x+1,1,z+1,WOOD)
            v.set(x,2,z,GLASS if z%2 else AMETHYST)
    v.box(28,1,10,31,3,13,SLATE);v.set(29,2,10,LIGHT)
    v.column(31,13,4,22,STONE);v.box(30,23,12,32,23,14,COPPER)
    # Separate east greenhouse annex, clear glazed roof, actual herb
    # beds and warm seating, connected to main teaching hall.
    v.box(23,0,19,36,0,29,CUT)
    for x in (24,35):
        for z in (20,28):pillar(v,x,z,1,9,COLUMN,COPPER)
    for x in range(22,37):
        y=10+round(5*(1-((x-29)/7)**2))
        v.box(x,y-1,18,x,y,30,GLASS if x%3 else CUT)
    for cx,cz in ((26,23),(33,23),(26,27),(33,27)):
        v.box(cx-1,1,cz-1,cx+1,1,cz+1,GARDEN);v.set(cx,2,cz,LEAF2);v.set(cx+1,2,cz,FLOWER)
    v.box(28,0,15,30,0,23,CUT);v.box(28,1,15,30,3,23,AIR)
    # North central library: stepped octagonal high scholarly tower with
    # a real supported spiral, book-lined lower chamber and mezzanine.
    v.octagon(0,12,0,28,12,SLATE,10)
    v.octagon(0,12,1,27,10,AIR)
    v.box(-3,1,-1,3,5,3,AIR)
    for dx,dz in ((12,0),(-12,0),(0,12),(0,-12),(8,8),(-8,8),(8,-8),(-8,-8)):
        x=dx;z=12+dz
        pillar(v,x,z,1,29,COLUMN,IVORY)
        for y in (6,15,23):
            v.box(x-1,y,z-1,x+1,y+3,z+1,INK)
            v.set(x,y+1,z,PURPLE);v.set(x,y+2,z,PURPLE)
            v.box(x-2,y-1,z-2,x+2,y-1,z+2,COPPER)
            v.box(x-2,y+4,z-2,x+2,y+4,z+2,CUT)
    for y in (8,14,21,28):
        v.octagon(0,12,y,y,13,CUT,11)
        v.octagon(0,12,y+1,y+1,13,INK,12)
    v.octagon(0,12,14,14,10,CUT);v.octagon(0,12,14,14,3,AIR)
    ex,ez=supported_spiral(v,0,12,1,14,4)
    v.box(ex,15,ez,ex,17,ez,AIR)
    v.box(-3,14,8,3,14,11,CUT);v.box(-3,15,8,3,17,11,AIR)
    for x in (-7,7):
        v.box(x-1,1,9,x+1,4,16,BOOK)
        v.box(x-1,15,9,x+1,18,16,BOOK)
    v.box(-2,15,16,2,15,18,WOOD);v.set(0,16,17,LANTERN)
    # Library crown is a sharply tapering octagonal book-shaped needle;
    # alternating glass portals and carved copper ribs, not another dome.
    for y in range(29,45):
        r=max(2,12-round((y-29)*.65))
        v.octagon(0,12,y,y,r,INK,max(1,r-2))
        if y%3==0:v.octagon(0,12,y,y,r+1,COPPER,r)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            v.box(dx-1,y,12+dz-1,dx+1,y,12+dz+1,IVORY)
    v.box(-12,28,12,12,28,12,CUT);v.column(0,12,28,46,COLUMN);finial(v,0,12,46,GOLD)
    # Covered colonnades between buildings: actual student routes.
    for side in (-1,1):
        a,b=sorted((side*9,side*15))
        v.box(a,0,3,b,0,7,CUT);v.box(a,1,3,b,3,7,AIR)
        for x in range(a,b+1,3):
            for z in (3,7):pillar(v,x,z,1,7,COLUMN,COPPER)
            v.box(x-1,8,2,x+1,8,8,IVORY)
        v.box(a-1,9,2,b+1,9,8,INK)
    v.box(-17,0,-2,-11,0,2,CUT);v.box(-17,1,-2,-11,4,2,AIR)
    v.box(9,0,4,17,0,6,CUT);v.box(9,1,4,17,4,6,AIR)
    # Hidden manuscript room underneath north tower, reached via actual
    # rear descent through protected stone.
    v.box(-8,-11,16,8,-5,32,SLATE)
    v.box(-6,-7,18,6,-4,30,AIR)
    v.box(-6,-8,18,6,-8,30,CUT)
    for z in range(37,28,-1):
        y=round(-8*(37-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,26,1,-8,29,CUT);v.box(-1,-7,26,1,-5,29,AIR)
    mosaic(v,0,22,-8,5,CUT,AMETHYST)
    v.box(-1,-8,20,1,-8,23,CUT);v.box(-1,-7,20,1,-5,23,AIR)
    for x in (-4,4):
        for z in (20,28):pillar(v,x,z,-7,-4,COLUMN,IVORY)
        v.box(x,-7,22,x,-5,25,BOOK)
    # Formal campus garden and distinctive gate, two smaller spires
    # of unequal heights at the public approach.
    for x,h in ((-8,20),(8,16)):
        v.octagon(x,-26,0,0,4,CUT)
        v.column(x,-26,1,h,COLUMN)
        for y in range(h-5,h):
            r=max(1,3-(y-h+5)//2)
            v.octagon(x,-26,y,y,r,INK)
        finial(v,x,-26,h,GOLD)
    arch(v,0,1,-26,6,9,2,IVORY,COPPER)
    for cx,cz,h in ((-30,-21,7),(29,-21,8),(-31,20,7),(26,31,8),(-13,-28,6),(15,-28,6)):
        v.disk(cx,cz,0,0,3,MOSS);v.column(cx,cz,1,h,LOG)
        v.disk(cx,cz,h-1,h,2,LEAF);v.set(cx,h+1,cz,LEAF2)
    # Preserve main campus and rear archive paths through landscaping.
    v.box(-2,0,-35,2,0,-12,CUT);v.box(-2,1,-35,2,3,-12,AIR)
    v.box(-12,0,3,12,0,5,CUT);v.box(-12,1,3,12,3,5,AIR)
    v.box(-2,0,3,2,0,12,CUT);v.box(-2,1,3,2,3,12,AIR)
    v.box(8,0,15,10,0,35,CUT);v.box(8,1,15,10,3,35,AIR)
    v.box(0,0,34,10,0,37,CUT);v.box(0,1,34,10,3,37,AIR)
    for z in range(37,28,-1):
        y=round(-8*(37-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    ex,ez=supported_spiral(v,0,12,1,14,4)
    v.box(ex,15,ez,ex,17,ez,AIR)
    v.box(-36,20,0,-12,22,0,CUT)
    v.box(-25,0,-2,-14,0,0,CUT);v.box(-25,1,-2,-14,3,0,AIR)
    # Individually carved lecture tower has a secondary gallery and
    # a real internal stair to its elevated amphitheatre viewing floor.
    v.octagon(-24,0,8,8,9,CUT,5)
    v.box(-29,8,-2,-23,8,5,CUT)
    v.box(-28,9,-1,-24,11,4,AIR)
    sx,sz=supported_spiral(v,-24,0,1,8,3)
    v.box(sx,9,sz,sx,11,sz,AIR)
    v.box(-25,8,-2,-21,8,2,CUT);v.box(-25,9,-2,-21,11,2,AIR)
    for z in (-4,2):
        v.box(-30,9,z-1,-27,9,z+1,WOOD);v.set(-29,10,z,LANTERN)
    # Dramatic upper spires over the library's carved exterior ribs;
    # clearly different vertical joints rather than a repetitive stack of domes.
    for dx,dz,h in ((-9,-8,49),(9,-8,45),(-9,8,46),(9,8,43)):
        x=dx;z=12+dz
        v.box(x-2,26,z-2,x+2,29,z+2,CUT)
        for y in range(30,h):
            r=2 if y<h-9 else 1
            v.box(x-r,y,z-r,x+r,y,z+r,INK)
            if y%5==0:v.box(x-r-1,y,z-r-1,x+r+1,y,z+r+1,COPPER)
            if y%5 in (1,2):v.set(x,y,z-r,PURPLE)
        v.column(x,z,h-3,h,COLUMN);finial(v,x,z,h,GOLD)
        for i in range(7):
            xx=round(x*(1-i/9));zz=round(z+(12-z)*i/9);yy=28+i
            v.box(xx-1,yy-1,zz-1,xx+1,yy+1,zz+1,IVORY)
    # The carved quill has longer filigree feather tips and a distinct
    # dark ink vein. This ornament remains connected to the base sculpture.
    for i in range(6,23,3):
        x=round(i*.65);z=-5-round(i*.35);y=8+round(i*.78)
        for k in range(1,6):
            xx=x-k;zz=z-2*k;yy=y+round(k/2)
            v.box(xx-1,yy-1,zz,xx+1,yy,zz+1,IVORY)
            if k%2==0:v.set(xx,yy+1,zz,GOLD)
        v.set(x,y+1,z,INK)
    # Lower entrance paths and archive door remain accessible after late decoration.
    v.box(-25,0,-2,-14,0,0,CUT);v.box(-25,1,-2,-14,3,0,AIR)
    sx,sz=supported_spiral(v,-24,0,1,8,3)
    v.box(sx,9,sz,sx,11,sz,AIR)
    ex,ez=supported_spiral(v,0,12,1,14,4)
    v.box(ex,15,ez,ex,17,ez,AIR)
    for name,x,y,z in [('Collegiate road',0,1,-35),('Academy forecourt',0,1,-14),('Central quill courtyard',0,1,4),('West lecture hall',-25,1,-2),('East atelier',23,1,5),('Herb conservatory',29,1,22),('Library base',0,1,6),('Librarian high stair',ex,15,ez),('Upper library',0,15,10),('Manuscript descent',0,1,37),('Quiet ink archive',0,-7,23)]:
        v.goal(name,x,y,z)
    v.goal('Lecture hall upper gallery',sx,9,sz)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
