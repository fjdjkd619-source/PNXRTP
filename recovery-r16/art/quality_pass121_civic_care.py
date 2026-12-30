"""P121: final focused roots, ochre forum, safflower city and bellflower hospice."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
CREAM='smooth_sandstone';RUSSET='red_sandstone';OCHRE='orange_terracotta';JADE='green_terracotta';PATINA='oxidized_copper';BRONZE='cut_copper';LILAC='purple_terracotta';ROSE='pink_terracotta'
def amphitheatre(v):
    import flagship_ochre_amphitheatre_forum as m
    p=keep(v,m)
    # Upper council chamber opens into an occupied curved south-facing
    # public speaking gallery with sheltered side seats above arena.
    v.box(-20,11,-21,20,11,-14,CUT);v.box(-19,12,-21,19,15,-14,AIR)
    for x in (-19,-13,-7,7,13,19):
        pillar(v,x,-14,12,20,COLUMN,GOLD)
        v.line((x,11,-14),(x,6,-17),CREAM,1)
    for x in range(-20,21):
        y=20+round(6*(1-((x)/20)**2));v.box(x,y-1,-17,x,y,-13,OCHRE if x%3 else CREAM);v.set(x,y+1,-13,GOLD)
    for x in (-12,12):
        v.box(x-2,12,-16,x+2,12,-15,WOOD);v.set(x,13,-15,BOOK)
    v.box(-2,11,-20,2,11,-15,CUT);v.box(-2,12,-20,2,14,-15,AIR)
    v.goal('Upper ochre covered public-speaking gallery',0,12,-16)
    # Stronger underside/rear retaining architecture: stepped carved
    # pilasters and gold/red sun emblem above each gate, not random noise.
    for t in range(195,346,15):
        a=math.radians(t);x=round(34*math.cos(a));z=-2+round(34*math.sin(a))
        v.line((x,1,z),(x,17,z),CREAM,1)
        v.line((x,17,z),(round(x*.92),23,round(z*.92)),RUSSET,1)
        v.box(x-1,15,z-1,x+1,16,z+1,BRONZE)
    restore(v,p)

def safflower(v):
    import flagship_safflower_court as m
    p=keep(v,m)
    # A true upper garden-facing gallery links eastern dyer loft with
    # adjacent artisan rooftops, breaking the row of repeated buildings.
    v.box(27,7,-9,34,7,6,CUT);v.box(28,8,-9,33,11,5,AIR)
    for z in (-8,-2,4):
        pillar(v,27,z,8,14,COLUMN,GOLD)
        v.line((27,7,z),(32,1,z),CREAM,1)
    for z in range(-10,8):
        y=14+round(5*(1-((z+1)/9)**2));v.box(26,y-1,z,29,y,z,JADE);v.set(26,y+1,z,GOLD)
    v.box(28,8,2,30,8,4,WOOD);v.set(29,9,3,BOOK)
    v.box(32,7,-9,34,7,-5,CUT);v.box(32,8,-9,34,10,-5,AIR)
    v.goal('Eastern upper safflower garden merchant gallery',32,8,1)
    # Imperial second-level bridge receives a true roofed waiting loggia
    # near crown, contrasting the smaller artisan districts.
    v.box(-17,12,-37,-7,12,-31,CUT);v.box(-16,13,-37,-8,16,-32,AIR)
    for x in (-16,-12,-8):
        pillar(v,x,-31,13,20,COLUMN,GOLD)
        v.line((x,12,-31),(x,6,-34),CREAM,1)
    for x in range(-18,-6):
        y=20+round(4*(1-((x+12)/6)**2));v.box(x,y-1,-33,x,y,-30,JADE);v.set(x,y+1,-30,GOLD)
    v.box(-10,13,-33,-8,13,-32,WOOD);v.set(-9,14,-32,BOOK)
    v.box(-13,12,-35,-11,12,-32,CUT);v.box(-13,13,-35,-11,15,-32,AIR)
    v.goal('Upper royal court roofed waiting loggia',-12,13,-33)
    # Diverse roof structures: dye studio has jade open lantern crown,
    # western textile atelier two tiered ochre gables, never identical roofs.
    for cx,cz,h,c in ((-34,-25,19,OCHRE),(-36,23,17,JADE),(34,7,18,TEAL),(36,-9,21,PATINA)):
        for x in range(cx-5,cx+6):
            yy=h-abs(x-cx)//2;v.box(x,yy-1,cz-2,x,yy,cz+2,c);v.set(x,yy+1,cz+2,CREAM)
        for x in (cx-5,cx+5):v.line((x,h-5,cz),(x,h-2,cz),LOG,1)
    restore(v,p)

def starling(v):
    import flagship_starling_bellflower_hospice as m
    p=keep(v,m)
    # Upper herbarium becomes a real crescent botanical promenade with
    # an independent screened consultation table and garden display.
    for t in range(180,361,4):
        a=math.radians(t);x=round(13*math.cos(a));z=round(13*math.sin(a))
        v.disk(x,z,9,9,2,CUT);v.disk(x,z,10,12,1,AIR)
        if t%12==0:
            v.set(x,10,z-1,LILAC);v.line((x,9,z),(round(x*.8),5,round(z*.8)),COLUMN,1)
    v.box(-2,9,-12,2,9,2,CUT);v.box(-2,10,-12,2,12,2,AIR)
    v.box(-7,10,-11,-5,10,-10,WOOD);v.set(-6,11,-10,BOOK)
    v.box(4,10,-11,6,10,-10,GARDEN);v.set(5,11,-11,LEAF2)
    v.goal('Upper bellflower crescent consultation garden',0,10,-11)
    # The two side clinics differ visually as well as by use: delicate
    # pink infirmary petal-arch and violet apothecary lattice crowns.
    for cx,h,c in ((-17,20,ROSE),(17,22,LILAC)):
        for z in range(-14,-1):
            y=h-round(abs(z+7)/2);v.box(cx-3,y-1,z,cx+3,y,z,c);v.set(cx+3,y+1,z,IVORY)
        for z in (-13,-2):v.line((cx,11,z),(cx,h-3,z),COLUMN,1)
    # Actual sculptural petal curtain ribs now show deliberate carved
    # gold and ivory pattern without losing the recognizable flower shape.
    for k in range(8):
        a=k*math.tau/8;x=round(20*math.cos(a));z=round(20*math.sin(a))
        v.line((x,22,z),(round(x*1.1),29,round(z*1.1)),IVORY,1)
        v.set(round(x*1.1),30,round(z*1.1),GOLD)
    restore(v,p)
