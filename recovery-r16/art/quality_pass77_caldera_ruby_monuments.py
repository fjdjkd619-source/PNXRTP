"""P77: monumental volcanic cliff skyline and layered ruby gate towers."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
BLACK='blackstone';RED='red_nether_brick';EMBER='orange_stained_glass'
RUBY='red_stained_glass';REDSTONE='red_sandstone';CREAM='smooth_sandstone';CLAY='red_terracotta'

def sablefire(v):
    # A full rear volcanic ridge citadel rises from the former largely
    # monotonous geology. The western furnace keep is broad and angular,
    # eastern heraldic chapel a slender stepped vaulted building.
    for cx,cz,r,high in ((-25,-39,12,46),(15,-42,10,57)):
        v.box(cx-r,14,cz-r,cx+r,14,cz+r,CUT)
        v.box(cx-r,15,cz-r,cx+r,high-8,cz+r,BLACK)
        v.box(cx-r+2,15,cz-r+2,cx+r-2,high-9,cz+r-2,AIR)
        v.box(cx-3,15,cz+r-2,cx+3,22,cz+r,AIR)
        for z in (cz-r,cz+r):
            for x in (cx-r+2,cx-4,cx+4,cx+r-2):
                v.box(x-1,15,z-1,x+1,high-8,z+1,SLATE)
                v.box(x-2,15,z-2,x+2,16,z+2,RED)
                for y in range(24,high-8,9):
                    v.box(x-1,y,z-2,x+1,y+1,z+2,COPPER)
                    v.box(x,y+2,z-1,x,y+5,z+1,EMBER)
                v.line((x,high-9,z),(x,high-2,z),COLUMN,1)
        for x in (cx-r,cx+r):
            for z in range(cz-r+3,cz+r,6):
                v.line((x,15,z),(x,high-10,z),SLATE,1)
                v.box(x-1,25,z-2,x+1,29,z+2,EMBER)
                v.box(x-2,24,z-3,x+2,24,z+3,RED)
                v.box(x-2,30,z-3,x+2,30,z+3,COPPER)
        # Rear and side elevations have actual pointed double portals
        # and buttresses with contrast from red and copper masonry.
        for z in (cz-r-1,cz+r+1):
            arch(v,cx,15,z,5,12,2,SLATE,RED)
            arch(v,cx,15,z+(1 if z<cz else -1),4,9,1,IVORY,COPPER)
        if cx<0:
            v.box(cx-r-1,high-7,cz-r-1,cx+r+1,high-6,cz+r+1,RED)
            for x in range(cx-r,cx+r+1,4):
                for z in (cz-r,cz+r):
                    v.box(x-1,high-5,z-1,x+1,high-2,z+1,SLATE)
                    v.set(x,high-1,z,COPPER)
            for x,z,h in ((cx-r+3,cz-7,high+5),(cx+r-3,cz+7,high+1)):
                v.octagon(x,z,high-7,h-4,4,SLATE,2)
                for y in range(h-3,h+1):v.octagon(x,z,y,y,max(1,3-(y-h+3)//2),RED)
                v.column(x,z,h-1,h+1,COPPER)
        else:
            for x in range(cx-r-1,cx+r+2):
                yy=high-7+round(10*(1-abs(x-cx)/(r+1)))
                v.box(x,yy-2,cz-r-1,x,yy,cz+r+1,RED)
                if x%3==0:v.box(x,yy+1,cz-r-1,x,yy+1,cz+r+1,COPPER)
            for x in (cx-r+2,cx+r-2):
                v.column(x,cz-r,high-8,high+5,SLATE)
                v.octagon(x,cz-r,high+3,high+5,2,RED);v.set(x,high+6,cz-r,COPPER)
        v.box(cx-5,15,cz-6,cx-3,15,cz-3,WOOD);v.set(cx-4,16,cz-4,COPPER)
        v.box(cx+3,15,cz-6,cx+5,18,cz-4,BOOK)
        v.goal('West caldera furnace guild citadel' if cx<0 else 'East volcanic heraldic chapel',cx,15,cz)
        # Access from the existing raised throne room, through a terrace
        # over actual rock. The ground gates and protected chests stay clear.
        a,b=sorted((cx,0));v.box(a,14,-30,b,14,-27,CUT);v.box(a,15,-30,b,18,-27,AIR)
        v.box(cx-2,14,cz+r-1,cx+2,14,-27,CUT);v.box(cx-2,15,cz+r-1,cx+2,18,-27,AIR)
    # Elevated cliff bridge joins the two existing rear crowns and
    # transforms the skyline into a genuine defensive complex.
    v.box(-25,29,-39,15,29,-36,SLATE);v.box(-25,30,-39,15,32,-36,AIR)
    for x in range(-23,16,6):
        for z in (-40,-35):
            pillar(v,x,z,27,34,COLUMN,COPPER)
            v.line((x,24,z),(x,29,z),SLATE,1)
        v.box(x-1,35,-40,x+1,35,-35,RED)
    for x in range(-25,16):v.box(x,36,-40,x,36,-35,BLACK)
    # Upper ridge crossing is an actual explorable defensive gallery,
    # reachable from both large new halls by supported stone stairs.
    for cx,cz,r in ((-25,-39,12),(15,-42,10)):
        v.box(cx-r+2,29,cz-r+2,cx+r-2,29,cz+r-2,CUT)
        v.box(cx-r+2,30,cz-r+2,cx+r-2,34,cz+r-2,AIR)
        ex,ez=supported_spiral(v,cx,cz,14,29,4)
        v.box(ex,30,ez,ex,32,ez,AIR)
        v.box(cx-2,29,-39,cx+2,29,-36,CUT)
        v.box(cx-2,30,-39,cx+2,32,-36,AIR)
        v.box(cx-2,30,cz-6,cx+2,30,cz-5,WOOD)
        v.set(cx,31,cz-6,BOOK)
    v.box(-25,29,-39,15,29,-36,CUT)
    v.box(-25,30,-39,15,32,-36,AIR)
    v.goal('High volcanic ridge defended bridge',0,30,-38)


def ruby(v):
    # The twin towers become vividly layered carved red/cream sandstone
    # and teal glazed oriels rather than pale repeated ring cylinders.
    # Both high chambers are physically accessible from the gate gallery.
    for cx,h,deck in ((-16,37,33),(16,31,26)):
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(8*math.cos(a));z=-5+round(8*math.sin(a))
            dx=round(math.cos(a));dz=round(math.sin(a))
            for y in range(7,h-5,9):
                v.box(x-1,y,z-1,x+1,y+5,z+1,RUBY)
                for d in (-1,1):
                    xx=x+dx+d*dz;zz=z+dz-d*dx
                    v.box(xx-1,y-1,zz-1,xx+1,y-1,zz+1,REDSTONE)
                    v.box(xx,y,zz,xx,y+5,zz,CLAY)
                    v.box(xx-1,y+6,zz-1,xx+1,y+6,zz+1,CREAM)
                v.box(x-1,y+7,z-1,x+1,y+7,z+1,TEAL)
        for y in (12,23,h):
            v.octagon(cx,-5,y,y,9,REDSTONE,7)
            v.octagon(cx,-5,y+1,y+1,9,COPPER,8)
        # Sculpted crowns: red and copper tiled pointed dome versus blue
        # green terraced lantern. Existing top height stays unchanged.
        top=h+(13 if cx<0 else 8)
        for y in range(h+2,top):
            r=max(2,8-(y-h-2)//(2 if cx<0 else 1))
            v.octagon(cx,-5,y,y,r,CLAY if cx<0 else TEAL,max(0,r-2))
            if y%3==0:v.octagon(cx,-5,y,y,r+1,CREAM,r)
        v.octagon(cx,-5,16,16,5,CUT);v.octagon(cx,-5,17,20,4,AIR)
        v.octagon(cx,-5,deck,deck,5,CREAM);v.octagon(cx,-5,deck+1,deck+5,4,AIR)
        sx=1 if cx<0 else -1
        a,b=sorted((cx,cx+sx*7))
        v.box(a,16,-7,b,16,-3,CREAM);v.box(a,17,-7,b,20,-3,AIR)
        ex,ez=supported_spiral(v,cx,-5,16,deck,3)
        v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-1,deck+1,-7,cx+1,deck+1,-6,WOOD);v.set(cx,deck+2,-7,BOOK if cx<0 else GOLD)
        v.goal('West high spice customs ledger chamber' if cx<0 else 'East high silk merchant survey chamber',cx,deck+1,-5)
    v.column(-16,-5,37,55,REDSTONE)
    v.box(-24,37,-6,-16,38,-4,CREAM)
    v.box(-18,37,-7,-14,38,-3,CREAM)
    v.box(-17,38,-6,-15,39,-4,COPPER)
    # Deep contrasting central arch tracery, red masonry and visual gold
    # ribs not just another flat sandstone facade.
    for z in (-13,-11,-8):
        arch(v,0,3,z,7,15,1,CLAY,CREAM)
        arch(v,0,3,z+1,5,12,1,REDSTONE,COPPER)
    for x in (-7,7):
        v.box(x-1,3,-15,x+1,18,-14,CLAY)
        v.box(x-2,18,-15,x+2,19,-13,CREAM)
    for x in range(-9,10):
        y=24+round(7*(1-abs(x)/9))
        v.box(x,y-1,-10,x,y,-9,REDSTONE);v.set(x,y+1,-10,TEAL if x%3 else GOLD)
