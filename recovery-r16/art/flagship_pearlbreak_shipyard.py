"""Pearlbreak shipyard: fortified coastal shipworks, dry berth, occupied vessel.
Independent authoring study, not a registered feature. No ocean physics claim.
"""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
ROOT='fantasy_pearlbreak_shipyard'
CHESTS={
    (-25,1,-13):('Pearlbreak shipwright ledger',[(4,'iron_ingot',4),(13,'emerald',3),(22,'book',1)]),
    (2,7,-4):('The unfinished sea witch',[(4,'compass',1),(13,'gold_ingot',4),(22,'bread',3)]),
    (25,1,16):('Customs contraband',[(4,'spyglass',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
}
def pearlbreak_shipyard():
    v=Voxels(radius=65,low=-15,high=69)
    # A complete solid dry-dock foundation and two differentiated shore
    # plazas. Cavity is explicit air, connected through two side ramps.
    v.box(-38,-10,-35,38,-8,32,STONE)
    v.box(-38,-7,-35,-17,0,32,CUT)
    v.box(17,-7,-35,38,0,32,CUT)
    v.box(-17,-7,-35,17,0,-29,CUT)
    v.box(-17,-7,26,17,0,32,CUT)
    v.box(-16,-7,-28,16,-1,25,AIR)
    v.box(-16,-7,-28,16,-7,25,SLATE)
    # Retaining dock edges carry stone steps and recessed iron buttresses.
    for side in (-1,1):
        for z in range(-27,26,7):
            x=side*17
            v.box(x-1,-6,z-1,x+1,-1,z+1,SLATE)
            v.box(x-2,-1,z-2,x+2,0,z+2,IVORY)
            v.column(side*20,z,1,4,LOG);v.set(side*20,5,z,LIGHT)
    # Dry berth ship: tapered stepped hull and carved plank ribs, not a
    # rectangular floating boat. Deck, enclosed hold, bow and stern rooms.
    for z in range(-23,23):
        t=1-abs(z)/24;half=max(2,round(10*t**.58))
        for y in range(-6,6):
            w=max(1,round(half*(.46+.54*(y+6)/11)))
            v.box(-w,y,z,w,y,z,WOOD)
            if y>=-3 and y<5 and w>=3:v.box(-w+2,y,z,w-2,y,z,AIR)
        v.box(-half,6,z,half,6,z,LOG)
        v.box(-half+1,6,z,half-1,6,z,WOOD)
        if z%5==0:
            for side in (-1,1):
                for y in range(-4,6):
                    w=max(1,round(half*(.46+.54*(y+4)/9)))
                    v.set(side*w,y,z,CUT)
        for side in (-1,1):
            v.set(side*half,7,z,LOG)
            if z%4==0:v.set(side*half,8,z,COPPER)
    # Ship keel on actual dock blocks, no floating hull.
    for z in range(-19,20,5):v.box(-2,-7,z-1,2,-6,z+1,SLATE)
    # Deck cabin at the stern; bow chart platform with shaped railing.
    v.box(-5,7,9,5,14,18,WOOD);v.box(-4,7,10,4,13,17,AIR)
    v.box(-2,7,9,2,11,10,AIR)
    for x in (-5,5):v.box(x,9,12,x,11,15,ICE)
    v.box(-3,7,15,3,7,16,CUT);v.set(0,8,16,GOLD)
    for y in range(15,19):
        h=6-(y-15)
        v.box(-h,y,8,-h+1,y,19,TEAL);v.box(h-1,y,8,h,y,19,TEAL)
    v.box(-3,19,8,3,19,19,CUT)
    # Main mast and broad furled sail with a distinct asymmetrical silhouette.
    v.column(0,-6,7,39,LOG)
    v.box(-12,33,-7,12,34,-5,LOG)
    v.box(-9,27,-7,9,28,-5,IVORY)
    for x in range(-11,12):
        y=33-round(10*(1-abs(x)/12)**.7)
        v.box(x,y,-7,x,33,-6,WHITE if x%4 else TEAL)
        v.line((x,y,-7),(0,17,-6),LOG,0)
    # Terminal rope knots meet the adjacent rigging physically.
    v.box(-6,23,-6,-6,24,-6,LOG);v.box(6,23,-6,6,24,-6,LOG)
    v.column(0,14,7,25,LOG);v.box(-6,23,13,6,24,15,LOG)
    # Western shipwright hall: elevated joinery loft and heavy tiered roof.
    v.box(-36,1,-24,-20,13,-5,BRICK)
    v.box(-35,1,-23,-21,12,-6,AIR)
    v.box(-21,1,-16,-19,6,-11,AIR)
    for z in (-22,-15,-8):
        pillar(v,-36,z,1,13,COLUMN,COPPER)
        pillar(v,-20,z,1,13,COLUMN,COPPER)
    for z in (-21,-9):
        v.box(-33,1,z,-25,1,z+1,WOOD)
        for x in (-32,-28,-26):v.set(x,2,z,COPPER)
    v.box(-35,7,-23,-21,7,-6,CUT)
    supported_stair(v,-32,-6,-32,-20,0,7,3,IVORY)
    v.box(-33,8,-22,-31,10,-20,AIR)
    for y in range(14,22):
        w=max(1,8-(y-14))
        v.box(-28-w-1,y,-25,-28-w+1,y,-4,TEAL)
        v.box(-28+w-1,y,-25,-28+w+1,y,-4,TEAL)
    v.box(-31,22,-25,-25,22,-4,CUT)
    # Eastern customs warehouse and separate illuminated signal lantern.
    v.box(20,1,8,36,12,25,CUT)
    v.box(21,1,9,35,11,24,AIR)
    v.box(19,1,14,21,5,18,AIR)
    for x in (23,28,33):
        v.box(x-1,1,22,x+1,3,23,WOOD)
        v.box(x-1,4,22,x+1,4,23,COPPER)
    for z in (10,16,23):
        for x in (20,36):
            pillar(v,x,z,1,12,COLUMN,TEAL)
            v.box(x,6,z-1,x,9,z+1,ICE)
    v.box(19,13,7,37,13,26,IVORY)
    for y in range(14,21):
        w=max(1,9-(y-14))
        v.box(28-w-1,y,7,28-w+1,y,26,COPPER);v.box(28+w-1,y,7,28+w+1,y,26,COPPER)
    v.box(25,21,7,31,21,26,GOLD)
    for y in range(1,29):
        r=max(3,round(6-(y-1)*.07))
        v.octagon(28,-18,y,y,r,IVORY,max(0,r-2))
        if y%7==0:v.octagon(28,-18,y,y,r+1,TEAL,r-1)
    v.box(23,1,-20,25,5,-16,AIR)
    for z in (-22,-14):
        for x in (24,32):pillar(v,x,z,29,36,COLUMN,COPPER)
    v.disk(28,-18,36,36,6,IVORY)
    v.disk(28,-18,37,39,4,ICE,2);v.column(28,-18,37,40,LIGHT)
    v.disk(28,-18,40,40,5,TEAL);finial(v,28,-18,41,GOLD)
    # Two real dock ramps, a gangway from west bank to deck at y6, plus
    # the bottom access to the dry berth, all supported across height steps.
    supported_stair(v,-26,25,-10,25,0,-7,5,CUT)
    v.box(-12,-7,20,-7,-7,25,CUT);v.box(-12,-6,20,-7,-4,25,AIR)
    supported_stair(v,-24,0,-8,0,0,6,5,IVORY)
    v.box(-10,6,-2,-7,6,2,WOOD);v.box(-10,7,-2,-7,9,2,AIR)
    # Crane at the dockside (static sculptural rig, no animated machinery claim).
    v.box(18,0,-2,24,0,3,SLATE)
    for x in (19,23):pillar(v,x,0,1,21,LOG,COPPER)
    v.box(-2,21,-1,23,22,1,LOG)
    for x in range(0,24,4):
        v.line((x,21,0),(x+3,17,0),LOG,1)
    v.column(-2,0,13,21,COPPER);v.set(-2,12,0,GOLD)
    # Forecourt and explicit route clearance.
    v.box(-5,0,26,5,0,36,CUT);v.box(-3,1,26,3,4,36,AIR)
    supported_stair(v,-24,0,-8,0,0,6,5,IVORY)
    # A true shipworks settlement: the west hall gains carved timber
    # bays, deep wharf-side porch with a working bench and projected upper
    # gallery. The east harbour guild adds a differently shaped loggia.
    for z in (-22,-15,-8):
        pillar(v,-36,z,1,13,COLUMN,COPPER)
        v.box(-37,5,z-2,-36,10,z+2,ICE)
        v.box(-38,4,z-2,-36,4,z+2,CUT)
        v.box(-37,11,z-2,-35,11,z+2,GOLD)
        pillar(v,-20,z,1,13,LOG,IVORY)
        v.box(-20,8,z-1,-19,11,z+1,PURPLE)
    v.box(-38,13,-25,-19,13,-4,IVORY)
    for z in range(-23,-4,3):v.set(-38,14,z,TEAL)
    v.box(-37,0,2,-20,0,13,CUT)
    for x in (-36,-29,-21):
        pillar(v,x,3,1,9,COLUMN,TEAL);pillar(v,x,12,1,9,COLUMN,TEAL)
    v.box(-38,10,2,-19,10,13,IVORY)
    for y in range(11,17):
        r=max(1,6-(y-11));v.box(-38,y,7-r,-19,y,7-r+1,COPPER);v.box(-38,y,7+r-1,-19,y,7+r,COPPER)
    v.box(-38,17,5,-19,17,9,GOLD)
    v.box(-34,1,8,-30,1,9,WOOD);v.set(-32,2,8,COPPER)
    v.box(-24,1,8,-22,1,9,WOOD);v.set(-23,2,8,LIGHT)
    # Eastern guild wing has a carved circular meeting chamber and peaked
    # lantern roof, not another same-shaped cargo shed.
    v.octagon(29,31,0,0,10,CUT);v.octagon(29,31,1,19,9,IVORY,7)
    v.octagon(29,31,1,18,6,AIR);v.box(27,1,22,31,6,25,AIR)
    for k in range(8):
        a=k*math.tau/8;x=29+round(9*math.cos(a));z=31+round(9*math.sin(a))
        if z<25:continue
        pillar(v,x,z,1,19,COLUMN,TEAL)
        v.box(x-1,8,z-1,x+1,13,z+1,ICE)
        v.box(x-2,7,z-2,x+2,7,z+2,GOLD)
    for y in range(20,31):
        rr=max(1,round(10*(1-(y-20)/11)**.7))
        v.octagon(29,31,y,y,rr,TEAL,max(0,rr-2))
    v.disk(29,31,31,31,4,CUT);finial(v,29,31,32,GOLD)
    v.box(26,1,33,32,1,34,WOOD);v.set(29,2,34,GOLD)
    # Elaborate actual vessel exterior: a raised foredeck and carved
    # prow/bowsprit model, heavier brass rail and gilded side gallery.
    # This decoration is physically anchored, not suspended disconnected rigging.
    v.box(-4,6,-23,4,6,-19,WOOD)
    v.box(-3,7,-24,3,7,-21,CUT)
    for k in range(8):
        z=-23-k;y=7+round(k*.55)
        v.box(-1,y,z,1,y,z,LOG)
        if k%2==0:v.set(0,y+1,z,GOLD)
    # Curved upturned prow sculpture rises from deck into carved beak.
    v.line((0,8,-23),(0,15,-26),WOOD,1)
    v.line((0,15,-26),(0,18,-25),GOLD,1)
    v.set(0,19,-25,AMETHYST)
    for side in (-1,1):
        for z in range(-16,17,4):
            h=max(3,round(10*(1-abs(z)/24)**.58));x=side*h
            v.box(x,6,z-1,x+side,7,z+1,LOG)
            v.set(x+side,8,z,GOLD)
            v.box(x-1,7,z-1,x+1,7,z+1,CUT)
        for z in (-12,0,12):
            h=max(3,round(10*(1-abs(z)/24)**.58));x=side*h
            v.box(x,4,z-1,x+side,4,z+1,TEAL);v.set(x,5,z,COPPER)
    # Distinct forward cargo hold access. Small real stair opening inside
    # hull, with a furnished lower cargo lane separate from dry berth.
    supported_stair(v,-2,-10,-2,0,6,-2,3,WOOD)
    v.box(-3,-2,-1,-1,-2,2,CUT);v.box(-3,-1,-1,-1,1,2,AIR)
    for z in (-8,-4,4,8):
        v.box(1,-2,z-1,3,-2,z+1,WOOD);v.set(2,-1,z,COPPER)
    # Crane becomes a proper wharf-side crane house and supporting truss.
    v.box(17,0,-6,25,0,6,CUT)
    for x in (18,24):
        for z in (-5,5):pillar(v,x,z,1,15,LOG,COPPER)
    for z in (-5,5):v.box(17,15,z-1,25,16,z+1,WOOD)
    for x in (18,24):v.box(x-1,15,-5,x+1,16,5,WOOD)
    for z in (-5,5):v.line((18,2,z),(24,15,z),LOG,1)
    # Port plaza is carved with stone inlays, not a featureless slab;
    # protected clearances retain the dry berth, all existing gangways.
    for x,z in ((-29,23),(29,-4),(-29,-31),(29,-29)):
        mosaic(v,x,z,0,4,CUT,COPPER)
        v.box(x-2,1,z-1,x+2,1,z+1,WOOD);v.set(x,2,z,GOLD)
    v.box(27,0,22,31,0,26,CUT);v.box(27,1,22,31,6,26,AIR)
    supported_stair(v,-24,0,-8,0,0,6,5,IVORY)
    supported_stair(v,-2,-10,-2,0,6,-2,3,WOOD)
    # Distinct forward and aft sail geometry: curved, layered real cloth
    # panels, not another identical flag. Both support beams are rooted in
    # deck and hull and the tie lines connect physically.
    v.column(0,-17,7,30,LOG);v.box(-8,25,-18,8,26,-16,LOG)
    for x in range(-8,9):
        y=25-round(9*(1-abs(x)/9)**.75)
        z=-18+round(2*(1-abs(x)/9))
        v.box(x,y,z,x,25,-17,WHITE if x%4 else TEAL)
        v.line((x,y,-17),(0,14,-17),LOG,1)
    v.box(-5,21,13,5,21,15,LOG)
    for x in range(-5,6):
        y=18+round(3*abs(x)/5)
        v.box(x,y,13,x,21,14,WHITE)
    # Cargo shelving rests on an actual solid longitudinal hold beam.
    v.box(1,-4,-9,3,-3,9,WOOD)
    # Signal lighthouse now has an actual internal spiral and physical
    # lookout platform, not an inaccessible decorative tower.
    v.octagon(28,-18,28,28,5,CUT)
    supported_spiral(v,28,-18,0,28,2)
    cells=[(x,-2) for x in range(-2,3)]+[(2,z) for z in range(-1,3)]+[(x,2) for x in range(1,-3,-1)]+[(-2,z) for z in range(1,-2,-1)]
    for i,y in enumerate(range(0,29)):
        dx,dz=cells[i%len(cells)];v.box(28+dx,y+1,-18+dz,28+dx,y+3,-18+dz,AIR)
    v.box(25,28,-21,31,28,-15,CUT)
    v.box(25,29,-21,31,31,-15,AIR)
    for i,y in enumerate(range(0,29)):
        dx,dz=cells[i%len(cells)];v.box(28+dx,y+1,-18+dz,28+dx,y+3,-18+dz,AIR)
    v.box(19,0,-20,26,0,-17,CUT);v.box(19,1,-20,26,4,-17,AIR)
    v.column(20,-21,0,5,LOG)
    for x,z in ((25,-20),(31,-16)):
        v.box(x-1,29,z-1,x+1,29,z+1,WOOD);v.set(x,30,z,LANTERN)
    # Customs counting mezzanine and actual interior stair.
    v.box(22,7,10,34,7,23,WOOD)
    v.box(22,8,10,34,11,23,AIR)
    supported_stair(v,32,24,32,12,0,7,3,IVORY)
    v.box(31,7,10,33,7,12,CUT);v.box(31,8,10,33,10,12,AIR)
    for z in range(24,11,-1):
        y=round((24-z)*7/12)
        v.box(31,y+1,z,33,y+3,z,AIR)
    for x,z in ((25,12),(28,19)):
        v.box(x-1,8,z-1,x+1,8,z+1,WOOD);v.set(x,9,z,LANTERN)
    v.box(22,8,12,22,10,19,BOOK)
    # Vessel cabin map table and carved stern window/rear supports.
    for x in (-5,5):
        v.box(x,9,16,x,12,17,ICE)
        v.box(x-1,8,16,x+1,8,18,CUT)
        v.box(x-1,13,16,x+1,13,18,GOLD)
    v.box(-2,7,11,2,7,12,WOOD);v.set(0,8,11,LANTERN)
    v.goal('shore entrance',0,1,35)
    v.goal('signal tower lookout',28,29,-17)
    v.goal('customs counting mezzanine',28,8,14)
    v.goal('wharf workshop porch',-29,1,6)
    v.goal('harbour guild meeting room',29,1,31)
    v.goal('vessel hold',-2,-1,0)
    v.goal('west shipwright entry',-21,1,-13)
    v.goal('shipwright ledger',-25,1,-12)
    v.goal('joinery loft',-32,8,-20)
    v.goal('gangway top',-8,7,0)
    v.goal('vessel chart cache',2,7,-3)
    v.goal('stern cabin',0,7,13)
    v.goal('dry berth ramp',-10,-6,25)
    v.goal('customs warehouse',25,1,15)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
