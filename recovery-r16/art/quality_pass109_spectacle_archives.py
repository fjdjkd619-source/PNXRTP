"""P109: festival ornament, theatre fly galleries, woven archives and lyric loggia."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
ROSE='pink_terracotta';RUBY='red_stained_glass';PATINA='oxidized_copper';VIOLET='purple_terracotta';BRONZE='cut_copper'
def carousel(v):
    import flagship_midsummer_carousel as m
    p=keep(v,m)
    # The upper bandstand becomes a real crescent viewing ring; raised
    # musical stands are distinct from the original ground carousel mounts.
    for t in range(0,181,5):
        a=math.radians(t);x=round(11*math.cos(a));z=round(11*math.sin(a))
        v.disk(x,z,10,10,2,WOOD);v.disk(x,z,11,13,1,AIR)
        if t%20==0:
            v.set(x,11,z+1,GOLD);v.line((x,10,z),(round(x*.7),6,round(z*.7)),LOG,1)
    v.box(-2,10,5,2,10,11,CUT);v.box(-2,11,5,2,13,11,AIR)
    v.box(3,11,10,5,11,11,WOOD);v.set(4,12,10,BOOK)
    v.goal('Festival crescent upper musicians lookout',0,11,10)
    # Each striped canopy bay is framed with shaped scalloped inlay and
    # four sculptural gilded fleur finials, not additional arbitrary towers.
    for k in range(12):
        t=k*math.tau/12
        for i in range(-4,5):
            a=t+i*math.pi/72;x=round(23*math.cos(a));z=round(23*math.sin(a));y=15-abs(i)//2
            v.column(x,z,y,16,IVORY if k%2 else ROSE)
            if i==0:v.set(x,y-1,z,GOLD)
        if k%3==0:
            x=round(12*math.cos(t));z=round(12*math.sin(t));v.line((x,22,z),(x,27,z),GOLD,1)
            for i in range(-2,3):v.set(x+i,26+abs(i)//2,z,IVORY)
    # West and east stall gain unmistakable different pitched canopies.
    for cx,c in ((-26,VIOLET),(26,PATINA)):
        for x in range(cx-6,cx+7):
            y=11+round(4*(1-((x-cx)/6)**2));v.box(x,y-1,-10,x,y,-7,c);v.set(x,y+1,-7,GOLD)
        for x in (cx-6,cx+6):pillar(v,x,-8,2,11,LOG,IVORY)
    restore(v,p)

def theatre(v):
    import flagship_velvetstar_marionette_theatre as m
    p=keep(v,m)
    # Actual elevated rear royal box gallery extends along side wall:
    # open viewing alcoves, velvet benches, partition columns, no obstructions.
    v.box(13,8,-2,16,8,11,CUT);v.box(13,9,-2,16,12,11,AIR)
    for z in (4,8):
        pillar(v,16,z,9,15,COLUMN,GOLD)
        v.box(14,9,z-1,15,9,z+1,VIOLET);v.set(15,10,z,BOOK)
        v.line((16,8,z),(18,5,z),COLUMN,1)
    v.box(13,8,9,16,8,11,CUT);v.box(13,9,9,15,11,11,AIR)
    v.goal('Upper stage-viewing side salon',14,9,10)
    # Elaborate stage fly-loft silhouette: unequal arch-capped pavilions
    # along rear roof, gold/velvet ribs and sculptural stage mechanism.
    for cx,base,h in ((-12,31,37),(12,29,38)):
        z=20
        for dx in (-4,4):pillar(v,cx+dx,z,base-4,base+2,COLUMN,GOLD)
        for x in range(cx-5,cx+6):
            y=base+2+round((h-base-2)*(1-((x-cx)/5)**2));v.box(x,y-1,z-3,x,y,z+3,VIOLET if cx<0 else RUBY)
            if x%3==0:v.set(x,y+1,z+3,GOLD)
        v.box(cx-3,base,z-3,cx+3,base,z+3,SLATE)
        v.column(cx,z,base-4,base+3,COLUMN)
    # Rich second front depth is built around the existing theatrical masks,
    # not replacing them. Recessed overhead arcade and colorful spandrels.
    for x in (-19,-14,14,19):
        v.line((x,1,-29),(x,16,-32),COLUMN,1)
        v.box(x-1,15,-32,x+1,17,-31,GOLD)
    for cx in (-16,16):
        for dx in range(-3,4):
            y=17+4-abs(dx);v.box(cx+dx,y,-31,cx+dx,y+1,-30,IVORY)
    restore(v,p)

def vesper(v):
    import flagship_vesper_loom_archive as m
    p=keep(v,m)
    # Elevated woven bridge: two real intermediate reference balconies
    # span the giant archive nave without closing its open central height.
    for x in range(-24,25):
        y=17+round(2*(1-(x/24)**2));z=-7
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+4,z+2,AIR)
        if x%4==0:
            for dz in (-3,3):
                v.line((x,y,z+dz),(x,y+5,z+dz),COLUMN,1)
                v.line((x,y+5,z+dz),(x,y+8,z),TEAL,1)
        v.box(x,y+8,z-1,x,y+8,z+1,BRONZE if x%3 else IVORY)
    supported_stair(v,-21,1,-21,-7,10,17,3,CUT)
    v.box(-21,17,-7,-19,17,-6,CUT);v.box(-21,18,-7,-19,20,-6,AIR)
    supported_stair(v,-21,1,-21,-7,10,17,3,CUT)
    v.box(-19,18,-6,-17,18,-5,WOOD);v.set(-18,19,-5,BOOK)
    v.goal('Upper woven manuscript crossing',0,20,-7)
    # Loom's outer stone frame receives a high woven fret of varying
    # material, with crisp edge rhythm and colored window reveals.
    for z in (-24,24):
        for cx in (-18,18):
            for x in range(cx-5,cx+6):
                y=27+round(7*(1-((x-cx)/5)**2));v.box(x,y-1,z,x,y,z,TEAL);v.set(x,y+1,z,GOLD)
            for x in (cx-5,cx+5):v.line((x,19,z),(x,28,z),IVORY,1)
        for x in (-24,-12,12,24):
            v.box(x-1,18,z,x+1,20,z,AMETHYST)
    restore(v,p)

def silversong(v):
    import flagship_silversong_lyric_house as m
    p=keep(v,m)
    # Main silver balcony becomes a two-sided ring with a deeper, actual
    # private instrumental score reading salon on the upper west flank.
    v.box(-23,14,2,-17,14,17,CUT);v.box(-22,15,2,-17,18,17,AIR)
    for z in (4,10,16):
        pillar(v,-23,z,15,22,COLUMN,TEAL)
        v.line((-23,14,z),(-25,10,z),COLUMN,1)
        v.box(-22,15,z-1,-21,15,z+1,WOOD);v.set(-21,16,z,BOOK)
    v.box(-21,14,-1,-18,14,3,CUT);v.box(-21,15,-1,-18,17,3,AIR)
    v.goal('West silver balcony private score salon',-19,15,10)
    # Roofline on theatre receives independent gabled tympana with
    # projecting carved gold music-like ornament (static geometry).
    for z in (-17,0,17):
        for side in (-1,1):
            x=side*18
            for i in range(-4,5):
                yy=35+round(5*(1-((i)/4)**2));v.box(x-side,yy-1,z+i,x+side*2,yy,z+i,PATINA)
                v.set(x+side*2,yy+1,z+i,IVORY)
            for zz in (z-4,z+4):v.line((x,29,zz),(x,35,zz),COLUMN,1)
    # Rear proscenium exterior becomes a true sculptural lyre relief with
    # different heights and dark recesses against the existing vaulted shell.
    for side in (-1,1):
        for i in range(10):
            x=side*(4+i);y=29+i//2;v.box(x-1,y,-25,x+1,y+1,-24,GOLD)
        v.column(side*4,-25,24,29,GOLD)
    for x in (-3,0,3):v.column(x,-25,25,33,IVORY)
    restore(v,p)
