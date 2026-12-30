"""P81: monumental carved guardian and falcon sculptural identity."""
from architecture import *
from architecture_study03 import supported_stair
STONEWHITE='polished_diorite';TERRA='terracotta';OCHRE='red_sandstone';CREAM='smooth_sandstone'

def warden(v):
    # A recognizable sleeping giant: broad angled helmet cheeks,
    # recessed closed eyes, protruding nose and pointed flowing stone
    # beard. These continuous volumes are part of actual monument,
    # not a choice of colored blocks on a blank facade.
    for side in (-1,1):
        for j in range(10):
            x=side*(8+round(2*math.sin(j*math.pi/9)))
            yy=42+j
            v.box(x-1,yy,-7,x+1,yy,7,SLATE)
            if j%3==0:v.box(x-2,yy,4,x+2,yy,8,STONEWHITE)
        v.line((side*9,48,7),(side*3,45,11),STONEWHITE,1)
        v.box(side*5-2,46,8,side*5+2,46,10,SLATE)
        v.box(side*5-2,47,9,side*5+2,47,10,AMETHYST)
        v.line((side*9,41,7),(side*5,35,10),STONEWHITE,2)
        # Ear guard and helmet ridges, meaningful silhouette edges.
        v.octagon(side*11,-2,44,48,3,SLATE)
        v.column(side*11,-2,49,52,STONEWHITE);v.set(side*11,53,-2,GOLD)
        # Broad articulated shoulder armor with load-bearing sculpt
        # and a distinct three-tier spike silhouette.
        for i in range(3):
            x=side*(16+i*4);z=-8+i
            v.box(x-3,36-i,z-5,x+3,39-i,z+5,SLATE)
            v.box(x-2,40-i,z-3,x+2,42-i,z+3,STONEWHITE)
            v.line((x,42-i,z),(x+side*2,46-i,z-2),STONEWHITE,1)
            v.set(x+side*2,47-i,z-2,AMETHYST)
        # Real layered finger and knee plates accentuate the pose.
        for dx in (-5,-1,3):
            x=side*26+dx
            v.box(x-1,16,20,x+1,17,24,STONEWHITE)
            v.box(x-1,15,24,x+1,16,26,SLATE)
        v.line((side*20,13,16),(side*22,17,24),STONEWHITE,2)
    v.box(-2,43,9,2,46,11,STONEWHITE);v.box(-1,42,10,1,44,12,STONEWHITE)
    v.box(-5,40,9,5,41,10,SLATE)
    for x in range(-6,7):
        y=36- round(7*(1-abs(x)/6))
        v.box(x,y,9,x,40,11,STONEWHITE if x%3 else ANDESITE)
        v.line((x,40,9),(x,y,11),SLATE,1)
    # Back carved cloak is a huge garment of continuous stone folds
    # falling from shoulders to the garden; a dark inner layer and five
    # structural long folds visibly change both rear elevations.
    for side in (-1,1):
        for j in range(7):
            x=side*(3+j*3);z=-18-round(j*.5)
            v.line((side*(4+j*2),35,-13),(x,16,z),SLATE,2)
            v.line((x,16,z),(x+side*2,1,z+2),ANDESITE,2)
            v.line((side*(4+j*2),35,-14),(x,16,z-1),STONEWHITE,1)
    # A carved high rear shrine actually opens into the shoulder room
    # and gives the giant another functional ceremonial location.
    v.box(-6,24,-17,6,24,-10,CUT);v.box(-5,25,-16,5,31,-10,AIR)
    v.box(-7,25,-18,7,32,-17,SLATE)
    for x in (-6,6):pillar(v,x,-18,25,32,COLUMN,AMETHYST)
    arch(v,0,25,-18,5,7,1,STONEWHITE,SLATE)
    v.box(-3,25,-15,3,25,-13,WOOD);v.set(0,26,-14,AMETHYST)
    v.box(-2,24,-14,2,24,-9,CUT);v.box(-2,25,-14,2,27,-9,AIR)
    supported_stair(v,-5,2,-5,-11,13,24,3,STONEWHITE)
    v.box(-6,24,-12,-2,24,-11,STONEWHITE);v.box(-6,25,-12,-2,27,-11,AIR)
    v.goal('High rear guardian relic shrine',0,25,-12)

def falcon(v):
    # Broad articulated falcon wings over the mesa distinctly fan out
    # from the real shrine's existing shoulders. Two courses of pinions,
    # carved pale feather ridges and jewel tips read at full distance.
    for side in (-1,1):
        for i in range(9):
            a=(side*(6+i),34+i//3,-13)
            b=(side*(22+i),36+round(6*math.sin(i*math.pi/16)),-13-i//2)
            c=(side*(34+i),30+i*2,-16-i//2)
            v.line(a,b,OCHRE,2);v.line(b,c,CREAM,2)
            v.line((a[0],a[1]+1,a[2]+2),(b[0],b[1]+1,b[2]+2),COPPER,1)
            v.line((b[0],b[1]+1,b[2]+2),(c[0],c[1]+1,c[2]+2),CREAM,1)
            v.box(c[0]-1,c[1]-1,c[2],c[0]+1,c[1]+1,c[2]+1,TEAL)
        v.line((side*10,29,-14),(side*34,35,-20),OCHRE,2)
        # Stronger sculpted face with inset eyes and projected cheek ridges.
        v.box(side*5-2,37,-5,side*5+2,39,-3,CREAM)
        v.box(side*5-1,37,-3,side*5+1,38,-2,TEAL)
        v.set(side*5,38,-1,GOLD)
        v.line((side*7,40,-5),(side*4,40,-2),CREAM,1)
    v.line((0,35,-4),(0,32,1),CREAM,2)
    v.line((0,32,1),(0,29,0),COPPER,1)
    # A monumental rear rock-cut temple, broad inner nave and projecting
    # colonnade, integrated in the old mesa and linked to shrine level.
    v.box(-17,11,-48,17,11,-20,CREAM)
    v.box(-16,12,-47,16,24,-21,AIR)
    v.box(-17,12,-49,17,26,-48,OCHRE)
    for x in (-16,-10,0,10,16):
        pillar(v,x,-49,12,27,COLUMN,COPPER)
        v.box(x-2,11,-51,x+2,12,-47,CREAM)
        v.box(x-2,25,-51,x+2,26,-47,CREAM)
        v.box(x-1,27,-50,x+1,29,-48,TEAL)
    for x in (-12,0,12):
        arch(v,x,12,-50,4,12,1,CREAM,COPPER)
    # Whole strong temple elevation has winged pediment, graduated
    # roof tiers and a bold central scarab-like gemstone relief.
    for x in range(-18,19):
        yy=28+round(8*(1-abs(x)/18))
        v.box(x,yy-2,-50,x,yy,-47,OCHRE)
        v.box(x,yy+1,-51,x,yy+1,-48,CREAM)
        if x%4==0:v.set(x,yy+2,-50,TEAL)
    for x in (-12,12):
        v.box(x-3,12,-44,x+3,12,-41,WOOD);v.set(x,13,-43,BOOK)
        for z in (-40,-32):pillar(v,x,z,12,24,COLUMN,COPPER)
    v.box(-4,11,-24,4,11,-20,CUT);v.box(-4,12,-24,4,16,-20,AIR)
    v.goal('Rear monumental falcon temple nave',0,12,-40)
