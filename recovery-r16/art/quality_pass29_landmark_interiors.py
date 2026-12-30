"""Pass29: four distinct landmark finishings with function-specific detail."""
from __future__ import annotations
from architecture import *

def colossus(v):
    # The helmet viewport gets a true layered brow and cheek archivolts.
    # All relief is tied directly to the existing stained-glass face plane.
    for side in (-1,1):
        x=side*7
        for y in (93,94,98,99):
            v.box(x-4,y,13,x+4,y,14,IVORY if y%2 else CUT)
        for xx in (side*3,side*11):
            v.box(xx,94,13,xx,98,15,TEAL)
            v.box(xx-side,95,14,xx-side,97,15,GOLD)
        for xx in range(side*4,side*11,side*2):
            rise=round((abs(xx)-4)*.35)
            v.box(xx,99+rise,12,xx,100+rise,14,IVORY if abs(xx)%4 else GOLD)
            v.set(xx,101+rise,13,TEAL)
        v.set(side*7,102,14,LIGHT)

def worldheart(v):
    # Four inhabited sky-garden loggias are nested against the four pedestal
    # ribs. Their low parapets and distinct plant beds are attached to the
    # existing flight structure; no bearing or traversal cells are removed.
    for side in (-1,1):
        for zc in (-7,7):
            x=side*13
            v.box(x,6,zc-3,x+side*7,6,zc+3,CUT)
            for z in (zc-3,zc+3):
                v.box(x,7,z,x+side*7,8,z,TEAL)
                v.set(x+side*3,9,z,LIGHT)
            for dx in (2,5,7):
                xx=x+side*dx
                v.column(xx,zc-3,7,10,COLUMN);v.column(xx,zc+3,7,10,COLUMN)
            v.box(x+side*2,7,zc-1,x+side*5,7,zc+1,GARDEN)
            v.column(x+side*3,8,zc,10,LOG);v.disk(x+side*3,zc,10,11,2,LEAF)
            v.box(x+side*6,7,zc-1,x+side*6,8,zc+1,WOOD)
            v.set(x+side*6,9,zc,LIGHT)

def artificer(v):
    # The upper vault becomes a functioning guild workshop: segmented bronze
    # benches, tool racks and an open inspection dais, all clear of the stair.
    for side in (-1,1):
        x=side*7
        v.box(x,14,-4,x+side*3,14,2,CUT)
        for z in (-3,-1,1):
            v.box(x+side,z*0+15,z,x+side*3,15,z,WOOD)
            v.set(x+side*2,16,z,GOLD if z==1 else AMETHYST)
        for z in (-4,2):
            v.column(x+side*3,z,14,18,COLUMN)
            v.box(x+side*4,17,z-1,x+side*4,17,z+1,CUT)
    # A differentiated toothed crown and four unequal chimneys make the
    # central labyrinth tower legible above its concentric gate rings.
    # A real octagonal annular plinth ties every crown buttress into the
    # existing central tower wall before its unequal pinnacles rise.
    v.octagon(0,0,31,31,14,CUT,11)
    for k in range(16):
        a=k*math.tau/16;x=round(13*math.cos(a));z=round(13*math.sin(a))
        h=34+(k%4)*2
        v.column(x,z,31,h,TEAL if k%2 else GOLD)
        v.set(x,h+1,z,LIGHT if k%4==0 else AMETHYST)

def scorpion(v):
    # Reinforce the living carapace silhouette with paired fluted ribs and
    # bronze heraldic inlays. These sit on the exterior curve, not the gallery.
    for side in (-1,1):
        for z in (-17,-10,-3,4,11,18):
            for y in range(10,25,2):
                rx=round(21*math.sqrt(max(.035,1-((y-15)/17)**2))*math.sqrt(max(.03,1-(z/26)**2)))
                x=side*(rx+1)
                v.box(x,y,z,x,y+1,z+1,IVORY if y%4==0 else TEAL)
            x=side*round(21*math.sqrt(max(.035,1-((18-15)/17)**2))*math.sqrt(max(.03,1-(z/26)**2)))
            v.box(x,11,z-1,x+side*2,12,z+1,GOLD)
            v.set(x+side*2,13,z,AMETHYST)
    # Pincer guardhouses receive differentiated, stepped roof caps on the
    # existing towers, with no blocks placed in the entrance aisle.
    for side,h,rad in ((-1,18,5),(1,23,6)):
        cx=side*19;cz=25
        for rise in range(5):
            r=max(1,rad-rise)
            v.octagon(cx,cz,h+rise,h+rise,r,SLATE if rise%2 else CUT,max(0,r-2))
        for dx,dz in ((rad-1,0),(-(rad-1),0),(0,rad-1),(0,-(rad-1))):
            v.column(cx+dx,cz+dz,h,h+4,COLUMN)
            v.set(cx+dx,h+5,cz+dz,GOLD)
