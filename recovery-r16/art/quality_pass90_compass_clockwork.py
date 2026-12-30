"""P90: inhabited celestial circumambulatory and thick clockwork gate."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def duskglass(v):
    p=protected_routes(v)
    # The astronomical fortress acquires a genuine upper orbit walk,
    # bridging the central observatory above its existing radial town.
    # Two distinct half-crescents leave the roof star visibly dominant.
    for side in (-1,1):
        for i in range(-65,66):
            a=math.radians(i);x=side*round(24*math.cos(a));z=round(24*math.sin(a))
            v.disk(x,z,26,26,2,CUT);v.disk(x,z,27,29,2,AIR)
            if i%7==0:
                xx=side*round(27*math.cos(a));zz=round(27*math.sin(a))
                v.line((xx,16,zz),(xx,26,zz),COLUMN,1)
                pillar(v,xx,zz,27,32,COLUMN,GOLD)
                v.disk(xx,zz,33,33,2,BLUE if side<0 else PURPLE)
                v.line((xx,33,zz),(x,33,z),IVORY,1)
            xx=side*round(27*math.cos(a));zz=round(27*math.sin(a))
            v.disk(xx,zz,26,27,1,IVORY)
            v.disk(x,z,33,33,2,BLUE if side<0 else PURPLE)
        # Gradual three-rise radial ascent to each arc, with genuinely
        # supported treads from the original upper celestial library.
        for j in range(10,25):
            y=23+round((j-10)*3/14);x=side*j
            v.box(x,y,-2,x,y,2,CUT);v.box(x,y+1,-2,x,y+3,2,AIR)
            if j%3==0:
                for z in (-3,3):v.line((x,y-6,z),(x,y,z),COLUMN,1)
        # Distinct curved lookout platform on each arc's far end.
        cx=side*13;cz=-20 if side<0 else 20
        v.disk(cx,cz,26,26,4,CUT);v.disk(cx,cz,27,30,3,AIR)
        for t in range(0,360,90):
            a=math.radians(t);x=cx+round(4*math.cos(a));z=cz+round(4*math.sin(a))
            pillar(v,x,z,27,33,COLUMN,GOLD)
        for y in range(34,40 if side<0 else 37):
            r=max(1,4-(y-34)//2);v.octagon(cx,cz,y,y,r,BLUE if side<0 else PURPLE,max(1,r-2))
        v.column(cx,cz,33,40 if side<0 else 37,COLUMN)
        v.box(cx-1,27,cz-2,cx+1,27,cz-2,WOOD);v.set(cx,28,cz-2,AMETHYST)
        v.goal('West meridian sighting belvedere' if side<0 else 'East solstice calculation belvedere',cx,27,cz)
        v.goal('West upper celestial orbit walk' if side<0 else 'East upper celestial orbit walk',side*24,27,0)
    restore(v,p)

def artificer(v):
    p=protected_routes(v)
    # Expand the clockwork mechanism into volumetric flanking gear
    # casings. Two stepped turbine-like bays project twenty blocks back
    # from the original wheel, giving the rear and sides a distinct
    # deep industrial silhouette rather than a single flat disk.
    for side in (-1,1):
        cx=side*22;cz=-19
        v.box(cx-5,0,cz-6,cx+5,22,cz+6,SLATE)
        v.box(cx-4,1,cz-5,cx+4,21,cz+5,AIR)
        v.box(cx-2,1,cz+5,cx+2,5,cz+8,AIR)
        for x in (cx-5,cx+5):
            for z in (cz-6,cz,cz+6):pillar(v,x,z,1,23,COLUMN,COPPER)
        for y in (8,16,23):
            v.box(cx-6,y,cz-7,cx+6,y,cz-6,COPPER)
            v.box(cx-6,y,cz+6,cx+6,y,cz+7,CUT)
        for y in range(24,33 if side<0 else 29):
            r=max(2,6-(y-24)//2);v.octagon(cx,cz,y,y,r,COPPER if side<0 else DARK,max(1,r-2))
        v.column(cx,cz,23,33 if side<0 else 29,COLUMN)
        # Massive axle penetrates the original side gate into a housing
        # whose uneven sides carry brass gearing, recessed apertures,
        # and a visible suspended inspection balcony.
        v.box(cx-2,16,cz,cx+2,20,-7,COPPER)
        v.box(cx-1,17,cz,cx+1,19,-7,GOLD)
        for z in (cz-4,cz+4):
            for t in range(72):
                a=t*math.tau/72;x=cx+round(7*math.cos(a));y=17+round(7*math.sin(a))
                v.box(x-1,y-1,z-1,x+1,y+1,z+1,COPPER if t%6 else GOLD)
                if t%9==0:v.line((cx,17,z),(x,y,z),COLUMN,1)
        v.box(cx-4,13,cz-5,cx+4,13,cz+5,CUT);v.box(cx-4,14,cz-5,cx+4,16,cz+5,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,13,3);v.box(ex,14,ez,ex,16,ez,AIR)
        v.box(cx-2,14,cz-4,cx+2,14,cz-3,WOOD);v.set(cx,15,cz-4,LIGHT)
        v.box(cx-2,0,cz+6,cx+2,0,cz+10,CUT);v.box(cx-2,1,cz+6,cx+2,4,cz+10,AIR)
        v.goal('West counterweight maintenance gallery' if side<0 else 'East spring balance inspection gallery',cx,14,cz)
    # Saddle-shaped elevated bridge across rear gate, inside the
    # articulated gear wings; distinct high maintenance station.
    for x in range(-22,23):
        y=13+round(6*(1-(x/22)**2));z=-19+round(4*(1-(x/22)**2))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,COPPER)
            if x%4==0:
                v.line((x,y-7,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,GOLD)
        v.box(x,y+6,z-3,x,y+6,z+3,DARK)
    v.goal('Elevated rear clockwork inspection saddle',0,20,-15)
    for cx in (-22,22):
        ex,ez=supported_spiral(v,cx,-19,0,13,3);v.box(ex,14,ez,ex,16,ez,AIR)
    restore(v,p)
