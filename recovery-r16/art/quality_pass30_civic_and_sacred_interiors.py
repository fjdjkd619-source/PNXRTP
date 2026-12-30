"""Pass30: inhabited functions and distinct room identities across four roots."""
from __future__ import annotations
from architecture import *
PEARL="smooth_quartz"; AQUA="prismarine_bricks"; BLUEGLASS="light_blue_stained_glass"

def pearlward(v):
    # Dry lens-control alcoves at the observatory's side walls: brass survey
    # stations, catalog shelves and paired lamps face the contained windows.
    for side in (-1,1):
        for z in (-15,-7,0):
            x=side*9
            v.box(min(x,x+side),-5,z-2,max(x,x+side),-5,z+2,WOOD)
            v.box(min(x,x+side),-4,z-1,max(x,x+side),-4,z+1,COPPER)
            v.set(x+side,-3,z,AMETHYST if z==0 else LIGHT)
            for dz in (-2,2):
                v.box(x,-5,z+dz,x,-3,z+dz,BOOK)
                v.set(x+side,-2,z+dz,GOLD)
    # A two-bay pearl-tide lectern gives the command room a readable purpose;
    # central stair and protected codex chest remain completely open.
    for side in (-1,1):
        x=side*5
        v.box(min(x,x+side*2),-6,-2,max(x,x+side*2),-6,2,PEARL)
        v.box(min(x,x+side*2),-5,-2,max(x,x+side*2),-5,2,AQUA)
        for z in (-2,2):
            v.column(x+side*2,z,-5,-2,PEARL)
            v.set(x+side*2,-1,z,BLUEGLASS)

def morrowveil(v):
    # Royal hall receives a carved high dais, two inhabited archive bays, and
    # a canopy. All furniture hugs the room margins; the stair axis stays clear.
    v.box(-6,15,-26,6,15,-25,CUT)
    v.box(-4,16,-26,4,17,-25,AMETHYST)
    for side in (-1,1):
        x=side*8
        for z in (-24,-20,-16):
            v.box(min(x,x+side*2),15,z-1,max(x,x+side*2),15,z+1,WOOD)
            v.box(x+side,16,z-1,x+side,18,z+1,BOOK)
            v.set(x+side*2,16,z,LIGHT if z==-20 else GOLD)
        for y in (18,23,28):
            v.box(side*12,y,-26,side*12,y,-12,IVORY if y==23 else CUT)
        for z in (-27,-10):
            v.box(side*7,29,z,side*10,29,z,WOOD)
            v.set(side*8,30,z,GOLD)
    # Exterior gatehouse receives separate dark-glass heraldic panels and
    # stepped merlons, attached to its existing deep arch piers.
    for side in (-1,1):
        x=side*8
        v.box(x,5,36,x,11,38,DARK)
        v.box(x+side,6,37,x+side,10,37,AMETHYST)
        for y in (4,11):v.box(x-side,y,35,x+side*2,y,38,GOLD if y==11 else CUT)

def cypress(v):
    # Unique sacred-use details on four upper floors: scroll cupboards,
    # candle stands, and direction-specific shrine stones beside the stairs.
    for idx,y in enumerate((40,48,56,64)):
        r=17-(idx+5)
        side=1 if idx%2==0 else -1
        x=side*max(3,r-3)
        v.box(x,y+1,-2,x+side*2,y+1,2,WOOD)
        for z in (-2,2):
            v.box(x+side,y+2,z,x+side,y+4,z,BOOK)
            v.set(x+side,y+5,z,LIGHT if idx%2==0 else AMETHYST)
        v.box(x+side*2,y+2,-1,x+side*2,y+2,1,CUT)
        v.set(x+side*2,y+3,0,GOLD)
        # Carved eave-end bells have unequal lengths across the roof corners.
        for sx,sz in ((-1,-1),(1,-1),(-1,1),(1,1)):
            xx=sx*(r+3);zz=sz*(r+3)
            v.column(xx,zz,y-8,y-5,COPPER)
            v.box(xx-sx,y-5,zz-sz,xx+sx,y-5,zz+sz,WOOD)
            v.set(xx,y-4,zz,AMETHYST if (idx+sx+sz)%2 else GOLD)

def thornveil(v):
    # The dispatch wing becomes a genuine courier office: sorting cubbies,
    # route map, labelled satchels and a secure night-drop at the inner wall.
    for z in (-4,0,4,8):
        v.box(-16,1,z,-14,1,z+2,WOOD)
        v.box(-16,2,z,-15,4,z+2,BOOK)
        v.box(-14,2,z,-14,3,z+2,CUT)
        v.set(-14,4,z+1,AMETHYST if z==4 else GOLD)
    v.box(-17,5,2,-17,7,8,SLATE)
    v.box(-16,6,3,-16,6,7,AMETHYST)
    for z in (3,5,7):v.set(-16,6,z,GOLD if z==5 else TEAL)
    v.box(-10,1,2,-8,1,6,WOOD)
    for z in (2,6):v.column(-9,z,2,6,COLUMN)
    v.set(-9,7,4,LIGHT)
