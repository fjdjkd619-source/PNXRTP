"""Separate suspended Worldheart design: preserve the entire authored forge
above a compact cliff/shore pedestal, with real lower access and flying ribs.
A constructive site-fit experiment, never a production replacement.
"""
from architecture import *
from architecture_study08 import supported_spiral
from terrain_clearance import clear_supported_paths
from flagship_worldheart_forge import BLACK,IRON,GLOW,worldheart_forge,CHESTS as ORIGINAL_CHESTS,SPAWNERS as ORIGINAL_SPAWNERS

LIFT=28
CHESTS={(x,y+LIFT,z):v for (x,y,z),v in ORIGINAL_CHESTS.items()}
SPAWNERS={(x,y+LIFT,z):v for (x,y,z),v in ORIGINAL_SPAWNERS.items()}

def suspended_worldheart():
    original=worldheart_forge();assert clear_supported_paths(original)['applied']
    v=Voxels(radius=original.radius,low=-10,high=original.high+LIFT)
    # Copy the exact final authored cells and palette first.
    v.names=list(original.names);v.ids=dict(original.ids)
    lo=original.low+LIFT-v.low
    v.a[lo:lo+original.a.shape[0]]=original.a
    v.goals=[(name,x,y+LIFT,z) for name,x,y,z in original.goals]
    # Compact real-rock pedestal, not a 9,000-column flat platform.
    v.octagon(0,0,-4,0,15,BLACK)
    v.octagon(0,0,1,10,14,SLATE,11)
    for y in (1,5,9):
        v.octagon(0,0,y,y,15,COPPER,13)
    for k in range(8):
        a=k*math.tau/8;x=round(14*math.cos(a));z=round(14*math.sin(a))
        pillar(v,x,z,1,10,BASALT,COPPER);v.set(x,10,z,GLOW)
    v.box(-4,0,-22,4,0,-12,CUT)
    v.box(-4,1,-17,4,7,-10,AIR)
    v.box(-6,0,-12,6,0,-10,IRON)
    for x in (-6,6):
        pillar(v,x,-16,1,9,BASALT,COPPER);v.set(x,10,-16,GLOW)
    # Curved flying ribs carry the expanded lower vault and upper forge.
    # No authored existing geometry may be overwritten by ribs.
    ribs=Voxels(radius=v.radius,low=v.low,high=v.high)
    for k in range(8):
        a=k*math.tau/8;prev=(round(14*math.cos(a)),1,round(14*math.sin(a)))
        for y in range(2,25):
            r=14+round(31*((y-1)/23)**.58)
            p=(round(r*math.cos(a)),y,round(r*math.sin(a)))
            ribs.line(prev,p,BLACK,2)
            ribs.line((prev[0],prev[1]+1,prev[2]),(p[0],p[1]+1,p[2]),COPPER,1)
            if y%5==0:ribs.set(p[0],y+1,p[2],GLOW)
            prev=p
    for x,y,z,m in ribs.entries():
        if v.at(x,y,z)==0:v.set(x,y,z,m)
    v.box(-3,1,-22,3,4,-10,AIR)
    # Stair inside the pedestal climbs through a small, explicit opening in
    # the old lowest crypt floor. Everything else in the forge is retained.
    v.box(-8,0,-8,-6,0,-6,IRON);v.box(-8,1,-7,-6,3,-6,AIR)
    ex,ez=supported_spiral(v,0,0,1,11,8)
    v.set(ex,11,ez,STONE)
    v.box(ex,12,ez,ex,14,ez,AIR)
    v.set(ex+1,12,ez,IRON);v.box(ex+1,13,ez,ex+1,15,ez,AIR)
    # Ground pilgrim gate side wings: a compact smiths' shrine and an
    # asymmetric carved ore memorial, tightly joined to the pedestal wall.
    # This local architectural layer distinguishes the suspended variant
    # without duplicating or blocking the original upper forge.
    for side in (-1,1):
        cx=side*9
        v.box(cx-2,0,-15,cx+2,0,-12,BLACK)
        v.box(cx-2,1,-14,cx+2,2,-13,IRON)
        v.column(cx,-13,3,7,BASALT)
        v.box(cx-2,7,-14,cx+2,8,-12,COPPER)
        v.set(cx,9,-13,GLOW)
        v.box(cx-2,8,-12,cx+2,8,-10,BLACK)
    v.box(-11,1,-15,-9,1,-14,CUT);v.set(-10,2,-15,AMETHYST)
    v.box(9,1,-15,11,1,-14,COPPER);v.set(10,2,-15,GOLD)
    v.goals.insert(0,("Ground pilgrim gate",0,1,-19))
    v.goals.insert(1,("Pedestal stair exit",ex,12,ez))
    return v
