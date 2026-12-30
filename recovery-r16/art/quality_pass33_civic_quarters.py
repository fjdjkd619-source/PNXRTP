"""Pass33: differentiated civic quarter interiors and palace rooms."""
from __future__ import annotations
from architecture import *
ROSE="pink_terracotta"
COP="cut_copper"
PALE="calcite"

def dawnwater(v):
    # Scriptorium annex: writing room, illuminated index cupboards and a
    # separate lector's lectern along the north wall; the marked entry at
    # (40,31,-49) and the central aisle remain unobstructed.
    v.box(36,31,-54,42,31,-52,WOOD)
    for x in (37,39,41):
        v.box(x,32,-54,x,35,-54,BOOK)
        v.set(x,36,-54,AMETHYST if x==39 else LIGHT)
    v.box(37,31,-46,39,31,-45,CUT)
    v.box(38,32,-46,39,34,-46,BOOK)
    v.set(39,35,-46,GOLD)
    # Customs hall receives paired counters and an elevated route map;
    # a clear lane is maintained through its real named goal at z=-37.
    for x,mat in ((47,COPPER),(54,TEAL)):
        v.box(x,31,-41,x+1,31,-39,WOOD)
        v.box(x,32,-41,x+1,34,-40,mat)
        v.set(x,35,-40,LIGHT)
        for z in (-41,-39):v.column(x,z,36,39,COLUMN)
    v.box(48,31,-34,53,31,-34,CUT)
    v.box(49,32,-34,52,34,-34,BOOK)
    v.set(50,35,-34,GOLD)

def gossamer(v):
    # West dye house becomes a workshop with two distinct indigo and rose
    # vats, a drying rack and loom bench. Keep the public path to its
    # existing central goal at (-24,1,11) clear.
    for x,mat in ((-31,PURPLE),(-27,ROSE),(-19,TEAL)):
        v.box(x,1,3,x+2,1,6,CUT)
        v.box(x,2,3,x+2,3,6,mat)
        v.box(x,4,3,x+2,4,6,WOOD)
        for z in (4,5):v.set(x+1,5,z,LIGHT if z==4 else GOLD)
    v.box(-30,1,8,-26,1,9,WOOD)
    for x in range(-29,-25):v.column(x,9,2,5,COP)
    # East spindle atelier is a tall, airy fitting room: three staggered
    # bobbin stands, pattern table and a high beam rack behind its entrance.
    for x,z,h in ((30,5,6),(18,14,8),(30,14,8)):
        v.octagon(x,z,1,1,3,CUT)
        v.column(x,z,2,h,COLUMN)
        for dy in (2,4,6):
            if dy<=h:v.octagon(x,z,dy,dy,4,ROSE if dy%4 else PALE,2)
        v.set(x,h+1,z,GOLD)
    v.box(16,1,11,18,1,13,WOOD)
    for x in (16,18):v.box(x,2,11,x,4,13,BOOK if x==18 else COP)
    v.box(18,9,3,31,9,3,PALE)
    for x in range(19,31,3):v.set(x,10,3,GOLD)

def oathglass(v):
    # The west clerk wing receives two enclosed, differentiated records
    # bays and a long table for sworn statements; the doorway at (-16,1,6)
    # and direct chest routes stay open.
    for z,mat in ((-2,BOOK),(2,COPPER),(6,AMETHYST)):
        v.box(-24,1,z,-23,4,z,mat)
        v.box(-24,5,z-1,-22,5,z+1,CUT)
        v.set(-23,6,z,LIGHT)
    v.box(-20,1,-4,-16,1,-2,WOOD)
    for x in (-19,-17):
        v.box(x,2,-4,x,3,-3,BOOK)
    v.box(-20,4,-4,-16,4,-2,TEAL)
    # The elevated advocate chamber gets a raised witness chair and paired
    # counsel benches along the flanks, not across the stair landing or the
    # chest approach at (15,7,-4).
    v.box(14,7,5,22,7,6,CUT)
    for x in (15,18,21):
        v.box(x,8,5,x,10,5,WOOD if x==18 else BOOK)
        v.set(x,11,5,GOLD if x==18 else LIGHT)
    for x in (14,22):
        v.column(x,7,7,12,COLUMN)
        v.box(x-1,13,6,x+1,13,8,TEAL)
    # A quiet, balanced oath sigil decorates the back wall above the verdict
    # chamber. It is wall-mounted relief, not a blocking room prop.
    for x in range(-3,4):
        y=-1+round(2*(1-abs(x)/3))
        v.set(x,y,15,AMETHYST if abs(x)<2 else GOLD)

def crescent(v):
    # Throne-room side alcoves receive distinct lunar-phase memorial panels,
    # recessed into the side walls rather than repeated surface stripes.
    for side in (-1,1):
        x=side*14
        for z,phase in ((-25,0),(-19,1),(-13,2)):
            v.box(x,4,z-2,x,11,z+2,TEAL if phase==1 else CUT)
            v.box(x-side,5,z-1,x-side,10,z+1,IVORY)
            v.set(x-side,7,z,AMETHYST if (phase+side)%2 else GOLD)
            v.box(x-side*2,11,z-2,x-side*2,12,z+2,GOLD)
    # A flush moon-phase floor compass in the outer royal gallery; every
    # replacement stays at the original floor level and outside stair cells.
    for x in range(-8,9):
        for z in range(-22,-14):
            d=math.hypot(x,z+18)
            if 5<=d<=7 and v.at(x,14,z)>1:v.set(x,14,z,TEAL if (x-z)%3 else IVORY)
            elif abs(x)<=1 and z in (-22,-21,-15):
                if v.at(x,14,z)>1:v.set(x,14,z,GOLD)
    # The two delegation chambers gain separate built-in display cases and
    # visitor benches, away from the named west/east room approach tiles.
    for side in (-1,1):
        cx=side*29
        for z in (-3,1,5):
            v.box(cx-side*7,1,z-1,cx-side*7,4,z+1,BOOK if side<0 else COPPER)
            v.set(cx-side*8,3,z,GOLD)
        v.box(cx-side*3,1,10,cx+side*2,1,12,WOOD)
        v.box(cx-side*2,2,10,cx+side,3,12,BLUE if side<0 else TEAL)
