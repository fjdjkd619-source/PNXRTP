"""P117: codex loggias, public tribunal terrace, ledger vault and orrery observation."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
BRONZE='cut_copper';PATINA='oxidized_copper';VIOLET='purple_terracotta';ONYX='polished_blackstone_bricks'
def codex(v):
    import flagship_ivory_codex_hall as m
    p=keep(v,m)
    # The upper cartography loft receives actual south viewing gallery,
    # a real occupied strip with book cases and maps beneath page curves.
    v.box(23,10,8,43,10,18,CUT);v.box(24,11,8,42,14,17,AIR)
    for x in (24,30,36,42):
        pillar(v,x,18,11,17,COLUMN,TEAL)
        v.line((x,10,18),(x,4,21),IVORY,1)
    for x in (28,34,40):
        v.box(x-2,11,15,x+2,11,17,WOOD);v.set(x,12,16,BOOK)
    v.box(23,10,7,26,10,11,CUT);v.box(23,11,7,26,13,11,AIR)
    v.goal('Upper celestial atlas south reading loggia',34,11,12)
    # Book's curved front/rear page edges acquire actual layered gold
    # ridges at different elevations and deep alternating stone archivolts.
    for side in (-1,1):
        for d in range(6,49):
            x=side*d;y=18+round(13*(d/49)**1.5)
            for z in (-26,26):
                v.box(x,y,z,x,y+1,z,IVORY);v.set(x,y+2,z,GOLD if d%3 else VIOLET)
        for z in (-18,-6,6,18):
            x=side*48;v.line((x,12,z),(x,22,z),COLUMN,1)
            v.box(x-1,19,z-2,x+1,20,z+2,BRONZE)
    restore(v,p)

    v.column(41,10,11,14,WOOD)

def tribunal(v):
    import flagship_oathglass_tribunal as m
    p=keep(v,m)
    # Upper public spectators' gallery curves round the eastern side of
    # the actual open forum, climbing from advocate gallery and leaving
    # central judge sightline intact.
    for t in range(0,91,4):
        a=math.radians(t);x=round(17*math.cos(a));z=round(17*math.sin(a))
        v.disk(x,z,6,6,2,CUT);v.disk(x,z,7,9,1,AIR)
        if t%12==0:
            v.set(x,7,z+1,TEAL);v.line((x,6,z),(round(x*.85),3,round(z*.85)),IVORY,1)
    v.box(17,6,1,18,6,3,CUT);v.box(17,7,1,18,9,3,AIR)
    v.box(12,7,13,14,7,14,WOOD);v.set(13,8,14,BOOK)
    v.goal('East upper public forum spectators balcony',12,7,12)
    # Ornamentally sculpted three distinct front arches and deeper
    # clerestory bays reinforce the amphitheatre's open civic architecture.
    for cx,h in ((-10,15),(0,21),(10,15)):
        for x in range(cx-4,cx+5):
            yy=h-abs(x-cx);v.box(x,yy-1,-20,x,yy,-18,TEAL);v.set(x,yy+1,-20,GOLD)
        for x in (cx-4,cx+4):v.line((x,7,-19),(x,h-3,-19),COLUMN,1)
    restore(v,p)

    v.column(15,5,7,9,COLUMN)

def kintsugi(v):
    import flagship_kintsugi_ledger_vault as m
    p=keep(v,m)
    # Expand surface accounting loft with a real glazed public records
    # terrace and pale framed roof, not a gratuitous extra basement.
    v.box(-26,6,9,-12,6,16,CUT);v.box(-25,7,9,-13,10,15,AIR)
    for x in (-25,-19,-13):
        pillar(v,x,16,7,13,COLUMN,GOLD)
        v.line((x,6,16),(x,1,12),IVORY,1)
    for x in range(-27,-11):
        y=13+round(5*(1-((x+19)/8)**2));v.box(x,y-1,13,x,y,17,TEAL);v.set(x,y+1,17,GOLD)
    v.box(-16,7,13,-13,7,15,WOOD);v.set(-14,8,14,BOOK)
    v.box(-19,6,9,-18,6,12,CUT);v.box(-19,7,9,-18,9,12,AIR)
    v.goal('Surface ledger upper public records terrace',-20,7,13)
    # Deep reserve's concealed monumental cracked-gold wall, with real
    # recessed carved archive niches; no light or actor changes.
    for z in (-18,-10,2,12):
        v.box(-25,-14,z-1,-24,-10,z+1,IVORY)
        v.box(-25,-13,z,-24,-11,z,GOLD)
        v.box(-23,-15,z-2,-21,-15,z+2,WOOD)
    # The underground excavation perimeter is technically an enclosing
    # shell. Carved gold seams across two sides express theme on exposed sites.
    for x in range(-29,30):
        y=max(-28,-24+round(7*math.sin(x/8)))
        for yy in (y,y+1):
            v.set(x,yy,-26,GOLD);v.set(x,yy,26,GOLD)
    for x in (-23,-12,12,23):
        for y in (-25,-15,-5):v.box(x-1,y,-26,x+1,y+1,-26,IVORY)
    restore(v,p)

def orrery(v):
    import flagship_orichalcum_orrery as m
    p=keep(v,m)
    # Real upper observatory expands into a cantilevered arcuate meridian
    # balcony, supported by existing tower piers. Huge gear stays intact.
    for t in range(0,181,4):
        a=math.radians(t);x=29+round(11*math.cos(a));z=17+round(8*math.sin(a))
        v.disk(x,z,30,30,2,CUT);v.disk(x,z,31,34,1,AIR)
        if t%20==0:
            v.set(x,31,z+1,BRONZE);v.line((x,30,z),(29,21,17),IVORY,1)
    v.box(27,30,17,31,30,25,CUT);v.box(27,31,17,31,33,25,AIR)
    v.box(25,31,24,27,31,25,WOOD);v.set(26,32,24,BOOK)
    v.goal('Upper arc observatory celestial plotting balcony',29,31,25)
    # Massive support towers gain light carved mechanical buttresses and
    # distinct open faceted caps, rather than monotonous horizontal strips.
    for side in (-1,1):
        for z in (-12,12):
            x=side*31
            v.line((x,14,z),(x+side*7,22,z),IVORY,1)
            v.line((x+side*7,22,z),(x,31,z),BRONZE,1)
            for y in (16,26):v.box(x+side*6-1,y,z-2,x+side*6+1,y+1,z+2,BRONZE)
    for cx,base,h,c in ((-45,17,28,ONYX),(45,17,25,PATINA)):
        for y in range(base,h+1):
            rr=max(1,round(6*((h-y)/max(1,h-base))**(.75 if cx<0 else 1.15)))
            v.octagon(cx,16,y,y,rr,c,max(1,rr-2))
        v.column(cx,16,base,h,COLUMN)
    restore(v,p)
