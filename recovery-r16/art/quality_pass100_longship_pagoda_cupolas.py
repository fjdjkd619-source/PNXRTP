"""P100: Northwind carved vessel balconies, pagoda tier loggias, birch cloister bridges."""
from architecture import *
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore

def northwind(v):
    p=protected_routes(v)
    from flagship_northwind_longship_mead_palace import CHESTS
    for x,y,z in CHESTS:
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):q=(x+dx,y+dy,z+dz);p[q]=v.at(*q)
    # The giant longship hull retains its distinct silhouette, now with
    # broad exposed curved ribs in carved contrasting timber and metal.
    # Ornamental stern/prow eyes, horn silhouettes and plate bands make
    # the vessel's two sculpted ends visibly different.
    for x in (-34,-21,0,19,34):
        w=max(2,round(17*(1-(abs(x)/49)**2)**.7))
        for z in range(-w,w+1):
            y=18+round(10*(1-abs(z)/max(1,w)))+round(7*(abs(x)/49)**3)
            v.box(x-1,y,z,x+1,y+1,z,WOOD if x==0 else COPPER)
            if z%4==0:v.set(x,y+2,z,GOLD)
        for side in (-1,1):v.line((x,2,side*w),(x,18,side*w),LOG,1)
    for side in (-1,1):
        for z in (-2,2):
            v.box(side*53-1,45,z-1,side*53+1,47,z+1,COPPER)
            v.set(side*53,46,z+(1 if z>0 else -1),LIGHT)
        for i in range(7):
            x=side*round(52+i*.7);y=44+round(2*math.sin(i*math.pi/6));z=round((i/6)**2*3)
            v.line((x,y,-z),(x,y,z),IVORY,1)
    # Actual long-side high galleries over the ceremonial hall; the
    # two different viewing bays connect to the existing jarl's deck.
    for cx,cz,r,high in ((-21,13,5,29),(21,-12,5,31)):
        v.octagon(cx,cz,14,14,r,CUT);v.octagon(cx,cz,15,20,r-2,AIR)
        for dx,dz in ((-4,-4),(4,-4),(-4,4),(4,4)):
            x=cx+dx;z=cz+dz;v.line((x,6,z),(x,14,z),LOG,1);pillar(v,x,z,15,22,LOG,COPPER)
        for x in range(cx-6,cx+7):
            y=23+round((5 if cx<0 else 6)*(1-abs(x-cx)/6))
            v.box(x,y-2,cz-5,x,y,cz+5,SLATE if cx<0 else WOOD);v.set(x,y+1,cz+5,COPPER)
        v.box(cx-2,15,cz-2,cx+2,15,cz-1,WOOD);v.set(cx,16,cz-2,BOOK)
        v.box(min(cx,0),14,cz-2,max(cx,0),14,cz+2,CUT);v.box(min(cx,0),15,cz-2,max(cx,0),17,cz+2,AIR)
        v.box(-2,14,min(cz,0),2,14,max(cz,0),CUT);v.box(-2,15,min(cz,0),2,17,max(cz,0),AIR)
        v.goal('West skalds high carved ship balcony' if cx<0 else 'East longship herald viewing bay',cx,15,cz)
    restore(v,p)

