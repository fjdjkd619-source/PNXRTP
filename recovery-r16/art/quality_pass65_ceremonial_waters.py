"""P65: ceremonial water courts, monumental rear elevations and inhabited galleries."""
from architecture import *
from architecture_study03 import supported_stair

def mirrorwater(v):
    # The west library/abbot's rear elevation gains a genuine high
    # curved stained glass cloister, built off its existing floor and roof
    # supports. It now contrasts the eastern circular chapter house.
    v.box(-33,0,-38,-14,0,-34,CUT)
    for x in (-32,-26,-20,-14):
        pillar(v,x,-38,1,16,COLUMN,TEAL)
        v.line((x,13,-38),(x,20,-34),IVORY,1)
    for x in range(-33,-13):
        h=17+round(7*(1-abs(x+23.5)/10));v.box(x,h-2,-39,x,h,-34,TEAL);v.set(x,h+1,-39,GOLD)
    v.box(-32,1,-37,-29,1,-36,WOOD);v.set(-30,2,-37,BOOK)
    v.box(-24,0,-36,-21,0,-31,CUT);v.box(-24,1,-36,-21,4,-31,AIR)
    v.goal('West rear cloister manuscript consultation',-24,1,-37)
    # East chapter chapel has a more dynamic ribbed roof, with raised
    # curving canopy support and a new vestibule instrument station.
    for z in range(-37,-26):
        yy=20+round(7*(1-abs(z+32)/5));v.box(42,yy-1,z,45,yy,z,COPPER);v.set(45,yy+1,z,IVORY)
    for z in (-37,-27):v.line((42,2,z),(45,19,z),COLUMN,1)
    v.box(39,1,-35,40,1,-33,WOOD);v.set(39,2,-34,AMETHYST)
    v.goal('East upper chapter star-record station',38,1,-34)

def lapis(v):
    # The highest palace's rear has two tall contrasting gate arches
    # framed as relief and three-dimensional recessed upper windows.
    # The shallow native z envelope is retained exactly.
    for cx,m in ((-7,TEAL),(7,BLUE)):
        for x in (cx-4,cx+4):
            v.line((x,25,-33),(x,43,-34),COLUMN,1)
            v.box(x-1,39,-35,x+1,40,-33,IVORY)
        for x in range(cx-4,cx+5):
            y=41+round((5 if cx<0 else 8)*(1-abs(x-cx)/4));v.box(x,y-1,-35,x,y,-33,m);v.set(x,y+1,-35,GOLD)
        v.box(cx-2,34,-34,cx+2,38,-33,ICE);v.box(cx-3,33,-35,cx+3,33,-33,COPPER)
    # Regental reception now has a raised rear map gallery with a genuine
    # interior stair, independent of the lower terrace and all pools.
    v.box(-8,31,-31,8,31,-24,CUT);v.box(-8,32,-31,8,36,-24,AIR)
    supported_stair(v,-6,-22,-6,-29,24,31,1,CUT)
    v.box(-6,31,-30,-4,31,-29,CUT);v.box(-6,32,-30,-4,34,-29,AIR)
    v.box(3,32,-30,6,32,-28,WOOD);v.set(4,33,-29,BOOK)
    v.box(6,32,-27,8,35,-25,BOOK)
    v.goal('Upper rear royal survey gallery',3,32,-26)
    # East botanical loggia gains a real elevated seating alcove on the
    # garden floor and a contrasting side canopy above the existing roots.
    for z in range(-31,-19):
        h=35+round(7*(1-abs(z+25.5)/6));v.box(35,h-1,z,38,h,z,TEAL);v.set(38,h+1,z,GOLD)
    for z in (-31,-20):v.line((35,25,z),(38,35,z),COLUMN,1)
    v.box(33,25,-22,35,25,-21,WOOD);v.set(34,26,-22,BOOK)
    v.goal('East upper botanical specimen seating',32,25,-23)

def sunscar(v):
    # The rear two terraces are now connected habitable sun-priest
    # galleries, with a large, deep carved relief along the otherwise
    # featureless rear face and structural arcades on the upper sanctuary.
    for cx in (-16,0,16):
        v.box(cx-5,13,-38,cx+5,13,-32,CUT)
        v.box(cx-4,14,-37,cx+4,20,-32,AIR)
        for x in (cx-5,cx+5):pillar(v,x,-39,14,24,COLUMN,TEAL)
        for x in range(cx-5,cx+6):
            h=23+round((5 if cx else 8)*(1-abs(x-cx)/5));v.box(x,h-1,-40,x,h,-38,IVORY);v.set(x,h+1,-40,GOLD)
        v.box(cx-2,18,-39,cx+2,21,-38,ICE)
        v.box(cx-3,14,-37,cx-1,14,-36,WOOD);v.set(cx-2,15,-37,BOOK)
    # A full rear arc corridor joining the priest gallery directly from
    # the intermediate terrace. No excavation outside the prior stone footprint.
    v.box(-25,13,-34,25,13,-31,CUT);v.box(-24,14,-34,24,17,-31,AIR)
    v.box(24,13,-31,25,13,1,CUT);v.box(24,14,-31,25,17,1,AIR)
    v.goal('Rear priest outer astronomical registry',16,14,-35)
    v.goal('Rear western ceremonial record wing',-16,14,-35)
    # Upper sanctuary rear receives a substantial monumental second sun
    v.box(-2,26,-38,2,47,-37,CUT)
    # crest, with pilasters at each side and a deeply carved arch shoulder.
    for x in (-13,13):v.line((x,26,-36),(x,44,-39),COLUMN,1);v.box(x-2,42,-40,x+2,43,-38,TEAL)
    for x in range(-13,14):
        h=43+round(6*(1-abs(x)/13));v.box(x,h-1,-40,x,h,-37,IVORY)
        v.set(x,h+1,-40,GOLD)
    for x in range(-5,6):
        for y in range(34,47):
            q=x*x+(y-40)**2
            if 17<=q<=29:v.set(x,y,-39,GOLD)
            elif q<16:v.set(x,y,-38,AMETHYST)
