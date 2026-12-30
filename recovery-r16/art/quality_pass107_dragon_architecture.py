"""P107: stave triforium, oathkeeper wing balconies and fossil reliquary portal."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
BONE='bone_block';ONYX='polished_blackstone_bricks';BRONZE='cut_copper';RUBY='red_stained_glass';GARNET='red_nether_brick'
def keep(v,mod):
    p=protected_routes(v)
    for pos in set(mod.CHESTS)|set(getattr(mod,'SPAWNERS',{}))|{getattr(mod,a) for a in ('TRIAL','VAULT') if hasattr(mod,a)}:
        for dx in (-1,0,1):
            for dz in (-1,0,1):
                for dy in (-1,0,1):
                    q=(pos[0]+dx,pos[1]+dy,pos[2]+dz);p[q]=v.at(*q)
    return p

def ashwood(v):
    import flagship_ashwood_dragon_stave_church as m
    p=keep(v,m)
    # Full-length north/side wooden triforium from the choir loft, with
    # separate scriptural reading niches and vaulted roof-brace brackets.
    v.box(12,11,-18,16,11,8,WOOD);v.box(12,12,-18,16,15,8,AIR)
    for z in range(-18,9,6):
        pillar(v,16,z,12,17,LOG,COPPER);v.line((16,16,z),(12,19,z),LOG,1)
        v.line((12,11,z),(16,7,z),LOG,1);v.box(12,12,z-1,12,12,z+1,IVORY)
    for z in (-17,-10,-3):
        v.box(15,12,z-1,16,12,z+1,WOOD);v.set(16,13,z,BOOK)
    v.box(12,11,4,16,11,10,WOOD);v.box(12,12,4,16,14,10,AIR)
    v.goal('Upper north scripture triforium',14,12,-12)
    # Facade relief is derived from actual dragon-stave roof language:
    # dark carved pilasters, gilded circular inlay, crown-like ridge lines.
    for side in (-1,1):
        for z in (-18,-9,0,9,18):
            x=side*20
            v.column(x,z,2,14,LOG)
            v.line((x,5,z-2),(x,11,z),COPPER)
            v.line((x,11,z),(x,5,z+2),COPPER)
            v.box(x-side,12,z-2,x,13,z+2,IVORY)
        for z in (-20,0,20):
            v.line((side*18,16,z),(side*13,22,z),COPPER,1)
            v.line((side*13,22,z),(side*7,26,z),LOG,1)
    for x in range(-8,9):
        y=33+round(5*(1-((x)/8)**2));v.box(x,y-1,10,x,y,11,COPPER);v.set(x,y+1,11,IVORY)
    for x in (-7,7):v.column(x,10,27,34,LOG)
    restore(v,p)

def dragon(v):
    import flagship_dragon_oath as m
    p=keep(v,m)
    # Independent ceremonial wings: an open colonnaded west oath platform
    # and a taller eastern forge/reliquary lantern tower, integrated below
    # the existing giant dragon roof. Protected actors remain underground.
    for cx,deck,h in ((-57,8,26),(57,11,33)):
        z=7;r=9
        v.octagon(cx,z,deck,deck,r,CUT)
        v.octagon(cx,z,deck+1,deck+6,r-2,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(r*math.cos(a));zz=z+round(r*math.sin(a))
            pillar(v,x,zz,1,deck+6,ONYX,IVORY)
            v.box(x-1,deck+6,zz-1,x+1,deck+7,zz+1,BRONZE)
        for y in range(deck+7,h+1):
            rr=max(1,round(r*((h-y)/max(1,h-deck-7))**(.65 if cx<0 else 1.1)))
            v.octagon(cx,z,y,y,rr,GARNET if cx<0 else BRONZE,max(1,rr-2))
        v.column(cx,z,deck+6,h,ONYX)
        v.box(cx-8,deck+7,z,cx+8,deck+7,z,BRONZE)
        v.box(cx-3,deck+1,z+2,cx+3,deck+1,z+4,WOOD);v.set(cx,deck+2,z+3,BOOK if cx<0 else AMETHYST)
        # Walk up from opposite sides, avoid original west/east plaza goals.
        sx=cx-3 if cx<0 else cx+3
        supported_stair(v,sx,14,sx,14-deck,0,deck,3,CUT)
        v.box(sx,deck,min(14-deck,z),cx if sx<cx else sx,deck,max(14-deck,z),CUT)
        v.box(min(sx,cx),deck+1,min(14-deck,z),max(sx,cx),deck+3,max(14-deck,z),AIR)
        v.goal('West oath council upper balustrade' if cx<0 else 'East dragon forge upper lantern gallery',cx,deck+1,z)
    # The low heavy central citadel becomes visually readable in dark
    # stone through a rhythmic arcade and sharply defined bronze frieze.
    for z in (-32,-20,-8,4,16,28):
        for side in (-1,1):
            x=side*(44-abs(z)//5)
            v.line((x,1,z),(x-side*2,15,z),IVORY,1)
            v.line((x-side*2,15,z),(x-side*5,21,z),BRONZE,1)
            v.box(x-1,12,z-2,x+1,13,z+2,GARNET)
    restore(v,p)

def wyrmjaw(v):
    import flagship_wyrmjaw_ossuary as m
    p=keep(v,m)
    # Sculptural fossil remains untouched; a carved dark memorial portal
    # ties white rib bones to the architectural mausoleum beneath them.
    for cx,h in ((-20,21),(20,17)):
        z=-13
        v.octagon(cx,z,0,0,5,CUT);v.octagon(cx,z,1,h-5,4,ONYX,3)
        v.octagon(cx,z,1,h-6,2,AIR)
        for zz in (z-3,z+3):pillar(v,cx,zz,1,h-4,IVORY,AMETHYST)
        for y in range(h-4,h+1):v.octagon(cx,z,y,y,max(1,h-y),ONYX if y%2 else IVORY)
        v.column(cx,z,h-4,h,ONYX)
        v.box(cx-1,1,z-5,cx+1,4,z-3,AIR)
        v.box(cx-1,0,z-6,cx+1,0,z-3,CUT)
        v.box(cx-1,1,z+1,cx+1,1,z+2,SLATE);v.set(cx,2,z+1,BOOK)
        v.goal('West fossil gate mourning chapel' if cx<0 else 'East fossil gate epitaph niche',cx,1,z)
    # Pointed blackstone arch frames the mouth with pale ribs and violet
    # recessed jewel spandrels; no spawner lighting, deep crypt unchanged.
    for side in (-1,1):
        for i in range(11):
            x=side*(14-i);y=10+i;v.box(x-1,y,-18,x+1,y+1,-16,ONYX)
            v.set(x,y+2,-17,AMETHYST if i%3==0 else IVORY)
        v.column(side*14,-17,1,10,ONYX)
        v.box(side*14-2,2,-18,side*14+2,3,-16,IVORY)
    v.box(-4,20,-18,4,21,-16,ONYX)
    # Open side aisle reaches two gate niches from front processional road.
    v.box(-23,0,-20,23,0,-18,CUT);v.box(-23,1,-20,23,4,-18,AIR)
    restore(v,p)
