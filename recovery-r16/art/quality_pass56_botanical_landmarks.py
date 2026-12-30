"""P56: expressive botanical landmark fronts and genuinely inhabited garden rooms."""
from architecture import *
from architecture_study03 import supported_stair

def roseglass(v):
    # Conservatory's previously modest facade becomes a substantial rose
    # portal: two unequal flared glazed lobes, carved stone petals and
    # deep outer pilasters, structurally attached to the existing front.
    for x in (-10,10):
        pillar(v,x,-5,1,16,COLUMN,IVORY)
        v.box(x-2,1,-6,x+2,2,-3,CUT)
        v.box(x-2,7,-6,x+2,8,-3,'pink_terracotta')
        v.box(x-2,14,-6,x+2,15,-3,IVORY)
    for x in range(-10,11):
        y=15+round(5*(1-abs(x)/10))
        v.box(x,y-2,-6,x,y,-3,'pink_stained_glass')
        v.set(x,y+1,-3,IVORY if x%2 else GOLD)
    for cx,cy,r in ((-7,18,3),(7,18,3),(0,21,4)):
        for dx in range(-r,r+1):
            for dy in range(-r,r+1):
                d=dx*dx+dy*dy
                if d<=r*r:v.box(cx+dx,cy+dy,-5,cx+dx,cy+dy,-3,IVORY if d>(r-1)**2 else 'pink_stained_glass')
    v.box(-2,1,-6,2,5,-3,AIR)
    # Existing gallery opens into a small asymmetric herbarium balcony
    # with a curved glazed front. Its dry floor joins the original loft.
    v.box(6,9,-11,11,9,-3,CUT);v.box(6,10,-10,11,12,-4,AIR)
    for x in (6,11):
        v.line((x,4,-6),(x,9,-4),IVORY,1);pillar(v,x,-3,10,14,COLUMN,IVORY)
    for x in range(6,12):
        y=15+round(3*(1-abs(x-8.5)/3));v.box(x,y-1,-5,x,y,-3,'pink_stained_glass')
    v.box(8,10,-5,10,10,-4,WOOD);v.set(9,11,-4,LEAF2)
    v.box(8,9,-11,10,9,-9,CUT);v.box(8,10,-11,10,12,-9,AIR)
    v.goal('upper rose herbarium transparent propagation balcony',8,10,-7)
    # Ground pharmacy enclosure and specimen screens remain distinct from
    # the nearby patient ward's private sleeping alcoves.
    v.box(-27,1,10,-25,1,12,WOOD);v.set(-26,2,11,LEAF2)
    v.goal('west pharmacy preparation bay',-24,1,10)
    for z in range(0,-10,-1):
        y=-z;v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,9,-13,2,9,-9,CUT);v.box(-2,10,-13,2,12,-9,AIR)
    v.set(0,10,-10,'chest')

def nacre(v):
    # Front broad white porch becomes a deep framed botanical gateway:
    # triple arched window ribs, an open round central crest and unequal
    # copper finials atop existing structural entrance masonry.
    for x in (-8,8):
        pillar(v,x,29,1,16,COLUMN,TEAL)
        v.box(x-2,5,28,x+2,6,30,IVORY)
        v.box(x-2,13,28,x+2,14,30,COPPER)
        for z in (28,30):v.box(x-1,8,z,x+1,12,z,CYAN)
        finial(v,x,29,17,TEAL)
    for x in range(-9,10):
        y=17+round(6*(1-abs(x)/9));v.box(x,y-2,28,x,y,30,TEAL)
        v.set(x,y+1,30,GOLD if x%3==0 else IVORY)
    for dx in range(-4,5):
        for dy in range(-4,5):
            if 9<=dx*dx+dy*dy<=16:v.set(dx,21+dy,30,COPPER)
    v.box(-2,1,28,2,7,30,AIR)
    # Seed turret receives a new upper balcony section with a second
    # independent specimen room inside its existing roof. Stair starts on
    # the exact upper research deck; no lower irrigation changes.
    v.octagon(34,12,12,12,4,CUT);v.octagon(34,12,13,14,4,AIR)
    supported_stair(v,32,14,32,10,8,12,1,IVORY)
    v.box(32,12,10,33,12,10,CUT);v.box(32,13,10,33,15,10,AIR)
    v.box(36,13,13,37,13,14,WOOD);v.set(36,14,13,LEAF2)
    v.goal('seed turret elevated orchid propagation room',35,13,12)
    # Left porch distinct asymmetrical sculpted floral window and low
    # plant display in an existing dry sheltered space.
    for z in (14,24):
        v.box(-37,5,z-1,-36,8,z+1,ICE);v.box(-38,4,z-2,-36,4,z+2,COPPER)
    v.box(-34,1,19,-32,1,20,WOOD);v.set(-33,2,19,FLOWER)
    v.goal('west porch orchid display bench',-31,1,19)

