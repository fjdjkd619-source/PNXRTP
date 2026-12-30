"""Pass39: inhabited amber lantern hall and five recognizable star docks."""
from __future__ import annotations
from architecture import *
COP="cut_copper"
def heliodor(v):
    # Keep the y15 circulation floor and its y16 clearance untouched. Instead,
    # add a raised inhabited ring over the open gallery: a lampwright bench,
    # lens racks, residents' bunks and a record desk have distinct colors/use.
    for r,y,mat,inner in ((11,17,COP,9),(10,20,TEAL,8),(7,23,GOLD,5)):
        v.octagon(0,0,y,y,r,mat,inner)
    v.column(7,0,20,23,CYAN)
    # Four overhead spokes tie the inhabited balcony/ceiling ring into the
    # original central suspension mast (not a floating decorative island).
    for end,mat in (((11,0),COP),((-11,0),TEAL),((0,11),GOLD),((0,-11),CYAN)):
        v.line((0,17,0),(end[0],17,end[1]),mat)
    for x,z,mat in ((-9,-3,TEAL),(9,-3,AMETHYST),(-5,8,GOLD),(5,8,CYAN)):
        v.column(x,z,18,24,COLUMN)
        v.box(x,19,z,x,22,z,mat)
        v.set(x,25,z,LIGHT)
    # Raised lampwright work bench and three swappable pane samples.
    v.box(-13,17,-5,-9,17,-1,WOOD)
    for x,mat in ((-12,'orange_stained_glass'),(-10,CYAN),(-8,AMETHYST)):
        v.box(x,18,-5,x,20,-5,mat);v.set(x,21,-5,GOLD if x==-10 else LIGHT)
    v.box(-14,22,-6,-8,22,-4,COP)
    # East residents' bunks and linen cabinet, visibly separated from work.
    for z,mat in ((-7,TEAL),(-2,PURPLE)):
        v.box(9,17,z,12,17,z+2,WOOD);v.box(9,18,z,12,18,z,mat)
        v.box(13,17,z,14,20,z+2,BOOK);v.set(14,21,z+1,LIGHT)
    # North archivist desk and instrument drawers.
    v.box(-3,17,-13,3,17,-10,WOOD);v.box(-2,18,-12,2,18,-11,ICE)
    for x,mat in ((-4,BOOK),(4,BOOK),(-5,TEAL),(5,AMETHYST)):
        v.box(x,17,-13,x,20,-11,mat);v.set(x,21,-12,GOLD if abs(x)==5 else LIGHT)
    v.goal('inhabited amber lantern hall',1,15,2)

