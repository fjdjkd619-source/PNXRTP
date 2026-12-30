"""Pass27: materially stronger ice-palace and canal-citadel main elevations."""
from __future__ import annotations
from architecture import *
FROST="packed_ice"; BLUEICE="blue_ice"; PALE="calcite"; SILVER="smooth_quartz"; GLASSICE="light_blue_stained_glass"; PRISM="prismarine_bricks"; TEAL="prismarine"; DARK="dark_prismarine"; COP="cut_copper"

def winter(v):
    # Double-depth portal: both pointed arches remain open at walking height;
    # icy voussoirs and dark reveals make the actual royal entrance legible.
    v.box(-7,0,-3,7,0,2,SILVER)
    for side in (-1,1):
        # Outer engaged jambs and stacked imposts frame, but never clear,
        # the authored walking arch behind them.
        for y in range(1,18):
            v.box(side*8,y,-3,side*8,y,-2,BLUEICE if y%4 else SILVER)
            if y in (5,10,15):v.box(side*9,y,-3,side*9,y+1,-2,COP)
        for x in (side*7,side*9):
            for y in (5,9,13):v.box(x,y,-4,x,y+1,-3,GLASSICE if y==9 else BLUEICE)
    # Main hall receives ice-trussed buttresses that flare into the glacier,
    # climb the full facade and step inward into the existing royal shoulders.
    for side in (-1,1):
        for y in range(0,29):
            shift=round(6*(1-y/29));half=max(1,round(4*(1-y/29)));cx=side*(16+shift)
            material=BLUEICE if y%5 in (0,1) else SILVER if y%5==2 else PALE
            v.box(cx-half,y,-11,cx+half,y,-4,material)
            if y%4==0:
                v.box(cx-half-1,y,-10,cx-half-1,y,-5,COP)
                v.box(cx+half+1,y,-10,cx+half+1,y,-5,COP)
        for z in (-10,-7):
            v.box(side*18,1,z,side*18,32,z,BLUEICE)
            for y in (4,11,18,25):
                v.box(side*19,y,z-1,side*19,y+3,z+1,GLASSICE)
                v.box(side*20,y-1,z-2,side*20,y-1,z+2,SILVER)
                v.box(side*20,y+4,z-2,side*20,y+4,z+2,CUT)
    # Tall recessed lancets break the flat cream wall between buttresses;
    # every window is framed twice and stays flush to its original envelope.
    for cx in (-10,10):
        v.box(cx-3,7,-9,cx+3,17,-8,DARK)
        v.box(cx-2,8,-7,cx+2,16,-7,GLASSICE)
        for x in (cx-3,cx+3):v.box(x,7,-10,x,18,-8,BLUEICE)
        for y in (7,12,17):v.box(cx-3,y,-10,cx+3,y,-8,SILVER if y!=12 else COP)

def serpent(v):
    # Three nested pointed arcades wrap the real southern palace entry; the
    # central opening remains aligned with the authored throne-hall doorway.
    # Three nested engaged portal ribs sit beside the inherited portal and
    # preserve the pre-existing entrance void instead of carving into it.
    for half,base,height,stone,band in ((8,1,17,IVORY,TEAL),(6,2,19,PRISM,GOLD),(4,3,21,IVORY,AMETHYST)):
        for side in (-1,1):
            x=side*half
            for y in range(base,height+1):
                v.box(x,y,-10,x,y,-9,stone if (y-base)%4 else band)
            for y in (base+4,base+9,base+14):
                if y<=height:v.box(x-side,y,-10,x-side,y,-9,band)
        for x in range(-half,half+1,2):
            y=height-abs(x)//2
            v.box(x,y,-10,x,y,-9,band if x%4==0 else stone)
    # Recessed paired lancets and projecting ribbed buttresses along the east
    # and west walls give the central tower visible depth from both sides.
    for side in (-1,1):
        x=side*15
        for z in (-25,-18,-12):
            v.box(x,7,z-2,x,15,z+2,DARK)
            v.box(x+side,8,z-1,x+side,14,z+1,ICE)
            v.box(x+side*2,7,z-2,x+side*2,7,z+2,TEAL)
            v.box(x+side*2,15,z-2,x+side*2,15,z+2,GOLD)
            v.box(x+side,1,z-3,x+side,29,z-2,PRISM)
            v.box(x+side,1,z+2,x+side,29,z+3,PRISM)
            for y in (5,11,17,23,29):
                v.box(x+side*2,y,z-3,x+side*2,y,z+3,IVORY if y%2 else TEAL)
    # A scaly cornice and offset turquoise crown-pylons articulate the top
    # of the central palace, transitioning into the existing serpent head.
    for x in range(-14,15,2):
        v.set(x,32,-29,GOLD if x%4==0 else TEAL);v.set(x,32,-9,IVORY if x%4==0 else PRISM)
    for side in (-1,1):
        for x,z,h in ((side*12,-21,38),(side*15,-18,35),(side*12,-12,32)):
            for y in range(31,h):
                offset=round((y-31)*.18)*side
                v.box(x+offset,y,z-1,x+offset,y,z+1,TEAL if y%4 else PRISM)
            v.box(x+round((h-31)*.18)*side,h,z-2,x+round((h-31)*.18)*side,h,z+2,GOLD)
