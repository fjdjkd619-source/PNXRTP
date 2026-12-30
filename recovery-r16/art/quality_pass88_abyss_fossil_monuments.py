"""P88: monumental Hollow Star gate crown and a true fossil university skyline."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
OBSIDIAN='crying_obsidian';RUBY='red_stained_glass';FOSSIL='smooth_sandstone';BAND='orange_terracotta';DIO='polished_diorite'

def hollow(v):
    protected=protected_routes(v)
    # A dramatic exterior processional gate, two massive lantern keeps
    # growing out of the ancient dome's outer ribs. The actual four
    # subterranean strata and all guardian and relic locations stay
    # untouched; the exterior now has strong vertical silhouette.
    for cx,cz,r,high,deck in ((-38,29,9,35,20),(38,29,8,31,17)):
        v.octagon(cx,cz,0,high-7,r,SLATE,r-2)
        v.octagon(cx,cz,1,high-8,r-2,AIR)
        v.octagon(cx,cz,0,0,r,CUT)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,1,z),(x,high-6,z),COLUMN,1)
            for y in range(7,high-9,8):
                v.box(x-1,y,z-1,x+1,y+4,z+1,RUBY)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,IVORY)
                v.box(x-2,y+5,z-2,x+2,y+5,z+2,TEAL)
        for y in range(high-6,high+1):
            rr=max(1,round(r*((high+1-y)/7)**(.7 if cx<0 else 1.3)))
            v.octagon(cx,cz,y,y,rr,OBSIDIAN if cx<0 else TEAL,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        v.column(cx,cz,high-7,high+1,AMETHYST)
        for dx,dz in ((r-2,0),(-r+2,0),(0,r-2),(0,-r+2)):
            v.line((cx+dx,high-11,cz+dz),(cx+dx,high-4,cz+dz),COLUMN,1)
            v.set(cx+dx,high-3,cz+dz,GOLD)
        v.octagon(cx,cz,deck,deck,r-2,CUT);v.octagon(cx,cz,deck+1,deck+4,r-3,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        # Separate side entrances connect to original high outer court
        # rather than sealing the processional tunnel.
        a,b=sorted((cx,-28 if cx<0 else 28))
        v.box(a,0,27,b,0,31,CUT);v.box(a,1,27,b,4,31,AIR)
        v.goal('West starward observatory lantern' if cx<0 else 'East resonance watch lantern',cx,deck+1,cz)
    # Vast curved ribs connect both towers to the dome without filling
    # the giant star engine. A real suspended upper observation avenue
    # follows the southern surface geometry, not a bypass of dungeon.
    for x in range(-38,39):
        y=20-round((x+38)*3/76);z=29+round(7*math.sin((x+38)*math.pi/76))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.box(x,y,z+dz,x,y+1,z+dz,IVORY)
            if x%6==0:
                v.line((x,y-8,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,TEAL)
        v.box(x,y+6,z-3,x,y+6,z+3,SLATE)
    v.goal('Surface elevated starward promenade',0,19,36)
    for cx,cz,deck in ((-38,29,20),(38,29,17)):
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    restore(v,protected)
    # Properly supported arch crown and overhead gallery ornament.
    v.line((-38,28,29),(-38,28,22),COLUMN,1)
    v.set(21,21,30,SLATE)

def ammonite(v):
    protected=protected_routes(v)
    # Two substantial fossil-university academic towers, proportioned
    # beneath the giant shell and integrated with its lecture galleries.
    # The west tower is a spiral geological archive, east a ribbed
    # mineral observation conservatory with an asymmetric crown.
    for cx,cz,r,high,deck in ((-22,-3,8,39,28),(22,-3,8,31,24)):
        v.octagon(cx,cz,12,high-7,r,FOSSIL,r-2)
        v.octagon(cx,cz,13,high-8,r-2,AIR)
        v.octagon(cx,cz,12,12,r,CUT)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));z=cz+round(r*math.sin(a))
            v.line((x,12,z),(x,high-6,z),COLUMN,1)
            for y in range(15,high-9,8):
                v.box(x-1,y,z-1,x+1,y+4,z+1,ICE)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,BAND)
                v.box(x-2,y+5,z-2,x+2,y+5,z+2,DIO)
        for y in range(high-6,high+4):
            rr=max(1,round(r*((high+4-y)/10)**(.85 if cx<0 else .5)))
            v.octagon(cx,cz,y,y,rr,TEAL if cx<0 else BAND,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        v.column(cx,cz,high-7,high+4,COPPER)
        v.octagon(cx,cz,deck,deck,r-2,CUT);v.octagon(cx,cz,deck+1,deck+5,r-3,AIR)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        v.goal('West high fossil morphology archive' if cx<0 else 'East high mineral specimen conservatory',cx,deck+1,cz)
    # Visually prominent elevated curatorial bridge supported by giant
    # shell-facing flying buttresses, actual terrace relates architecture
    # to fossil rather than an abstract flat spiral.
    for x in range(-22,23):
        y=28-round((x+22)*4/44);z=-3+round(5*math.sin((x+22)*math.pi/44))
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.box(x,y,z+dz,x,y+1,z+dz,IVORY)
            if x%4==0:
                v.line((x,y-7,z+dz),(x,y,z+dz),DIO,1)
                pillar(v,x,z+dz,y+2,y+5,COLUMN,COPPER)
        v.box(x,y+6,z-3,x,y+6,z+3,TEAL)
    v.goal('Raised fossil university curatorial bridge',0,27,2)
    for cx,deck in ((-22,28),(22,24)):
        ex,ez=supported_spiral(v,cx,-3,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    # Strengthen both fossil faces with broad radial segmentation
    # grooves and secondary ribs, using a distinct warm mineral band.
    for i in range(0,291,18):
        t=i/290*math.tau*2.15;r=27*(1-i/330)+3
        x=round(r*math.cos(t));y=34+round(r*math.sin(t));z=-16+round(2*math.cos(t))
        thick=max(1,5-i//85)
        for s in (-1,1):
            zz=z+s*(thick+2)
            v.line((x,y,zz),(round(x*.8),34+round((y-34)*.8),zz),DIO,1)
            v.box(x-1,y-1,zz,x+1,y+1,zz,BAND)
    restore(v,protected)
