"""Heliodor Lantern Citadel: monumental hollow amber lantern suspended
within four unequal medieval towers, inhabited workshops and hidden repository."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_heliodor_lantern_citadel'
CHESTS={
 (-26,1,-7):('Heliodor glassmaker reserve',[(4,'glass_bottle',4),(13,'gold_ingot',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The lantern watch registry',[(4,'paper',5),(13,'emerald',3),(22,'spyglass',1)]),
 (0,15,4):('The amber observatory seal',[(4,'amethyst_shard',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The hidden lantern chronicle',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def heliodor_lantern_citadel():
    v=Voxels(radius=61,low=-12,high=87)
    # Distinct local stone bases with four separate corner bastions
    # connected through bridge galleries and a large central chamber.
    v.octagon(0,0,-1,0,38,CUT);v.box(-6,0,33,6,0,47,CUT)
    for cx,cz,r,high,m in ((-26,-17,9,47,COPPER),(26,-17,11,53,TEAL),(-26,17,8,39,COPPER),(26,17,9,43,BLUE)):
        v.octagon(cx,cz,0,0,r+1,CUT);v.octagon(cx,cz,1,high-10,r,IVORY,r-2)
        v.octagon(cx,cz,1,high-11,r-3,AIR)
        v.box(cx-3,1,cz+r-2,cx+3,7,cz+r+2,AIR)
        for k in range(8):
            a=k*math.tau/8;x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            pillar(v,x,z,1,high-10,COLUMN,TEAL)
            for y in (8,18,28):
                if y+5<high-10:
                    v.box(x-1,y,z-1,x+1,y+4,z+1,'orange_stained_glass')
                    v.box(x-2,y-1,z-2,x+2,y-1,z+2,GOLD)
        for y in range(high-9,high+1):
            rr=max(1,round((r+1)*(1-(y-high+9)/9)**.7))
            v.octagon(cx,cz,y,y,rr,m,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        v.column(cx,cz,1,high,COLUMN);finial(v,cx,cz,high+1,GOLD)
    # Between corner towers, visible structural hanging arches and
    # gold-studded copper chains that carry the huge ornamental lantern.
    for side in (-1,1):
        for z in (-17,17):
            cx=side*26
            v.line((cx,27,z),(0,56,0),COLUMN,1)
            v.line((cx,28,z),(0,57,0),COPPER,1)
    # Hollow glass lantern: expanded hexagonal body and gilded vertical
    # ribs, real bulb-like inner central crystal suspended from the frame.
    for y in range(21,62):
        if y<=28:r=8+(y-21)*2
        elif y<=48:r=22
        else:r=max(3,round(22*(1-(y-48)/14)**.75))
        v.octagon(0,0,y,y,r,'yellow_stained_glass',max(0,r-2))
        if y%6==0:v.octagon(0,0,y,y,r+1,COPPER,r-1)
        for k in range(8):
            a=k*math.tau/8;x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.box(x-1,y,z-1,x+1,y,z+1,COLUMN if y%5 else GOLD)
    v.octagon(0,0,62,63,5,CUT);v.column(0,0,63,67,COPPER);finial(v,0,0,68,GOLD)
    v.column(0,0,0,55,COLUMN)
    for y in range(32,47):
        r=max(1,round(6*(1-abs(y-39)/8)));v.octagon(0,0,y,y,r,AMETHYST)
    v.set(0,47,0,LIGHT)
    # A conspicuous arch-shaped bronze lantern handle, physically rooted
    # to the cap, and raised faceted amber panes with filigree panels.
    for x in range(-10,11):
        y=65+round(10*math.sqrt(max(0,1-(x/10)**2)))
        v.box(x,y-1,-1,x,y+1,1,COPPER)
    v.box(-10,60,-2,-8,70,2,CUT);v.box(8,60,-2,10,70,2,CUT)
    v.box(-9,62,-2,9,62,2,COPPER)
    for k in range(8):
        a=k*math.tau/8;x=round(22*math.cos(a));z=round(22*math.sin(a))
        for y in (31,40,47):
            v.box(x-2,y,z-2,x+2,y,z+2,GOLD)
            v.set(x,y+1,z,LIGHT)
    # Actual elevated central observatory platform, separate staircase
    # into the amber gallery, ground floor workshop rooms.
    v.octagon(0,0,14,14,15,CUT)
    supported_stair(v,-12,16,-12,-2,0,14,3,IVORY)
    for x,z in ((-8,-7),(8,-7),(-8,7),(8,7)):
        v.box(x-2,15,z-1,x+2,15,z+1,WOOD);v.set(x,16,z,BOOK)
    for side in (-1,1):
        cx=side*26
        v.box(cx-9,0,-12,cx+9,0,10,CUT)
        v.box(cx-9,1,-12,cx+9,12,10,IVORY);v.box(cx-8,1,-11,cx+8,11,9,AIR)
        v.box(cx-3,1,9,cx+3,7,12,AIR)
        for z in (-9,-2,5):
            x=cx+side*9;pillar(v,x,z,1,12,COLUMN,TEAL)
            v.box(x-1,5,z-2,x+1,9,z+2,ICE)
            v.box(x-2,4,z-3,x+2,4,z+3,GOLD)
            v.box(cx-6,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,AMETHYST if side<0 else BOOK)
        for y in range(13,23):
            r=max(1,10-(y-13));v.box(cx-r-1,y,-13,cx-r+1,y,11,COPPER if side<0 else SLATE)
            v.box(cx+r-1,y,-13,cx+r+1,y,11,COPPER if side<0 else SLATE)
        v.box(cx-3,23,-13,cx+3,23,11,GOLD)
    # Carved ceremonial entrance and little terrace gardens.
    for x in (-7,7):pillar(v,x,34,1,12,COLUMN,TEAL)
    arch(v,0,1,35,6,11,2,IVORY,GOLD);v.box(-4,1,33,4,8,47,AIR)
    for cx in (-12,12):
        for z in (21,29):
            v.octagon(cx,z,0,0,5,CUT);v.disk(cx,z,1,1,4,GARDEN)
            v.column(cx,z,2,5,LOG);v.disk(cx,z,5,6,3,LEAF2);v.set(cx,7,z,FLOWER)
    # Hidden vault chamber and actual service stair.
    v.box(-11,-9,-20,11,-1,-5,DARK);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.goal('lantern gate',0,1,45);v.goal('glassmaker chamber',-26,1,-4);v.goal('watch chamber',26,1,-4);v.goal('amber gallery',0,15,2);v.goal('hidden chronicle',0,-7,-11)
    # Upper inhabited lantern city: a western glazed workshop and a
    # contrasting eastern navigators' gallery, both directly reached
    # from the existing central observatory via supported arch bridges.
    for side in (-1,1):
        cx=side*26
        v.box(min(side*13,cx),13,-5,max(side*13,cx),14,5,CUT)
        for x in range(min(side*14,cx),max(side*14,cx)+1,4):
            for z in (-4,4):
                v.line((x,7,z),(x,13,z),COLUMN,1)
                pillar(v,x,z,15,20,COLUMN,TEAL)
                v.box(x-1,20,z-1,x+1,21,z+1,IVORY)
        v.box(min(side*13,cx),14,-2,max(side*13,cx),14,2,IVORY)
        v.box(min(side*13,cx),15,-2,max(side*13,cx),18,2,AIR)
        v.box(cx-7,14,-10,cx+7,14,9,CUT)
        v.box(cx-7,15,-9,cx+7,22,9,IVORY)
        v.box(cx-6,15,-8,cx+6,21,8,AIR)
        v.box(cx-side*7-1,15,-3,cx-side*7+1,18,3,AIR)
        for z in (-7,-1,6):
            x=cx+side*7
            pillar(v,x,z,15,23,COLUMN,TEAL)
            v.box(x,17,z-1,x,20,z+1,'yellow_stained_glass' if side<0 else CYAN)
            v.box(x+side,16,z-2,x+side,16,z+2,GOLD)
            v.box(x+side,21,z-2,x+side,22,z+2,CUT)
        if side<0:
            for x in range(cx-8,cx+9):
                yy=24+round(8*(1-abs(x-cx)/8))
                v.box(x,yy-2,-10,x,yy,10,COPPER)
                if x%3==0:v.box(x,yy+1,-10,x,yy+1,-9,GOLD)
            v.box(cx-5,15,-7,cx-3,15,-4,WOOD);v.set(cx-4,16,-5,AMETHYST)
            v.box(cx+3,15,5,cx+5,16,7,BOOK)
        else:
            for y in range(24,36):
                rr=max(1,8-(y-24)//2);v.octagon(cx,0,y-1,y,rr,TEAL,max(0,rr-2))
            finial(v,cx,0,36,GOLD)
            v.box(cx-5,15,-7,cx-2,15,-5,WOOD);v.set(cx-3,16,-6,BOOK)
            v.box(cx+3,15,5,cx+5,18,7,BOOK)
    # Layered ground facade and small independent market pavilion
    # flanking the processional entrance, giving the citadel a human-scale
    # inhabited threshold rather than free standing ornamental towers.
    for cx,m in ((-24,COPPER),(24,TEAL)):
        v.box(cx-6,-1,26,cx+6,0,35,CUT)
        for x in (cx-5,cx+5):
            for z in (27,34):pillar(v,x,z,1,8,COLUMN,GOLD)
        for z in (27,34):arch(v,cx,1,z,5,7,2,IVORY,m)
        v.box(cx-6,9,26,cx+6,9,35,CUT)
        for x in range(cx-7,cx+8):
            yy=10+round(5*(1-abs(x-cx)/7));v.box(x,yy-1,25,x,yy,36,m)
        v.box(cx-3,1,31,cx+3,1,32,WOOD);v.set(cx,2,31,LANTERN)
        v.box(min(cx,0),0,31,max(cx,0),0,33,CUT);v.box(min(cx,0),1,31,max(cx,0),3,33,AIR)
    supported_stair(v,-12,16,-12,-2,0,14,3,IVORY)
    v.goal('West upper glassmakers atelier',-26,15,0)
    v.goal('East upper lantern navigation chamber',26,15,0)
    v.goal('Western entrance lantern bazaar',-24,1,30)
    v.goal('Eastern entrance lantern bazaar',24,1,30)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