def petalmoon(v):
    # West covered tea terrace becomes distinctive moon-gate architecture,
    # with a genuinely projecting crescent balcony roof over its open porch.
    v.box(-28,0,-3,-26,0,5,CUT)
    for z in (-3,5):
        pillar(v,-28,z,1,8,LOG,IVORY);v.box(-29,7,z-1,-27,8,z+1,WOOD)
    for z in range(-4,7):
        y=9+round(4*(1-abs(z-1)/5));v.box(-29,y-1,z,-25,y,z,'cherry_planks')
        v.set(-29,y+1,z,IVORY)
    for dy in range(-3,4):
        for dz in range(-3,4):
            if 5<=dy*dy+dz*dz<=10:v.set(-28,5+dy,1+dz,IVORY)
    v.box(-27,1,-1,-25,4,3,AIR)
    v.box(-23,1,-3,-20,1,-2,WOOD);v.set(-22,2,-3,LEAF2)
    v.goal('western crescent tea viewing porch',-24,1,1)
    # East guest balcony's open face gains a visibly unequal upper
    # pavilion, a real second-level reading room set into the hillside.
    v.box(21,8,-12,26,8,-5,WOOD);v.box(21,9,-12,26,10,-5,AIR)
    supported_stair(v,25,-5,25,-9,4,8,1,WOOD)
    v.box(24,8,-9,25,8,-9,WOOD);v.box(24,9,-9,25,11,-9,AIR)
    v.box(21,9,-12,22,9,-10,WOOD);v.set(22,10,-11,BOOK)
    for z in (-11,-6):v.box(26,9,z-1,26,10,z+1,GLASS)
    v.box(26,9,-8,27,9,-8,WOOD)
    v.goal('east moon balcony upper reading alcove',23,9,-7)

def starvine(v):
    # The formerly stocky manor becomes a vertical multi-layered fantasy
    # silhouette: an expressive front loggia with winglike trellis arches,
    # and two unequal corner wind-stations anchored to the manor walls.
    v.box(-10,8,10,10,8,13,CUT)
    for x in (-9,-3,3,9):
        pillar(v,x,13,9,20,COLUMN,TEAL)
        v.box(x-1,13,12,x+1,14,14,IVORY)
    for x in (-6,0,6):arch(v,x,9,13,3,10,1,IVORY,PURPLE)
    for x in range(-11,12):
        y=21+round(6*(1-abs(x)/11));v.box(x,y-1,12,x,y,14,TEAL)
        v.set(x,y+1,14,GOLD if x%3==0 else IVORY)
    for x,z,h,r,mat in ((-8,-10,39,3,TEAL),(8,-10,34,2,PURPLE)):
        v.box(x-2,20,z-2,x+2,21,z+2,CUT)
        v.octagon(x,z,22,h-5,r,IVORY,max(0,r-2))
        for z0 in (z-r,z+r):v.box(x-1,h-10,z0,x+1,h-6,z0,CYAN)
        for k in range(6):v.octagon(x,z,h-4+k,h-4+k,max(1,r-k//2),mat)
        v.set(x,h+2,z,GOLD)
    v.box(-3,9,11,3,14,14,AIR)
    # The lower manor receives a separate actual upper craft gallery
    # underneath the crown; old upper wind-ledge stair is untouched.
    v.box(-8,14,-9,8,14,-3,CUT);v.box(-8,15,-9,8,18,-3,AIR)
    supported_stair(v,-7,-3,-7,-9,8,14,1,CUT)
    v.box(-7,14,-9,-6,14,-9,CUT);v.box(-7,15,-9,-6,17,-9,AIR)
    v.box(4,15,-8,7,15,-6,WOOD);v.set(5,16,-7,BOOK)
    v.box(6,15,-5,7,17,-4,BOOK)
    v.goal('central manor upper vine charter room',0,15,-6)
    # West tasting loft receives a deep projecting vineyard-facing bay.
    for z in (8,13):
        v.box(-44,7,z-2,-43,7,z+2,IVORY);pillar(v,-43,z,8,12,COLUMN,TEAL)
        v.box(-44,9,z-1,-44,11,z+1,PURPLE);v.box(-44,12,z-2,-43,12,z+2,COPPER)
    v.goal('west tasting loft vine balcony',-40,7,10)
    supported_stair(v,0,20,0,4,8,24,3,WOOD)
    v.box(-1,24,3,1,24,5,WOOD);v.box(-1,25,3,1,28,5,AIR)
    supported_stair(v,0,20,0,4,8,24,3,WOOD)
