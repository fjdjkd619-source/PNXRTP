"""P79: glacier cathedral crowns and a monumental coiled canal skyline."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
FROST='packed_ice';BLUEICE='blue_ice';PALE='calcite';GLACIER='light_blue_stained_glass'

def winter(v):
    # The palace's rear glacier becomes two vast differently shaped
    # carved crystal courts. From afar this is an inhabited cathedral
    # crown rather than a cluster of identical conical ice shoulders.
    for cx,cz,r,high in ((-30,-35,11,45),(30,-37,12,52)):
        v.box(cx-r,14,cz-r,cx+r,14,cz+r,CUT)
        v.box(cx-r,15,cz-r,cx+r,high-10,cz+r,PALE)
        v.box(cx-r+2,15,cz-r+2,cx+r-2,high-11,cz+r-2,AIR)
        v.box(cx-3,15,cz+r-2,cx+3,23,cz+r,AIR)
        # Deep, sculpted lancets with broad buttress arches.
        for z in (cz-r,cz+r):
            for x in (cx-r+2,cx-4,cx+4,cx+r-2):
                v.line((x,15,z),(x,high-9,z),BLUEICE,1)
                v.box(x-2,14,z-2,x+2,15,z+2,IVORY)
                v.box(x-2,high-11,z-2,x+2,high-10,z+2,IVORY)
            for x in (cx-6,cx,cx+6):
                v.box(x-2,20,z,x+2,high-14,z,GLACIER)
                for y in range(20,high-13,6):v.box(x-3,y,z-1,x+3,y,z+1,IVORY)
        for x in (cx-r,cx+r):
            for z in range(cz-r+3,cz+r,6):
                v.line((x,15,z),(x,high-11,z),BLUEICE,1)
                v.box(x-1,21,z-2,x+1,high-15,z+2,GLACIER)
                v.box(x-2,20,z-3,x+2,20,z+3,IVORY)
                v.box(x-2,high-14,z-3,x+2,high-14,z+3,IVORY)
        # The western building has enormous vaulted ice nave ribs; the
        # east is a crystalline radial conservatory with a staggered crown.
        if cx<0:
            for x in range(cx-r-1,cx+r+2):
                y=high-9+round(10*(1-abs(x-cx)/(r+1)))
                v.box(x,y-2,cz-r-1,x,y,cz+r+1,FROST)
                if x%3==0:v.box(x,y+1,cz-r-1,x,y+1,cz+r+1,IVORY)
            for z in (-44,-36,-28):
                for x in (cx-r,cx+r):v.line((x,16,z),(x,high-9,z),BLUEICE,1)
        else:
            for y in range(high-9,high+5):
                rr=max(1,round(r*((high+5-y)/14)**.72))
                v.octagon(cx,cz,y,y,rr,GLACIER,max(0,rr-2))
                if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
            v.column(cx,cz,high-9,high+5,BLUEICE)
            for x,z in ((cx-r+2,cz),(cx+r-2,cz),(cx,cz-r+2),(cx,cz+r-2)):
                v.line((x,high-13,z),(cx,high+4,cz),IVORY,1)
        # Vast interior winter court actually reached from the existing
        # throne hall, with bordered floor and separate occupied desks.
        v.box(cx-5,15,cz-6,cx-2,15,cz-3,WOOD);v.set(cx-3,16,cz-4,BOOK)
        v.box(cx+3,15,cz-6,cx+6,19,cz-4,BOOK)
        a,b=sorted((cx,0));v.box(a,14,-28,b,14,-26,CUT);v.box(a,15,-28,b,18,-26,AIR)
        v.box(cx-2,14,cz+r-1,cx+2,14,-26,CUT);v.box(cx-2,15,cz+r-1,cx+2,18,-26,AIR)
        v.goal('West carved ice nave royal reception' if cx<0 else 'East crystal conservatory council',cx,15,cz)
        v.box(cx-r+2,28,cz-r+2,cx+r-2,28,cz+r-2,CUT)
        v.box(cx-r+2,29,cz-r+2,cx+r-2,32,cz+r-2,AIR)
        ex,ez=supported_spiral(v,cx,cz,14,28,4)
        v.box(ex,29,ez,ex,31,ez,AIR)
        v.box(cx-2,29,cz-6,cx+2,29,cz-5,WOOD);v.set(cx,30,cz-6,AMETHYST)
    # Linking elevated glacier gallery with enormous ice arc supports;
    # sheltered, fully graded walkway over existing rock and below crown.
    v.box(-30,28,-35,30,28,-32,CUT);v.box(-30,29,-35,30,31,-32,AIR)
    for x in range(-28,29,7):
        for z in (-36,-31):
            v.line((x,19,z),(x,28,z),BLUEICE,1)
            pillar(v,x,z,29,34,COLUMN,BLUEICE)
        v.box(x-1,35,-36,x+1,35,-31,IVORY)
    v.box(-30,36,-36,30,36,-31,GLACIER)
    v.goal('Grand elevated winter-cloister crossing',0,29,-34)

def serpent(v):
    # A true monumental coiled serpent skyline: continuous curved
    # body links the palace's existing crest to two canal-wall towers,
    # scaled dorsal plates unmistakably wrap the citadel.
    path=[]
    for i in range(45):
        t=i/44;a=math.pi*(.10+1.35*t)
        r=31-12*t;x=round(r*math.cos(a));z=round(r*math.sin(a)-5*t)
        y=17+round(20*t)
        path.append((x,y,z))
    for p,q in zip(path,path[1:]):v.line(p,q,TEAL,2)
    for i,(x,y,z) in enumerate(path):
        if i%4==0:
            v.box(x-1,y+1,z-1,x+1,y+3,z+1,IVORY)
            v.set(x,y+4,z,GOLD if i%8 else AMETHYST)
        if i in (0,8,16,24,32,40):
            # Anchored stone supports integrated into dry curtain wall.
            base=12 if abs(x)+abs(z)>25 else 24
            v.line((x,base,z),(x,y,z),PRISM,1)
            v.box(x-1,base,z-1,x+1,base+1,z+1,IVORY)
    # Join the coiled sculpture definitively into original crown body.
    v.line(path[-1],(-12,39,-18),TEAL,2)
    # A high occupied pair of tower observatories on the existing rear
    # corners, accessible by internal spirals and elevated canal gallery.
    for cx,deck in ((-17,30),(17,26)):
        cz=-29
        v.octagon(cx,cz,14,14,3,CUT)
        v.octagon(cx,cz,15,18,3,AIR)
        v.octagon(cx,cz,deck,deck,4,CUT)
        v.octagon(cx,cz,deck+1,deck+5,3,AIR)
        ex,ez=supported_spiral(v,cx,cz,14,deck,2)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-1,deck+1,cz-2,cx+1,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-2,BOOK)
        a,b=sorted((cx,-11 if cx<0 else 11))
        v.box(a,14,-29,b,14,-27,CUT);v.box(a,15,-29,b,17,-27,AIR)
        v.goal('West high serpent guard observatory' if cx<0 else 'East high tide chart observatory',cx,deck+1,cz)
