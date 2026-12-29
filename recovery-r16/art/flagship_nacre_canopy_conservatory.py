"""Nacre Canopy Conservatory: a botanists' glasshouse over living gardens.

A three-lobed glazed orchid shell, seed bank, plant laboratory, real contained
reflecting basins, and ascending canopy walk with lookout. Unregistered art.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_nacre_canopy_conservatory'
CHESTS={
 (-24,1,7):('The orchid keeper',[(4,'golden_carrot',3),(13,'emerald',4),(22,'book',1)]),
 (24,1,-7):('The seed catalogue',[(4,'enchanted_book',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
 (0,15,-18):('The canopy pollinator',[(4,'spyglass',1),(13,'diamond',1),(22,'emerald',3)])
}
def nacre_canopy_conservatory():
    v=Voxels(radius=52,low=-7,high=52)
    v.box(-31,-3,-27,31,-1,27,STONE)
    v.box(-32,0,-28,32,0,28,IVORY)
    v.box(-8,0,28,8,0,36,CUT);v.box(-4,1,27,4,5,36,AIR)
    # Three lobes of an articulated glasshouse roof: central tall nave,
    # lower asymmetrical seed and orchid rooms with opening into the aisle.
    for cx,rx,rz,h in ((0,16,24,28),(-23,10,19,17),(23,10,17,20)):
        for y in range(1,h+1):
            t=y/h;xx=max(1,round(rx*math.sqrt(max(.01,1-t*t))));zz=max(1,round(rz*math.sqrt(max(.01,1-t*t))))
            for x in range(cx-xx,cx+xx+1):
                for z in range(-zz,zz+1):
                    q=((x-cx)/xx)**2+(z/zz)**2
                    if .50<q<=1.12:
                        a=math.atan2(z/zz,(x-cx)/xx)
                        mat=COLUMN if abs(math.sin(a*6))<.17 else ICE if (y+x+z)%8 else CYAN
                        v.set(x,y,z,mat)
            if y%5==0:
                for k in range(72):
                    a=k*math.tau/72;x=cx+round(xx*math.cos(a));z=round(zz*math.sin(a))
                    v.set(x,y,z,TEAL)
        v.disk(cx,0,h-2,h,5,CUT);v.box(cx-2,h,-2,cx+2,h+1,2,CUT);v.set(cx,h+2,0,GOLD)
    # Architectural seams and buttresses reinforce the different lobes
    # rather than leaving glass faces as disconnected sculptural fragments.
    for x in (-30,-15,15,30):
        for z in (-16,-7,7,16):
            pillar(v,x,z,1,12,COLUMN,TEAL)
            v.box(x-1,12,z-1,x+1,13,z+1,CUT)
    for z in (-18,-9,0,9,18):
        arch(v,0,1,z,13,22,1,IVORY,GOLD)
    # Independent orchards, seed beds and path around real bounded water.
    for cx,cz in ((-11,13),(11,13),(0,-13)):
        v.disk(cx,cz,0,0,5,CUT);v.disk(cx,cz,1,1,5,IVORY)
        v.disk(cx,cz,1,1,3,WATER);v.disk(cx,cz,2,2,3,AIR)
        v.disk(cx,cz,2,2,5,TEAL,4)
    for x,z in ((-23,-14),(-23,14),(-30,-6),(23,-13),(23,13),(30,5)):
        v.box(x-2,1,z-2,x+2,1,z+2,GARDEN)
        v.column(x,z,2,7,LOG)
        v.disk(x,z,7,8,4,LEAF2);v.disk(x,z,9,9,3,LEAF);v.set(x,10,z,FLOWER)
    # West orchid laboratory: raised beds, tiered display banks, potting
    # bench and carved trellis. East is a formal seed archive instead.
    for z in (-10,0,10):
        v.box(-29,1,z-2,-26,1,z+2,GARDEN)
        for k in range(-1,2):v.set(-28,2,z+k,FLOWER if k else LEAF2)
        v.box(-29,3,z-2,-29,5,z+2,COLUMN)
        v.box(-28,5,z-2,-27,5,z+2,LEAF)
    v.box(-23,1,-4,-20,1,-2,WOOD);v.set(-22,2,-3,GOLD)
    v.box(19,1,-10,28,1,-8,WOOD)
    for x in (20,24,27):v.set(x,2,-9,BOOK)
    for z in (-12,0,10):
        v.box(29,1,z-2,30,4,z+2,BOOK)
        v.box(28,5,z-2,30,5,z+2,CUT)
    v.box(21,1,4,26,1,7,GARDEN)
    for x in (22,25):v.set(x,2,6,FLOWER)
    # Layered elevated orchid walk traces a crescent through the glass
    # nave; the upper lookout is genuinely accessible by a broad stair.
    v.box(-14,14,-20,14,14,-15,CUT)
    v.box(-14,14,-20,-10,14,6,IVORY)
    v.box(10,14,-20,14,14,6,IVORY)
    for z in range(-19,7,4):
        for x in (-14,14):
            pillar(v,x,z,1,14,COLUMN,TEAL)
            v.set(x,15,z,GOLD)
    for x in range(-13,14,3):v.set(x,15,-20,TEAL)
    supported_stair(v,-12,18,-12,-12,0,14,3,IVORY)
    v.box(-13,14,-17,-11,14,-12,CUT);v.box(-13,15,-17,-11,17,-12,AIR)
    # Detail the walkway: a bench, leaf-and-flower display and a small
    # botanical instrument; leave the central route intact.
    v.box(-8,15,-19,-4,15,-18,WOOD)
    v.box(4,15,-19,8,15,-18,GARDEN);v.set(5,16,-19,FLOWER);v.set(7,16,-19,LEAF2)
    v.column(11,-19,15,19,COLUMN);v.set(11,20,-19,AMETHYST)
    v.box(-4,1,24,4,5,36,AIR)
    v.box(-16,1,-3,-10,5,3,AIR);v.box(10,1,-3,16,5,3,AIR)
    supported_stair(v,-12,18,-12,-12,0,14,3,IVORY)
    v.box(-13,14,-18,13,14,-16,CUT);v.box(-13,15,-18,13,17,-16,AIR)
    v.box(-13,14,-16,-11,14,-12,CUT);v.box(-13,15,-16,-11,17,-12,AIR)
    # Central portico is a real distinctive building volume before the
    # glass shells: stacked open arcades on a carved foundation, tiered
    # pointed roof, delicate sculpted floral window and gilded finials.
    v.box(-11,-1,25,11,0,40,CUT)
    v.box(-10,1,29,10,19,30,IVORY)
    v.box(-6,1,28,6,9,31,AIR)
    for z in (30,34):
        arch(v,0,1,z,6,13,2,IVORY,GOLD)
        v.box(-4,1,z-2,4,8,z+2,AIR)
    for x in (-9,9):
        pillar(v,x,34,1,22,COLUMN,TEAL)
        v.box(x-2,22,32,x+2,23,36,CUT)
        v.box(x-1,24,33,x+1,28,35,TEAL)
        finial(v,x,34,29,GOLD)
    for x in range(-7,8):
        for dy in range(-6,7):
            d=math.hypot(x,dy)
            if d<=6:
                m=IVORY if d>4.5 else PURPLE if min(abs(x),abs(dy),abs(x-dy),abs(x+dy))>1 else GOLD
                v.box(x,17+dy,30,x,17+dy,31,m)
    for y in range(20,30):
        w=max(1,11-(y-20));v.box(-w-1,y,29,-w+1,y,37,TEAL);v.box(w-1,y,29,w+1,y,37,TEAL)
    v.box(-3,30,29,3,30,37,GOLD)
    # The glass lobes now read as distinct Victorian-fantasy masonry
    # conservatories. Deep brass mullions, raised racing ribs and hip
    # roof ridge bands break up the former monotonous glass surface.
    for cx,rx,rz,h in ((0,16,24,28),(-23,10,19,17),(23,10,17,20)):
        for k in range(8):
            a=k*math.tau/8;prev=None
            for yy in range(2,h-1):
                f=math.sqrt(max(.01,1-(yy/h)**2));xx=cx+round(rx*f*math.cos(a));zz=round(rz*f*math.sin(a))
                # Add a two-wide raised strip, anchored in the glass face.
                if prev:
                    v.line(prev,(xx,yy,zz),CUT,1)
                    v.set(xx,yy,zz,GOLD if yy%4==0 else TEAL)
                prev=(xx,yy,zz)
        for yy in (5,11):
            if yy>=h:continue
            f=math.sqrt(max(.01,1-(yy/h)**2));rx1,rz1=round(rx*f),round(rz*f)
            for k in range(96):
                a=k*math.tau/96;x=cx+round(rx1*math.cos(a));z=round(rz1*math.sin(a))
                v.box(x-1,yy,z-1,x+1,yy,z+1,TEAL)
                if k%8==0:v.set(x,yy+1,z,GOLD)
    # West and east annex entry structures have different shapes and
    # ornament: an arcaded flower porch and a seed archive turret.
    v.box(-38,0,12,-18,0,27,IVORY)
    for x in (-36,-29,-21):
        pillar(v,x,24,1,10,COLUMN,TEAL);v.set(x,11,24,LIGHT)
        pillar(v,x,14,1,10,COLUMN,TEAL)
    v.box(-38,11,13,-18,11,25,CUT)
    for y in range(12,19):
        w=max(1,7-(y-12));v.box(-38,y,19-w,-18,y,19-w+1,TEAL);v.box(-38,y,19+w-1,-18,y,19+w,TEAL)
    v.box(-38,19,17,-18,19,21,GOLD)
    for x in (-34,-26,-20):v.box(x-1,1,22,x+1,1,23,GARDEN);v.set(x,2,23,FLOWER)
    v.octagon(34,12,0,0,8,CUT);v.octagon(34,12,1,15,7,IVORY,5)
    v.octagon(34,12,1,14,4,AIR);v.box(27,1,10,30,5,14,AIR)
    for z in (6,18):
        for x in (31,37):pillar(v,x,z,1,15,COLUMN,TEAL);v.set(x,16,z,GOLD)
    for yy in range(16,25):
        rr=max(1,round(8*(1-(yy-16)/9)**.7));v.octagon(34,12,yy,yy,rr,TEAL,max(0,rr-2))
    v.disk(34,12,25,25,3,IVORY);finial(v,34,12,26,AMETHYST)
    for z in (9,15):v.box(37,1,z-1,37,4,z+1,BOOK);v.set(37,5,z,GOLD)
    # Real furnished access to the west porch and the east seed turret.
    v.box(-24,0,10,-20,0,16,CUT);v.box(-24,1,10,-20,5,16,AIR)
    v.box(26,0,10,31,0,14,CUT);v.box(26,1,10,31,5,14,AIR)
    # Populate the actual interior with a botanical collection rather than
    # leaving most glass volume empty. Separate pink orchid, gold lily,
    # blue fern and lush tree terraces use varied elevations and containers.
    for i,(cx,cz) in enumerate(((-7,-6),(7,-6),(-7,6),(7,6),(-20,-13),(20,9))):
        v.box(cx-2,1,cz-2,cx+2,1,cz+2,CUT)
        v.box(cx-1,2,cz-1,cx+1,2,cz+1,GARDEN)
        for dx,dz in ((-1,-1),(1,-1),(-1,1),(1,1)):
            v.set(cx+dx,3,cz+dz,FLOWER if (i+dx+dz)%2==0 else LEAF2)
        if i%2==0:
            v.column(cx,cz,3,5,LOG);v.disk(cx,cz,5,6,2,LEAF2);v.set(cx,7,cz,FLOWER)
        else:
            v.column(cx,cz,3,4,COLUMN);v.set(cx,5,cz,AMETHYST if i==3 else GOLD)
        v.set(cx-2,2,cz,TEAL);v.set(cx+2,2,cz,GOLD)
    # Restore the original garden and upper aisle after mullion authoring.
    v.box(-5,1,24,5,7,40,AIR)
    v.box(-16,1,-3,-10,5,3,AIR);v.box(10,1,-3,16,5,3,AIR)
    supported_stair(v,-12,18,-12,-12,0,14,3,IVORY)
    v.box(-13,14,-18,13,14,-16,CUT);v.box(-13,15,-18,13,17,-16,AIR)
    v.box(-13,14,-16,-11,14,-12,CUT);v.box(-13,15,-16,-11,17,-12,AIR)
    # Accessible second floor in the existing seed turret with a dry
    # research table and curated specimen banks, not just a roof ornament.
    v.octagon(34,12,8,8,5,CUT)
    supported_stair(v,32,16,32,8,0,8,3,IVORY)
    for z in (9,12,15):
        v.box(36,9,z,37,11,z+1,BOOK);v.set(37,12,z,GOLD)
    v.box(34,9,13,35,9,14,WOOD);v.set(34,10,14,AMETHYST)
    v.box(-29,0,-13,-18,0,-5,CUT)
    v.box(-23,1,-12,-19,1,-10,WOOD);v.set(-21,2,-11,LEAF2)
    v.box(-24,1,-9,-23,5,-8,BOOK)
    v.box(-22,1,-14,-21,6,-13,COLUMN)
    v.goal('upper seed research loft',35,9,11)
    v.goal('orchid grafting workspace',-20,1,-7)
    v.goal('garden gate',0,1,35)
    v.goal('orchid porch',-29,1,19)
    v.goal('seed turret archive',34,1,12)
    v.goal('central nave',0,1,3)
    v.goal('orchid keeper',-24,1,8)
    v.goal('western beds',-22,1,-6)
    v.goal('seed catalogue',24,1,-6)
    v.goal('eastern seed beds',24,1,3)
    v.goal('upper stair exit',-12,15,-12)
    v.goal('canopy lookout',0,15,-17)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
