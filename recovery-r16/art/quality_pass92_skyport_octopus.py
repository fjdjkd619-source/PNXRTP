"""P92: sky-vessel rigging service deck and sculptural octopus archive arms."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
COBALT='blue_terracotta';CYAN='cyan_terracotta';SHELL='white_terracotta'

def skyport(v):
    p=protected_routes(v)
    # High west rigging service mast and aerial customs connecting deck
    # add a second route through the skyport distinct from the original
    # lower cargo gangway. Brass ribs and wide cloth wind vanes express
    # port engineering instead of yet another generic roof.
    cx=-26;cz=-3;deck=29
    v.octagon(cx,cz,18,40,5,SLATE,3);v.octagon(cx,cz,19,39,3,AIR)
    v.octagon(cx,cz,18,18,5,CUT)
    v.box(cx-2,19,cz+4,cx+2,23,cz+6,AIR)
    for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
        x=cx+dx;z=cz+dz;pillar(v,x,z,19,41,COLUMN,COPPER)
        for y in (22,30,36):v.box(x-1,y,z-1,x+1,y+3,z+1,ICE)
    v.octagon(cx,cz,deck,deck,4,CUT);v.octagon(cx,cz,deck+1,deck+5,3,AIR)
    for y in range(41,49):
        rr=max(1,6-(y-41)//2);v.octagon(cx,cz,y,y,rr,TEAL,max(1,rr-2))
    v.column(cx,cz,40,52,COLUMN)
    for side in (-1,1):
        # Two broad curved sail-like vanes, anchored to the mast; the
        # opposite sides are visibly different rigging profiles.
        for i in range(14):
            x=cx+side*i;y=48-round(i*.65);z=cz+round(i*i/100)
            v.line((x,y,z),(x,y-8+i//3,z),"white_wool" if side<0 else "blue_wool",1)
            v.line((x,y,z),(cx,49,cz),COPPER)
        v.line((cx,41,cz),(cx+side*13,39,cz+2),COLUMN,1)
    ex,ez=supported_spiral(v,cx,cz,18,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    v.box(cx-2,deck+1,cz-2,cx+2,deck+1,cz-1,WOOD);v.set(cx,deck+2,cz-2,BOOK)
    v.goal('West rigging service helm',cx,deck+1,cz)
    # Suspended bridge traverses the front of the civic island,
    # physically supported by carved piers and overhead suspension ribs.
    for x in range(-26,8):
        y=29-round((x+26)/33);z=-3+round(14*(x+26)/33)
        v.box(x,y,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,y+3,z+2,AIR)
        for dz in (-3,3):
            v.set(x,y+1,z+dz,IVORY)
            if x%4==0:
                v.line((x,y-8,z+dz),(x,y,z+dz),COLUMN,1)
                pillar(v,x,z+dz,y+2,y+5,COPPER,TEAL)
        if x%2==0:v.box(x,y+6,z-3,x+1,y+6,z+3,TEAL)
    v.goal('Aurewind high rigging service bridge',-12,30,3)
    ex,ez=supported_spiral(v,cx,cz,18,deck,2);v.box(ex,deck+1,ez,ex,deck+3,ez,AIR)
    restore(v,p)

def cobalt(v):
    p=protected_routes(v)
    # The scroll archives now grow into two unmistakable giant curved
    # octopus arms. Pale paired suckers underline the sculptural shape;
    # layered teal and cobalt ridges follow genuinely curved sections.
    # Each arm is itself a walkable elevated archive belvedere.
    for side in (-1,1):
        pts=[]
        for i in range(26):
            t=i/25;x=side*round(10+19*t);z=round((4+17*t*t) if side<0 else (4-22*t*t));y=16+round(t*(1 if side<0 else 3))
            pts.append((x,y,z))
            v.disk(x,z,y-3,y-1,2,COBALT)
            v.disk(x,z,y,y,2,PRISM)
            v.disk(x,z,y+1,y+3,1,AIR)
            if i%4==0:
                v.disk(x,z,y-4,y-4,2,SHELL,1)
                v.set(x,y-4,z,GOLD)
            # side rails move with the curving tentacle; alternating
            # deep relief and pale highlights reinforce its silhouette.
            for dz in (-3,3):
                v.box(x,y-1,z+dz,x,y+1,z+dz,CYAN)
                if i%3==0:v.set(x,y+2,z+dz,SHELL)
        x,y,z=pts[-1]
        v.octagon(x,z,y,y,4,PRISM);v.octagon(x,z,y+1,y+4,3,AIR)
        # West end is a wide open tide-watching shell, east a narrower
        # spiral ink reading chamber with arched ribs over the desk.
        for t in range(0,360,45):
            a=math.radians(t);xx=x+round(4*math.cos(a));zz=z+round(4*math.sin(a))
            v.column(xx,zz,y+1,y+5,COLUMN)
            if side<0:v.line((xx,y+4,zz),(x,y+8,z),PRISM,1)
            else:v.line((xx,y+5,zz),(x,y+10,z),COBALT,1)
        v.disk(x,z,y+8 if side<0 else y+10,y+8 if side<0 else y+10,2,GOLD)
        v.box(x-2,y+1,z-2,x+2,y+1,z-1,WOOD);v.set(x,y+2,z-2,BOOK)
        v.goal('West sculpted tide-watching arm' if side<0 else 'East curled ink archive belvedere',x,y+1,z)
        # Join the arm's mouth to the original upper crown archive.
        v.box(min(0,side*12),16,2,max(0,side*12),16,6,CUT)
        v.box(min(0,side*12),17,2,max(0,side*12),19,6,AIR)
    # Add a recognizable layered crest of shell ribs and elongated
    # lateral eye surrounds to the existing sculpted mantle, preserving
    # the original upper reading floors and exact chest approach.
    for side in (-1,1):
        for i in range(16):
            t=i/15;x=side*round(6+9*math.sin(t*math.pi/2));y=35+round(11*t);z=round(13-8*t)
            v.line((x,y,z),(x,y,z-3),SHELL,1)
            if i%4==0:v.line((x,y,z),(x,y+2,z),GOLD,1)
    restore(v,p)
    # Reconnect preserved upper staircase and shelf top with genuine
    # lateral structural brackets, not unsupported residual blocks.
    v.box(-9,18,4,-7,18,4,CUT);v.column(-9,4,18,21,COLUMN);v.box(-9,19,3,-7,19,3,CUT)
    v.box(6,20,5,8,20,5,BOOK)
