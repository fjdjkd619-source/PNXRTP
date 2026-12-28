"""Original lunar sanctuary: crescent monument and open astronomer's garden."""
from architecture import *

def moon_pavilion():
    v=Voxels(radius=49,low=-4,high=69)
    # Layered raised octagonal terrace with multiple physical entry points.
    v.octagon(0,0,-3,0,43,DARK);v.octagon(0,0,1,1,41,SLATE)
    v.octagon(0,0,1,1,39,STONE);v.octagon(0,0,1,1,38,ANDESITE)
    for r,mat in ((39,IVORY),(36,TEAL),(34,IVORY)):
        v.octagon(0,0,1,1,r,mat,r-1)
    v.box(-5,0,-44,5,0,-39,DARK);v.box(-5,1,-42,5,1,-35,IVORY)
    # Three radiating paths around the central two-ring dry moon mosaic.
    v.box(-3,1,-36,3,1,28,IVORY);v.box(-33,1,-3,33,1,3,IVORY)
    mosaic(v,0,-7,1,12,IVORY,TEAL)
    for x,z in ((-17,-18),(17,-18),(-17,11),(17,11)):
        v.octagon(x,z,1,2,7,CUT);v.octagon(x,z,2,2,5,WATER)
        v.set(x,1,z,LIGHT) # luminous floor, water remains inside continuous rim
        v.octagon(x,z,3,3,7,TEAL,6)
        for dx,dz in ((-8,-4),(8,-4),(-4,8),(4,8)):
            v.box(x+dx-1,2,z+dz-1,x+dx+1,2,z+dz+1,GARDEN)
            v.set(x+dx,3,z+dz,LEAF2)
    # Inlaid celestial paths, low clipped gardens and scholarly viewing seats.
    for x,z in ((-29,-25),(29,-25),(-27,-8),(27,-8),(-11,18),(11,18)):
        v.octagon(x,z,1,1,4,IVORY)
        for dx in range(-3,4):
            for dz in range(-3,4):
                if abs(dx)+abs(dz)==3 or dx==0 or dz==0:v.set(x+dx,1,z+dz,TEAL)
        v.set(x,1,z,LIGHT)
    for sign in (-1,1):
        for z in (-27,-6,7):
            x=sign*9
            v.box(x-2,1,z-1,x+2,1,z+1,CUT);v.box(x-2,2,z-1,x+2,2,z+1,WOOD)
            v.box(x-2,3,z+1,x+2,3,z+1,IVORY)
        for z in range(-27,-9,4):
            x=sign*34
            v.box(x-1,2,z-1,x+1,2,z+1,GARDEN);v.set(x,3,z,LEAF);v.set(x,4,z,LEAF2)
        # Repeated, small brass-lit stone plaques rather than oversized decoration.
        for z in (-24,-12,6,16):
            x=sign*5
            v.set(x,1,z,TEAL);v.set(x+sign,1,z,GOLD);v.set(x,1,z+1,LIGHT)
    # Curved open colonnade sweeps round the rear 180 degrees, never enclosing court.
    # Thick stone piers and gold cornice follow the crescent in plan.
    def arc(radius):return [(round(radius*math.cos(math.radians(t))),round(radius*math.sin(math.radians(t)))) for t in range(0,181)]
    for r in range(28,38):
        for x,z in arc(r):
            v.column(x,z,1,1,IVORY)
            v.column(x,z,16,17,CUT if r in (28,37) else TEAL)
            if r in (29,36):v.set(x,18,z,GOLD if (x+z)%8==0 else IVORY)
    for t in range(0,181,15):
        for r in (29,37):
            x,z=round(r*math.cos(math.radians(t))),round(r*math.sin(math.radians(t)))
            pillar(v,x,z,2,16,IVORY,CUT)
            v.box(x-1,11,z-1,x+1,11,z+1,TEAL);v.set(x,18,z,LIGHT)
        if t%30==0:
            x,z=round(33*math.cos(math.radians(t))),round(33*math.sin(math.radians(t)))
            v.box(x-1,17,z-1,x+1,20,z+1,IVORY);finial(v,x,z,21,AMETHYST)
    # Central rear sanctum: an open arch, nested ribs, shrine platform and suspended moon.
    v.box(-12,1,22,12,1,34,IVORY)
    for x in (-12,12):
        v.box(x-2,2,22,x+2,29,34,DARK)
        for z in (23,28,33):pillar(v,x,z,2,29,IVORY,CUT)
        for y in (8,16,24,29):v.box(x-3,y,21,x+3,y,34,TEAL)
    # Giant golden/ivory crescent in x/y, extruded shallowly along z.
    for y in range(22,59):
        for x in range(-20,21):
            outer=x*x+(y-40)*(y-40)<=19*19
            inner=(x-8)*(x-8)+(y-43)*(y-43)<16*16
            if outer and not inner:
                for z in range(29,34):v.set(x,y,z,GOLD if z in (29,33) and (x*x+(y-40)*(y-40)>17*17) else IVORY)
    # Attach the bottom of the crescent to a visible stepped bridge/keystone, open underneath.
    v.box(-15,20,28,15,23,34,TEAL);v.box(-14,23,29,14,24,33,CUT)
    for x in (-10,0,10):v.set(x,24,28,LIGHT)
    # Rear side reading chambers below the curving roof, two open exits each.
    for sign in (-1,1):
        x=sign*25
        v.box(x-4,2,15,x+4,2,23,WOOD)
        for z in (16,20,23):
            v.box(x-4,3,z,x-3,6,z,BOOK);v.box(x+3,3,z,x+4,6,z,BOOK)
        v.box(x-2,3,22,x+2,6,24,AIR)
        v.set(x,3,19,LIGHT)
    # Portal pylons and smaller arch leaving clear paths between gardens.
    for x in (-10,10):
        pillar(v,x,-31,2,14,IVORY,CUT);v.box(x-2,14,-33,x+2,16,-29,TEAL);finial(v,x,-31,17,AMETHYST)
    for x in range(-10,11):
        y=15+round(5*(1-abs(x)/10));v.box(x,y,-32,x,y+1,-30,IVORY)
        if x%3==0:v.set(x,y+2,-31,GOLD)
    for x,z in ((-29,-16),(29,-16),(-18,27),(18,27)):lantern(v,x,z,2)
    for point in [('south approach',0,2,-40),('moon court',0,2,-7),('west pool promenade',-28,2,-18),('east pool promenade',28,2,-18),('west gallery',-32,2,6),('east gallery',32,2,6),('rear shrine',0,2,25),('west archives',-25,3,17),('east archives',25,3,17)]:v.goal(*point)
    return v

STUDY07={'fantasy_moon_pavilion':moon_pavilion}
