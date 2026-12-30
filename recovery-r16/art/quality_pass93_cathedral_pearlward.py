"""P93: inhabited opal belfries and Pearlward wave-spanning lens piers."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
PALE='calcite';AQUA='prismarine_bricks';PEARL='smooth_quartz';COP='oxidized_copper';BLUEGLASS='light_blue_stained_glass'

def opal(v):
    p=protected_routes(v)
    # Bright structural Gothic ribs run up and over the dark nave roof,
    # growing from projecting stone buttresses instead of random trim.
    # Distinct roof-crossing transept profiles emphasize the cathedral's
    # length, with gold finials and pale tracery visible from every side.
    for z,peak in ((-20,44),(-4,48),(12,44)):
        for side in (-1,1):
            x=side*20
            v.box(x-2,0,z-2,x+2,3,z+2,SLATE)
            v.line((x,4,z),(side*17,24,z),COLUMN,1)
            v.box(x-2,9,z-2,x+2,9,z+2,IVORY)
            v.box(x-2,18,z-2,x+2,18,z+2,COPPER)
            for i in range(18):
                xx=side*(17-i);y=24+round((peak-24)*(i/17)**.8)
                v.box(xx-1,y-1,z-1,xx+1,y+1,z+1,IVORY)
                v.set(xx,y+2,z,GOLD if i%4==0 else CUT)
            v.column(side*20,z,23,29,COLUMN);v.set(side*20,30,z,GOLD)
        v.box(-2,peak-2,z-2,2,peak+1,z+2,CUT);v.column(0,z,peak+2,peak+6,COPPER);v.set(0,peak+7,z,GOLD)
    # Two real upper belfry stations inside the pre-existing massive
    # front towers. Recessed windows, projecting galleries, contrasting
    # open front arches, and furnished bell keeper rooms use the tower mass.
    for cx,cz,deck,h in ((-19,18,26,38),(19,18,29,44)):
        v.box(cx-5,deck,cz-5,cx+5,deck,cz+5,CUT)
        v.box(cx-5,deck+1,cz-5,cx+5,h-2,cz+5,AIR)
        for dx in (-5,5):
            for dz in (-5,5):pillar(v,cx+dx,cz+dz,deck+1,h,COLUMN,GOLD)
        for z in (cz-7,cz+7):
            for x in (cx-3,cx+3):
                v.box(x-1,deck+3,z,x+1,h-3,z,PURPLE)
                v.box(x-2,deck+2,z-1,x+2,deck+2,z+1,IVORY)
            arch(v,cx,deck+1,z,4,h-deck-1,2,IVORY,GOLD)
        # External bell balcony has an actual supported floor; deep
        # overhanging braces and gold railing complete each elevation.
        v.box(cx-5,deck,cz+4,cx+5,deck,cz+10,CUT)
        v.box(cx-4,deck+1,cz+4,cx+4,deck+4,cz+9,AIR)
        for x in range(cx-5,cx+6):v.set(x,deck+1,cz+10,GOLD if x%4==0 else IVORY)
        for x in (cx-4,cx+4):v.line((x,deck-6,cz+7),(x,deck,cz+10),COLUMN,1)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        v.box(cx-2,deck+4,cz-1,cx+2,deck+7,cz+1,GOLD)
        v.set(cx,deck+3,cz,AMETHYST)
        ex,ez=supported_spiral(v,cx,cz,0,deck,3);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
        v.box(cx-2,1,cz+6,cx+2,5,cz+8,AIR)
        v.goal('West opal bell keeper balcony' if cx<0 else 'East brass carillon keeper balcony',cx,deck+1,cz+8)
    restore(v,p)
    for side in (-1,1):v.line((side*20,23,-20),(side*17,24,-20),COLUMN,1)
    # The static carillon hangs from its actual overhead beam.
    v.column(-19,18,33,39,COPPER);v.column(19,18,36,45,COPPER)
    v.set(19,31,15,AIR)

def pearlward(v):
    p=protected_routes(v)
    # The compact contained-water diagnostic scene obtains a distinct
    # elevated surface architecture without modifying even one existing
    # water cell. Wave-shaped suspension arcades connect real side
    # lens piers with the original entrance beacon.
    for side in (-1,1):
        cx=side*21;cz=4;deck=10 if side<0 else 11
        # Rim supports are on the pre-existing lens hall roof and above
        # its sealed waterline; the open upper gallery is not a flooded room.
        v.box(cx-5,deck,cz-5,cx+5,deck,cz+5,CUT)
        v.box(cx-4,deck+1,cz-4,cx+4,deck+6,cz+4,AIR)
        for dx,dz in ((-5,-5),(-5,5),(5,-5),(5,5)):
            x=cx+dx;z=cz+dz
            v.column(x,z,4,deck,PEARL);pillar(v,x,z,deck+1,deck+6,COLUMN,AQUA)
        for z in (cz-5,cz+5):arch(v,cx,deck+1,z,4,6,1,PEARL,COP)
        # West optic shell has a sweeping roof, east survey dome is
        # asymmetric with a copper instrument finial.
        for x in range(cx-5,cx+6):
            y=deck+7+round(5*(1-((x-cx)/5)**2)) if side<0 else deck+7+round(4*(1-abs(x-cx)/5))
            v.box(x,y-1,cz-5,x,y,cz+5,BLUEGLASS if side<0 else COP)
            v.set(x,y+1,cz-5,PEARL)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        v.box(cx-1,deck+1,cz,cx+1,deck+2,cz,AQUA);v.set(cx,deck+3,cz,AMETHYST)
        v.goal('West upper refracting lens pavilion' if side<0 else 'East upper incident-light survey pavilion',cx,deck+1,cz+2)
        # Actual curving stair-ramp: starts on the old surface beacon
        # at y4, reaches upper pavilion y10/11 with one-block rises.
        for i in range(25):
            t=i/24;x=side*round(8+13*t);z=round(20-16*t);y=4+round((deck-4)*t)
            v.box(x-1,y,z-1,x+1,y,z+1,CUT);v.box(x-1,y+1,z-1,x+1,y+3,z+1,AIR)
            for dx in (-2,2):
                v.set(x+dx,y+1,z,PEARL)
                if i%4==0:
                    v.line((x+dx,max(4,y-4),z),(x+dx,y,z),AQUA,1)
                    pillar(v,x+dx,z,y+2,y+5,COLUMN,COP)
            if i%2==0:v.box(x-2,y+6,z,x+2,y+6,z+1,BLUEGLASS)
        v.goal('West wave-spanning lens pier' if side<0 else 'East wave-spanning survey pier',side*14,1+4+round((deck-4)*.5),12)
    # Additional deck braces join the current solid side crowns, above
    # the waterline and without altering contained basin or dry tunnel.
    for cx,deck in ((-21,10),(21,11)):
        for dx in (-4,4):v.line((cx+dx,4,4),(cx+dx,deck,4),AQUA,1)
    restore(v,p)
    # Remove loose decorative bracket fragments only; the bridge's
    # actual loadbearing tread and route remain unchanged.
    for side in (-1,1):
        for x in range(9,12):
            for z in range(20,22):
                if v.names[v.at(side*x,6,z)]==COP:v.set(side*x,6,z,AIR)
        for x in range(13,16):
            for z in range(15,17):
                if v.names[v.at(side*x,8,z)]==COP:v.set(side*x,8,z,AIR)
    v.set(-18,9,11,AIR)
    for x in range(15,18):
        if v.names[v.at(x,10,13)]==COP:v.set(x,10,13,AIR)
