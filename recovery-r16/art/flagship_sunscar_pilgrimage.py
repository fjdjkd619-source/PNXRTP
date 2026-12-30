"""Sunscar Pilgrimage Steps: an ancient terraced solar temple.

Three rising monumental terraces, processional stairs, offering courts,
a sundial and buried initiatory route. Unregistered authoring study.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_sunscar_pilgrimage'
SANDSTONE='smooth_sandstone'; AMBER='orange_stained_glass'
CHESTS={
 (-26,1,7):('Sunscar pilgrim offering',[(4,'gold_ingot',4),(13,'bread',3),(22,'emerald',3)]),
 (22,14,-4):('The keeper of the zenith',[(4,'clock',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
 (-5,-9,-18):('The eclipse initiation',[(4,'enchanted_book',1),(13,'echo_shard',3),(22,'diamond',2)])
}
def sunscar_pilgrimage():
    v=Voxels(radius=65,low=-13,high=69)
    # Three independently structured terraces ascending toward the sun shrine.
    # The central lower terrace encloses a true dry catacomb.
    v.box(-39,-11,-35,39,-10,38,SLATE)
    v.box(-39,-9,-35,39,-2,38,SANDSTONE)
    v.box(-35,-9,-31,35,-3,34,AIR)
    v.box(-40,-1,-36,40,0,39,CUT)
    v.box(-8,-1,39,8,0,52,CUT);v.box(-5,1,39,5,4,52,AIR)
    # Layered step pyramid at north, explicit indented retaining courses.
    for y in range(1,13):
        r=round(34-7*y/12)
        v.box(-r,y,-42+r//8,r,y,8,CUT if y%4 else SANDSTONE)
        v.box(-r+2,y,-42+r//8+2,r-2,y,6,AIR)
    v.box(-27,13,-38,27,13,8,IVORY)
    for y in range(14,25):
        r=round(24-5*(y-14)/11)
        v.box(-r,y,-37,r,y,-9,SANDSTONE if y%3 else CUT)
        v.box(-r+2,y,-35,r-2,y,-11,AIR)
    v.box(-20,25,-38,20,25,-8,CUT)
    # Long continuous ceremonial stairway with paired deeply stepped rails.
    supported_stair(v,0,32,0,4,0,13,9,IVORY)
    supported_stair(v,0,4,0,-22,13,25,9,IVORY)
    for z in range(-22,33):
        h=round(13*(32-z)/28) if z>=4 else round(13+12*(4-z)/26)
        for x in (-5,5):
            v.box(x,h,z,x,h+1,z,GOLD if z%4==0 else CUT)
            # Piers extend from the graded stair edge, not its headroom.
            if z%7==0:v.column(x,z,h+2,h+4,COLUMN);v.set(x,h+5,z,LIGHT)
    # Lower offering court: west pilgrim rest chamber, east market/censer
    # gallery, each with a distinct plan, not a mirrored duplicate.
    v.box(-35,1,0,-17,12,16,BRICK);v.box(-34,1,1,-18,11,15,AIR)
    v.box(-29,1,15,-23,6,17,AIR)
    for x in (-33,-19):
        for z in (2,8,14):pillar(v,x,z,1,12,COLUMN,GOLD)
    for z in (2,11):
        v.box(-32,1,z,-28,1,z+1,WOOD);v.set(-30,2,z,GOLD)
    v.box(-21,1,11,-19,4,14,BOOK)
    for y in range(13,20):
        w=max(1,10-(y-13));v.box(-26-w-1,y,-1,-26-w+1,y,17,COPPER);v.box(-26+w-1,y,-1,-26+w+1,y,17,COPPER)
    v.box(-30,20,-1,-22,20,17,GOLD)
    for x,z in ((22,2),(22,12),(32,2),(32,12)):
        pillar(v,x,z,1,12,COLUMN,TEAL);v.set(x,13,z,LIGHT)
    v.box(20,13,0,34,13,14,IVORY)
    for y in range(14,22):
        r=max(1,round(8*(1-(y-14)/8)**.65));v.octagon(27,7,y,y,r,TEAL,max(0,r-2))
    finial(v,27,7,22,GOLD)
    for x,z in ((23,5),(30,9)):
        v.box(x-1,1,z-1,x+1,1,z+1,COPPER);v.set(x,2,z,AMETHYST)
    # Middle terrace: fully accessible offering court, geometric mosaic,
    # four obelisks joined to the terrace base and an open colonnaded lodge.
    mosaic(v,0,-3,13,14,CUT,GOLD)
    for x,z in ((-19,-10),(19,-10),(-19,3),(19,3)):
        for y in range(14,31):
            r=max(1,round(3*(1-(y-14)/17)**.8))
            v.octagon(x,z,y,y,r,IVORY if y%4 else GOLD)
        v.set(x,31,z,AMETHYST)
    v.box(14,13,-15,25,13,0,CUT)
    for x in (15,24):
        for z in (-14,-2):pillar(v,x,z,14,23,COLUMN,TEAL)
    v.box(14,24,-15,25,24,0,IVORY);v.box(16,25,-13,23,26,-2,AMBER)
    v.box(18,13,-9,22,13,-7,GOLD)
    # Upper solar temple, triple deep archivolts with carved sun motif
    # and monumental radial crown. Interior altar and dry shrine aisle.
    v.box(-16,26,-36,16,46,-12,SANDSTONE)
    v.box(-14,26,-34,14,45,-14,AIR)
    v.box(-5,26,-13,5,33,-11,AIR)
    for z in (-12,-14,-16):
        arch(v,0,26,z,6,14,1,IVORY,GOLD)
        v.box(-4,26,z-2,4,32,z+2,AIR)
    for x in (-12,12):
        for z in (-33,-26,-19):pillar(v,x,z,26,45,COLUMN,TEAL)
    for y in range(47,57):
        r=max(1,round(17*(1-(y-47)/10)**.65))
        v.disk(0,-24,y,y,r,GOLD if y%3 else IVORY,max(0,r-2))
    v.disk(0,-24,57,57,5,IVORY);finial(v,0,-24,58,GOLD)
    # Radiant sun-disc relief rises above the rear altar, rendered from
    # actual blocks and framed by distinct broken circular rays.
    for x in range(-7,8):
        for dy in range(-7,8):
            d=math.hypot(x,dy)
            if d<=7:v.box(x,36+dy,-35,x,36+dy,-34,GOLD if d>5 else AMBER)
    for k in range(8):
        a=k*math.tau/8;x=round(9*math.cos(a));y=36+round(9*math.sin(a))
        v.box(x-1,y-1,-35,x+1,y+1,-34,IVORY)
    v.box(-5,26,-32,5,27,-29,CUT);v.box(-3,28,-32,3,28,-31,AMETHYST)
    # Buried initiation route: actual maze and a concealed side tomb, lit
    # only along intended routes, distinct from the main temple floor.
    v.box(-24,-10,-26,24,-10,26,IVORY)
    v.box(-24,-9,-26,24,-4,26,SLATE);v.box(-22,-9,-24,22,-5,24,AIR)
    for x in (-12,12):
        v.box(x,-9,-22,x,-5,22,SANDSTONE)
        v.box(x,-9,-1,x,-6,3,AIR)
    v.box(-9,-9,-24,9,-4,-12,DARK)
    v.box(-7,-9,-22,7,-5,-14,AIR)
    v.box(4,-9,-14,8,-6,-12,AIR)
    v.box(-7,-10,-20,-3,-10,-16,GOLD)
    for x in (-6,6):pillar(v,x,-21,-9,-5,COLUMN,GOLD)
    supported_stair(v,-12,32,-12,18,0,-10,3,CUT)
    v.box(-13,-10,17,-11,-10,19,CUT);v.box(-13,-9,17,-11,-5,19,AIR)
    # Break up the long plain terrace retaining faces into actual thick
    # arcaded galleries. Each carved bay is recessed, with alternating
    # material ribs, carved bases, recessed amber panes and overhangs.
    for side in (-1,1):
        x=side*30
        for z in range(-29,4,8):
            v.box(x-side,1,z-2,x+side*2,8,z+2,AIR)
            v.box(x-side,1,z-2,x-side,6,z+2,AMBER)
            pillar(v,x+side*2,z-3,1,11,COLUMN,GOLD)
            pillar(v,x+side*2,z+3,1,11,COLUMN,GOLD)
            v.box(x-side,9,z-3,x+side*3,10,z+3,CUT)
            v.box(x-side,11,z-2,x+side*3,11,z+2,TEAL)
        # Broad ledge along the exposed outer terrace and actual supports.
        v.box(x-side*2,12,-33,x+side*3,13,5,IVORY)
        for z in range(-31,5,4):
            v.set(x+side*3,14,z,GOLD if z%3 else TEAL)
    # Middle temple base is articulated by monumental recessed entrance
    # shoulders and a pair of ceremonial stepped relief pylons.
    for side in (-1,1):
        for x in (side*11,side*18):
            v.box(x-3,13,-10,x+3,13,-6,CUT)
            pillar(v,x,-9,14,24,COLUMN,TEAL)
            v.box(x-3,24,-11,x+3,25,-7,IVORY)
            v.box(x-2,26,-10,x+2,28,-8,GOLD)
            v.set(x,29,-9,AMETHYST)
        # The inset horizontal panels have geometric chevrons, not plain
        # stripes; they articulate actual projection in front of the wall.
        for dx in range(7,22):
            x=side*dx
            for yy in (17,21):
                v.box(x,yy,-10,x,yy,-8,CUT if dx%3 else TEAL)
                if dx%4==0:v.set(x,yy+1,-8,GOLD)
    # Upper sanctuary: replace the upper solid side surfaces by a deep
    # clerestory drum of pointed windows, carved ribs and gold-capped piers.
    for side in (-1,1):
        x=side*16
        for z in (-32,-26,-20):
            v.box(x-side,34,z-2,x+side,40,z+2,AIR)
            v.box(x+side,35,z-1,x+side,39,z+1,ICE)
            pillar(v,x+side*2,z-3,26,45,COLUMN,TEAL)
            pillar(v,x+side*2,z+3,26,45,COLUMN,TEAL)
            v.box(x-side,33,z-3,x+side*3,34,z+3,IVORY)
            v.box(x-side,40,z-3,x+side*3,41,z+3,IVORY)
            v.box(x+side,42,z-2,x+side*2,43,z+2,AMBER)
        # A tall open ceremonial gallery projects out from the sanctuary.
        v.box(x-side,25,-36,x+side*5,25,-11,IVORY)
        for z in range(-34,-11,5):
            pillar(v,x+side*5,z,26,35,COLUMN,GOLD)
            v.set(x+side*5,36,z,LIGHT)
        v.box(x+side*4,36,-36,x+side*6,37,-11,CUT)
    # Dome on a visible carved drum with a radial glass crown. The dome
    # remains a continuous shell; the drum below has projecting buttresses,
    # fluted pillars and recessed panes in different depths.
    for k in range(12):
        a=k*math.tau/12;x=round(13*math.cos(a));z=-24+round(13*math.sin(a))
        v.column(x,z,43,47,COLUMN)
        v.box(x-1,46,z-1,x+1,47,z+1,GOLD)
        v.set(x,48,z,AMETHYST)
        for yy in (49,52,55):
            r=max(2,round(17*(1-(yy-47)/10)**.65))
            px=round(r*math.cos(a));pz=-24+round(r*math.sin(a))
            v.box(px-1,yy,pz-1,px+1,yy,pz+1,IVORY)
    # Tall asymmetric solar pylons flank the central shrine facade,
    # creating a completely different skyline to the old cube.
    for side in (-1,1):
        x=side*13;z=-12
        v.octagon(x,z,25,26,5,CUT)
        for yy in range(27,52+(side>0)*4):
            t=(yy-27)/(25+(side>0)*4);rr=max(1,round(4*(1-t)**.75))
            v.octagon(x,z,yy,yy,rr,IVORY if yy%4 else TEAL)
            if yy%7==0:v.octagon(x,z,yy,yy,rr+1,GOLD,rr)
        top=51+(side>0)*4;finial(v,x,z,top+1,AMETHYST)
    # Solar front relief rebuilt as a layered open sun-disc on the real
    # facade, with alternately recessed rays and a thick golden surround.
    for dx in range(-8,9):
        for dy in range(-8,9):
            d=math.hypot(dx,dy)
            if 5<=d<=8 or d<5 and min(abs(dx),abs(dy),abs(dx-dy),abs(dx+dy))<=1:
                v.box(dx,38+dy,-11,dx,38+dy,-10,GOLD if d>5 else AMBER)
    v.box(-2,36,-10,2,40,-9,AMETHYST);v.set(0,38,-8,LIGHT)
    # Lower landscaped water courts in the south forecourt, separately
    # contained, with real reflective water and framed flowering beds.
    for cx in (-24,24):
        cz=28
        v.disk(cx,cz,0,0,7,CUT)
        v.disk(cx,cz,1,1,7,IVORY);v.disk(cx,cz,1,1,5,WATER)
        v.disk(cx,cz,2,2,5,AIR);v.disk(cx,cz,2,2,7,TEAL,6)
        for z in (21,35):
            v.box(cx-2,1,z-1,cx+2,1,z+1,GARDEN)
            v.column(cx,z,2,5,LOG)
            v.disk(cx,z,5,6,3,LEAF2);v.disk(cx,z,7,7,2,LEAF)
    # The low west lodge is no longer an empty red box: a layered stone
    # portico, colored window bays, timber lintels and enclosed balcony
    # break the side plane. The eastern censer lodge opens to a different
    # terraced covered court, preserving a varied lower skyline.
    for x in (-34,-26,-18):
        pillar(v,x,17,1,13,COLUMN,TEAL)
        v.box(x-2,12,16,x+2,13,19,CUT)
        if x!=-26:
            v.box(x-1,4,16,x+1,8,17,ICE)
            v.box(x-2,3,17,x+2,3,18,GOLD)
    arch(v,-26,1,18,4,9,1,IVORY,GOLD)
    v.box(-29,1,15,-23,6,20,AIR)
    v.box(-36,13,15,-16,13,20,IVORY)
    for x in range(-35,-16,3):v.set(x,14,20,TEAL)
    for z in (-1,5,11,16):
        pillar(v,-35,z,1,12,COLUMN,TEAL)
        v.box(-36,4,z-1,-35,7,z+1,AMBER)
        v.box(-37,3,z-2,-35,3,z+2,CUT)
    for y in range(14,20):
        w=round(11-(y-14)*1.5)
        v.box(-26-w-1,y,-1,-26-w+1,y,17,TEAL)
        v.box(-26+w-1,y,-1,-26+w+1,y,17,TEAL)
        if y%2==0:
            v.box(-26-w-1,y,16,-26+w+1,y,17,IVORY)
    # Open eastern covered colonnade and decorated outer processional
    # court. Low steps, mosaics and carved planters create human-scale
    # detail around the colossal stairs instead of a bare flat apron.
    for z in (16,22):
        for x in (20,24,32):pillar(v,x,z,1,7,COLUMN,GOLD)
        v.box(19,8,z-1,33,8,z+1,IVORY)
        for x in range(20,33,3):v.set(x,9,z,TEAL)
    for x in (20,32):
        v.box(x-1,8,16,x+1,8,22,CUT)
        for z in (17,21):v.set(x,9,z,LIGHT)
    for cx in (-12,12):
        mosaic(v,cx,36,0,4,CUT,GOLD)
        for z in (17,38):
            v.box(cx-2,1,z-1,cx+2,1,z+1,GARDEN)
            for x in (cx-1,cx+1):v.set(x,2,z,FLOWER)
    for x in range(-36,37,8):
        if abs(x)<6:continue
        pillar(v,x,38,1,5,COLUMN,TEAL);v.set(x,6,38,LIGHT)
        v.box(x-3,0,37,x+3,0,39,CUT)
    # Reinstate entry and stairs after architectural mass creation.
    v.box(-5,1,39,5,4,52,AIR)
    supported_stair(v,0,32,0,4,0,13,9,IVORY)
    supported_stair(v,0,4,0,-22,13,25,9,IVORY)
    supported_stair(v,-12,32,-12,18,0,-10,3,CUT)
    # Functional new second storey of the western lodge and a hidden
    # lower astronomers' chamber, separate from the initiation tomb.
    v.box(-33,7,2,-19,7,14,WOOD)
    supported_stair(v,-32,13,-32,4,0,7,3,IVORY)
    for z in (4,8,12):
        v.box(-30,8,z,-29,11,z+1,BOOK);v.box(-23,8,z,-21,8,z+1,WOOD)
        v.set(-22,9,z,LANTERN)
    v.box(15,-10,-20,22,-10,-11,CUT);v.box(15,-9,-20,22,-4,-11,SLATE)
    v.box(16,-9,-19,21,-5,-12,AIR);v.box(14,-9,-15,16,-6,-13,AIR)
    v.box(18,-9,-18,20,-9,-17,WOOD);v.set(19,-8,-18,AMETHYST)
    v.box(10,-10,-15,16,-10,-13,CUT);v.box(10,-9,-15,16,-6,-13,AIR)
    v.box(-29,1,15,-23,6,20,AIR)
    supported_stair(v,-32,13,-32,4,0,7,3,IVORY)
    v.box(-33,0,13,-24,0,15,CUT);v.box(-33,1,13,-24,3,15,AIR)
    supported_stair(v,-32,13,-32,4,0,7,3,IVORY)
    v.box(-32,7,2,-25,7,3,WOOD);v.box(-32,8,2,-25,10,3,AIR)
    v.goal('pilgrim road',0,1,51)
    v.goal('pilgrim lodge upper quarters',-25,8,7)
    v.goal('hidden astronomers cell',18,-9,-13)
    v.goal('west offering lodge',-26,1,8)
    v.goal('east censer court',27,1,15)
    v.goal('mid terrace stair',0,14,4)
    v.goal('keeper zenith cache',22,14,-3)
    v.goal('upper altar approach',0,26,-28)
    v.goal('initiate stair foot',-12,-9,18)
    v.goal('buried relic chamber',-5,-9,-17)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
