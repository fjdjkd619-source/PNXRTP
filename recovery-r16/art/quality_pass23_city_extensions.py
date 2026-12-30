"""Distinct authored city extensions for pass 23.

Pure voxel overlays. They add no blocks, entities, or runtime behaviour not
already represented by the native R16 material/structure layer.
"""
from __future__ import annotations

from architecture import *

ROCK="tuff"; PALE="calcite"; IRIS="purple_terracotta"
COP="oxidized_copper"; WOOD2="spruce_planks"; HEART="stripped_dark_oak_log"; BLACK="blackstone"
TUFF="tuff"; AMBER="orange_stained_glass"


def nimbus(v):
    # A fourth inhabited island makes the archipelago read as an actual
    # connected district. The tapered basalt root grows into a quartz dock;
    # the dock's short, graded causeway lands on the existing east ward.
    cx, cz, top = 70, 28, 20
    for y in range(top-15, top+1):
        t=(y-(top-15))/15
        r=max(1, round(12*t**0.66))
        ox=round(3*(1-t)*math.sin(t*2.7))
        oz=round(2*(1-t)*math.cos(t*2.2))
        v.octagon(cx+ox,cz+oz,y,y,r,ROCK if y<top-2 else MOSS)
        if y in (top-12,top-7,top-3):
            v.octagon(cx+ox,cz+oz,y,y,r+1,SLATE,r-1)
    for yy in range(top-11,top-2):
        r=max(1,round((yy-(top-12))*0.32))
        v.octagon(cx,cz,yy,yy,r,AMETHYST if yy%2 else GOLD)
    # Raised landing and six-block causeway, with paired load-bearing ribs.
    v.octagon(cx,cz,top,top,11,CUT,9)
    v.octagon(cx,cz,top+1,top+1,9,IVORY,7)
    for k in range(7):
        x=63+k; z=14+k; y=top
        v.box(x-1,y-2,z-1,x+1,y,z+1,HEART)
        v.box(x-1,y,z-1,x+1,y,z+1,IVORY)
        if k in (0,3,6):
            for dx,dz in ((-2,0),(2,0)):
                v.column(x+dx,z+dz,y+1,y+4,COLUMN)
                v.set(x+dx,y+5,z+dz,LIGHT)
    # The Windwright's bonded customs/watch lodge is an inhabitable landmark,
    # not a freestanding beacon: recessed doorway, floor, counters, loft and
    # a stepped asymmetric roof are all tied into the island's landing.
    v.box(66,top+1,24,76,top+20,34,PALE)
    v.box(68,top+1,26,74,top+18,32,AIR)
    v.box(67,top+1,27,67,top+5,31,AIR)
    v.box(68,top+1,26,74,top+1,32,WOOD2)
    for x,z in ((66,24),(76,24),(66,34),(76,34)):
        pillar(v,x,z,top+1,top+20,COLUMN,COP)
        v.box(x-1,top+5,z,x+1,top+7,z,ICE)
        v.box(x-2,top+10,z-1,x+2,top+10,z+1,CUT)
        v.box(x-2,top+15,z-1,x+2,top+15,z+1,IVORY)
    # Customs counter, map wall, mooring ledger and a genuinely open loft.
    v.box(70,top+2,27,73,top+2,29,WOOD2)
    for x in (70,72): v.set(x,top+3,28,BOOK if x==70 else GOLD)
    v.box(69,top+3,31,73,top+8,31,BOOK)
    v.box(70,top+9,27,74,top+9,32,CUT)
    for x in range(70,75):
        v.box(x,top+10,27,x,top+10,32,WOOD2)
    for x in (69,75):
        v.column(x,28,top+2,top+18,COLUMN)
        v.set(x,top+19,28,GOLD)
    # Roof profile: asymmetric two-stage eaves, ribbed lantern and crown.
    for rise in range(7):
        half=7-rise
        v.box(71-half,top+20+rise,29-half,71+half,top+20+rise,29+half,
              COP if rise<2 else IRIS if rise<5 else PALE)
    v.octagon(71,29,top+27,top+29,3,PALE)
    v.set(71,top+30,29,LIGHT)
    # Connected exterior mooring balconies and a hanging, stone-supported
    # crystal keel make the island's underside part of the design.
    for z in (22,34):
        v.box(68,top+7,z,74,top+7,z,CUT)
        for x in (68,74):
            v.column(x,z,top+1,top+6,COLUMN)
            v.set(x,top+8,z,GOLD)
    v.column(cx,cz,top-16,top-14,AMETHYST)
    v.octagon(cx,cz,top-18,top-17,3,AMETHYST)
    v.set(cx,top-19,cz,LIGHT)


