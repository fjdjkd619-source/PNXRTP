"""Study11 coastal tidal instrument complex, authored distinct landmark."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral


def tidal_clock():
    """The Four Tides: raised tidal clock court, eight measuring basins and public instrument hall."""
    v=Voxels(radius=61,low=-12,high=87)
    # Layered octagonal plinth and stepped sea-facing access with a white wave border.
    v.octagon(0,0,-5,-3,31,DARK);v.octagon(0,0,-2,0,34,PRISM)
    v.octagon(0,0,1,1,33,ANDESITE);v.octagon(0,0,1,1,32,WHITE,30)
    v.box(-5,1,-45,5,1,-31,PRISM);v.box(-5,-3,-45,5,0,-31,STONE)
    for x in (-5,5):
        for z in (-43,-35):pillar(v,x,z,2,7,'prismarine',CUT);v.set(x,8,z,LIGHT)
    # Sealed sunken basin pairs, leaving straight axial stone processional routes.
    for sx in (-1,1):
        for sz in (-1,1):
            for cx,cz in ((sx*18,sz*9),(sx*9,sz*18)):
                v.disk(cx,cz,0,0,5,PRISM);v.disk(cx,cz,1,1,5,TEAL);v.disk(cx,cz,1,1,4,WATER)
                for x,z in circle_points(cx,cz,5)[::5]:v.set(x,2,z,CUT)
                v.set(cx,1,cz,LIGHT)
            # Gauge station: three-sided roof canopy, brass trim and marked instrument board.
            cx,cz=sx*23,sz*23
            v.octagon(cx,cz,1,1,5,PRISM);v.octagon(cx,cz,2,2,4,WHITE,3)
            for x,z in ((cx-3,cz-3),(cx+3,cz-3),(cx-3,cz+3),(cx+3,cz+3)):
                pillar(v,x,z,2,10,'prismarine',CUT)
            v.octagon(cx,cz,10,10,5,TEAL);v.octagon(cx,cz,11,11,4,PRISM);v.octagon(cx,cz,12,12,2,CUT)
            v.set(cx,13,cz,LIGHT)
            for yy in range(3,9):v.set(cx+sx*2,yy,cz+sz*3,GOLD if yy%2 else CYAN)
            v.box(cx+sx*2,3,cz+sz*3,cx+sx*3,3,cz+sz*3,PRISM)
    # Tower: tall, hollow octagonal clock body, tapered faceted dome and a real loft.
    v.octagon(0,0,2,37,11,PRISM,9)
    v.octagon(0,0,2,3,11,TEAL,9)
    for yy in (11,23,37):
        v.octagon(0,0,yy,yy,12,CUT,9)
        v.octagon(0,0,yy+1,yy+1,12,TEAL,10)
    for x,z in ((-10,-5),(10,-5),(-10,5),(10,5),(-5,-10),(5,-10),(-5,10),(5,10)):
        for y in range(3,23):v.set(x,y,z,'prismarine' if y%5 else CUT)
    # Recessed sea-glass lancets and classical buttress ribs distinguish
    # the measurement chamber from the four clock-face drums.
    for sign in (-1,1):
        for t in (-5,5):
            for y in range(14,21):
                v.set(t, y, sign*11, CYAN);v.set(sign*11,y,t,CYAN)
            for y in (13,21):
                v.box(t-2,y,sign*11,t+2,y,sign*12,CUT)
                v.box(sign*11,y,t-2,sign*12,y,t+2,CUT)
            for y in range(14,21):
                for edge in (-1,1):
                    v.set(t+edge,y,sign*11,IVORY);v.set(sign*11,y,t+edge,IVORY)
        for t in (-8,8):
            v.box(t-1,4,sign*9,t+1,8,sign*10,PRISM)
            v.box(sign*9,4,t-1,sign*10,8,t+1,PRISM)
            v.box(t-1,9,sign*9,t+1,10,sign*11,TEAL)
            v.box(sign*9,9,t-1,sign*11,10,t+1,TEAL)
    # Three axes through tower lobby. Four massive gates with arches.
    v.box(-3,2,-12,3,7,-9,AIR);v.box(-3,2,9,3,7,12,AIR)
    v.box(-12,2,-3,-9,7,3,AIR);v.box(9,2,-3,12,7,3,AIR)
    # Floor inlays and inner observation ring.
    mosaic(v,0,0,1,7,IVORY,TEAL)
    for x,z in ((-4,-4),(4,-4),(-4,4),(4,4)):
        v.column(x,z,2,4,COPPER);v.set(x,5,z,LIGHT)
    v.octagon(0,0,26,26,10,PRISM,5)
    ex,ez=supported_spiral(v,0,0,2,26,7)
    v.set(ex,26,ez,STONE);v.box(ex-1,27,ez-1,ex+1,29,ez+1,AIR)
    for x,z in circle_points(0,0,6)[::5]:
        if v.at(x,26,z)>1:v.set(x,27,z,CUT)
    # Genuine circular dial relief on south/north and east/west (faces stand proud).
    for side in (-1,1):
        for u in range(-7,8):
            for h in range(-7,8):
                r=u*u+h*h
                if r<=49:
                    m=IVORY if r>=36 else BLUE
                    if r>=36 and (abs(u)<2 or abs(h)<2):m=GOLD
                    v.set(u,29+h,side*12,m);v.set(side*12,29+h,u,m)
        for t in range(0,6):
            v.set(t,29+t//2,side*13,GOLD);v.set(side*13,29+t//2,t,GOLD)
            v.set(0,29-t,side*13,CYAN);v.set(side*13,29-t,0,CYAN)
        v.set(0,29,side*13,LIGHT);v.set(side*13,29,0,LIGHT)
    v.octagon(0,0,38,38,12,IVORY)
    for y in range(39,53):
        r=max(1,round(12*(1-(y-38)/15)**.67))
        v.octagon(0,0,y,y,r,TEAL if y%3 else CUT,max(0,r-2))
    v.column(0,0,52,54,CUT);finial(v,0,0,54,GOLD)
    # Copper braces and articulated wave balustrades, not disconnected decoration.
    for x,z in ((-29,0),(29,0),(0,29)):
        lantern(v,x,z,2)
    for x,z in circle_points(0,0,32)[::4]:
        if abs(x)>6 and abs(z)>6:v.set(x,2,z,PRISM);v.set(x,3,z,IVORY)
    for g in [('sea quay',0,2,-41),('south court',0,2,-24),('east gauge',23,2,23),
              ('west gauge',-23,2,23),('north court',0,2,25),('instrument lobby',0,2,0),
              ('clock loft',ex,27,ez)]:v.goal(*g)
    return v

STUDY11={'fantasy_tidal_clock':tidal_clock}
