"""Ashwood Dragon Stave Church: carved timber sanctuary, dragon ridge ornaments,
multi-tier steep roofs, choir loft and secret underground ossuary. Author-only."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_ashwood_dragon_stave_church'
CHESTS={
 (-13,1,-17):('The ashwood pilgrim offering',[(4,'bread',4),(13,'gold_ingot',2),(22,'enchanted_book',1)]),
 (13,1,-17):('The dragon carvers tools',[(4,'iron_ingot',4),(13,'stick',5),(22,'spyglass',1)]),
 (3,12,10):('The choirmaster hymnbook',[(4,'paper',5),(13,'emerald',3),(22,'enchanted_book',1)]),
 (6,-7,-13):('The sealed dragon ossuary',[(4,'bone',6),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def ashwood_dragon_stave_church():
    v=Voxels(radius=48,low=-10,high=69)
    # Rocky irregular skirt and stone sill, three independent architectural
    # masses: nave, polygonal chancel and shorter covered entrance.
    v.box(-20,-2,-23,20,-1,22,MOSS)
    v.box(-18,0,-22,18,0,22,CUT)
    v.box(-12,0,22,12,0,35,CUT)
    v.box(-7,0,35,7,0,38,CUT)
    v.box(-18,1,-22,18,14,22,LOG)
    v.box(-16,1,-20,16,13,20,AIR)
    v.box(-12,1,21,12,10,35,WOOD);v.box(-10,1,21,10,9,33,AIR)
    v.box(-4,1,33,4,7,35,AIR)
    v.octagon(0,-25,0,0,15,CUT);v.octagon(0,-25,1,13,14,LOG,12);v.octagon(0,-25,1,12,11,AIR)
    v.box(-7,1,-24,7,10,-19,AIR)
    # Real basement below the chancel, secret descending side access.
    v.box(-11,-9,-22,11,-1,-5,STONE);v.box(-10,-7,-21,10,-2,-6,AIR)
    supported_stair(v,-8,-4,-8,-15,0,-8,3,CUT)
    for x in (-7,7):
        for z in (-19,-9):
            pillar(v,x,z,-7,-2,COLUMN,SLATE);v.box(x-1,-7,z-1,x+1,-6,z+1,SLATE)
    # Stave layers exterior: deep sill, narrow arched lancets, relief panels.
    for side in (-1,1):
        for z in (-18,-9,0,9,18):
            x=side*18
            pillar(v,x,z,1,13,LOG,COPPER)
            v.box(x-1,2,z-1,x+1,3,z+1,BRICK)
            v.box(x,6,z-2,x,11,z+2,AMETHYST)
            v.box(x,12,z-1,x,12,z+1,GLASS)
            v.box(x+side,5,z-2,x+side,5,z+2,LOG)
            for dy in (1,2,3):v.set(x+side,8+dy,z,GOLD)
        v.box(side*18,14,-22,side*18,15,22,COPPER)
    # Dramatic layered shingle roofs with exposed curved gable rib ends,
    # graduated central tower roofs, distinct low porch / chancel roofs.
    def gable(cx,cz,half,length,base,height):
        for y in range(base,base+height+1):
            t=(y-base)/height;r=max(1,round(half*(1-t)**0.78))
            for side in (-1,1):
                x=cx+side*r
                v.box(x-1,y,cz-length,x+1,y,cz+length,SLATE)
                v.box(x-1,y,cz-length-1,x+1,y,cz-length-1,LOG)
                v.box(x-1,y,cz+length+1,x+1,y,cz+length+1,LOG)
                if y%3==0:v.box(x,y,cz-length,x,y,cz+length,COPPER)
        v.box(cx-1,base+height,cz-length,cx+1,base+height+1,cz+length,LOG)
        for side in(-1,1):
            z=cz+side*(length+1);y=base+height+1
            v.line((cx,y,z),(cx,y+4,z+side*3),LOG,1)
            v.line((cx,y+4,z+side*3),(cx,y+3,z+side*5),LOG,1)
            v.set(cx,y+4,z+side*5,GOLD);v.set(cx,y+3,z+side*6,BRICK)
    gable(0,0,20,24,15,13)
    gable(0,28,13,9,10,10)
    gable(0,-27,15,13,14,10)
    v.box(-9,22,-9,9,38,9,LOG);v.box(-7,23,-7,7,36,7,AIR)
    for x in (-9,9):
        for z in(-6,0,6):v.box(x,28,z-1,x,34,z+1,AMETHYST)
    gable(0,0,12,12,37,10)
    v.box(-5,43,-5,5,52,5,LOG)
    gable(0,0,7,7,51,9);finial(v,0,0,61,GOLD)
    # Sculpted entrance facade: multiple depths, exposed arch, dragon
    # scale mosaics and flanking carved timber end-grain posts.
    v.box(-11,0,35,11,0,37,CUT)
    for x in (-9,9):
        pillar(v,x,35,1,10,LOG,COPPER)
        v.box(x-1,5,36,x+1,7,36,BRICK);v.set(x,6,37,GOLD)
    arch(v,0,1,35,5,9,2,LOG,COPPER)
    v.box(-4,1,34,4,6,37,AIR)
    for x in (-6,6):
        v.column(x,36,2,6,LOG);v.set(x,7,36,LANTERN)
    for z in (-19,-9,9,19):
        for side in (-1,1):
            x=side*18
            v.line((x+side*2,0,z),(x,5,z),LOG,1)
    # Choir loft and lattice rail; rows of carved pews.
    v.box(-15,11,4,15,11,19,WOOD)
    supported_stair(v,-13,19,-13,7,0,11,3,WOOD)
    for x in range(-10,11,3):v.set(x,12,4,LOG)
    for x in (-10,-5,5,10):
        for z in (-8,0,12):v.box(x-1,1,z,x+1,1,z+2,WOOD);v.box(x-1,2,z+2,x+1,2,z+2,LOG)
    for x in(-10,10):v.box(x-2,12,14,x+2,12,16,WOOD);v.set(x,13,15,BOOK)
    v.box(-4,1,-30,4,1,-25,IVORY);v.box(-2,2,-30,2,3,-30,GOLD)
    for x in(-7,7):v.column(x,-31,1,6,COLUMN);v.set(x,7,-31,LIGHT)
    for x in(-15,15):v.box(x-1,1,-15,x+1,1,-11,WOOD);v.set(x,2,-13,BOOK)
    v.goal('threshold',0,1,37);v.goal('nave',0,1,0);v.box(-3,0,-24,3,0,-10,CUT);v.box(-3,1,-24,3,4,-10,AIR)
    v.goal('altar',0,1,-23);v.goal('choir loft',0,12,10);v.goal('ossuary',2,-7,-11)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.goal('chest '+CHESTS[x,y,z][0],x,y,z+1 if y==1 else z-1)
    return v