def gloamvault(v):
    # Turn the surface mouth into a legible civic arrival: a descending
    # seven-wide processional ramp, side retaining wings and a framed guard
    # lodge. Its endpoint meets the already-authored mouth at z=-22.
    for z in range(-39,-22):
        y=1-round((z+39)/6)
        v.box(-5,y-1,z,5,y,z,CUT if z%3 else IVORY)
        v.box(-7,y-1,z,-6,y+3,z,SLATE)
        v.box(6,y-1,z,7,y+3,z,SLATE)
        if (z+39)%4==0:
            for x in (-7,7):
                v.column(x,z,y+4,y+7,COLUMN)
                v.set(x,y+8,z,AMETHYST)
    # Twin gate lodges flank the arrival without closing the existing central
    # three-wide door. Each has a real hollow chamber, side windows and roof.
    for side in (-1,1):
        x0,x1=sorted((side*9,side*18))
        v.box(x0,1,-34,x1,1,-27,CUT)
        v.box(x0,2,-34,x1,12,-27,SLATE if side<0 else TUFF)
        v.box(x0+2,2,-32,x1-2,10,-29,AIR)
        # Door points inward to the processional lane; a raised inner sill
        # connects to ramp level while the actual main portal stays open.
        face=x1 if side<0 else x0
        v.box(face,2,-32,face,6,-29,AIR)
        for x in (x0,x1):
            for z in (-34,-27):
                pillar(v,x,z,2,14,COLUMN,COPPER)
                v.set(x,15,z,AMETHYST)
        for z in (-32,-29):
            v.box(x0+1,5,z,x1-1,5,z,AMBER)
        for rise in range(5):
            v.box(x0-1,13+rise,-35+rise,x1+1,13+rise,-26-rise,
                  COPPER if rise%2==0 else BLACK)
        v.set(side*13,18,-30,GOLD)
    # A broad multi-layer lintel makes the original portal read as the
    # threshold of a buried city; a relief inscription is face-mounted.
    for y,mat in ((13,IVORY),(15,COPPER),(17,SLATE)):
        v.box(-21,y,-23,21,y,-21,mat)
    for x in range(-17,18,4):
        v.column(x,-22,14,18,COLUMN)
        v.set(x,19,-22,LIGHT if x==1 else GOLD)
    # Side galleries are open arcades on the approach, with recessed niches,
    # benches, roof braces, and two different ceremonial uses.
    for side in (-1,1):
        cx=side*28
        v.box(cx-8,1,-35,cx+8,1,-28,CUT)
        for x in (cx-7,cx-3,cx+3,cx+7):
            pillar(v,x,-34,2,11,COLUMN,TEAL if side<0 else COPPER)
            v.set(x,12,-34,IVORY)
        v.box(cx-9,12,-36,cx+9,12,-27,SLATE)
        for x in (cx-5,cx+5):
            v.box(x-1,2,-32,x+1,5,-32,AMBER if side<0 else AMETHYST)
            v.box(x-2,1,-31,x+2,1,-29,WOOD2)
        v.box(cx-2,2,-33,cx+2,4,-33,BOOK if side<0 else GOLD)
        v.box(cx-1,2,-29,cx+1,3,-29,IVORY)
