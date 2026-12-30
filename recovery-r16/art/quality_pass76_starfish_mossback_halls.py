"""P76: expressive starfish port and inhabited living turtle monument."""
from architecture import *
from architecture_study03 import supported_stair

def coral(v):
    # Five radiating raised galleries now carry the star-shaped silhouette
    # above the quay level. Each is a genuine open arcade, with its own
    # accent, arch rhythm and bay length, terminating at an actual pier.
    for k in range(5):
        a=math.pi/2+k*math.tau/5
        ux,uz=math.cos(a),math.sin(a);vx,vz=-uz,ux
        mat=(TEAL,COPPER,PRISM,TEAL,IVORY)[k]
        for r in (16,20,24,28):
            x,z=round(r*ux),round(r*uz)
            for s in (-1,1):
                xx,zz=round(x+3*s*vx),round(z+3*s*vz)
                v.box(xx-1,0,zz-1,xx+1,0,zz+1,CUT)
                pillar(v,xx,zz,1,10,COLUMN,mat)
                v.box(xx-1,10,zz-1,xx+1,11,zz+1,IVORY)
            for t in range(-3,4):
                xx,zz=round(x+t*vx),round(z+t*vz)
                yy=11+round(4*(1-abs(t)/3))
                v.box(xx,yy-1,zz,xx,yy,zz,IVORY)
                v.set(xx,yy+1,zz,mat)
        # A coral ridge along the radial galleries forms the five clear
        # arms of a unified monumental roof, open to docks on either side.
        for r in range(15,29):
            x,z=round(r*ux),round(r*uz)
            yy=16-round((r-15)*4/13)
            for t in (-1,0,1):
                xx,zz=round(x+t*vx),round(z+t*vz)
                v.box(xx,yy-1,zz,xx,yy,zz,mat)
        for s in (-1,1):
            v.line((round(16*ux+3*s*vx),10,round(16*uz+3*s*vz)),
                   (round(28*ux+3*s*vx),10,round(28*uz+3*s*vz)),PRISM,1)
    for side in (-1,1):
        v.line((side*14,10,-19),(side*14,16,-19),COLUMN,1)
        v.line((side*14,14,-19),(side*13,14,-18),IVORY,1)
        v.line((side*14,14,-19),(side*14,15,-17),IVORY,1)
        v.line((side*16,10,-23),(side*16,16,-23),COLUMN,1)
        v.line((side*16,10,-23),(side*14,10,-19),PRISM,1)
    # Tall central gallery's real windows: a starfish radial relief with
    # copper spines and sculpted blue tracery. Ground trade lanes preserved.
    for k in range(5):
        a=math.pi/2+k*math.tau/5
        x,z=round(13*math.cos(a)),round(13*math.sin(a))
        v.line((x,12,z),(0,24,0),IVORY,1)
        v.line((x,13,z),(0,25,0),TEAL,1)
    # An upper dockmaster chart room in the existing east hall.
    v.box(9,8,-14,21,8,0,CUT);v.box(9,9,-14,21,12,0,AIR)
    supported_stair(v,20,-2,20,-10,0,8,1,CUT)
    v.box(19,8,-11,20,8,-10,CUT);v.box(19,9,-11,20,11,-10,AIR)
    v.box(12,9,-12,16,9,-10,WOOD);v.set(14,10,-11,BOOK)
    v.box(10,9,-6,10,11,-3,BOOK)
    v.goal('Dockmaster upper star chart gallery',15,9,-7)
    supported_stair(v,20,-2,20,-10,0,8,1,CUT)

def turtle(v):
    # A clear expressive sculpted head with projecting brows, curved
    # cheek plates and rounded tapering snout. The old stone foundation
    # supports the actual habitable gatehouse in its neck.
    for x in (-7,7):
        v.box(x-2,7,32,x+2,10,34,MOSS)
        v.box(x-2,9,34,x+2,10,36,TEAL)
        v.box(x-1,7,35,x+1,8,36,IVORY)
        v.set(x,8,37,DARK)
        v.set(x,8,38,PRISM)
        v.line((x,4,36),(x,7,38),STONE,1)
    v.box(-5,3,36,5,4,38,SLATE)
    v.box(-4,5,37,4,6,39,MOSS)
    v.box(-3,5,39,3,5,40,CUT)
    v.box(-6,1,22,6,1,32,CUT)
    v.box(-5,2,23,5,5,31,AIR)
    v.box(-3,2,19,3,5,24,AIR)
    v.box(-5,2,26,-4,4,29,BOOK)
    v.box(3,2,26,5,2,29,WOOD);v.set(4,3,27,GOLD)
    v.goal('Living turtle neck caravan gatehouse',0,2,28)
    # Raised vaulted ribs define differentiated merchant and resting bays
    # beneath the shell, complete with stalls and sheltered chamber walls.
    for side in (-1,1):
        cx=side*17
        for z in (-13,13):
            for x in (cx-4,cx+4):
                pillar(v,x,z,1,12,COLUMN,TEAL)
                v.box(x-1,12,z-1,x+1,13,z+1,IVORY)
            arch(v,cx,1,z,3,10,1,IVORY,COPPER)
        for z in (-13,13):
            v.box(cx-3,1,z-2,cx+3,1,z+2,WOOD)
            v.set(cx,2,z,BOOK if side<0 else GOLD)
    # Ribbed carapace scales are physically raised following the original
    # surface. Six independent radial medallions read as organic armor
    # rather than featureless green checkerboard.
    for cx,cz in ((-16,-11),(0,-15),(16,-11),(-16,11),(0,15),(16,11)):
        for dx in range(-5,6):
            for dz in range(-4,5):
                d=(dx/5)**2+(dz/4)**2
                if .68<=d<=1.05:
                    x,z=cx+dx,cz+dz
                    for y in range(28,6,-1):
                        if v.at(x,y,z)>1:
                            if y+1<=29:v.set(x,y+1,z,TEAL if (dx+dz)%3 else IVORY)
                            break
