"""P64: civic arts with rich public facades and meaningful interior circulation."""
from architecture import *
from architecture_study03 import supported_stair
BLACK='blackstone'

def amphitheatre(v):
    # Great rear council wall has a double-depth upper ceremonial arcade
    # with varied carved gables and recessed sapphire galleries, rather
    # than all-orange stepped buttresses.
    for cx in (-17,17):
        for x in (cx-5,cx+5):v.line((x,12,-29),(x,24,-33),COLUMN,1)
        for x in range(cx-6,cx+7):
            yy=23+round((5 if cx<0 else 8)*(1-abs(x-cx)/6));v.box(x,yy-1,-33,x,yy,-29,TEAL);v.set(x,yy+1,-33,IVORY)
        v.box(cx-3,15,-32,cx+3,18,-31,SLATE);v.box(cx-2,16,-33,cx+2,17,-32,ICE)
        v.box(cx+3,12,-24,cx+4,12,-23,WOOD);v.set(cx+3,13,-24,BOOK)
        v.goal('West public speaking preparation desk' if cx<0 else 'East tribunal legal record table',cx,12,-23)
    # Lower market wings' broad outer gables gain unequal silhouettes.
    for cx,m in ((-26,TEAL),(26,COPPER)):
        for x in range(cx-8,cx+9):
            y=11+round((5 if cx<0 else 9)*(1-abs(x-cx)/8));v.box(x,y-1,16,x,y,19,m);v.set(x,y+1,19,GOLD)
        for x in (cx-7,cx+7):v.line((x,2,17),(x,11,19),IVORY,1)

def onyx(v):
    # The chess court's two strategic manuscript houses are genuinely
    # different crowns: open black stepped gallery and white gabled roof.
    for cx,m in ((-30,BLACK),(30,IVORY)):
        for x in range(cx-8,cx+9):
            yy=10+round((6 if cx<0 else 9)*(1-abs(x-cx)/8));v.box(x,yy-1,-7,x,yy,-4,m);v.set(x,yy+1,-4,GOLD)
        for x in (cx-7,cx+7):pillar(v,x,-5,1,10,COLUMN,GOLD)
        v.box(cx-3,7,-5,cx+3,8,-4,AMETHYST if cx<0 else TEAL)
        v.box(cx-3,1,-17,cx-1,1,-16,WOOD);v.set(cx-2,2,-17,BOOK)
        v.goal('Onyx opening analysis table' if cx<0 else 'Ivory endgame manuscript desk',cx,1,-15)
    # Crown of the southern royal viewing gallery echoes the game's
    # distinct queen silhouette, but as functional roof and crown relief.
    for x in range(-10,11):
        yy=17+round(6*(1-abs(x)/10));v.box(x,yy-1,28,x,yy,30,IVORY);v.set(x,yy+1,30,GOLD if x%3==0 else BLACK)
    for x in (-9,9):v.line((x,10,28),(x,18,30),COLUMN,1)

def safflower(v):
    # Both artisan districts retain the richly regional roof idiom,
    # but two public buildings use opposite distinctive silhouettes.
    cx=-34
    for z in range(-31,-18):
        yy=12+round(7*(1-abs(z+25)/6));v.box(-44,yy-1,z,-41,yy,z,TEAL);v.set(-44,yy+1,z,GOLD)
    for z in (-30,-20):v.line((-42,1,z),(-45,12,z),COLUMN,1)
    cx=34
    for z in range(-15,-2):
        yy=12+round(5*(1-abs(z+9)/6));v.box(41,yy-1,z,45,yy,z,COPPER);v.set(45,yy+1,z,IVORY)
    for z in (-14,-4):v.line((42,1,z),(45,12,z),COLUMN,1)
    v.box(30,7,-13,40,7,-5,CUT);v.box(30,8,-13,40,11,-5,AIR)
    supported_stair(v,36,-4,36,-12,0,7,3,CUT)
    v.box(33,7,-13,37,7,-12,CUT);v.box(33,8,-13,37,10,-12,AIR)
    v.box(35,0,-3,37,0,-4,CUT);v.box(35,1,-3,37,3,-4,AIR)
    supported_stair(v,36,-4,36,-12,0,7,3,CUT)
    v.box(38,8,-11,39,8,-8,WOOD);v.set(39,9,-9,BOOK)
    v.goal('Eastern upper safflower dye inspection room',33,8,-9)
    v.box(-31,8,-26,-30,8,-24,WOOD);v.set(-31,9,-25,AMETHYST)
    v.goal('Western textile colour sampling counter',-32,8,-23)

def quillstone(v):
    # Tall postal guild's bare flat rectangular base receives a major
    # double-height projecting arcade, sculptural snow-eave gables and a
    # transverse folded quill motif tied into its lookout ridge.
    for x in (13,24,35):
        v.line((x,23,2),(x,35,5),COLUMN,1)
        v.box(x-1,33,3,x+1,34,5,COPPER)
    for x in range(13,36):
        h=35+round(11*(1-abs(x-24)/11));v.box(x,h-2,3,x,h,6,TEAL if x%4 else CUT);v.set(x,h+1,6,GOLD)
    v.box(21,27,3,27,30,5,ICE);v.box(23,28,5,25,29,6,PURPLE)
    for i in range(11):
        x=24+i;z=-11+round(i*.3);y=44+round(6*i/10)
        v.box(x-1,y-1,z-1,x+1,y,z+1,IVORY)
        if i%2==0:v.line((x,y,z),(x+1,y-3,z+2),COPPER,1)
    # Real external dispatch porch reached from existing raised road.
    v.box(26,22,3,33,22,8,CUT);v.box(26,23,3,33,26,8,AIR)
    v.box(31,23,6,33,23,7,WOOD);v.set(32,24,6,BOOK)
    for x in (27,33):pillar(v,x,8,23,31,COLUMN,COPPER)
    v.box(26,31,6,34,32,8,COPPER)
    v.goal('High dispatch sheltered courier roster',29,23,6)
    # Middle rotunda gets a real public-facing letter sorting table and
    # layered fan arch, not another box above the hamlet.
    v.box(-6,11,2,-3,11,4,WOOD);v.set(-5,12,3,BOOK)
    v.goal('Middle rotunda letter inspection table',-2,11,2)
    for x in range(-6,7):
        y=19+round(7*(1-abs(x)/6));v.box(x,y-1,6,x,y,8,CUT);v.set(x,y+1,8,TEAL)
    for x in (-6,6):pillar(v,x,7,11,19,COLUMN,COPPER)
