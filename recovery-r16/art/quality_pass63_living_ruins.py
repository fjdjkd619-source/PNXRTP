"""P63: living ruins and cultivated fairy sanctuaries."""
from architecture import *
from architecture_study03 import supported_stair

def rosethorn(v):
    # Arched sculpted rose gateway above the north hedge entrance, with
    # independent nested ribbons and contrasting petals. This entrance
    # is intentionally distinct from the crescent at the garden's heart.
    for side in (-1,1):
        for z in (-31,-28):pillar(v,side*6,z,1,9,COLUMN,COPPER)
        v.line((side*6,7,-31),(side*3,13,-30),IVORY,1)
    for x in range(-6,7):
        yy=10+round(5*(1-abs(x)/6));v.box(x,yy-1,-31,x,yy,-28,CUT);v.set(x,yy+1,-30,'pink_stained_glass')
    for x in (-5,0,5):v.box(x-1,12,-30,x+1,13,-29,LEAF2);v.set(x,14,-30,'pink_terracotta')
    # West pavilion's lateral planted display bay and north hidden bower
    # get different accessible work surfaces and half-roofs.
    v.box(-26,0,2,-23,0,7,CUT)
    v.box(-26,1,3,-25,1,5,WOOD);v.set(-26,2,4,LEAF2)
    v.goal('West thorn gardener pruning station',-24,1,5)
    for x in range(-26,-17):
        y=8+round(4*(1-abs(x+22)/4));v.box(x,y-1,-28,x,y,-27,TEAL);v.set(x,y+1,-28,GOLD)
    v.box(-24,1,-24,-23,1,-23,WOOD);v.set(-24,2,-24,BOOK)
    v.goal('Hidden rose bower plant ledger',-22,1,-24)

def rosewood(v):
    # The living trunk's great elevated boughs now have contrasting carved
    # bark/ivory ribs with distinct roof shapes. West is glass herbarium,
    # east is open ceremonial grove, neither a copied brown mushroom cap.
    for x in range(-37,-23):
        h=25+round(8*(1-abs(x+30)/7));v.box(x,h-1,23,x,h,25,TEAL);v.set(x,h+1,25,IVORY)
    for x in (-36,-24):
        v.line((x,15,23),(x,24,25),IVORY,1);v.box(x-1,23,24,x+1,24,25,COPPER)
    v.box(-34,15,17,-32,15,18,WOOD);v.set(-33,16,17,LEAF2)
    v.goal('High western herbal specimen desk',-31,15,17)
    for z in range(12,25):
        h=29+round(7*(1-abs(z-18)/6));v.box(33,h-1,z,35,h,z,IVORY);v.set(35,h+1,z,GOLD if z%3==0 else TEAL)
    for z in (12,24):v.line((33,22,z),(35,29,z),LOG,1)
    v.box(31,22,18,32,22,20,WOOD);v.set(31,23,19,BOOK)
    v.goal('High eastern seed ritual catalogue',30,22,17)

def jadefall(v):
    # The broken rear shrine gains a layered monumental jade lintel and
    # asymmetric weathered mask relief, set into actual existing columns.
    for x in range(-12,13):
        h=12+round(6*(1-abs(x)/12))
        if x not in (-6,-5,7,8):v.box(x,h-2,36,x,h,38,CUT);v.set(x,h+1,38,TEAL)
    for x in (-11,11):v.line((x,4,36),(x,13,39),COLUMN,1)
    v.box(-5,12,38,5,15,39,SLATE);v.box(-4,13,39,-2,14,39,GOLD);v.box(2,13,39,4,14,39,GOLD)
    v.box(-1,11,39,1,14,39,CUT)
    # The eastern archaeological chamber opens a distinct secondary
    # recording niche with an irregular stepped crown instead of flat ruin.
    for z in range(20,29):
        h=9+round(5*(1-abs(z-24)/4));v.box(38,h-1,z,40,h,z,TEAL)
    for z in (20,28):pillar(v,39,z,1,9,COLUMN,COPPER)
    v.box(38,0,23,39,0,25,CUT);pillar(v,39,24,1,13,COLUMN,COPPER)
    v.box(36,1,21,36,3,26,BOOK);v.box(33,1,23,35,1,24,WOOD);v.set(34,2,23,LANTERN)
    v.goal('East ruined stone inscription registry',32,1,23)
    v.box(-41,1,5,-39,1,6,WOOD);v.set(-40,2,5,AMETHYST)
    v.box(-42,0,5,-38,0,7,CUT);v.box(-41,1,7,-38,3,8,AIR)
    v.goal('West weaver ruin artefact sorting bay',-40,1,7)

def moonmoth(v):
    # A sweeping stained-glass moth-wing arch above the herbarium, not
    # another identical dome. Multiple distinct curved wing panels root
    # into the existing surrounding shelter and retain productive beds.
    for side in (-1,1):
        cx=-25;cz=-13
        for i in range(10):
            x=cx+side*i;z=cz-5+round(3*math.sin(math.pi*i/9));y=9+round(9*math.sin(math.pi*i/12))
            v.box(x-1,y-1,z-1,x+1,y,z+1,IVORY)
            if i%2==0:v.box(x,y+1,z,x,y+2,z+1,'pink_stained_glass')
            if i%4==0:v.line((x,7,z+1),(x,y,z),COLUMN,1)
        v.line((cx,8,cz-5),(cx+side*6,15,cz-2),COPPER,1)
    v.box(-26,1,-12,-25,1,-10,WOOD);v.set(-26,2,-11,BOOK)
    v.goal('West moth cultivation and silk ledger table',-24,1,-12)
    # Eastern upper nursery gains a distinctive arch canopy around the
    # original cocoon chamber, plus a raised keeper examination station.
    for z in (2,12):
        for x in range(12,22):
            h=11+round(7*(1-abs(x-16.5)/4.5));v.box(x,h-1,z,x,h,z,IVORY);v.set(x,h+1,z,PURPLE)
    for x in (12,21):v.line((x,9,12),(x,15,14),COLUMN,1)
    v.box(13,8,7,14,8,9,WOOD);v.set(14,9,8,AMETHYST)
    v.goal('East cocoon silk examination station',15,8,8)
