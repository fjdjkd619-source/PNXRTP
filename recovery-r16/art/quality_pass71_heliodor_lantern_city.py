"""P71: real inhabited rear and upper districts of the Heliodor lantern citadel."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral

def heliodor(v):
    # Rear previously empty terrace becomes a dense lantern guild city,
    # two substantially different blocks with connected public lane,
    # deep projecting stone arches and real upper-level rooms.
    v.box(-22,0,-32,22,0,-23,CUT);v.box(-21,1,-32,21,3,-23,AIR)
    for side in (-1,1):
        cx=side*12
        v.box(cx-8,0,-28,cx+8,0,-17,CUT)
        v.box(cx-8,1,-28,cx+8,18,-17,IVORY)
        v.box(cx-7,1,-27,cx+7,17,-18,AIR)
        v.box(cx-3,1,-29,cx+3,7,-27,AIR)
        for z in (-27,-18):
            for x in (cx-7,cx,cx+7):pillar(v,x,z,1,19,COLUMN,TEAL if side<0 else COPPER)
        for x in (cx-5,cx+5):
            v.box(x-1,5,-29,x+1,9,-28,ICE)
            v.box(x-2,4,-30,x+2,4,-28,GOLD)
            v.box(x-2,10,-30,x+2,11,-28,CUT)
            v.box(x-1,13,-29,x+1,16,-28,'orange_stained_glass' if side<0 else CYAN)
            v.box(x-2,12,-30,x+2,12,-28,COPPER)
        # Asymmetrical roof forms: furnace workshop domed lantern crown,
        # east is tall pointed navigator's hall with articulated buttresses.
        if side<0:
            for yy in range(19,31):
                r=max(1,round(10*(1-(yy-19)/12)**.7))
                v.octagon(cx,-22,yy,yy,r,TEAL,max(0,r-2))
                if yy%3==0:v.octagon(cx,-22,yy,yy,r+1,COPPER,r)
            finial(v,cx,-22,31,GOLD)
        else:
            for x in range(cx-9,cx+10):
                yy=20+round(12*(1-abs(x-cx)/9))
                v.box(x,yy-2,-30,x,yy,-16,SLATE);v.set(x,yy+1,-30,GOLD)
            for x in (cx-7,cx+7):v.line((x,3,-29),(x,20,-32),IVORY,1)
        # Functional workshop floor and elevated artisan/navigator gallery.
        v.box(cx-6,9,-26,cx+6,9,-19,CUT);v.box(cx-6,10,-26,cx+6,16,-19,AIR)
        supported_stair(v,cx+5,-18,cx+5,-27,0,9,1,CUT)
        v.box(cx+4,9,-27,cx+6,9,-26,CUT);v.box(cx+4,10,-27,cx+6,12,-26,AIR)
        v.box(cx-5,10,-24,cx-3,10,-21,WOOD)
        for zz,mat in ((-24,'orange_stained_glass'),(-22,CYAN),(-21,AMETHYST)):
            v.set(cx-4,11,zz,mat if side<0 else BOOK)
        v.box(cx-5,1,-26,cx-2,1,-24,WOOD);v.set(cx-4,2,-25,COPPER if side<0 else AMETHYST)
        v.box(cx+3,1,-26,cx+5,4,-24,BOOK)
        v.goal('West rear glass furnace records workshop' if side<0 else 'East rear navigation public charter hall',cx,1,-23)
        v.goal('West raised lantern glazing gallery' if side<0 else 'East raised navigator route archive',cx,10,-23)
        supported_stair(v,cx+5,-18,cx+5,-27,0,9,1,CUT)
    v.box(-20,0,-31,20,0,-29,CUT);v.box(-20,1,-31,20,4,-29,AIR)
    # Two narrow outer lanes link new rear streets to existing ground halls.
    for side in (-1,1):
        x=side*22
        v.box(x-2,0,-29,x+2,0,-7,CUT);v.box(x-2,1,-29,x+2,3,-7,AIR)
        v.box(min(x,side*26),0,-5,max(x,side*26),0,-2,CUT)
        v.box(min(x,side*26),1,-5,max(x,side*26),3,-2,AIR)
    # An upper crosswalk further unites the atrium and new rear street.
    # Real corbels and open colonnaded galleries beneath the enormous
    # lantern, not isolated decorative bridges.
    for side in (-1,1):
        x=side*12
        v.box(x-2,14,-22,x+2,14,-9,CUT);v.box(x-2,15,-22,x+2,18,-9,AIR)
        for z in (-20,-16,-12):
            for xx in (x-2,x+2):v.line((xx,9,z),(xx,14,z),COLUMN,1)
            for xx in (x-2,x+2):pillar(v,xx,z,15,21,COLUMN,COPPER)
        v.box(x-3,22,-22,x+3,22,-9,TEAL if side<0 else SLATE)
        v.box(x-1,15,-23,x+1,15,-22,WOOD);v.set(x,16,-23,LIGHT)
        v.goal('Rear western suspended lantern walkway' if side<0 else 'Rear eastern suspended chart walkway',x,15,-18)
    # Both rear towers have a proper independently occupied intermediate
    # gallery rather than meaningless vertical tubes. Existing central
    # columns remain loadbearing and original roof shapes are preserved.
    for cx,r in ((-26,9),(26,11)):
        v.octagon(cx,-17,8,8,r-3,CUT)
        v.octagon(cx,-17,9,14,r-3,AIR)
        ex,ez=supported_spiral(v,cx,-17,0,8,3)
        v.box(ex,9,ez,ex,11,ez,AIR)
        v.box(cx-2,8,-19,cx+2,8,-16,CUT);v.box(cx-2,9,-19,cx+2,11,-16,AIR)
        v.box(cx-2,9,-21,cx+2,9,-20,WOOD);v.set(cx,10,-21,BOOK if cx<0 else AMETHYST)
        v.goal('Rear west tower glazing inspector watch room' if cx<0 else 'Rear east tower signal keeper ledger room',cx,9,-18)
        for z in (-22,-13):
            v.line((cx-5,18,z),(cx-8,30,z),IVORY,1);v.line((cx+5,18,z),(cx+8,30,z),IVORY,1)
    # The lantern's giant amber chamber is now traversable high above its
    # lower observatory. A genuine rear-tower stair continues to an upper
    # inner ring deck, with a supported causeway crossing into the actual
    # suspended crystal chamber; the huge lantern is not merely scenery.
    v.octagon(0,0,34,34,19,IVORY,12)
    v.octagon(0,0,34,34,17,CUT,14)
    for i,(x,z) in enumerate(circle_points(0,0,18)):
        v.set(x,35,z,GOLD if i%4==0 else TEAL)
        if i%7==0:v.set(x,36,z,LIGHT)
    for i in range(13):
        x=-26+i;z=-17+round(i*7/12)
        v.box(x-1,33,z-1,x+1,34,z+1,CUT);v.box(x-1,35,z-1,x+1,37,z+1,AIR)
        if i%4==0:v.line((x,29,z),(x,33,z),COLUMN,1)
    v.octagon(-26,-17,34,34,6,CUT)
    v.octagon(-26,-17,35,38,5,AIR)
    ex,ez=supported_spiral(v,-26,-17,0,34,3)
    v.box(ex,35,ez,ex,37,ez,AIR)
    v.box(-26,34,-18,-22,34,-16,CUT);v.box(-26,35,-18,-22,37,-16,AIR)
    # Ensure prior intermediate inspector landing remains open while the
    # longer spiral passes through it. Recut the same graded treads.
    v.box(-28,8,-19,-24,8,-16,CUT);v.box(-28,9,-19,-24,11,-16,AIR)
    ex,ez=supported_spiral(v,-26,-17,0,34,3)
    v.box(ex,35,ez,ex,37,ez,AIR)
    # Upper crystal-viewing and lens-adjustment platforms, distinct from
    # lower lampwright benches, remain outside the actual suspended core.
    v.box(-15,35,-7,-13,35,-5,WOOD);v.set(-14,36,-6,BOOK)
    v.box(13,35,5,15,35,7,COPPER);v.set(14,36,6,AMETHYST)
    v.goal('West tower upper access to colossal lantern',ex,35,ez)
    v.goal('High internal lantern crystal-viewing gallery',-15,35,-9)
    v.goal('High internal lantern lens calibration station',15,35,3)
