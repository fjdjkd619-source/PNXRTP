"""P95: fungal canopy streets, ornate howdah galleries, elevated petal chambers."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
STEM='mushroom_stem';CAP='red_mushroom_block';BROWN='brown_mushroom_block';PINK='pink_terracotta';PETAL='pink_stained_glass';JADE='oxidized_copper'

def mycelial(v):
    p=protected_routes(v)
    # Two distinct airborne fungal craft studios suspended below the
    # giant mushroom canopy. Their curving organic stalk supports and
    # scalloped roofs give the settlement a layered real city skyline.
    for cx,cz,deck,r,h in ((-13,19,17,5,27),(13,23,19,6,30)):
        for y in range(1,deck):
            x=cx+round(2*math.sin(y*math.pi/deck));z=cz-round(2*math.sin(y*math.pi/deck))
            v.disk(x,z,y,y,2,STEM)
        v.octagon(cx,cz,deck,deck,r,WOOD);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            pillar(v,x,z,deck+1,deck+6,STEM,AMETHYST)
            if t%90==0:v.box(x-1,deck+3,z-1,x+1,deck+4,z+1,'magenta_stained_glass')
        for y in range(deck+7,h+1):
            rr=max(1,round((r+1)*math.sqrt(max(.035,1-((y-deck-7)/(h-deck-6))**2))))
            v.disk(cx,cz,y,y,rr,CAP if cx<0 else BROWN,max(1,rr-2))
            if y%3==0:
                for x,z in circle_points(cx,cz,max(1,rr-1))[::4]:v.set(x,y,z,STEM)
        v.column(cx,cz,deck+6,h+1,STEM)
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West canopy spore-dye atelier' if cx<0 else 'East hanging botanical seed exchange',cx,deck+1,cz)
    # Genuine curved branch street from the original lantern library,
    # visually supported by organic curved braces and fungal lamps.
    for x in range(-13,14):
        y=17+round((x+13)*2/26);z=19+round((x+13)*4/26)-round(5*(1-(x/13)**2))
        v.box(x,y,z-2,x,y,z+2,WOOD);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,STEM)
            if x%3==0:
                v.line((x,y-8,z+dz),(x,y,z+dz),STEM,1)
                v.column(x,z+dz,y+2,y+5,LOG);v.set(x,y+6,z+dz,LIGHT)
        if x%3==0:v.disk(x,z,y+6,y+6,2,BROWN if x>0 else CAP)
    v.goal('Hanging fungal branch street',0,19,16)
    for cx,cz,deck in ((-13,19,17),(13,23,19)):
        ex,ez=supported_spiral(v,cx,cz,0,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    restore(v,p)

def elephant(v):
    p=protected_routes(v)
    # The ceremonial howdah gains two architecturally unique, occupied
    # side loggias. Broad projecting ribbed balconies and varied carved
    # canopy profiles stand away from the animal's silhouette to frame
    # it rather than replace the sculptural head, legs, and body.
    for cx,cz,r,high in ((-12,7,5,58),(12,-7,5,61)):
        v.octagon(cx,cz,44,44,r,CUT);v.octagon(cx,cz,45,51,r-1,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,39,z),(x,44,z),COLUMN,1)
            pillar(v,x,z,45,52,COLUMN,GOLD)
            if t%90==0:v.box(x-1,47,z-1,x+1,49,z+1,TEAL)
        for z in (cz-5,cz+5):arch(v,cx,45,z,4,7,1,IVORY,GOLD)
        for y in range(53,high+1):
            rr=max(1,round(r*((high+1-y)/(high-52))**(.55 if cx<0 else 1.2)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else BRICK,max(1,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,CUT,rr)
        v.column(cx,cz,52,high+1,COLUMN)
        v.box(cx-2,45,cz-2,cx+2,45,cz-1,WOOD);v.set(cx,46,cz-2,BOOK)
        v.box(min(cx,0),44,cz-1,max(cx,0),44,cz+1,CUT)
        v.box(min(cx,0),45,cz-1,max(cx,0),48,cz+1,AIR)
        v.goal('West royal musicians saddle loggia' if cx<0 else 'East ivory royal viewing loggia',cx,45,cz)
    # Distinct large jewelry on the elephant's forehead and articulated
    # sculptural harness. Use deep gemstone sockets and gilded eyebrows,
    # never change the silhouette of the tusks or carve the trunk.
    for y in range(32,44):
        for x in range(-6,7):
            if x*x+(y-38)**2<=36:
                z=-32+round((y-38)**2/20)
                v.box(x,y,z-1,x,y,z,GOLD if x*x+(y-38)**2>21 else TEAL)
                if abs(x)+abs(y-38)<4:v.set(x,y,z-2,AMETHYST)
    for side in (-1,1):
        for i in range(12):
            x=side*(10+i);y=38-round(5*(i/11)**2);z=-32+round(i*.85)
            v.line((x,y,z),(x,y-2,z),GOLD,1)
            if i%3==0:v.box(x-1,y-4,z-1,x+1,y-3,z+1,BRICK)
        for x in (side*14,side*18):
            v.line((x,33,-26),(x,24,-19),GOLD,1)
    restore(v,p)

def lotus(v):
    p=protected_routes(v)
    # Secondary petal-shaped garden chambers at two unequal heights;
    # their curled balconies and slender luminous ribs grow from the
    # original lotus instead of obscuring its great pink petals.
    for cx,cz,deck,r,h in ((-15,-10,19,5,32),(15,10,20,5,35)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+5,r-2,AIR)
        for t in range(0,360,60):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,deck-10,z),(x,deck,z),JADE,1)
            pillar(v,x,z,deck+1,deck+5,COLUMN,JADE)
        for i in range(8):
            a=i*math.tau/8
            for y in range(deck+6,h+1):
                t=(y-deck-6)/(h-deck-5);rr=max(1,round(r*(1-t)))
                x=cx+round(rr*math.cos(a));z=cz+round(rr*math.sin(a))
                v.box(x-1,y,z-1,x+1,y,z+1,PETAL if i%2 else PINK)
                if y%3==0:v.set(x,y,z,GOLD)
        v.column(cx,cz,deck+6,h+1,JADE)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West petal seed-meditation balcony' if cx<0 else 'East petal water-song observatory',cx,deck+1,cz)
        # Radial real curved walkway from the original shrine upper level.
        for i in range(16):
            t=i/15;x=round(cx*t);z=round(cz*t);y=22+round((deck-22)*t)
            v.box(x-1,y,z-1,x+1,y,z+1,CUT);v.box(x-1,y+1,z-1,x+1,y+3,z+1,AIR)
            for dz in (-2,2):
                v.set(x,y+1,z+dz,IVORY)
                if i%4==0:
                    v.line((x,y-6,z+dz),(x,y,z+dz),JADE,1)
                    pillar(v,x,z+dz,y+2,y+5,COLUMN,JADE)
            if i%3==0:v.disk(x,z,y+6,y+6,2,PETAL)
    restore(v,p)
