"""Marblewake Sculptors' Quarry: inhabited quarry studios beneath a colossal carved
stone mask. Sculptures are static authored geometry, not animated mobs."""
from architecture import *
ROOT="fantasy_marblewake_quarry"
CHESTS={
    (-18,1,7):("Marblewake Apprentice Tools",[]),
    (20,1,10):("Marblewake Stone Merchant",[]),
    (0,11,-11):("Marblewake Master's Ledger",[]),
    (1,-5,-16):("Marblewake Sealed Study",[]),
}
SPAWNERS={}
BROWN="brown_terracotta"; TUFF="tuff"; WHITE_STONE="calcite"; OAK="oak_planks"
def marblewake_quarry():
    v=Voxels(radius=54,low=-12,high=68)
    # Uneven excavated rock terraces wrap around open quarry courtyard.
    for cx,cz,r,h in ((-32,-10,13,16),(-20,-26,20,30),(0,-31,22,44),(23,-26,18,28),(34,-9,12,15)):
        for y in range(-8,h+1):
            rr=max(2,r-max(0,y)//4)
            v.disk(cx,cz,y,y,rr,TUFF if y%5 else ANDESITE)
    for z in range(-22,25):
        half=30-abs(z)//5
        v.box(-half,-8,z,half,-1,z,STONE)
        v.box(-half,0,z,half,0,z,ANDESITE)
    # Broken rock spurs and varied mineral seams interrupt the round quarry shoulders.
    for cx,cz,r,h in ((-38,-15,6,9),(-28,-28,7,23),(15,-42,6,19),(31,-24,8,17),(39,-6,5,8),(-12,-38,5,27)):
        for y in range(-5,h+1):
            rr=max(1,r-y//5)
            v.octagon(cx,cz,y,y,rr,ANDESITE if y%4 else STONE)
        v.octagon(cx,cz,h,h,max(1,r-h//5),MOSS)
    # Colossal chisel-cut mask in uneven cliff face, deep eye sockets
    # and stylised stepped cheek/jaw reliefs.
    for y in range(10,45):
        half=round(14*math.sqrt(max(0,1-((y-28)/21)**2)))
        face=-14-round(3*((y-28)/20)**2)
        v.box(-half,y,face-5,half,y,face,WHITE_STONE)
        if y%5==0:v.box(-half,y,face-1,half,y,face,CUT)
    for cx in (-7,7):
        for y in range(28,36):
            w=max(1,4-abs(y-32)//2)
            v.box(cx-w,y,-19,cx+w,y,-12,AIR)
            v.box(cx-w,y,-20,cx+w,y,-20,DARK)
        for dx in range(-5,6):
            yy=36+round(2*(1-abs(dx)/5))
            v.box(cx+dx,yy,-16,cx+dx,yy+1,-13,COLUMN)
        v.box(cx-3,24,-14,cx+3,25,-12,IVORY)
    for y in range(24,36):
        f=-10-max(0,y-30)//2
        w=2 if y<29 else 1
        v.box(-w,y,-17,w,y,f,IVORY)
    v.box(-5,19,-15,5,21,-12,DARK)
    v.box(-6,18,-15,6,18,-11,CUT);v.box(-6,22,-16,6,22,-13,IVORY)
    # Carved forehead diadem and cheek ornament preserve the distinct face.
    for x in range(-10,11,4):
        y=40-round(abs(x)/5)
        v.box(x-1,y,-18,x+1,y+1,-16,CUT)
        v.set(x,y+1,-15,GOLD)
        v.set(x,y+1,-16,GOLD)
    for side in (-1,1):
        for y in range(23,28):
            x=side*(11-(y-23)//2)
            v.box(x,y,-14,x,y,-12,COLUMN)
    # Upper stone carving terrace at mask's feet, via broad exposed stairs.
    v.box(-16,10,-16,16,10,-6,STONE);v.box(-16,11,-16,16,14,-6,AIR)
    for x in (-14,-8,8,14):
        pillar(v,x,-6,11,16,COLUMN,STONE)
    for x in range(-15,15,6):arch(v,x+3,11,-6,3,6,1,IVORY,SLATE)
    v.box(-17,17,-16,17,17,-4,STONE)
    v.box(-16,10,-16,16,10,-4,STONE)
    v.box(-16,15,-4,16,16,-4,IVORY)
    for z in range(6,-6,-1):
        y=round((6-z)*10/11)
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,10,-7,2,10,-5,CUT);v.box(-2,11,-7,2,13,-5,AIR)
    # Side studios have different floorplans, running arcades and rumpled roofs.
    for side,cx,cz,h in ((-1,-19,8,9),(1,20,8,7)):
        v.box(cx-8,0,cz-7,cx+8,0,cz+8,STONE)
        v.box(cx-8,1,cz-7,cx+8,h,cz+8,WHITE_STONE)
        v.box(cx-6,1,cz-5,cx+6,h-1,cz+6,AIR)
        v.box(cx-3,1,cz+7,cx+3,4,cz+8,AIR)
        for z in (cz-6,cz,cz+6):
            for x in (cx-8,cx+8):pillar(v,x,z,1,h+1,COLUMN,STONE)
        for x in range(cx-6,cx+7,4):arch(v,x,2,cz+9,2,5,1,IVORY,STONE)
        v.box(cx-2,1,cz+8,cx+2,4,cz+9,AIR)
        for x in range(cx-10,cx+11):
            rr=h+2+round(5*(1-abs(x-cx)/10))
            v.box(x,rr,cz-9,x,rr,cz+10,BROWN)
            if x%3==0:v.box(x,rr+1,cz-9,x,rr+1,cz+10,BRICK)
            v.box(x,h+1,cz-7,x,rr-1,cz-7,WOOD)
            v.box(x,h+1,cz+8,x,rr-1,cz+8,WOOD)
        for x in (cx-4,cx+4):
            v.box(x-1,1,cz-4,x+1,1,cz-2,OAK)
            v.set(x,2,cz-3,LANTERN)
    pillar(v,-13,19,0,6,STONE,CUT)
    # In-progress sculptures, contrasting chiselled blocks and actual shop counters.
    for cx,cz,h in ((-8,12,6),(8,15,5),(-12,-2,7),(14,-2,6)):
        v.box(cx-2,0,cz-2,cx+2,1,cz+2,CUT)
        for y in range(2,h+1):
            r=2 if y<4 else 1
            v.octagon(cx,cz,y,y,r,WHITE_STONE)
        v.set(cx,h+1,cz,COLUMN)
    # Hidden former master's archive beneath mask: broad cut chambers and ramp.
    v.box(-8,-8,-21,8,-1,-10,SLATE);v.box(-6,-5,-19,6,-2,-12,AIR)
    v.box(-6,-6,-19,6,-6,-12,CUT)
    for z in range(-6,-12,-1):
        y=z+6
        v.box(6,-8,z,8,y,z,STONE);v.box(6,y+1,z,8,y+3,z,AIR)
    v.box(4,-6,-14,8,-6,-11,CUT);v.box(4,-5,-14,8,-2,-11,AIR)
    v.box(6,-6,-11,8,-5,-11,STONE);v.box(6,-4,-11,8,-2,-11,AIR)
    for x in (-5,5):v.box(x,-5,-18,x,-3,-14,BOOK)
    for x,z in ((-21,20),(26,18),(-27,-5),(32,-4)):
        v.column(x,z,0,5,LOG);v.disk(x,z,5,6,3,LEAF);v.disk(x,z,7,7,2,LEAF2)
    for label,x,y,z in [('Quarry road',0,1,23),('Sculpture court',0,1,10),('Apprentice workshop',-19,1,12),('Stone shop',20,1,12),('Master stair',0,1,6),('Master balcony',0,11,-8),('Mask feet',0,11,-13),('Secret ramp',7,1,-6),('Sealed study',2,-5,-14)]:v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
