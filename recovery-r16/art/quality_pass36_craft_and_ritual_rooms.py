"""Pass36: distinct craft, worship, and civic production interiors."""
from __future__ import annotations
from architecture import *
BRONZE="cut_copper"
COP="cut_copper"
PATINA="oxidized_copper"
BLACK="blackstone"
PALE="calcite"
RED="red_terracotta"
PURPLEWALL="purple_terracotta"
def ashwood(v):
    # A true pipe-organ console in the raised choir: stepped keys, paired
    # unequal pipe banks, and music folios. The stair landing stays central.
    v.box(-5,12,16,5,12,18,WOOD)
    v.box(-4,13,16,4,13,17,COPPER)
    for x in (-4,-3,-2,-1,0,1,2,3,4):v.set(x,14,16,GOLD if x%3==0 else IVORY)
    for side in (-1,1):
        for i,h in enumerate((5,8,6,10,7)):
            x=side*(4+i)
            v.column(x,19,13,12+h,LOG)
            v.box(x-1,12+h,18,x+1,12+h,20,COPPER if i%2 else IVORY)
        v.box(side*9,12,15,side*9,15,18,BOOK)
        v.set(side*9,16,16,LIGHT)
    # The undercroft gains six distinct memorial plinths and name tablets
    # along its side walls; the route and the sealed center aisle remain clear.
    for x,accent in ((-8,AMETHYST),(-5,GOLD),(5,TEAL),(8,AMETHYST)):
        z=-19
        v.box(x-1,-7,z-1,x+1,-7,z+1,SLATE)
        v.box(x-1,-6,z-1,x+1,-5,z+1,CUT if accent!=TEAL else COPPER)
        v.box(x,-4,z-1,x,-3,z+1,accent)
        v.set(x,-2,z,LIGHT)

def duskpetal(v):
    # Lanternwright atelier: a scale-adjustable frame with separated color
    # glass bins and a cooling stand, not another chest/display shelf.
    v.box(-33,1,-17,-29,1,-15,WOOD)
    v.box(-32,2,-17,-30,3,-17,COPPER)
    for x,mat in ((-34,'orange_stained_glass'),(-32,CYAN),(-30,AMETHYST),(-28,ICE)):
        v.box(x,1,-20,x+1,1,-19,SLATE)
        v.box(x,2,-20,x+1,4,-20,mat)
        v.set(x,5,-20,GOLD if x==-32 else LIGHT)
    # A hanging lantern frame above the assembly table is tied to two beams.
    for x in (-34,-28):v.column(x,-14,1,8,LOG)
    v.box(-34,9,-14,-28,9,-14,COPPER)
    v.box(-33,5,-13,-29,7,-13,RED)
    v.column(-31,-13,5,9,LIGHT)
    # The residential loft becomes lived-in: two different sleeping nooks,
    # a shared linen cabinet and a stair-side reading lamp. Keep gallery goal.
    for x,z,mat in ((-29,9,RED),(-23,12,PURPLEWALL)):
        v.box(x,10,z,x+3,10,z+2,WOOD)
        v.box(x,11,z,x+3,11,z,mat)
        v.box(x+1,11,z+2,x+2,12,z+2,BOOK)
        v.set(x+1,13,z+2,LANTERN)
    v.box(-28,10,6,-25,10,7,CUT)
    v.box(-27,11,6,-26,13,6,BOOK)

def fivefold(v):
    # Mason's studio: separate stone-block drafting board, tool wall and
    # a small articulated hand maquette that echoes the sanctuary's form.
    v.box(-26,1,5,-22,1,8,WOOD)
    v.box(-25,2,6,-23,2,7,CUT)
    for z,mat in ((3,BRONZE),(5,COPPER),(7,AMETHYST),(9,TEAL)):
        v.box(-27,1,z,-27,4,z,BOOK if z%2 else CUT)
        v.set(-27,5,z,mat)
    for i,(x,h) in enumerate(((-25,6),(-24,8),(-23,7),(-22,5),(-21,6))):
        v.column(x,11,2,h,IVORY if i%2 else WHITE)
        v.set(x,h+1,11,GOLD)
    # Offering hall gets a carved five-bowl table with colored regional
    # deposits; its western/northern approach is left open.
    v.box(25,1,1,29,1,4,SLATE)
    for x,mat in ((26,AMETHYST),(28,GOLD)):
        v.box(x,2,2,x,3,4,COPPER)
        v.set(x,4,3,mat)
        v.set(x,5,3,LIGHT if mat==GOLD else IVORY)
    v.box(25,1,5,27,1,7,WOOD)
    for y in (2,3,4):v.box(25,y,6,27,y,6,BOOK if y==3 else CUT)
    # The forgotten archive's shelves are built into the side walls; the
    # central access to its relic remains unobstructed.
    for side in (-1,1):
        x=side*7
        for z in (-16,-13,-9):
            v.box(x,-7,z,x,-4,z+1,BOOK if side<0 else CUT)
            v.set(x,-3,z,LIGHT if z==-13 else AMETHYST)

def copperleaf(v):
    # Die shop: an engraved-die bench with tool drawers, two heavy press
    # yokes and a cooling shelf. No prop is placed on its labeled approach.
    v.box(-29,1,5,-25,1,8,WOOD)
    v.box(-28,2,6,-26,2,7,COP)
    for x in (-29,-27,-25):
        v.set(x,2,5,COP)
        v.box(x,3,5,x,4,5,BLACK)
        v.set(x,5,5,GOLD if x==-27 else COP)
    for z in (4,10):
        v.column(-30,z,1,7,COP)
        v.column(-24,z,1,7,COP)
        v.box(-30,8,z,-24,8,z,BLACK)
    v.box(-28,9,7,-26,10,7,PALE)
    # Assay hall is a separate weighing and sampling suite: a balance beam,
    # suspended pans and three labeled specimen drawers.
    v.box(18,1,5,22,1,7,WOOD)
    v.column(20,6,2,7,BLACK)
    v.box(16,8,6,24,8,6,COP)
    for x in (17,23):
        v.line((x,8,6),(x,6,6),COP,0)
        v.box(x-1,5,5,x+1,5,7,GOLD if x==23 else PATINA)
    for z,mat in ((3,GOLD),(5,PATINA),(7,BLACK)):
        v.box(25,1,z,28,1,z+1,STONE)
        v.box(25,2,z,28,4,z,mat)
        v.set(28,5,z,COP)
    # Upper office gets a wall-scale mint ledger cabinet and a distinct
    # illuminated map table, stationed beside rather than across its stair.
    v.box(-8,10,-21,-6,13,-21,BOOK)
    v.box(-5,10,-21,-2,10,-18,WOOD)
    v.box(-5,11,-20,-2,11,-17,PALE)
    for x,z,mat in ((-5,-19,COP),(-2,-20,GOLD),(-3,-17,TEAL)):
        v.set(x,12,z,mat);v.set(x,13,z,LIGHT if mat==GOLD else IVORY)

