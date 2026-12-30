"""Petalmoon tea pavilion: slender curved roofs, blossom garden and private cellar.
Original fantasy architecture with no third-party resource-pack assets.
"""
from architecture import *
ROOT="fantasy_petalmoon_tea_pavilion"
ROSE="pink_terracotta"; CHERRY="cherry_planks"; BLOSSOM="cherry_leaves"
CHESTS={
    (-4,1,1):("Petalmoon Tea Master's Cabinet",[(4,"honey_bottle",2),(13,"bread",2),(22,"emerald",1)]),
    (17,5,-8):("Petalmoon Guest's Offering",[(4,"paper",3),(13,"amethyst_shard",2),(22,"gold_ingot",1)]),
    (0,-5,9):("Petalmoon Secret Blossom Scroll",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"emerald",1)]),
}
SPAWNERS={}

def petalmoon_pavilion():
    v=Voxels(radius=38,low=-12,high=40)
    # Small irregular garden terraces join the two tea rooms and pond.
    for cx,cz,r in ((0,0,17),(-10,-14,10),(15,-8,12),(-18,10,8),(20,13,9),(4,18,8),(-4,-18,8),(-20,-8,7)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,r+(1 if y<-1 else 0),STONE if y<0 else GARDEN)
    v.box(-16,-3,-9,16,0,11,STONE)
    v.box(-2,-3,-24,2,0,-9,STONE);v.box(-2,-3,11,2,0,22,STONE)
    for cx,cz,r,h in ((-24,-5,6,2),(-24,14,6,1),(24,15,7,2),(22,-13,6,2),(10,22,6,1),(-10,22,6,2)):
        for y in range(-3,h+1):
            rr=max(2,r-(y+3)//2)
            v.disk(cx,cz,y,y,rr,STONE if y<0 else MOSS)
    # Distinct curved sweep roofs, deliberately dark timber and blossom
    # palette rather than repetitive stone domes.
    v.box(-16,0,-9,16,0,11,WOOD)
    v.box(-14,1,-7,14,7,9,CHERRY)
    v.box(-12,1,-5,12,6,7,AIR)
    v.box(-3,1,-9,3,5,-5,AIR)
    v.box(-2,1,7,2,5,11,AIR)
    for x in (-14,-8,0,8,14):
        for z in (-7,9):pillar(v,x,z,1,8,LOG,IVORY)
    for x in (-10,-5,5,10):
        for z in (-7,9):
            v.box(x-1,3,z,x+1,6,z,GLASS)
            v.box(x-2,2,z-1,x+2,2,z+1,IVORY)
            v.column(x,z,3,6,WOOD)
    for z in range(-10,13):
        lift=min(3,max(0,abs(z-1)-8))
        for x in range(-17,18):
            y=9+round(7*(1-abs(x)/17))+lift
            v.box(x,y-2,z,x,y,z,WOOD if x%4 else ROSE)
            if abs(x)>=15:v.set(x,y+1,z,ROSE)
        v.box(-1,16+lift,z,1,17+lift,z,IVORY)
    # Slender curved roof horns at the ends. Delicate tile profile and
    # carved rear blossom relief distinguishes the building silhouette.
    for sign in (-1,1):
        for i in range(5):
            z=sign*(11+i);y=17+i
            v.box(-1,y-2,z-1,1,y,z+1,WOOD)
            v.set(0,y+1,z,ROSE)
        v.set(0,23,sign*15,GOLD)
    for cx in (-9,9):
        for x in range(cx-3,cx+4):
            for y in range(9,16):
                d=(x-cx)**2+(y-12)**2
                if d<=9:
                    v.box(x,y,10,x,y,12,IVORY if d>=6 else ROSE)
                    if d>=6 or x==cx or y==12:v.set(x,y,13,AMETHYST)
    # Real furnished tea room and separate attendants' lower side bays.
    for x,z in ((-8,-2),(8,-2),(-8,4),(8,4)):
        v.box(x-2,1,z-1,x+2,1,z+1,WOOD)
        v.set(x,2,z,GLASS)
        v.box(x-2,1,z+2,x+2,1,z+2,CHERRY)
    v.box(-12,1,1,-11,3,6,BOOK)
    v.box(11,1,1,12,1,6,WOOD)
    # Elevated private guest pavilion reached by a genuine staircase.
    v.box(9,1,-15,21,4,-3,STONE)
    v.box(10,4,-14,20,4,-4,WOOD)
    for z in range(-1,-6,-1):
        y=-z-1
        v.box(17,0,z,19,y,z,WOOD);v.box(17,y+1,z,19,y+3,z,AIR)
    for x in (11,19):
        for z in (-13,-5):pillar(v,x,z,5,10,LOG,IVORY)
    for z in (-13,-5):arch(v,15,5,z,3,5,1,WOOD,ROSE)
    for x in range(9,22):
        y=11+round(4*(1-abs(x-15)/6))
        v.box(x,y-2,-15,x,y,-3,WOOD if x%3 else ROSE)
    v.box(14,15,-15,16,15,-3,IVORY)
    v.box(13,5,-12,16,5,-10,WOOD);v.set(14,6,-11,AMETHYST)
    # Quiet contained pond with curved stepping bridge, asymmetric garden.
    v.disk(-10,-14,-1,-1,7,PRISM)
    v.disk(-10,-14,0,0,6,WATER)
    v.disk(-10,-14,0,0,7,STONE,7)
    for x in range(-17,-2):
        y=round(2*(1-((x+10)/7)**2))
        v.box(x,y-1,-14,x,y,-12,WOOD)
        v.box(x,y+1,-14,x,y+3,-12,AIR)
        v.set(x,y,-15,LOG);v.set(x,y+1,-15,ROSE)
    # Organic blossom trunks with curved side branches and uneven
    # crowns around the garden rather than a uniform decorative row.
    for cx,cz,h in ((-20,-8,9),(-18,10,8),(20,13,10),(4,18,8),(-4,-18,9)):
        v.disk(cx,cz,0,0,3,MOSS)
        v.column(cx,cz,1,h,LOG)
        for side in (-1,1):
            for i in range(4):
                x=cx+side*i;y=h-3+min(i,3)
                v.box(x,y-1,cz,x,y,cz,LOG)
            v.disk(cx+side*3,cz,h-1,h,3,BLOSSOM)
            v.disk(cx+side*3,cz,h+1,h+1,2,BLOSSOM)
        v.disk(cx,cz,h+2,h+2,3,BLOSSOM)
        v.set(cx,h+3,cz,FLOWER)
    # Front moon gate with stepped wood eaves and actual open passage.
    for x in (-5,5):
        pillar(v,x,-20,1,10,LOG,IVORY)
        v.box(x-2,11,-22,x+2,11,-18,ROSE)
    arch(v,0,1,-20,4,8,1,WOOD,ROSE)
    v.box(-7,12,-21,7,12,-19,WOOD)
    for x in (-7,7):v.box(x,13,-21,x,14,-19,ROSE)
    v.set(0,13,-20,GOLD)
    # Hidden blossom scroll archive under rear garden.
    v.box(-7,-8,3,7,-4,17,SLATE)
    v.box(-5,-5,5,5,-2,15,AIR)
    v.box(-5,-6,5,5,-6,15,CUT)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-6,13,1,-6,15,CUT);v.box(-1,-5,13,1,-3,15,AIR)
    mosaic(v,0,9,-6,4,IVORY,ROSE)
    for x in (-4,4):
        for z in (6,13):pillar(v,x,z,-5,-2,LOG,IVORY)
        v.box(x,-5,8,x,-3,10,BOOK)
    # Small irregular flower terraces and stepping stones frame the road.
    for cx,cz in ((-22,-2),(22,7),(-10,20),(11,20)):
        v.disk(cx,cz,0,0,3,MOSS)
        for dx,dz in ((0,0),(-1,1),(1,-1)):
            v.set(cx+dx,1,cz+dz,GARDEN);v.set(cx+dx,2,cz+dz,FLOWER)
    # Detailed verandas and warm garden lanterns: actual carved
    # thresholds and layered eaves instead of a single oversize roof.
    for sign in (-1,1):
        z=sign*9
        for x in (-11,-5,5,11):
            pillar(v,x,z+2*sign,1,7,LOG,IVORY)
            v.box(x-2,8,z+sign,x+2,8,z+3*sign,ROSE)
            v.set(x,9,z+2*sign,GOLD)
        for cx in (-8,8):
            v.box(cx-3,0,z+sign,cx+3,0,z+4*sign,WOOD)
            v.box(cx-3,7,z+sign,cx+3,7,z+4*sign,WOOD)
            v.box(cx-2,8,z+2*sign,cx+2,8,z+3*sign,ROSE)
            for x in (cx-2,cx+2):v.set(x,1,z+4*sign,IVORY)
        v.box(-2,1,z-sign,2,4,z+4*sign,AIR)
    # Rocky garden border gets small stepping stones, shaded flowering
    # islands and differently shaped blossom trees to avoid a flat plate.
    for cx,cz,r in ((-21,-16,4),(22,-10,5),(-22,12,4),(19,20,4),(-12,23,4)):
        for y in range(-3,1):
            v.disk(cx,cz,y,y,max(2,r-(y+3)//2),STONE)
        v.disk(cx,cz,1,1,max(1,r-2),GARDEN)
        for dx,dz in ((0,0),(-1,1),(1,-1)):
            v.set(cx+dx,2,cz+dz,FLOWER)
    for x,z in ((-7,-18),(7,-17),(-7,16),(7,16)):
        v.box(x-1,0,z-1,x+1,0,z+1,CUT)
        pillar(v,x,z,1,5,LOG,IVORY)
        v.box(x-1,6,z-1,x+1,6,z+1,ROSE)
        v.set(x,7,z,LIGHT)
    # Independent western covered tea terrace on the edge of the pond:
    # spring wood frame, carved curved eaves, sliding screen-like panes,
    # plush seats and blossom bowls. Physically linked to main tea room.
    v.box(-28,-3,-5,-14,0,7,STONE)
    v.box(-27,0,-4,-15,0,6,CHERRY)
    for x in (-26,-16):
        for z in (-3,5):pillar(v,x,z,1,7,LOG,IVORY)
    for z in (-3,5):arch(v,-21,1,z,4,6,1,WOOD,ROSE)
    for x in range(-28,-13):
        y=8+round(5*(1-abs(x+20.5)/7.5))
        v.box(x,y-1,-5,x,y,7,ROSE if x%3 else WOOD)
        v.set(x,y+1,-5,IVORY)
    for z in (-2,1,4):
        v.box(-26,2,z-1,-26,5,z+1,GLASS)
        v.box(-27,1,z-1,-25,1,z+1,WOOD)
        v.set(-25,6,z,LIGHT)
    v.box(-23,1,2,-20,1,3,WOOD);v.set(-21,2,2,GLASS)
    v.box(-19,0,0,-12,0,2,CHERRY);v.box(-19,1,0,-12,3,2,AIR)
    # Guest wing gains a distinct elevated open tea balcony around its
    # slope, with real screens, dark furniture, lanterns and curved cornice.
    v.box(20,4,-13,27,4,-4,CHERRY)
    for x in (21,26):
        for z in (-12,-5):
            v.box(x-1,0,z-1,x+1,3,z+1,STONE)
            pillar(v,x,z,5,10,LOG,IVORY)
    for x in range(20,28):
        y=11+round(4*(1-((x-23.5)/4.5)**2))
        v.box(x,y-1,-14,x,y,-3,WOOD if x%3 else ROSE)
    for z in (-11,-8,-5):
        v.box(26,6,z-1,26,9,z+1,GLASS)
        v.box(27,5,z-1,27,5,z+1,ROSE)
        v.set(27,10,z,LIGHT)
    v.box(23,5,-11,25,5,-10,WOOD);v.set(24,6,-11,AMETHYST)
    v.box(19,4,-9,25,4,-7,CHERRY);v.box(19,5,-9,25,7,-7,AIR)
    # Distinct finials and decorative dormer gables, not repetitive
    # contrast stripes alone. The rafters project with curved undersides.
    for side in (-1,1):
        for z in (-5,5):
            x=side*12
            v.box(x-side*2,11,z-2,x+side*2,13,z+2,LOG)
            v.box(x+side*2,12,z-1,x+side*2,14,z+1,GLASS)
            for i in range(-3,4):
                yy=15+3-abs(i)
                v.box(x-side*2,12,z+i,x-side,yy,z+i,WOOD)
                v.box(x-side*2,yy-1,z+i,x+side*3,yy,z+i,ROSE)
                v.set(x+side*3,yy+1,z+i,IVORY)
    # Asymmetric natural blossom grove along the rear path, ornamental
    # stepping stones and low covered garden gate.
    for cx,cz,h in ((-24,12,8),(23,19,9),(-17,20,6),(8,23,7),(22,-14,8)):
        v.disk(cx,cz,0,0,3,MOSS);v.column(cx,cz,1,h,LOG)
        for i in range(4):
            x=cx+round(2*math.sin(i));z=cz+i
            v.box(x,h-3+i//2,z,x,h-1+i//2,z,LOG)
            v.disk(x,z,h+i//3,h+1+i//3,2,BLOSSOM)
        v.disk(cx,cz,h+1,h+2,3,BLOSSOM)
        v.set(cx,h+3,cz,FLOWER)
    for x in (-5,5):
        pillar(v,x,16,1,6,LOG,IVORY)
        v.box(x-1,7,15,x+1,7,17,ROSE)
    for x in range(-6,7):
        y=8+round(3*(1-(x/6)**2))
        v.box(x,y-1,15,x,y,17,WOOD)
        v.set(x,y+1,16,ROSE)
    v.box(-2,0,12,2,0,21,CHERRY);v.box(-2,1,12,2,3,21,AIR)
    for z in range(21,14,-1):
        y=round(-6*(21-z)/6)
        v.box(-1,-8,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    for label,x,y,z in [('Moon gate road',0,1,-24),('Tea entry',0,1,-10),('Tea room',0,1,0),('Master room',-10,1,2),('Guest stair',18,1,-1),('Guest pavilion',15,5,-8),('Garden bridge',-10,3,-13),('Secret descent',0,1,21),('Scroll archive',0,-5,10)]:
        v.goal(label,x,y,z)
    v.box(26,9,-8,27,9,-8,LOG)
    v.box(-26,5,1,-25,6,1,LOG)
    v.goal('Western tea terrace',-22,1,0)
    v.goal('Guest moon balcony',24,5,-8)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
