"""Pass41: deeply articulated canal tower, serpent crest and raised crossing."""
from __future__ import annotations
from architecture import *
from architecture_study03 import supported_stair
BLUE='blue_stained_glass';COP='cut_copper'

def serpent(v):
    # Two recessed outer frames and a third narrow inner rib give the broad
    # central palace façade actual depth, pilasters, sill courses and a
    # readable window rhythm instead of a single blank rectangular wall.
    for depth,half,top,stone,band in ((31,13,27,SLATE,TEAL),(33,10,29,PRISM,GOLD),(35,7,31,IVORY,AMETHYST)):
        for x in (-half,half):
            v.column(x,-depth,1,top,stone)
            for y in (6,13,20,top):v.box(x-1,y,-depth-1,x+1,y,-depth-1,band)
        for y in (6,13,20,top):v.box(-half,y,-depth-1,half,y,-depth-1,band)
        for x in range(-half+2,half-1,4):
            v.box(x,8,-depth-2,x+1,18,-depth-2,ICE if x%2 else BLUE)
            v.box(x-1,7,-depth-2,x+2,7,-depth-2,GOLD)
            v.box(x-1,19,-depth-2,x+2,19,-depth-2,IVORY)
    # The upper crown receives a segmented serpentine crest: raised spine,
    # uneven dorsal fins and paired jewel scales follow the existing coil
    # head without copying its silhouette or blocking the palace interior.
    path=[(-14,34,-18),(-12,39,-18),(-8,43,-17),(-3,46,-16),(2,47,-15),(7,44,-15),(11,40,-16),(14,35,-18)]
    for a,b in zip(path,path[1:]):v.line(a,b,TEAL,2)
    for i,(x,y,z) in enumerate(path[1:-1]):
        v.line((x,y,z),(x+(1 if i%2 else -1),y+4,z),IVORY,1)
        v.set(x,y+1,z-2,GOLD if i%2 else AMETHYST)
    # Raised canal crossing joins palace promenade to both flanking channels.
    # It bridges water overhead, so no cell or flow is replaced.
    v.box(-2,14,-10,2,14,9,SLATE)
    v.box(-21,14,5,21,14,9,IVORY)
    supported_stair(v,0,23,0,9,1,14,3,IVORY)
    for x in (-21,-17,-12,-8,8,12,17,21):
        pillar(v,x,5,15,18,COLUMN,TEAL if x<0 else GOLD)
        v.set(x,19,5,LIGHT)
    for x in (-20,-16,-12,-8,8,12,16,20):
        v.box(x,15,5,x,16,9,TEAL if x<0 else PRISM)
    v.goal('serpent canal crest bridge',0,15,7)
    # Turn the featureless palace box into a true ceremonial elevation.  The
    # three bays are recessed through the outer wall and glazed one block
    # behind it; all stone ribs are attached to the existing keep, not a
    # floating ornamental screen.
    # Four narrow lancets are actual openings at three levels, with dark
    # reveals and colored panes sitting in the inner plane.
    for cx in (-10,10):
        for y0,y1 in ((5,12),(18,25)):
            v.box(cx-1,y0,-30,cx+1,y1,-30,AIR)
            v.box(cx,y0+1,-29,cx,y1-1,-29,BLUE)
            for x in (cx-2,cx+2):
                v.column(x,-31,y0,y1,IVORY)
                v.box(x-1,y0-1,-32,x+1,y0-1,-30,GOLD)
                v.box(x-1,y1+1,-32,x+1,y1+1,-30,TEAL)
            # Canted canopy, sill, and tiny engaged supports cast real
            # shadows and visibly step forward from the wall plane.
            v.box(cx-4,y0-2,-33,cx+4,y0-2,-30,SLATE)
            v.box(cx-4,y1+2,-33,cx+4,y1+2,-30,PRISM)
            for x in (cx-3,cx+3):
                pillar(v,x,-32,y0-1,y0+1,COLUMN,GOLD)
                pillar(v,x,-32,y1-1,y1+1,COLUMN,TEAL)
    # Central 2-storey rose window: a broad pointed arch and radial stone
    # tracery make the tower read as a palace rather than a blank cube.
    for x in range(-7,8):
        top=30-abs(x)//2
        v.box(x,top,-32,x,top,-30,IVORY if x%2 else GOLD)
        if abs(x)<=5:
            v.box(x,20,-30,x,top-1,-30,AIR)
            v.box(x,20,-29,x,top-2,-29,BLUE if x%3 else AMETHYST)
        if x%2==0:
            v.line((0,21,-33),(x,top-1,-33),TEAL,1)
    for y in (18,20,22):
        v.box(-7,y,-33,7,y,-32,GOLD if y==22 else PRISM)
    # Projecting inhabited gallery decks at both storeys, with parapets,
    # load-bearing colonnettes, and separate alcove silhouettes.
    for y0,depth,half,accent in ((13,-34,14,TEAL),(26,-35,12,GOLD)):
        v.box(-half,y0,depth,half,y0,depth+4,SLATE)
        v.box(-half,y0+1,depth,half,y0+1,depth,IVORY)
        for x in range(-half,half+1,3):
            v.column(x,depth+3,y0+1,y0+5,accent if x%2 else TEAL)
            v.set(x,y0+6,depth+3,GOLD if x%2 else LIGHT)
        for x in (-half,half):
            v.column(x,depth+1,y0+1,y0+8,accent)
            v.box(x-1,y0+8,depth,x+1,y0+8,depth+5,IVORY)
    # Unequal flanking lantern turrets break the keep's rectangular skyline;
    # each turret has a different roof and a visible open upper chamber.
    for side,h,mat in ((-1,45,TEAL),(1,40,GOLD)):
        x=side*17;z=-29
        v.octagon(x,z,1,h-5,5,PRISM,3)
        v.octagon(x,z,1,h-6,3,AIR)
        for yy in (8,16,24,h-5):v.octagon(x,z,yy,yy,6,IVORY,3)
        v.octagon(x,z,h-4,h-1,7,TEAL if side<0 else COP,4)
        for yy in range(h,h+7):
            rr=max(1,5-(yy-h)//2)
            v.octagon(x,z,yy,yy,rr,mat if yy%2 else IVORY,max(0,rr-2))
        v.set(x,h+7,z,LIGHT)
        v.line((side*14,28,-31),(x,36,z),IVORY,2)
        v.line((side*14,28,-27),(x,36,z),TEAL,1)
    # The long side elevations also receive real paired lancets.  Their
    # frames are on the outside of the existing walls, while the central
    # circulation aisle and all recorded chest positions stay untouched.
    for side in (-1,1):
        for zc in (-25,-18,-11):
            for y0,y1 in ((5,12),(18,25)):
                # Surface-set dark glazed panels articulate the wall without
                # cutting a disconnecting notch through the authored shell.
                v.box(side*16,y0,zc-1,side*16,y1,zc+1,DARK)
                v.box(side*16,y0+1,zc,side*16,y1-1,zc,BLUE if zc!=-18 else AMETHYST)
                for zz in (zc-2,zc+2):
                    v.column(side*18,zz,y0-1,y1+1,IVORY if zc==-18 else PRISM)
                    v.box(side*18,y0-1,zz-1,side*18,y0-1,zz+1,GOLD)
                    v.box(side*18,y1+1,zz-1,side*18,y1+1,zz+1,TEAL)
                v.box(side*19,y0-2,zc-3,side*19,y0-2,zc+3,SLATE)
                v.box(side*19,y1+2,zc-3,side*19,y1+2,zc+3,IVORY)
        # A pair of flying buttresses physically land on the keep's shoulder.
        for zc in (-27,-10):
            v.line((side*20,13,zc),(side*15,23,zc),TEAL,1)
            v.line((side*20,13,zc+2),(side*15,23,zc+2),IVORY,1)
