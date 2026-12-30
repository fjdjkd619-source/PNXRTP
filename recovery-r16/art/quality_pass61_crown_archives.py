"""P61: differentiated crown architecture and inhabited archive elevations."""
from architecture import *
from architecture_study03 import supported_stair

def obsidian(v):
    # Broad eastern forge dome now becomes a monumental vaulted foundry
    # with three distinct loading ribs and separate open apprenticeship bay.
    for z in (-12,0,12):
        for x in (86,91):pillar(v,x,z,33,45,COLUMN,COPPER)
        v.line((91,45,z),(86,53,z),SLATE,1);v.line((86,53,z),(80,56,z),COPPER,1)
    for z in range(-13,14):
        h=47+round(5*(1-abs(z)/13));v.box(86,h-1,z,91,h,z,SLATE);v.set(91,h+1,z,COPPER)
    v.box(86,32,-13,90,32,13,CUT);v.box(87,33,-12,89,36,12,AIR)
    v.box(87,33,-9,89,33,-6,WOOD);v.set(88,34,-8,COPPER)
    v.box(83,32,-3,89,32,3,CUT);v.box(83,33,-3,89,35,3,AIR)
    v.goal('Eastern forge apprenticeship loading loggia',88,33,0)
    # Western archive gains a timbered upper map floor and a dramatic
    # triangular archivolt at the west-facing elevation, offset from spire.
    v.box(-80,47,5,-58,47,11,CUT);v.box(-80,48,5,-58,52,11,AIR)
    supported_stair(v,-62,-2,-62,6,40,47,1,CUT)
    v.box(-62,47,6,-61,47,7,CUT);v.box(-62,48,6,-61,50,7,AIR)
    v.box(-77,48,8,-73,48,10,WOOD);v.set(-75,49,9,BOOK)
    v.goal('Western archive upper map gallery',-71,48,7)
    for z in range(-12,13):
        h=55+round(9*(1-abs(z)/12));v.box(-88,h-1,z,-86,h,z,COPPER if z%3==0 else CUT)
        v.set(-88,h+1,z,GOLD if z%4==0 else SLATE)
    for z in (-12,12):pillar(v,-88,z,41,55,COLUMN,COPPER)
    v.box(-89,44,-2,-86,50,2,PURPLE)

def boreal(v):
    # Western frozen willow conservatory gets a walkable curved arbor
    # with hanging icicle-like stone ribs, distinct eastern sentinel roof.
    for i in range(17):
        x=-72+i;z=18+round(3*math.sin(math.pi*i/16));yy=10+round(5*math.sin(math.pi*i/16))
        v.box(x-1,0,z-1,x+1,0,z+1,CUT)
        v.box(x-1,yy-1,z-1,x+1,yy,z+1,ICE)
        if i%4==0:pillar(v,x,z,1,yy,COLUMN,TEAL)
        v.set(x,yy+1,z,IVORY)
    v.box(-67,1,13,-64,1,14,WOOD);v.set(-65,2,14,BOOK)
    v.goal('West aurora botanist icy willow seat',-63,1,14)
    for i in range(13):
        x=55+i;h=19+round(8*(1-abs(x-61)/6));v.box(x,h-1,13,x,h,16,IVORY);v.set(x,h+1,16,ICE)
    for x in (55,67):pillar(v,x,15,1,19,COLUMN,TEAL)
    v.box(63,1,8,66,1,10,WOOD);v.set(65,2,9,AMETHYST)
    v.goal('East sentinel snow-chart desk',62,1,9)

def codex(v):
    # Deep frontal scholastic portico with two contrasting heraldic
    # octagonal volumes, each actually accessible; main central book spine
    # remains clear. Exterior endpapers read as an inhabited archive base.
    for side in (-1,1):
        cx=side*16
        v.box(cx-6,0,21,cx+6,0,29,CUT)
        for x in (cx-6,cx+6):
            for z in (23,28):pillar(v,x,z,1,12,COLUMN,TEAL if side<0 else COPPER)
        for x in range(cx-6,cx+7):
            h=13+round((5 if side<0 else 8)*(1-abs(x-cx)/6));v.box(x,h-1,23,x,h,29,PURPLE if side<0 else TEAL)
            v.set(x,h+1,29,GOLD)
        v.box(cx-4,1,22,cx+4,4,27,AIR)
        v.box(cx-3,1,26,cx-1,1,27,WOOD);v.set(cx-2,2,26,BOOK if side<0 else AMETHYST)
        v.box(cx-2,0,20,cx+2,0,26,CUT);v.box(cx-2,1,20,cx+2,3,26,AIR)
        v.goal('West public illuminated folio consultation' if side<0 else 'East atlas instrument consultation',cx,1,25)
    # Window tracery rises off the rear binding into two different
    # silhouettes rather than replicating the page motifs everywhere.
    for cx,c in ((-31,PURPLE),(31,TEAL)):
        for x in range(cx-6,cx+7):
            h=14+round(9*(1-abs(x-cx)/6));v.box(x,h-1,-27,x,h,-25,c);v.set(x,h+1,-27,GOLD)
        for x in (cx-5,cx+5):pillar(v,x,-26,1,14,COLUMN,GOLD)
        v.box(cx-2,6,-26,cx+2,10,-25,ICE)

def reliquary(v):
    # West and east annexes gain distinctive projecting roof profiles and
    # actual independent ceremonial side halls, not another mirrored tower.
    for z in range(9,18):
        y=10+round(6*(1-abs(z-13)/4));v.box(-39,y-1,z,-37,y,z,TEAL);v.set(-39,y+1,z,GOLD)
    for z in (9,17):pillar(v,-38,z,1,10,COLUMN,AMETHYST)
    v.box(-38,0,9,-35,0,17,CUT);v.box(-37,1,11,-35,3,15,AIR)
    v.box(-38,1,9,-37,1,10,WOOD);v.set(-38,2,9,LANTERN)
    v.goal('Western saint chapel outer prayer wing',-36,1,13)
    for x in range(28,41):
        h=11+round(6*(1-abs(x-34)/6));v.box(x,h-1,23,x,h,25,COPPER);v.set(x,h+1,25,IVORY)
    for x in (29,39):pillar(v,x,24,1,11,COLUMN,AMETHYST)
    v.box(29,0,23,39,0,25,CUT);v.box(31,1,23,37,3,24,AIR)
    v.box(36,1,24,38,1,24,WOOD);v.set(37,2,24,BOOK)
    v.goal('East baptistry ceremonial records portico',34,1,24)