def coral(v):
    # Five clear radiating loading piers extend the existing starfish arms;
    # every quay tip gets a distinct civic use and roof silhouette.
    for k in range(5):
        a=math.pi/2+k*math.tau/5
        ux,uz=math.cos(a),math.sin(a)
        for rr in range(31,35):
            cx,cz=round(rr*ux),round(rr*uz)
            v.disk(cx,cz,0,0,3,CUT if rr%2 else IVORY)
        cx,cz=round(35*ux),round(35*uz)
        # A six-block landing reaches the outboard supports and cargo fixtures
        # while remaining inside the authored 42-block geometry envelope.
        v.disk(cx,cz,0,0,6,CUT)
        if k:
            # The four outlying wharves use a continuous stone apron to ground
            # their stalls/gantries. The north approach keeps its original
            # open route at r29 and uses side ribs instead of covering it.
            v.disk(cx,cz,1,1,6,PRISM)
        else:
            v.disk(cx,cz,1,1,5,PRISM,2)
        # Anchor bollards and quay-edge lanterns establish scale from both
        # shoreline and harbor-court views.
        for sx,sz in ((-4,-4),(-4,4),(4,-4),(4,4)):
            x,z=cx+sx,cz+sz
            pillar(v,x,z,1,5,COLUMN,COP)
            v.set(x,6,z,LIGHT)
        if k==0:
            # North headland light: open octagonal keeper tower with a broad
            # lantern chamber and a visible turquoise cap.
            v.octagon(cx,cz,1,11,4,PRISM,2)
            v.octagon(cx,cz,1,10,2,AIR)
            v.octagon(cx,cz,12,15,4,IVORY,2)
            v.octagon(cx,cz,16,16,5,COP,2)
            v.line((cx+4,16,cz),(cx,16,cz),COP)
            v.column(cx+3,cz,12,20,COP)
            v.column(cx,cz,17,19,GOLD);v.set(cx,20,cz,LIGHT)
            v.box(cx-1,1,cz+4,cx+1,3,cz+4,AIR)
            v.goal('outer beacon dock',round(24*ux),1,round(24*uz))
        elif k==1:
            # Northeast fish exchange pavilion: broad hipped roof, raised
            # ice counter and separate drying rack at the leeward side.
            for dx,dz in ((-4,-4),(-4,4),(4,-4),(4,4)):pillar(v,cx+dx,cz+dz,1,7,LOG,COP)
            for y,r in ((8,6),(9,5),(10,4),(11,3),(12,2)):
                v.octagon(cx,cz,y,y,r,TEAL if y%2 else IVORY,max(0,r-2))
            v.box(cx-3,1,cz-1,cx+3,1,cz+1,WOOD)
            v.box(cx-2,2,cz,cx+2,3,cz,ICE)
            v.box(cx-6,2,cz-1,cx-6,6,cz+1,COP)
            v.goal('northeast fish quay',round(24*ux),1,round(24*uz))
        elif k==2:
            # Southeast customs house uses a vaulted two-bay facade and a
            # sealed ledger table, unlike the market's open canopy.
            v.box(cx-5,1,cz-4,cx+5,1,cz+4,SLATE)
            v.box(cx-5,2,cz-4,cx+5,8,cz+4,CUT)
            v.box(cx-4,2,cz-3,cx+4,7,cz+3,AIR)
            v.box(cx-2,2,cz+4,cx+2,5,cz+4,AIR)
            for x in (cx-4,cx+4):pillar(v,x,cz-3,2,8,COLUMN,COP)
            v.box(cx-4,9,cz-5,cx+4,9,cz+5,TEAL)
            v.box(cx-3,2,cz-2,cx+3,2,cz-1,WOOD)
            v.set(cx,3,cz-2,GOLD)
            v.goal('southeast customs pier',round(24*ux),1,round(24*uz))
        elif k==3:
            # Southwest net loft: open timber gantry, triangular line reels
            # and an elevated walk deck above cargo rather than another tower.
            for dx in (-5,5):
                for dz in (-4,4):v.column(cx+dx,cz+dz,1,9,LOG)
            v.box(cx-6,10,cz-5,cx+6,10,cz+5,COP)
            v.box(cx-5,11,cz-4,cx+5,11,cz+4,WOOD)
            for dx in (-4,-2,0,2,4):
                # Each diagonal net line is carried by a real foot and a
                # distinct upper gantry post rather than hanging in air.
                v.column(cx+dx,cz-4,1,4,LOG)
                v.column(cx+dx,cz+4,9,10,LOG)
                v.line((cx+dx,4,cz-4),(cx+dx,9,cz+4),CYAN,1)
            v.box(cx-2,1,cz-3,cx+2,1,cz+3,SLATE)
            v.set(cx,2,cz,GOLD)
            v.goal('southwest net loft quay',round(24*ux),1,round(24*uz))
        else:
            # Western tide office is a low round shell with a carved tidal
            # calendar, safe desk and exposed roof lantern.
            v.octagon(cx,cz,1,7,5,IVORY,3)
            v.octagon(cx,cz,1,6,3,AIR)
            v.octagon(cx,cz,8,8,6,TEAL,3)
            v.octagon(cx,cz,9,11,4,COP,2)
            v.line((cx+4,11,cz),(cx,11,cz),COP)
            v.column(cx+3,cz,8,15,COP)
            v.column(cx,cz,12,14,GOLD);v.set(cx,15,cz,LIGHT)
            v.box(cx-2,2,cz+3,cx+2,2,cz+3,WOOD)
            for dx,mat in ((-1,ICE),(0,GOLD),(1,AMETHYST)):v.set(cx+dx,3,cz+3,mat)
            v.goal('western tide office quay',round(24*ux),1,round(24*uz))
