"""P58: public celestial galleries, acoustical terraces and sky monastery wing."""
from architecture import *
from architecture_study03 import supported_stair

def orrery(v):
    # Rear astronomers' academy makes a curved, inhabitable public arcade
    # on the largely empty stone foundation. Central apparatus stays intact.
    for side in (-1,1):
        pts=[]
        for i in range(13):
            x=side*(15+3*i);z=-41-round(11*math.sin(math.pi*i/12));pts.append((x,z))
        for (x,z),(xx,zz) in zip(pts,pts[1:]):
            v.line((x,0,z),(xx,0,zz),IVORY,2)
            v.line((x,8,z),(xx,8,zz),COPPER,2)
            v.line((x,9,z),(xx,9,zz),SLATE,1)
        for x,z in pts[::2]:
            pillar(v,x,z,1,8,COLUMN,COPPER)
            v.box(x-1,8,z-1,x+1,10,z+1,IVORY);v.set(x,11,z,GOLD)
        for x,z in pts[1:-1:3]:
            v.box(x-1,1,z-1,x+1,1,z,WOOD);v.set(x,2,z-1,LANTERN)
    # Two distinct calibration stations in the rear garden. Real clear
    # working floor and shelves, not a hollow ornamental pavilion.
    for cx,c in ((-17,AMETHYST),(17,TEAL)):
        v.octagon(cx,-34,0,0,7,CUT)
        for x,z in ((cx-5,-38),(cx+5,-38),(cx-5,-29),(cx+5,-29)):pillar(v,x,z,1,8,COLUMN,GOLD)
        for x in range(cx-6,cx+7):
            h=9+round(4*(1-abs(x-cx)/6));v.box(x,h-1,-40,x,h,-28,COPPER)
        v.box(cx-3,1,-37,cx+3,1,-35,WOOD);v.set(cx,2,-36,c)
        v.box(cx+4,1,-38,cx+4,3,-32,BOOK)
        v.goal('West public star catalogue' if cx<0 else 'East brass instrument calibration',cx,1,-32)

def hourglass(v):
    # A dramatic pair of differently articulated outer tower attachments,
    # with seasonal stained-glass bows and deep corbel-carrying arches.
    for side in (-1,1):
        x=side*67
        for z in (-18,18):
            # load transfers from each corner rib to the gallery roof;
            # curved diagonal buttress rather than repeated horizontal bands.
            for i in range(18):
                y=5+4*i
                xx=side*(71-round(8*i/17));zz=z+round(3*math.sin(i*math.pi/17))
                v.box(xx-1,y,zz-1,xx+1,y+4,zz+1,COLUMN)
                if i%4==0:v.box(xx-2,y,zz-2,xx+2,y,zz+2,COPPER)
            v.line((side*64,73,z),(side*63,78,z),CUT,1)
        # External lower side chapel roof with carved arch and varied crest.
        for z in range(-10,11):
            y=15+round((5 if side<0 else 8)*(1-(z/10)**2))
            v.box(min(x,side*71),y-1,z,max(x,side*71),y,z,TEAL if side<0 else COPPER)
            v.set(side*71,y+1,z,IVORY)
        v.box(min(side*66,side*70),0,-10,max(side*66,side*70),0,10,CUT)
        for z in (-10,10):pillar(v,side*70,z,1,15,COLUMN,COPPER)
        v.box(min(side*67,side*69),1,-7,max(side*67,side*69),1,-5,WOOD)
        v.set(side*68,2,-6,BOOK if side<0 else AMETHYST)
        v.box(min(side*64,side*69),0,3,max(side*64,side*69),0,6,CUT)
        v.box(min(side*64,side*69),1,3,max(side*64,side*69),3,6,AIR)
        v.goal('West seasonal botany alcove' if side<0 else 'East season chronometry alcove',side*68,1,3)

def zephyra(v):
    # Behind the harp, curved scorekeeper wings accentuate the towering
    # soundboard but remain lower than the monumental instrument itself.
    for side in (-1,1):
        for i in range(12):
            x=side*(9+i); z=-14+round(5*(i/11)**2)
            y=6+round(9*math.sin(i*math.pi/15))
            v.box(x-1,0,z-1,x+1,0,z+1,CUT)
            v.box(x-1,y-1,z-1,x+1,y,z+1,TEAL if side<0 else COPPER)
            if i%3==0:
                pillar(v,x,z,1,y,COLUMN,IVORY)
                v.box(x-1,y,z-1,x+1,y,z+1,CUT);v.set(x,y+1,z,GOLD)
        # sheltered floor extends the narrow archive toward the side pavilion.
        cx=side*13
        v.box(cx-3,0,-12,cx+3,0,-6,IVORY)
        v.box(cx-3,1,-11,cx-3,3,-9,BOOK)
        v.box(cx+1,1,-10,cx+2,1,-8,WOOD);v.set(cx+1,2,-9,AMETHYST)
        v.box(min(0,cx),0,-7,max(0,cx),0,-5,CUT)
        v.box(min(0,cx),1,-7,max(0,cx),3,-5,AIR)
        v.goal('West choir score reading wing' if side<0 else 'East string tuning wing',cx,1,-7)

def zephyrglass(v):
    # Main suspended library acquires a ceremonial double-ribbed gable
    # and attached recessed glazed apse: a monastic facade instead of a box.
    for x in (-11,11):
        v.line((x,19,-13),(x,30,-15),IVORY,1)
        v.line((x,30,-15),(x,34,-13),TEAL,1)
    for x in range(-11,12):
        y=33+round(7*(1-abs(x)/11));v.box(x,y-1,-14,x,y,-12,IVORY)
        v.box(x,y+1,-13,x,y+1,-12,TEAL)
    for x in range(-5,6):
        for y in range(29,38):
            q=x*x+(y-33)**2
            if q<=17:v.set(x,y,-13,ICE if q<10 else GOLD)
    # Open west terrace cloister with strongly projecting canopy over
    # the existing orchard path. Furnish with herb and books: distinct uses.
    for x in (-36,-30):
        for z in (-3,1):pillar(v,x,z,25,30,COLUMN,COPPER)
    for z in range(-3,2):
        y=32+round(3*(1-abs(z+1)/2));v.box(-37,y,z,-29,y,z,TEAL)
    v.box(-36,25,-2,-35,25,-1,GARDEN);v.set(-36,26,-2,LEAF2)
    v.goal('Orchard herb teaching cloister',-34,25,2)
    # Eastern star gallery has the third island's entirely different
    # cantilevered crescent visor, supported by the balcony's stone rib.
    for i in range(9):
        x=33+i;z=9-round(3*math.sin(math.pi*i/8));y=39+round(4*math.sin(math.pi*i/8))
        v.box(x-1,y-1,z-1,x,y,z+1,COPPER)
        if i%4==0:v.line((x-1,37,11),(x-1,y,z),COLUMN,1)
    v.box(39,42,8,39,44,8,GOLD)
    v.set(39,32,9,BOOK)
    v.goal('Eastern crescent star gallery',35,31,8)
