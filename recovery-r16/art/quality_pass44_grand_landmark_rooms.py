"""P44: functional rooms and signature architectural relief for four large landmarks."""
from architecture import *

def vesper(v):
    # The upper wings are not interchangeable: a vellum preparation bench
    # and cloth press on the west, archive drawers and illuminator on east.
    v.box(-21,11,-19,-15,11,-17,WOOD)
    for x,mat in ((-20,BOOK),(-18,IVORY),(-16,GOLD)):
        v.set(x,12,-19,mat);v.set(x,13,-19,LIGHT)
    v.box(-20,11,-10,-18,11,-6,WOOD)
    for x in (-20,-18):v.column(x,-8,12,16,LOG)
    v.box(-20,16,-9,-18,16,-7,COPPER);v.box(-19,13,-9,-19,15,-7,WHITE)
    v.box(20,11,-19,24,11,-17,WOOD)
    for z in (-18,-13,-9):
        v.box(24,11,z,24,14,z+1,BOOK);v.set(24,15,z,LIGHT)
    v.box(15,11,2,18,11,5,CUT);v.set(16,12,3,AMETHYST);v.set(17,12,3,GOLD)
    # Long suspended ornamental shuttle of a loom is hung from the original
    # cross-beams.  Solid anchored sculpture, not asserted to animate.
    for x in (-8,8):v.column(x,0,24,30,COPPER)
    v.box(-8,24,-1,8,24,1,WOOD)
    for x in range(-9,10):
        r=max(0,3-abs(x)//3)
        v.box(x,21-r,0,x,21+r,0,TEAL)
        if abs(x)%3==0:v.set(x,21,1,GOLD)
    v.column(-8,0,21,24,IVORY);v.column(8,0,21,24,IVORY)
    # Low reading benches, lamps and a display atlas at opposite ends of
    # the main nave; preserve its axial corridor and monumental entrance.
    for side in (-1,1):
        x=side*10
        for z in (-18,-6,10):
            v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,BOOK);v.set(x,3,z,LIGHT)

def blackthorn(v):
    # Sacred manuscript gallery and cantor loft acquire actual workspaces.
    # Back-wall cabinetry matches each function with different relief.
    for x in (-24,-21,-15):
        v.box(x,8,-5,x+1,8,-3,WOOD);v.set(x,9,-4,BOOK)
    for x in (13,16,22):
        v.box(x,8,-5,x+1,8,-3,CUT);v.set(x,9,-4,GOLD)
    # Ground chapel reliquary and a side memorial gallery are deliberately
    # separate spaces; the original goal and altar access stay untouched.
    for x in (-28,-20):
        pillar(v,x,36,1,6,SLATE,IVORY)
        v.box(x-1,6,35,x+1,6,37,CUT);v.set(x,7,36,LIGHT)
    v.box(-28,1,35,-27,1,37,WOOD);v.box(-21,1,35,-20,1,37,WOOD)
    v.box(10,-7,14,12,-7,15,WOOD);v.box(10,-6,14,11,-5,14,BOOK)
    # Rear chapel has a deep ribbed carved archivolt and narrow finials
    # rooted on the existing chapel wall rather than floating trim.
    for x in (-30,-24,-18):
        v.box(x-1,0,39,x+1,12,40,SLATE)
        v.box(x-2,1,39,x+2,2,40,CUT)
        for y in (5,10):v.box(x-1,y,39,x+1,y,41,IVORY)
        finial(v,x,39,13,SLATE)
    for x in (-27,-21):arch(v,x,3,39,2,7,1,IVORY,SLATE)

def coralwake(v):
    # Lower chart office and upper astronomical tide observatory use real
    # dry floors. No edits to moat cells, boundary water or pressure walls.
    v.box(-19,1,-2,-17,1,0,WOOD)
    for x,mat in ((-18,BLUE),(-17,AMETHYST)):v.set(x,2,-2,mat);v.set(x,3,-2,LIGHT)
    v.box(-29,9,5,-27,9,7,WOOD);v.set(-29,10,6,BOOK)
    v.box(18,10,-8,22,10,-7,CUT)
    for x,mat in ((19,BLUE),(21,CYAN)):
        v.column(x,-7,11,13,mat);v.set(x,14,-7,LIGHT)
    # A cantilever-mounted static tidal astrolabe, supported by a pier.
    for x in (-8,8):
        v.box(x-1,0,-6,x+1,0,-4,CUT);pillar(v,x,-5,1,7,COLUMN,PRISM)
    v.box(-8,7,-5,8,7,-5,COPPER)
    for dx in range(-5,6):
        for dy in range(-5,6):
            q=dx*dx+dy*dy
            if 17<=q<=26:v.set(dx,13+dy,-5,GOLD if q>21 else PRISM)
    v.column(0,-5,7,9,COPPER);v.column(0,-5,13,18,PRISM)
    v.box(-4,13,-5,4,13,-5,PRISM);v.set(0,13,-4,AMETHYST)

def sablefire(v):
    # Quartermaster's weapon racks, armour storage and captain's planning
    # desks give both barracks distinct roles (decorative, no actual weapon
    # systems). Carved arms display is nothing more than static blocks.
    v.box(-36,1,0,-33,1,2,WOOD)
    for x in (-36,-34):v.box(x,2,0,x,4,0,SLATE);v.set(x,5,0,LIGHT)
    v.box(32,1,0,36,1,2,WOOD)
    v.box(33,2,0,35,3,0,AMETHYST);v.set(34,4,0,LIGHT)
    v.box(-41,11,-25,-36,11,-24,WOOD)
    for x in (-41,-39,-37):v.column(x,-25,12,14,SLATE);v.set(x,15,-25,COPPER)
    # East watch pavilion has a static compass dial and map chest desk off
    # the existing route.  The cliff wall and treasuries are not expanded.
    v.box(42,10,-25,44,10,-23,WOOD);v.set(43,11,-24,GOLD)
    v.box(42,10,-18,44,10,-17,CUT);v.set(43,11,-18,LIGHT)
    # Gate heraldic sculptural crown: nested basalt points and crimson
    # inlays attached to the existing upper gate parapet.
    for x in range(-12,13):
        y=24+round(8*(1-abs(x)/12))
        v.box(x,24,30,x,y,31,SLATE)
        v.box(x,y,29,x,y,31,'red_nether_brick')
    for x in (-9,-5,5,9):
        v.box(x-1,24,31,x+1,26,32,BASALT);v.set(x,27,32,COPPER)
