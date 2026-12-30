"""P59: sculptural court architecture and inhabited performance wings."""
from architecture import *
from architecture_study03 import supported_stair

def peacock(v):
    # The pavilions become visually different: western crescent arcade
    # and eastern raised music dome with articulated roof ribs and clerestory.
    for i in range(13):
        x=-31+i;z=10+round(3*math.sin(math.pi*i/12));y=8+round(5*math.sin(math.pi*i/12))
        v.box(x-1,0,z-1,x+1,0,z+1,CUT);v.box(x-1,y-1,z-1,x+1,y,z+1,TEAL)
        if i%3==0:pillar(v,x,z,1,y,COLUMN,GOLD)
        v.set(x,y+1,z,IVORY)
    for i in range(7):
        x=21+round(9*math.cos(i*math.pi/6));z=-4+round(9*math.sin(i*math.pi/6))
        v.line((x,18,z),(20,28,-4),GOLD,1)
    for x in (13,24):
        v.box(x-2,7,6,x+2,12,8,PRISM);v.box(x-3,6,6,x+3,6,9,IVORY)
    # Functional diplomatic records and performers' rehearsal spaces.
    v.box(-30,1,-1,-27,1,1,WOOD);v.set(-29,2,0,BOOK)
    v.box(-30,1,3,-30,3,5,BOOK);v.goal('West court diplomatic records alcove',-27,1,3)
    v.box(21,1,9,25,1,9,WOOD);v.set(23,2,9,AMETHYST)
    v.box(21,1,6,25,1,6,CUT);v.goal('East musicians practice dais',23,2,6)

def carousel(v):
    # The festival stalls get distinct roof structures: puppet-maker
    #'s carved clock gable and musicians' raised double bell canopy.
    for cx,c in ((-26,AMETHYST),(26,COPPER)):
        for x in (cx-6,cx+6):pillar(v,x,-9,1,10,COLUMN,GOLD)
        for x in range(cx-6,cx+7):
            yy=10+round((5 if cx<0 else 8)*(1-abs(x-cx)/6))
            v.box(x,yy-1,-10,x,yy,-9,IVORY if cx<0 else COPPER)
        for x in range(cx-3,cx+4):
            for y in range(9,15):
                d=(x-cx)**2+(y-12)**2
                if d<=9:v.set(x,y,-9,c if d<5 else GOLD)
        if cx>0:
            for x in (cx-4,cx+4):
                v.box(x-1,12,-21,x+1,16,-19,LOG);v.box(x-2,17,-22,x+2,17,-18,COPPER);v.set(x,18,-20,GOLD)
        v.box(cx-4,1,-14,cx-3,1,-12,WOOD);v.set(cx-4,2,-13,BOOK if cx<0 else LANTERN)
        v.goal('West marionette display counter' if cx<0 else 'East festival sheet-music booth',cx-2,1,-13)
    # A sweeping fan of fabric-like gables over the public entrance,
    # supported on the existing outer ring, unlike the symmetrical roof.
    for x in (-5,5):pillar(v,x,22,1,10,LOG,GOLD)
    for x in range(-5,6):
        yy=10+round(6*(1-abs(x)/5));v.box(x,yy-1,21,x,yy,24,BRICK);v.set(x,yy+1,24,GOLD)
    for x in (-5,5):v.box(x-1,9,21,x+1,10,24,IVORY);v.set(x,8,23,LANTERN)

def theatre(v):
    # West costume guild gets a projecting, theatrical double arched face
    # and loft; front crown ornament is distinct from east royal tower.
    v.box(-34,0,2,-30,0,12,CUT)
    for z in (2,7,12):pillar(v,-33,z,1,10,COLUMN,COPPER)
    for z in range(2,13):
        h=10+round(5*(1-abs(z-7)/5));v.box(-34,h-1,z,-30,h,z,PURPLE);v.set(-34,h+1,z,GOLD)
    v.box(-32,3,3,-31,6,5,GLASS);v.box(-32,3,9,-31,6,11,GLASS)
    v.box(-30,1,6,-29,3,8,AIR);v.box(-33,1,6,-29,3,8,AIR)
    v.box(-32,1,3,-31,1,5,WOOD);v.set(-32,2,4,AMETHYST)
    v.goal('Costume guild display arcade',-32,1,7)
    # East tower crowns its royal box with a visible raised ceremonial
    # canopy and pendant buttresses; seating box is actually furnished.
    for z in (-5,5):
        v.line((25,18,z),(29,25,z),COLUMN,1);v.box(28,24,z-2,30,25,z+2,COPPER)
    for z in range(-5,6):
        h=26+round(5*(1-abs(z)/5));v.box(27,h-1,z,30,h,z,PURPLE)
    v.box(10,9,3,12,9,4,WOOD);v.set(11,10,3,LANTERN)
    v.goal('Royal box sheltered rear seat',13,9,3)

def crane(v):
    # The guesthouse roof becomes a carved feather pavilion facing the
    # pond. Contrasting deep arches support a real guest verandah.
    for z in (-1,5,11):pillar(v,-29,z,1,8,COLUMN,COPPER)
    for z in range(-3,14):
        h=9+round(5*(1-abs(z-5)/8));v.box(-30,h-1,z,-27,h,z,IVORY)
        v.set(-30,h+1,z,TEAL if z%3 else COPPER)
    v.box(-29,0,-1,-27,0,12,WOOD)
    v.box(-29,1,5,-25,3,8,AIR)
    v.box(-29,1,2,-28,1,3,WOOD);v.set(-29,2,2,LANTERN)
    v.goal('West hospice feather verandah',-28,1,6)
    # East aviary's open perch gallery receives slender roof pinions,
    # curved side crowns and a small observation seat set by the rail.
    for z in (4,14):
        v.line((24,16,z),(29,20,z),IVORY,1);v.line((29,20,z),(30,17,z),COPPER,1)
        v.box(29,17,z-1,30,18,z+1,GOLD)
    for z in range(4,15):
        y=18+round(4*(1-abs(z-9)/5));v.box(26,y-1,z,29,y,z,TEAL)
    v.box(24,7,8,24,7,10,WOOD);v.set(24,8,9,LANTERN)
    v.goal('East upper aviary observer alcove',23,7,9)
