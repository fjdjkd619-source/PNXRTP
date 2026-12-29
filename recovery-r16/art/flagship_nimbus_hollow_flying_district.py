"""Nimbus Hollow Flying District: three irregular floating inhabited islands,
graded suspended bridges, multi-level housing, council hall and under-island archive.
Author geometry only, no natural floating registration claim."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_nimbus_hollow_flying_district"
CHESTS={
    (-53,1,7):("Nimbus Lower Merchant",[]),
    (-55,1,-9):("Nimbus Cloud Ferryman",[]),
    (0,11,-18):("Nimbus Council Archive",[]),
    (54,21,6):("Nimbus Upper Guild",[]),
    (5,11,15):("Nimbus Skygarden Offering",[]),
    (0,3,-15):("Nimbus Hidden Root Treasury",[]),
}
SPAWNERS={}
PALE="calcite"; IRIS="purple_terracotta"; COP="oxidized_copper"; WOOD2="spruce_planks"; ROCK="tuff"
def nimbus_hollow_flying_district():
    v=Voxels(radius=82,low=-35,high=87)
    # Three geological islands, each descending into an off-centre tapered
    # rocky root. Heights, outline, horizontal displacement all differ.
    for cx,cz,top,r,depth,phase in ((-55,1,0,21,26,.7),(0,-5,10,25,35,2.1),(55,2,20,21,25,4.0)):
        for y in range(top-depth,top+1):
            t=(y-(top-depth))/depth
            rr=max(1,round(r*t**.62))
            xx=cx+round(4*(1-t)*math.sin(phase+t*2));zz=cz+round(3*(1-t)*math.cos(phase+t*2))
            v.octagon(xx,zz,y,y,rr,ROCK if y<top else GARDEN)
            if y%5==0:v.box(xx-rr,y,zz-1,xx+rr,y,zz+1,SLATE)
        # Unique satellite rock fins anchored into the island body.
        for dx,dz in ((-r//2,5),(r//2,-6),(0,-r//2)):
            for y in range(top-depth//2,top+1):
                q=max(1,round(5*(y-top+depth//2)/(depth//2)))
                v.octagon(cx+dx,cz+dz,y,y,q,ANDESITE if y<top else MOSS)
    # A fourth off-axis garden islet gives the archipelago a non-linear
    # composition. Each rock root ends in a sculpted hanging crystal.
    for y in range(-13,5):
        rr=max(1,round(10*((y+13)/17)**.65))
        v.octagon(0,34,y,y,rr,ROCK if y<4 else GARDEN)
    for cx,cz,bottom,top in ((-55,1,-29,-20),(0,-5,-33,-20),(55,2,-10,0),(0,34,-17,-8)):
        v.column(cx,cz,bottom,top,AMETHYST)
        for y in range(bottom+1,top+1):
            v.octagon(cx,cz,y,y,max(1,round(4*(y-bottom)/(top-bottom))),AMETHYST if y%3 else GOLD)
    # Truly supported rising suspended bridges, each with arch ribs,
    # walkable decks and decorative rails. Bridge trajectories staggered.
    supported_stair(v,-41,8,-12,8,0,10,5,CUT)
    supported_stair(v,16,-7,43,-7,10,20,5,IVORY)
    for x0,x1,z,y0,y1 in ((-41,-12,8,0,10),(16,43,-7,10,20)):
        span=x1-x0
        for x in range(x0,x1+1):
            y=round(y0+(y1-y0)*(x-x0)/span)
            for zz in (z-3,z+3):
                v.box(x,y-2,zz,x,y,zz,STONE)
                if x%3==0:
                    v.column(x,zz,y+1,y+3,COLUMN);v.set(x,y+4,zz,LIGHT)
            v.box(x,y-2,z-3,x,y-1,z+3,STONE)
        for side in (-1,1):
            zz=z+side*3
            for x in range(x0,x1+1):
                y=round(y0+(y1-y0)*(x-x0)/span)-round(5*math.sin(math.pi*(x-x0)/span))
                v.box(x,y-1,zz,x,y+1,zz,PALE)
    supported_stair(v,0,18,0,27,10,4,3,IVORY)
    for z in range(18,28):
        y=round(10-6*(z-18)/9)
        v.box(-2,y-2,z,2,y-1,z,STONE)
        for x in (-2,2):
            v.box(x,y-1,z,x,y,z,CUT)
            if z%3==0:v.column(x,z,y+1,y+3,COLUMN);v.set(x,y+4,z,LIGHT)
    # Lower island dense merchant ward, small but distinct inhabited
    # buildings, raised timber balconies, ferry office and market street.
    for cx,cz,w,d,h,col in ((-66,-11,7,6,9,WOOD2),(-51,-11,6,7,12,PALE),(-66,11,6,7,8,IRIS),(-50,12,7,6,10,WOOD2)):
        v.box(cx-w,0,cz-d,cx+w,0,cz+d,STONE)
        v.box(cx-w,1,cz-d,cx+w,h,cz+d,col)
        v.box(cx-w+1,1,cz-d+1,cx+w-1,h-1,cz+d-1,AIR)
        v.box(cx-2,1,cz+d-1,cx+2,4,cz+d+1,AIR)
        for x in (cx-w,cx,cx+w):
            for z in (cz-d,cz+d):pillar(v,x,z,1,h+1,LOG,IVORY)
        for x in range(cx-w+2,cx+w,4):
            for z in (cz-d,cz+d):v.box(x-1,4,z,x+1,7,z,ICE)
        for x in range(cx-w-1,cx+w+2):
            yy=h+2+round((5 if cz<0 else 3)*(1-abs(x-cx)/(w+1)))
            v.box(x,yy,cz-d-1,x,yy,cz+d+1,COP if cz<0 else IRIS)
            v.box(x,h+1,cz-d,x,yy-1,cz-d,col)
        for x in (cx-3,cx+3):
            v.box(x-1,1,cz-d+2,x+1,1,cz-d+3,WOOD);v.set(x,2,cz-d+2,LANTERN)
    # Merchant square and public access alley, then middle island civic hall.
    v.box(-73,0,-1,-42,0,2,CUT)
    v.box(-60,0,-17,-57,0,18,STONE)
    for x in (-69,-48):
        for z in (-1,3):pillar(v,x,z,1,5,LOG,IVORY)
        v.box(x-3,6,-2,x+3,6,4,IRIS);v.box(x-2,1,0,x+2,1,1,WOOD)
    v.box(-56,0,3,-51,0,13,CUT);v.box(-56,1,3,-51,3,13,AIR)
    # Main island central palace/council hall, deep Gothic windows,
    # asymmetrical towers and high civic galleries.
    v.box(-12,10,-25,12,10,-7,CUT)
    v.box(-12,11,-25,12,27,-7,PALE);v.box(-10,11,-23,10,26,-9,AIR)
    v.box(-3,11,-9,3,16,-6,AIR)
    for x in (-11,-6,6,11):
        for z in (-26,-6):pillar(v,x,z,11,28,COLUMN,COP)
    for x in (-8,0,8):arch(v,x,12,-6,4,12,1,IVORY,IRIS)
    v.box(-3,11,-7,3,16,-6,AIR)
    for side in (-1,1):
        for z in (-21,-16,-11):
            x=side*12
            v.box(x,15,z-1,x,23,z+1,'purple_stained_glass')
            pillar(v,x+side,z-2,11,27,COLUMN,COP)
            v.box(min(x,x+side*2),24,z-2,max(x,x+side*2),25,z+2,IVORY)
    for x in range(-14,15):
        y=29+round(11*(1-abs(x)/14))
        v.box(x,y,-27,x,y+1,-5,IRIS)
        if x%4==0:v.box(x,y+2,-27,x,y+2,-5,COP)
        v.box(x,28,-25,x,y-1,-25,PALE)
    for cx,cz,h in ((-14,-19,45),(14,-12,51)):
        v.octagon(cx,cz,10,h,6,PALE,4)
        for y in range(15,h,7):v.octagon(cx,cz,y,y,7,IRIS,5)
        for x,z in circle_points(cx,cz,5)[::4]:pillar(v,x,z,11,h,COLUMN,COP)
        for y in range(h+1,h+10):
            rr=max(1,6-(y-h-1)//2)
            v.octagon(cx,cz,y,y,rr,IRIS,max(0,rr-2))
        v.box(cx-2,h+8,cz-2,cx+2,h+9,cz+2,PALE);finial(v,cx,cz,h+9,GOLD)
    for x in (-7,7):
        v.box(x-2,11,-22,x+2,11,-20,WOOD);v.set(x,12,-21,LANTERN)
        v.box(x-2,11,-12,x+2,13,-11,BOOK)
    v.box(-12,10,-7,12,10,-3,CUT)
    v.box(-12,19,-6,12,20,-4,PALE)
    # Sky garden on main island: surrounding paths and contained fountain.
    v.box(-14,10,5,14,10,22,CUT);mosaic(v,0,13,10,9,IVORY,COP)
    v.disk(0,15,9,9,5,PALE);v.disk(0,15,10,10,5,COP)
    v.disk(0,15,10,10,3,WATER);v.column(0,15,10,13,PRISM);v.set(0,14,15,LIGHT)
    for x,z in ((-9,3),(9,6),(-10,18),(10,18)):
        v.column(x,z,10,17,LOG);v.disk(x,z,17,18,4,LEAF);v.disk(x,z,19,19,2,LEAF2)
    # Garden island pavilion with a completely separate shape and
    # asymmetrical vegetation, balcony and an actual accessible room.
    v.octagon(0,34,4,4,8,CUT)
    for x,z in circle_points(0,34,6)[::3]:pillar(v,x,z,5,11,COLUMN,COP)
    for y in range(12,20):
        rr=max(1,round(8*(1-(y-12)/8)**.72))
        v.octagon(0,34,y,y,rr,COP,max(0,rr-2))
    v.box(-2,19,32,2,20,36,PALE);finial(v,0,34,20,GOLD)
    for x,z in ((-5,35),(5,35),(0,40)):
        v.column(x,z,4,8,LOG);v.disk(x,z,8,9,2,LEAF2)
    # Upper island residential and craft district. Individual shop
    # footprint, watch pavilion and bridge gate, not a clone of lower houses.
    v.box(42,20,-7,67,20,16,IVORY)
    v.box(46,21,-4,62,33,12,STONE);v.box(48,21,-2,60,32,10,AIR)
    v.box(45,21,3,48,26,7,AIR)
    for x in (46,54,62):
        for z in (-4,12):pillar(v,x,z,21,34,COLUMN,COP)
    for x in range(45,64):
        y=35+round(7*(1-abs(x-54)/10))
        v.box(x,y,-6,x,y,14,COP)
        v.box(x,34,-4,x,y-1,-4,STONE)
    for x in (50,58):
        v.box(x-2,21,0,x+2,21,2,WOOD);v.set(x,22,1,LANTERN)
        v.box(x-2,21,7,x+2,23,9,BOOK)
    # Upper island watchtower above cliff edge with distinctive tiled roof.
    v.octagon(66,-7,20,20,8,CUT);v.octagon(66,-7,21,39,7,PALE,5)
    v.octagon(66,-7,21,38,4,AIR);v.box(59,21,-9,62,27,-5,AIR)
    for x,z in circle_points(66,-7,6)[::4]:pillar(v,x,z,21,39,COLUMN,IRIS)
    for y in range(40,50):
        rr=max(1,round(8*(1-(y-40)/10)**.7))
        v.octagon(66,-7,y,y,rr,IRIS,max(0,rr-2))
    finial(v,66,-7,50,GOLD)
    # Lower root treasury actually reachable inside central island via dry
    # graded stair and separate archive underneath council hall.
    v.box(-8,2,-23,8,2,-11,SLATE);v.box(-6,3,-21,6,7,-13,AIR)
    for z in range(-7,-15,-1):
        y=10-(-7-z)
        v.box(-2,1,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,2,-16,2,2,-14,IVORY);v.box(-2,3,-16,2,6,-14,AIR)
    for x in (-5,5):v.box(x,3,-20,x,5,-16,BOOK)
    # Preserve terraces and bridge treads after all later structures.
    supported_stair(v,-41,8,-12,8,0,10,5,CUT)
    supported_stair(v,16,-7,43,-7,10,20,5,IVORY)
    v.box(-12,10,6,-9,10,10,CUT);v.box(-12,11,6,-9,13,10,AIR)
    v.box(43,20,-9,46,20,-5,CUT);v.box(43,21,-9,46,23,-5,AIR)
    for z in range(-7,-15,-1):
        y=10-(-7-z)
        v.box(-2,1,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    supported_stair(v,0,18,0,27,10,4,3,IVORY)
    v.box(-2,4,27,2,4,30,CUT);v.box(-2,5,27,2,7,30,AIR)
    v.column(2,27,5,8,COLUMN);v.set(2,9,27,LIGHT)
    for label,x,y,z in [('Lower merchant road',-58,1,2),('Merchant house',-50,1,13),('Lower ferry office',-51,1,-8),('First bridge',-41,1,8),('Central landing',-11,11,8),('Council hall',0,11,-12),('Skygarden path',5,11,17),('Garden satellite pavilion',0,5,34),('Second bridge',16,11,-7),('Upper landing',44,21,-7),('Upper guild',54,21,4),('Watchtower',66,21,-7),('Hidden root treasury',0,3,-18)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
