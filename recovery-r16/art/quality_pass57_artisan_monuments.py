"""P57: monumental foundry/ceramic facades with differentiated artisan districts."""
from architecture import *
from architecture_study03 import supported_stair

def worldheart(v):
    # The north ore hall gains an actual gantry-level observation room,
    # contrasting with the circular quench works. New floor and windows
    # entirely within the existing shell, no hot-heart or vat edits.
    v.box(-34,7,23,-23,7,37,CUT);v.box(-34,8,23,-23,12,37,AIR)
    supported_stair(v,-32,24,-32,31,0,7,1,CUT)
    v.box(-32,7,31,-31,7,31,CUT);v.box(-32,8,31,-31,10,31,AIR)
    v.box(-29,8,33,-25,8,35,WOOD);v.set(-27,9,34,BOOK)
    v.box(-24,8,24,-23,11,26,BOOK)
    v.goal('West ore hall upper gantry registry',-28,8,30)
    # Huge angular copper loading gantry carried by actual north kiln
    # wall. A distinct facade silhouette unlike the circular heart ring.
    for x in (-34,-23):
        pillar(v,x,39,1,16,BASALT,COPPER)
        v.line((x,16,39),(x,24,42),SLATE,1)
    v.box(-34,24,40,-23,25,42,COPPER)
    for x in (-33,-29,-25):v.column(x,42,21,24,SLATE);v.set(x,26,42,GOLD)
    for x in range(-34,-22):
        yy=16+round(5*(1-abs(x+28.5)/6));v.box(x,yy-1,39,x,yy,40,COPPER)
    # East quench room: low gauges on dry outer floor and opposing
    # instrument counter. Do not write to the central sealed water vat.
    v.box(32,1,31,34,1,33,WOOD);v.set(33,2,32,AMETHYST)
    v.goal('East quench gallery calibration desk',33,1,30)

def sunstone(v):
    # Western glaze workshop new high roof lantern: vertical curved
    # terracotta chimney with open blue-glazed upper band. Distinct from
    # the giant amphora and from the eastern tile gallery.
    for cx,cz,h,r,mat in ((-23,-4,33,4,COPPER),(23,8,29,3,TEAL)):
        v.octagon(cx,cz,23,23,r,CUT)
        v.octagon(cx,cz,24,h-4,r,BRICK,max(0,r-2))
        for k in range(4):
            x=cx+round(r*math.cos(k*math.pi/2));z=cz+round(r*math.sin(k*math.pi/2))
            v.box(x-1,h-8,z-1,x+1,h-5,z+1,ICE)
        for i in range(4):v.octagon(cx,cz,h-3+i,h-3+i,max(1,r-i//2),mat)
        v.set(cx,h+1,cz,GOLD)
        v.column(cx,cz,23,h,BRICK)
    # Functional existing upper lofts: dye drawers and firing logs with
    # deliberately different occupations rather than copied furniture.
    v.box(-29,9,-8,-27,9,-6,WOOD);v.set(-28,10,-7,AMETHYST)
    v.box(27,9,-8,29,9,-6,WOOD);v.set(28,10,-7,BOOK)
    v.goal('western glaze loft sample table',-26,9,-7)
    v.goal('eastern glaze loft firing records',26,9,-7)
    # Amphora's ceramic relief now has projecting shoulder arches,
    # applied above existing dry door and without new ground bearings.
    for x in (-9,9):
        v.line((x,12,12),(x,20,10),IVORY,1)
        v.box(x-1,18,10,x+1,19,12,TEAL);v.set(x,20,11,GOLD)
    for x in range(-8,9):
        y=20+round(5*(1-abs(x)/8));v.box(x,y-1,11,x,y,12,COPPER)

def saffron(v):
    # Glass-inspection loft gets a projecting colonnaded window gallery,
    # supported by angled sandstone corbels on actual west kiln wall.
    v.box(-33,7,1,-29,7,7,CUT)
    for z in (2,6):
        v.line((-31,3,z),(-32,7,z),STONE,1);pillar(v,-32,z,8,13,COLUMN,COPPER)
    for z in range(1,8):
        y=14+round(4*(1-abs(z-4)/3));v.box(-33,y-1,z,-30,y,z,TEAL)
        v.set(-33,y+1,z,GOLD if z%3==0 else IVORY)
    v.box(-33,9,3,-33,12,5,ICE)
    v.box(-32,8,3,-30,10,5,AIR)
    v.box(-33,8,3,-32,8,4,WOOD);v.set(-33,9,3,AMETHYST)
    v.goal('Glass-inspection west oriel worktable',-31,8,4)
    # Distinct windtower eastern facade: deep carved pierced arches and
    # a stepped lantern hood, projecting onto actual tower floor.
    for x in (14,18):
        pillar(v,x,19,13,20,COLUMN,TEAL);v.box(x-1,19,18,x+1,20,20,COPPER)
    for x in range(13,20):
        y=21+round(5*(1-abs(x-16)/3));v.box(x,y-1,18,x,y,20,COPPER)
        v.set(x,y+1,20,GOLD)
    v.box(15,13,17,17,13,18,WOOD);v.set(16,14,18,BOOK)
    v.goal('Windtower covered instrument niche',17,13,16)

def mosaicguild(v):
    # The east workshop acquires a real glazed mezzanine reached by a
    # short supported stair. Original sparse pier cells remain unchanged.
    v.box(9,7,-6,19,7,6,CUT);v.box(9,8,-6,19,10,6,AIR)
    supported_stair(v,11,5,11,0,2,7,1,CUT)
    v.box(11,7,0,12,7,0,CUT);v.box(11,8,0,12,10,0,AIR)
    v.box(16,8,-5,18,8,-3,WOOD);v.set(17,9,-4,AMETHYST)
    v.box(18,8,3,19,10,5,BOOK)
    v.goal('east ceramic upper geometric sample loft',15,8,0)
    # Contrast the orange-heavy broad front with a double carved turquoise
    # mosaic portal and inset medallions. The axis remains passable and
    # supports begin at raised floor, not the natural ground.
    for x in (-7,7):
        pillar(v,x,8,3,15,COLUMN,TEAL)
        v.box(x-2,7,7,x+2,8,9,BLUE)
        v.box(x-2,13,7,x+2,14,9,IVORY)
        for y in (9,12):v.set(x,y,9,GOLD)
    for x in range(-7,8):
        y=16+round(6*(1-abs(x)/7));v.box(x,y-1,7,x,y,9,TEAL)
        v.set(x,y+1,9,IVORY if x%2 else GOLD)
    for dx in range(-4,5):
        for dy in range(-4,5):
            q=dx*dx+dy*dy
            if q<=16:v.set(dx,19+dy,9,BLUE if q<9 else GOLD if q>13 else CYAN)
    v.box(-2,3,7,2,7,9,AIR)
    v.box(-18,3,4,-16,3,6,WOOD);v.set(-17,4,5,COPPER)
    v.goal('west mosaic tessera cutting workstation',-15,3,5)
