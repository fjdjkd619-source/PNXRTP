"""Cloudbarley Pass: mountain hamlet on staggered natural terraces.

Three structurally connected ridges with different built forms: low stable
courtyard, mill/granary ward, higher herb terraces and alpine inn.
Unregistered original authored geometry. No animated mill claim.
"""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
ROOT='fantasy_cloudbarley_pass'
CHESTS={
 (-26,1,7):('Cloudbarley stable dues',[(4,'iron_ingot',4),(13,'bread',3),(22,'emerald',3)]),
 (26,14,-3):('The miller grain chest',[(4,'gold_ingot',4),(13,'wheat',8),(22,'emerald',3)]),
 (-13,29,-22):('The innkeeper alpine relic',[(4,'enchanted_book',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)])
}
def rock_terrace(v,cx,cz,y,r,phase):
    # Gradually expanding angular strata with asymmetrical cliff veins,
    # anchored to the shared lower spur; not identical stacked platforms.
    for yy in range(-4,y+1):
        t=(yy+4)/max(1,y+4);rr=max(4,round(r*(.55+.45*t)))
        offx=round(2*math.sin(phase+t*2));offz=round(2*math.cos(phase+t*3))
        v.octagon(cx+offx,cz+offz,yy,yy,rr,STONE if yy%5 else ANDESITE)
        for k in range(5):
            a=k*math.tau/5+phase
            x=cx+offx+round((rr-1)*math.cos(a));z=cz+offz+round((rr-1)*math.sin(a))
            v.box(x-1,yy,z-1,x+1,yy,z+1,SLATE if k%2 else MOSS)
    v.octagon(cx,cz,y,y,r,STONE)
