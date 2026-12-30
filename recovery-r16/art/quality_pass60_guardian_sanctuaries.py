"""P60: guardian monuments with sculpted profiles and distinct sacred chambers."""
from architecture import *
from architecture_study03 import supported_stair

def dragon(v):
    # The sentry plazas gain opposite vaulted side sanctuaries beneath
    # the giant wings, with forceful asymmetric rooflines and deep arcades.
    for side in (-1,1):
        cx=side*57
        v.box(cx-9,0,-13,cx+9,0,-4,CUT)
        for x in (cx-8,cx,cx+8):
            for z in (-12,-5):
                if x!=cx or z!=-5:pillar(v,x,z,1,10,COLUMN,COPPER)
        for x in range(cx-10,cx+11):
            h=11+round((5 if side<0 else 8)*(1-abs(x-cx)/10))
            v.box(x,h-1,-14,x,h,-4,SLATE);v.set(x,h+1,-14,GOLD if x%3==0 else COPPER)
        v.box(cx-6,1,-11,cx-3,1,-9,WOOD);v.set(cx-4,2,-10,BOOK if side<0 else AMETHYST)
        v.box(cx+5,1,-11,cx+6,3,-8,BOOK if side<0 else COPPER)
        v.box(cx-3,0,-5,cx+3,0,1,CUT);v.box(cx-3,1,-5,cx+3,3,1,AIR)
        v.goal('West wing oathkeepers records' if side<0 else 'East wing dragon-scale reliquary',cx,1,-8)
    # Front gatehouses now bear upright, raked dragon-wing porticos.
    for side in (-1,1):
        cx=side*33
        for x in (cx-6,cx+6):
            v.line((x,4,36),(x,16,40),CUT,1);v.line((x,16,40),(x,23,36),COPPER,1)
        for x in range(cx-6,cx+7):
            yy=19+round(5*(1-abs(x-cx)/6));v.box(x,yy-1,36,x,yy,40,COPPER)
            v.set(x,yy+1,40,GOLD)

def warden(v):
    # Giant's worn stone head, sculpted brow, cheek bones and distinct
    # helmet crest, all within original proportions. Never enlarge the head
    # to a generic tower, and leave the crown original profile untouched.
    for side in (-1,1):
        v.box(side*3,45,7,side*7,48,8,SLATE)
        v.box(side*3,46,8,side*6,47,9,AMETHYST)
        v.line((side*8,49,6),(side*3,48,9),IVORY,1)
        v.line((side*8,44,6),(side*6,41,9),IVORY,1)
        for y in (35,38):
            v.line((side*12,y,2),(side*22,y,-3),CUT,1)
            v.box(side*15-1,y,1,side*15+1,y+1,3,AMETHYST)
    v.box(-2,42,8,2,46,9,IVORY);v.box(-4,40,8,4,41,9,SLATE)
    # Shoulder reliquary now has a rear ceremonial stained stone recess.
    v.box(-3,25,-12,3,25,-11,WOOD);v.set(0,26,-11,BOOK)
    v.goal('Shoulder reliquary rear prayer bench',0,25,-8)
    # Knee restoration workshop expands its actual work surfaces and
    # has a contrasting broken plinth on the east exterior armor.
    v.box(21,1,13,24,1,15,WOOD);v.set(22,2,14,COPPER)
    v.goal('Mason knee carving bench',19,1,14)
    for z in range(13,23):
        y=9+round(4*(1-abs(z-18)/5));v.box(28,y-1,z,31,y,z,IVORY)
        if z%3==0:v.set(31,y+1,z,SLATE)

def starfall(v):
    # West shrine roof and eastern stellar tower are no longer near-
    # monochrome: faceted crystal roof ribs curve into carved masonry.
    for x in range(-30,-16):
        h=12+round(7*(1-((x+23.5)/7)**2))
        v.box(x,h-1,8,x,h,10,IVORY);v.set(x,h+1,10,AMETHYST)
    for x in (-29,-18):pillar(v,x,10,1,10,COLUMN,COPPER)
    for z in (4,8):v.line((28,20,z),(32,26,z),COLUMN,1);v.box(31,25,z-1,33,26,z+1,AMETHYST)
    for z in range(4,9):
        yy=26+round(5*(1-abs(z-6)/2));v.box(26,yy-1,z,33,yy,z,COPPER)
        v.set(33,yy+1,z,LIGHT)
        if z==6:v.box(26,yy-3,z,27,yy,z,COPPER)
    # Shrine library and upper lookout chart set beside original aisles.
    v.box(-27,1,-4,-25,1,-3,WOOD);v.set(-26,2,-4,AMETHYST)
    v.goal('West meteor fragment study bench',-23,1,-3)
    v.box(10,13,3,12,13,3,WOOD);v.set(11,14,3,LIGHT)
    v.goal('Upper celestial measurement station',13,13,5)

def falcon(v):
    # The otherwise opaque mesa's outer side faces gain dramatic, tiered
    # exposed rock reliefs and dry niche loggias. Each is integrated into
    # the existing temple's artisan sanctuary, not a gratuitous new tower.
    for side in (-1,1):
        cx=side*24
        for z in range(-20,-6):
            x=cx+side*7
            h=17+round(5*(1-abs(z+13)/7))
            v.box(x-side,h-2,z,x+side*3,h,z,IVORY)
            v.set(x+side*3,h+1,z,TEAL if z%3 else COPPER)
        for z in (-18,-8):
            x=cx+side*8;pillar(v,x,z,8,17,COLUMN,COPPER)
            v.box(x-1,16,z-1,x+1,17,z+1,IVORY)
        v.box(cx+side*4,7,-17,cx+side*8,7,-10,CUT)
        v.box(cx+side*5,8,-17,cx+side*8,11,-10,AIR)
        v.box(cx+side*5,8,-17,cx+side*7,8,-16,WOOD);v.set(cx+side*6,9,-16,LANTERN)
        v.goal('West rock-cut falcon archive side apse' if side<0 else 'East rock-cut workshop relief niche',cx+side*6,8,-13)
    # Rear mesa is given three monumental, differing sculpted sandstone
    # relief fins around the central apex instead of flat ochre elevation.
    for cx,h,r in ((-15,25,5),(0,31,7),(15,27,6)):
        for i in range(-r,r+1):
            x=cx+i;z=-43+round((i/r)**2*3);yy=h-abs(i)//2
            v.box(x,yy-9,z,x,yy,z,CUT)
            v.box(x,yy,z-1,x,yy+1,z+1,COPPER)
            if i%3==0:v.box(x,yy-6,z-1,x,yy-3,z-1,TEAL)