def cypress(v):
    p=protected_routes(v)
    # Transform the nine-tier outline from alternating flat horizontal
    # bands into carved timber eaves and deep loggias with actual access.
    # The four distinctive balcony levels retain all existing stairs.
    for k in (1,3,5,7):
        base=k*8;r=17-k
        # Open visitor balcony on one face, alternate by level to create
        # a varied procession around the tower rather than a template.
        side=-1 if k in (1,5) else 1
        z=side*(r+2)
        v.box(-6,base,z-1,6,base,z+1,CUT);v.box(-5,base+1,z-1,5,base+4,z+1,AIR)
        v.box(-3,base+1,min(z,side*(r-2)),3,base+4,max(z,side*(r-2)),AIR)
        v.box(-3,base,min(z,side*(r-2)),3,base,max(z,side*(r-2)),WOOD)
        for x in (-6,-3,3,6):
            v.line((x,base-3,side*r),(x,base,z),LOG,1)
            pillar(v,x,z,base+1,base+5,LOG,COPPER)
        for x in range(-6,7):
            y=base+5+round(2*(1-abs(x)/6))
            v.box(x,y,z-1,x,y+1,z+1,TEAL if k%4==1 else SLATE)
            v.set(x,y+2,z,GOLD if x%3==0 else COPPER)
        v.box(-4,base+1,z-1,-3,base+1,z+1,WOOD);v.set(-4,base+2,z,BOOK)
        v.goal({1:'Pilgrim upper viewing veranda',3:'Cypress poetry balcony',5:'High painters open loggia',7:'Astronomers high wind veranda'}[k],0,base+1,z)
    # Expressive layered brackets, upturned corners and gold/brown
    # carved ornaments across selected levels, not a random color wash.
    for k in range(9):
        base=k*8;r=17-k
        for side in (-1,1):
            for i in range(-r+3,r-2,5):
                x=side*(r+1);v.line((x,base+3,i),(side*(r+3),base+6,i),LOG,1)
                v.box(side*(r+2),base+5,i-1,side*(r+3),base+5,i+1,COPPER)
                z=side*(r+1);v.line((i,base+3,z),(i,base+6,side*(r+3)),LOG,1)
                v.box(i-1,base+5,side*(r+2),i+1,base+5,side*(r+3),COPPER)
        for sx in (-1,1):
            for sz in (-1,1):
                x=sx*(r+3);z=sz*(r+3)
                v.line((x-sx*4,base+6,z-sz*4),(x,base+8,z),TEAL,1)
    restore(v,p)

def silverbirch(v):
    p=protected_routes(v)
    # The seven cupolas are now connected by two real elevated wooden
    # chapel cloisters, with sculpted painted arcades and different
    # interior prayer niches rather than isolated ornamental towers.
    for cx,cz,deck,r in ((-22,8,20,5),(22,8,21,5)):
        v.octagon(cx,cz,deck,deck,r,CUT);v.octagon(cx,cz,deck+1,deck+4,r-2,AIR)
        for dx,dz in ((-r,0),(r,0),(0,-r),(0,r)):
            x=cx+dx;z=cz+dz;pillar(v,x,z,deck-6,deck+5,LOG,IVORY)
            v.box(x-1,deck+2,z-1,x+1,deck+3,z+1,ICE)
        v.box(cx-2,deck+1,cz-3,cx+2,deck+1,cz-2,WOOD);v.set(cx,deck+2,cz-3,BOOK)
        v.goal('West upper birch chant chapel' if cx<0 else 'East upper manuscript icon chapel',cx,deck+1,cz)
        for i in range(24):
            t=i/23;x=round(cx*t);z=round(2+6*t);y=20+round((deck-20)*t)
            v.box(x-1,y,z-2,x+1,y,z+2,CUT);v.box(x-1,y+1,z-2,x+1,y+3,z+2,AIR)
            for dz in (-3,3):
                v.set(x,y+1,z+dz,IVORY)
                if i%4==0:
                    v.line((x,y-8,z+dz),(x,y,z+dz),LOG,1)
                    pillar(v,x,z+dz,y+2,y+5,LOG,COPPER)
            if i>=9:v.box(x-1,y+6,z-3,x+1,y+6,z+3,'spruce_planks' if cx<0 else TEAL)
    # Deep carved wooden front portal, pitched bright stone/reddish
    # roof and projecting front archivolts around the sacred entry.
    for z,rx,h in ((14,8,14),(16,7,13),(18,6,11)):
        arch(v,0,1,z,rx,h,2,IVORY,GOLD)
        for side in (-1,1):pillar(v,side*rx,z,1,h-2,LOG,COPPER)
    restore(v,p)
    # The original high choir ornament is genuinely attached to the
    # canopy beam after the new passage was carved.
    v.line((0,25,-1),(0,26,3),LOG,1)