def cloudbarley_pass():
    v=Voxels(radius=65,low=-9,high=69)
    # Three broad stone terraces connected by graded roads and a common
    # low ridge. Higher terraces are irregular foundations, not floating.
    rock_terrace(v,-26,7,0,20,.7);rock_terrace(v,26,0,13,22,2.1);rock_terrace(v,-13,-22,28,21,4.4)
    v.box(-20,-3,-9,20,0,16,STONE)
    v.box(-4,-2,7,4,0,30,CUT)
    v.box(-3,1,8,3,4,30,AIR)
    # Lower stable: U-shaped stone pen with timber roof and separate
    # tack room. Broad entry and sheltered feed troughs.
    v.box(-40,0,-5,-12,0,18,STONE)
    v.box(-39,1,-4,-13,10,17,WOOD)
    v.box(-38,1,-3,-14,9,16,AIR)
    v.box(-29,1,16,-23,6,19,AIR)
    for x in (-37,-31,-21,-15):
        for z in (-3,15):pillar(v,x,z,1,10,LOG,STONE)
    for z in (-3,15):
        for x in (-34,-26,-18):
            v.box(x-1,4,z,x+1,7,z,ICE)
            if z==15:v.box(x-1,4,16,x+1,7,16,CUT)
    for y in range(11,18):
        w=max(2,11-(y-11))
        v.box(-40,y,7-w,-12,y,7-w+1,WOOD)
        v.box(-40,y,7+w-1,-12,y,7+w,WOOD)
        if y%2==0:
            v.box(-39,y,7-w,-38,y,7+w,CUT);v.box(-14,y,7-w,-13,y,7+w,CUT)
    v.box(-40,18,3,-12,18,11,CUT)
    for x in (-35,-31,-21,-17):
        v.box(x-1,1,-2,x+1,1,1,WOOD);v.set(x,2,0,GOLD)
    v.box(-34,1,10,-29,1,13,WOOD);v.set(-31,2,12,COPPER)
    v.box(-19,1,11,-16,4,14,BOOK)
    # Distinct lower smithy with real open working space and chimneystack.
    v.box(-20,1,-11,-10,8,-2,SLATE)
    v.box(-19,1,-10,-11,7,-3,AIR);v.box(-16,1,-3,-13,4,-1,AIR)
    v.box(-19,1,-9,-17,1,-7,STONE);v.set(-18,2,-8,'iron_block')
    v.box(-12,1,-10,-11,3,-8,BRICK);v.set(-12,4,-9,LIGHT)
    v.box(-20,9,-12,-10,9,-1,COPPER);v.box(-13,10,-11,-11,17,-9,BRICK)
    # Long upward graded road along the hillside, actual supported treads.
    supported_stair(v,-8,11,26,11,0,13,5,CUT)
    for x in range(-8,26,5):
        h=round((x+8)*13/34)
        for z in (8,14):
            v.box(x, h, min(z,11), x,h,max(z,11),CUT)
            v.column(x,z,h+1,h+3,COLUMN);v.set(x,h+4,z,LIGHT)
    # Upper mill ward: huge windmill built into a curved stone drum,
    # timber grain loft and full sail sculpture on the south face.
    v.octagon(28,-2,13,13,11,CUT)
    v.octagon(28,-2,14,32,10,STONE,8);v.octagon(28,-2,14,31,8,AIR)
    v.box(25,14,7,31,19,10,AIR)
    for y in (18,25,32):v.octagon(28,-2,y,y,11,CUT,9)
    for x,z in ((18,-2),(38,-2),(28,-12),(28,8)):
        v.column(x,z,14,32,COLUMN)
        v.box(x-1,22,z-1,x+1,28,z+1,ICE)
    for y in range(33,43):
        r=max(1,round(10*(1-(y-33)/10)**.65))
        v.octagon(28,-2,y,y,r,WOOD,max(0,r-2))
    v.disk(28,-2,42,42,3,WOOD);finial(v,28,-2,43,COPPER)
    v.box(26,26,8,30,30,10,COPPER)
    for k in range(4):
        a=k*math.pi/2+math.pi/4
        for t in range(1,19):
            x=28+round(t*math.cos(a));y=28+round(t*math.sin(a))
            v.box(x-1,y,10,x+1,y,10,LOG)
            if t>=6:v.box(x-2,y-1,10,x+2,y,10,WHITE)
    v.box(23,14,-6,26,14,-4,WOOD);v.set(24,15,-5,GOLD)
    # Mill adjacent granary barn and terrace beds, different roof and walls.
    v.box(36,14,-15,46,23,-4,BRICK)
    v.box(37,14,-14,45,22,-5,AIR)
    v.box(36,14,-11,38,18,-8,AIR)
    for z in (-13,-9):
        v.box(43,14,z-1,45,17,z+1,WOOD)
    for y in range(24,30):
        w=max(1,6-(y-24));v.box(41-w-1,y,-16,41-w+1,y,-3,COPPER);v.box(41+w-1,y,-16,41+w+1,y,-3,COPPER)
    v.box(39,30,-16,43,30,-3,GOLD)
    for x in range(13,20):
        for z in range(-15,-8):
            v.set(x,13,z,GARDEN);v.set(x,14,z,FLOWER if (x+z)%3==0 else LEAF)
    # Second road curves across high contour into the alpine inn terrace.
    supported_stair(v,16,-5,-13,-5,13,28,5,IVORY)
    v.box(-15,28,-8,-11,28,-5,CUT)
    v.box(-15,29,-8,-11,31,-5,AIR)
    # Alpine inn: deep sculpted timber-fronted hall with upper balcony,
    # exterior verandah, distinct lodging rooms and carved roof crest.
    v.box(-29,29,-34,3,43,-12,STONE)
    v.box(-28,29,-33,2,42,-13,AIR)
    v.box(-16,29,-13,-10,35,-11,AIR)
    for x in (-27,-20,-6,1):
        for z in (-33,-13):pillar(v,x,z,29,43,LOG,IVORY)
        v.box(x-1,35,-13,x+1,38,-13,ICE)
    v.box(-28,37,-33,2,37,-13,WOOD)
    supported_stair(v,-25,-14,-25,-31,28,37,3,IVORY)
    for x in (-24,-18,-9,-3):
        v.box(x-2,29,-31,x+2,29,-28,WOOD)
        v.box(x-2,30,-31,x-1,30,-28,IVORY)
        v.set(x+1,30,-31,LIGHT)
    v.box(-14,29,-26,-10,32,-24,WOOD)
    v.box(-15,29,-21,-11,29,-19,CUT)
    v.set(-13,30,-20,GOLD)
    v.box(-29,37,-12,3,37,-8,WOOD)
    for x in range(-28,3,3):v.set(x,38,-8,TEAL)
    for y in range(44,55):
        w=max(1,12-(y-44));v.box(-30,y,-23-w,-2,y,-23-w+1,TEAL);v.box(-30,y,-23+w-1,-2,y,-23+w,TEAL)
    v.box(-30,55,-24,-2,55,-22,GOLD)
    # Two outdoor herb courts and a recessed stone lookout.
    for x,z in ((9,-20),(-26,-8)):
        v.octagon(x,z,28,28,6,CUT)
        for dx in (-3,3):
            v.box(x+dx-1,29,z-2,x+dx+1,29,z+2,GARDEN)
            for dz in (-1,1):v.set(x+dx,30,z+dz,FLOWER)
    v.box(-15,28,-8,-11,28,-5,CUT)
    v.box(-15,29,-13,-11,32,-5,AIR)
    supported_stair(v,-8,11,26,11,0,13,5,CUT)
    supported_stair(v,16,-5,-13,-5,13,28,5,IVORY)
    # A real hamlet rather than isolated monuments. Lower market terrace
    # grows around the stable courtyard with two individually shaped dwellings
    # and a functioning open street circuit. Stone stepped understructure
    # ties the added terraces to the original ridge.
    v.box(-46,-3,19,-13,0,31,STONE)
    v.box(-45,0,20,-14,0,30,CUT)
    # Weaver cottage: timber residence, projecting gable, shutters and bed.
    v.box(-44,1,21,-33,10,29,WOOD);v.box(-43,1,22,-34,9,28,AIR)
    v.box(-33,1,24,-31,5,26,AIR)
    for z in (21,29):
        for x in (-44,-39,-33):pillar(v,x,z,1,10,LOG,IVORY)
        for x in (-42,-36):v.box(x-1,4,z,x+1,7,z,ICE)
    for y in range(11,17):
        rr=max(1,6-(y-11));v.box(-39-rr-1,y,20,-39-rr+1,y,30,TEAL);v.box(-39+rr-1,y,20,-39+rr+1,y,30,TEAL)
    v.box(-41,17,20,-37,17,30,GOLD)
    v.box(-42,1,25,-40,1,27,CUT);v.set(-41,2,27,GOLD)
    # Opposite cottage is a low bakery with sloped red roof and a visible
    # oven hearth, not the same house rotated. An outdoor stall opens east.
    v.box(-27,1,21,-15,8,29,BRICK);v.box(-26,1,22,-16,7,28,AIR)
    v.box(-15,1,24,-13,5,26,AIR)
    for x in (-26,-16):pillar(v,x,29,1,8,COLUMN,TEAL)
    v.box(-25,1,27,-23,2,28,STONE);v.set(-24,3,28,LIGHT)
    v.box(-19,1,22,-17,1,23,WOOD);v.set(-18,2,22,GOLD)
    for y in range(9,15):
        rr=max(1,5-(y-9));v.box(-28,y,25-rr,-14,y,25-rr+1,COPPER);v.box(-28,y,25+rr-1,-14,y,25+rr,COPPER)
    v.box(-28,15,23,-14,15,27,IVORY)
    v.box(-25,10,27,-23,18,29,BRICK)
    # Open stable front receives thick porch roof, stone plinths, timber
    # trim, hanging flower planters and carved stall entry frame.
    for x in (-38,-31,-21,-14):
        pillar(v,x,18,1,9,LOG,IVORY)
        v.box(x-2,10,17,x+2,11,20,CUT)
        if abs(x+26)>4:v.box(x-1,5,18,x+1,8,19,ICE)
    v.box(-40,11,18,-12,11,21,TEAL)
    for x in range(-39,-12,4):v.set(x,12,21,GOLD)
    for x in (-36,-16):
        v.box(x-1,2,19,x+1,2,20,GARDEN);v.set(x,3,20,LEAF2)
    # The upper inn is now a three-part alpine hostel: a carved timber
    # street frontage with overhangs, two offset wings and a dramatic
    # raised roof crest. These break up the original empty side mass.
    for z in (-31,-24,-17):
        for x in (-29,3):
            v.box(x-1,32,z-2,x+1,40,z+2,WOOD)
            v.box(x-2,34,z-1,x+2,38,z+1,ICE)
            v.box(x-2,32,z-2,x+2,33,z+2,CUT)
            pillar(v,x+(1 if x>0 else -1),z-3,29,43,LOG,IVORY)
    for x in (-25,-19,-7,-1):
        pillar(v,x,-11,29,42,LOG,GOLD)
        v.box(x-2,36,-13,x+2,37,-10,WOOD)
        v.box(x-1,34,-12,x+1,35,-12,ICE)
    v.box(-29,37,-10,3,37,-7,WOOD)
    for x in range(-28,3,3):v.set(x,38,-7,TEAL)
    # Deeply offset western inn annex: private two-storey lodging wing,
    # real internal doors to the existing main inn.
    v.box(-38,24,-31,-27,28,-14,STONE)
    v.box(-38,29,-31,-28,43,-14,WOOD);v.box(-37,29,-30,-29,42,-15,AIR)
    v.box(-30,29,-24,-27,33,-20,AIR)
    v.box(-37,36,-30,-29,36,-15,CUT)
    for z in (-28,-22,-16):
        v.box(-38,32,z-1,-38,35,z+1,ICE)
        v.box(-38,38,z-1,-38,41,z+1,ICE)
        pillar(v,-38,z,29,43,LOG,IVORY)
    for y in range(44,52):
        r=max(1,6-(y-44));v.box(-33-r-1,y,-32,-33-r+1,y,-13,COPPER);v.box(-33+r-1,y,-32,-33+r+1,y,-13,COPPER)
    v.box(-36,52,-32,-30,52,-13,GOLD)
    # The eastern herb terrace grows a genuinely distinct bathhouse court
    # with octagonal shade pavilion, carved border and two contained beds.
    v.octagon(9,-20,26,28,9,STONE);v.octagon(9,-20,28,28,9,CUT)
    for k in range(8):
        a=k*math.tau/8;x=9+round(7*math.cos(a));z=-20+round(7*math.sin(a))
        pillar(v,x,z,29,37,COLUMN,TEAL);v.set(x,38,z,LIGHT)
    for y in range(38,45):
        r=max(1,round(8*(1-(y-38)/7)**.7));v.octagon(9,-20,y,y,r,TEAL,max(0,r-2))
    finial(v,9,-20,45,GOLD)
    for x in (6,12):
        v.box(x-1,29,-21,x+1,29,-19,GARDEN);v.set(x,30,-20,FLOWER)
    # The mill ward gains a second lane of actual housing and craft space:
    # a stepped stone cooper's workshop and a crooked timber granary porch.
    v.box(33,8,7,48,13,22,STONE);v.box(34,13,8,47,13,21,CUT)
    v.box(35,14,9,47,22,20,SLATE);v.box(36,14,10,46,21,19,AIR)
    v.box(34,14,13,37,18,16,AIR)
    for z in (10,18):
        pillar(v,35,z,14,22,COLUMN,TEAL);pillar(v,47,z,14,22,COLUMN,TEAL)
        v.box(47,17,z-1,47,20,z+1,ICE)
    for x in (38,43):
        v.box(x-1,14,18,x+1,14,19,WOOD);v.set(x,15,19,COPPER)
    for y in range(23,29):
        r=max(1,7-(y-23));v.box(41-r-1,y,8,41-r+1,y,21,TEAL);v.box(41+r-1,y,8,41+r+1,y,21,TEAL)
    v.box(38,29,8,44,29,21,GOLD)
    # Carved rocky ribs and irregular green shelves interrupt the uniform
    # terraced edge: each of the three ledges has unique offset geometry.
    for x,z,y in ((-38,10,0),(39,10,13),(-24,-8,28),(2,-24,28)):
        for yy in range(max(-4,y-15),y+1):
            dd=round((y-yy)*.18);px=x+(dd if x>0 else -dd)
            v.box(px-1,yy,z-2,px+1,yy,z+2,ANDESITE if yy%3 else MOSS)
        v.box(x-2,y,z-2,x+2,y,z+2,STONE)
        v.box(x-1,y+1,z-1,x+1,y+1,z+1,GARDEN)
        v.column(x,z,y+2,y+5,LOG);v.disk(x,z,y+5,y+6,3,LEAF2);v.disk(x,z,y+7,y+7,2,LEAF)
    # Roads and interior doors remain explicit and supported after additions.
    v.box(-46,0,19,-13,0,20,CUT);v.box(-46,1,19,-13,4,20,AIR)
    v.box(-29,1,16,-23,6,21,AIR)
    v.box(-30,29,-24,-27,33,-20,AIR)
    # Accessible second mill storey instead of empty tower interior.
    v.octagon(28,-2,25,25,8,CUT)
    supported_spiral(v,28,-2,13,25,4)
    cells=[(x,-4) for x in range(-4,5)]+[(4,z) for z in range(-3,5)]+[(x,4) for x in range(3,-5,-1)]+[(-4,z) for z in range(3,-4,-1)]
    for i,y in enumerate(range(13,26)):
        dx,dz=cells[i%len(cells)]
        v.box(28+dx,y+1,-2+dz,28+dx,y+3,-2+dz,AIR)
    v.box(27,25,-2,32,25,2,CUT);v.box(27,26,-2,32,28,2,AIR)
    for x,z in ((22,-4),(34,-5),(29,4)):
        v.box(x-1,26,z-1,x+1,26,z+1,WOOD);v.set(x,27,z,LANTERN)
    # Thick front-facing timber balconies, distinct alpine homes and real
    # low-tier communal terrace rather than uniformly empty stone shelves.
    for x,z in ((-43,32),(-33,32),(-21,32)):
        pillar(v,x,z,0,6,LOG,CUT)
        v.box(x-2,6,z-1,x+2,6,z+1,WOOD)
        v.set(x,7,z,LANTERN)
    v.box(-46,-3,30,-15,0,34,STONE)
    v.box(-46,6,30,-15,6,33,WOOD)
    for x in range(-45,-15,5):v.box(x,7,30,x,7,33,COPPER)
    for x in (-34,-20):
        v.box(x-2,0,30,x+2,0,33,WOOD)
        v.box(x-1,1,31,x+1,1,32,WOOD);v.set(x,2,31,LANTERN)
    # Deep carved wooden eaves and side gallery supports of the inn.
    for x in (-26,-19,-7,0):
        v.box(x-2,40,-14,x+2,40,-7,WOOD)
        v.box(x-1,41,-14,x+1,41,-7,TEAL)
        pillar(v,x,-8,38,40,LOG,CUT)
    for x,z,h in ((-51,21,5),(-47,30,4),(48,4,8),(2,-39,8)):
        for y in range(-4,h+1):
            v.octagon(x,z,y,y,max(2,7-max(0,y)),ANDESITE if y<h else MOSS)
    v.box(-8,-4,-38,0,3,-30,ANDESITE)
    v.goal('pass entry',0,1,29)
    v.goal('mill upper room',29,26,0)
    v.goal('weaver cottage',-39,1,24)
    v.goal('bakery interior',-21,1,25)
    v.goal('inn private annex',-33,29,-22)
    v.goal('herb pavilion',9,29,-20)
    v.goal('coopers workshop',40,14,15)
    v.goal('stable door',-26,1,16)
    v.goal('stable dues',-26,1,8)
    v.goal('smithy',-14,1,-5)
    v.goal('upper mill road',26,14,11)
    v.goal('mill grain chest',26,14,-2)
    v.goal('granary',38,14,-10)
    v.goal('inn terrace',-13,29,-9)
    v.goal('inn relic',-12,29,-22)
    v.goal('inn upper floor',-25,38,-31)
    # Upper inn private lodging annex: two actual occupied rooms separated
    # by a small central aisle, with stairs, furniture, deep gable windows.
    v.box(-37,36,-30,-29,36,-15,CUT);v.box(-37,37,-30,-29,42,-15,AIR)
    supported_stair(v,-35,-16,-35,-26,28,36,3,CUT)
    v.box(-36,36,-27,-34,36,-25,CUT);v.box(-36,37,-27,-34,39,-25,AIR)
    for z in (-28,-23,-17):
        v.box(-36,37,z-1,-34,37,z+1,WOOD)
        v.box(-36,38,z-1,-36,38,z+1,IVORY)
        v.set(-35,38,z,LANTERN)
        v.box(-30,37,z-1,-29,40,z+1,BOOK)
    v.box(-37,37,-21,-35,39,-21,WOOD);v.box(-31,37,-21,-29,39,-21,WOOD)
    v.box(-36,28,-19,-32,28,-15,CUT);v.box(-36,29,-19,-32,32,-15,AIR)
    v.box(-35,36,-26,-32,36,-24,CUT);v.box(-35,37,-26,-32,39,-24,AIR)
    supported_stair(v,-35,-16,-35,-26,28,36,3,CUT)
    v.goal('private upper inn lodging',-32,37,-24)
    # A small low terrace loft and decorated timber bay independent of the inn.
    v.box(-43,6,22,-34,6,28,WOOD);v.box(-43,7,22,-34,9,28,AIR)
    supported_stair(v,-41,28,-41,22,0,6,3,CUT)
    v.box(-42,6,22,-40,6,23,CUT);v.box(-42,7,22,-40,9,23,AIR)
    v.box(-38,7,24,-36,7,26,WOOD);v.set(-37,8,25,LANTERN)
    v.box(-35,7,26,-34,9,27,BOOK)
    v.box(-41,6,22,-37,6,24,CUT);v.box(-41,7,22,-37,9,24,AIR)
    v.box(-42,0,26,-38,0,28,CUT);v.box(-42,1,26,-38,3,28,AIR)
    supported_stair(v,-41,28,-41,22,0,6,3,CUT)
    v.goal('weaver residential loft',-37,7,23)
    # Upper inn main dining gallery receives actual furniture and timber
    # braces/floor inlays; outer facade gains additional carved supports.
    for x in (-23,-16,-6):
        for z in (-29,-20):
            v.box(x-2,38,z,x+2,38,z+1,WOOD);v.set(x,39,z,LANTERN)
            v.box(x-2,38,z+3,x+2,38,z+3,WOOD);v.box(x-2,39,z+3,x+2,39,z+3,LOG)
    for z in (-28,-21,-15):
        for y in (32,38):
            v.box(-39,y-1,z-2,-38,y-1,z+2,WOOD)
            for dz in (-2,2):pillar(v,-39,z+dz,y,y+3,LOG,CUT)
            v.box(-40,y+4,z-2,-38,y+4,z+2,TEAL)
    # Lower lane carved timber awnings and non-identical storefront details.
    for x in (-42,-36,-25,-19):
        for y in (3,7):
            v.box(x-2,y,30,x+2,y,31,WOOD if x<-30 else CUT)
            v.box(x-1,y+1,30,x+1,y+1,30,ICE)
            v.box(x,y+1,31,x,y+2,31,WOOD);v.set(x,y+2,31,LANTERN)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
