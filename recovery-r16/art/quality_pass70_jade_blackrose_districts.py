"""P70: deep stepped rear civic streets and Gothic city transepts."""
from architecture import *
from architecture_study03 import supported_stair

def jade(v):
    # Rear stepped pyramid becomes a real three-storey city frontage,
    # not a broad uniform set of layered stone stripes. Each terrace
    # includes a navigable lane and independently carved two-part halls.
    v.box(-36,-3,-43,36,0,-36,STONE);v.box(-34,1,-43,34,4,-36,AIR)
    v.box(33,0,-39,45,0,-25,CUT);v.box(33,1,-39,45,3,-25,AIR)
    v.box(-45,0,-39,-33,0,-25,CUT);v.box(-45,1,-39,-33,3,-25,AIR)
    for i,(y,z,span) in enumerate(((0,-40,32),(8,-33,27),(16,-26,20),(24,-19,13))):
        v.box(-span,y,z-3,span,y,z+3,CUT)
        v.box(-span+1,y+1,z-2,span-1,y+5,z+2,AIR)
        for side in (-1,1):
            cx=side*round(span*.62)
            v.box(cx-6,y,z+2,cx+6,y,z+9,CUT)
            v.box(cx-5,y+1,z+3,cx+5,y+7,z+8,AIR)
            v.box(cx-3,y+1,z+1,cx+3,y+4,z+3,AIR)
            for x in (cx-6,cx+6):
                pillar(v,x,z-3,y+1,y+9,COLUMN,TEAL)
                v.box(x-1,y+8,z-4,x+1,y+9,z-2,GOLD)
            for x in range(cx-6,cx+7):
                yy=y+9+round((4 if side<0 else 6)*(1-abs(x-cx)/6))
                v.box(x,yy-2,z-4,x,yy,z-2,PRISM if i%2 else IVORY)
                v.set(x,yy+1,z-4,GOLD if x%3==0 else TEAL)
            # Two deliberately different rooms: left archives and right
            # celestial instrument shops, with actual benches and shelves.
            v.box(cx-4,y+1,z+6,cx-2,y+1,z+7,WOOD)
            v.set(cx-3,y+2,z+6,BOOK if side<0 else AMETHYST)
            v.box(cx+3,y+1,z+5,cx+4,y+4,z+7,BOOK if side<0 else COPPER)
            if i>=1:v.box(cx-2,y+3,z-3,cx+2,y+5,z-2,ICE)
            v.goal(f'Rear terrace {i+1} {"western archive" if side<0 else "eastern ceremonial guild"}',cx,y+1,z+4)
    # Continuous terrace stair system runs along the rear wall, offset
    # alternately so each street has a distinct civic landing and enough
    # headroom. It links the existing outer path on both sides at y=0.
    for x,z0,z1,y0,y1 in ((25,-42,-34,0,8),(19,-34,-26,8,16),(12,-26,-18,16,24)):
        v.box(x-1,y0,z0-1,x+1,y0,z0,CUT);v.box(x-1,y0+1,z0-1,x+1,y0+3,z0,AIR)
        supported_stair(v,x,z0,x,z1,y0,y1,3,CUT)
        v.box(x-1,y1,z1,x+1,y1,z1+1,CUT);v.box(x-1,y1+1,z1,x+1,y1+3,z1+1,AIR)
        supported_stair(v,x,z0,x,z1,y0,y1,3,CUT)
    # More expressive central stepped rear shrine: giant double-depth
    # jade mask and slanted flanking pillars, visual anchor on the
    # previously nearly blank rear plane. Avoid stair lanes entirely.
    for z,y,r in ((-45,3,7),(-37,11,6),(-29,19,5)):
        for x in range(-r,r+1):
            yy=y+round(7*(1-abs(x)/r));v.box(x,yy-1,z,x,yy,z+2,PRISM)
            v.set(x,yy+1,z,GOLD if x%3==0 else TEAL)
        for x in (-r,r):pillar(v,x,z,y,y+6,COLUMN,TEAL)
    # Tall roof shrine rear now integrates a second distinct observation
    # balcony, reached from the existing ceremonial upper altar level.
    v.box(-8,38,-16,8,38,-12,CUT);v.box(-7,39,-15,7,43,-12,AIR)
    for x in (-7,7):pillar(v,x,-16,39,48,COLUMN,GOLD)
    for x in range(-8,9):
        yy=48+round(6*(1-abs(x)/8));v.box(x,yy-1,-17,x,yy,-15,TEAL);v.set(x,yy+1,-17,GOLD)
    v.box(2,39,-15,5,39,-14,WOOD);v.set(3,40,-15,AMETHYST)
    v.box(-4,39,-14,4,43,-11,AIR)
    v.goal('Crown rear rain-priest observatory balcony',0,39,-14)

def blackrose(v):
    # Main cathedral is no longer a black box between four similar
    # merchant roofs: two entirely different Gothic transepts now project
    # into the city's street junctions. Their deep carved architecture
    # supports actual choir, archive and high council viewing rooms.
    for side in (-1,1):
        cx=side*22;x0,x1=sorted((side*14,side*30))
        v.box(x0,0,-9,x1,0,9,CUT)
        v.box(x0,1,-9,x1,20,9,SLATE);v.box(x0+1,1,-8,x1-1,19,8,AIR)
        v.box(min(side*12,side*18),1,-3,max(side*12,side*18),7,3,AIR)
        for z in (-8,0,8):
            pillar(v,side*30,z,1,21,COLUMN,PURPLE)
            v.line((side*31,3,z),(side*28,20,z),IVORY,1)
            v.box(side*30,7,z-1,side*31,15,z+1,'magenta_stained_glass')
            v.box(side*29,6,z-2,side*32,7,z+2,COPPER)
            v.box(side*29,16,z-2,side*32,17,z+2,IVORY)
        for z in range(-10,11):
            h=21+round((11 if side<0 else 8)*(1-abs(z)/10));v.box(x0-1,h-2,z,x1+1,h,z,SLATE if side<0 else PURPLE);v.set(side*31,h+1,z,GOLD if z%3==0 else IVORY)
        for z in (-8,8):
            v.box(side*30-1,21,z-1,side*30+1,22,z+1,IVORY)
            v.column(side*30,z,23,29,COLUMN);finial(v,side*30,z,29,GOLD)
        v.box(x0+2,9,-7,x1-2,9,7,CUT);v.box(x0+2,10,-7,x1-2,15,7,AIR)
        sx=side*26
        supported_stair(v,sx,7,sx,-3,0,9,3,CUT)
        v.box(sx-1,9,-4,sx+1,9,-3,CUT);v.box(sx-1,10,-4,sx+1,12,-3,AIR)
        for z in (-5,3):
            v.box(cx-3,10,z,cx-1,10,z+1,WOOD);v.set(cx-2,11,z,BOOK if side<0 else AMETHYST)
        v.box(cx-3,1,-5,cx+3,1,-4,WOOD);v.set(cx,2,-5,LANTERN)
        v.goal('West Gothic choir and music preparation transept' if side<0 else 'East Gothic council witnesses transept',cx,1,1)
        v.goal('West choir manuscript upper gallery' if side<0 else 'East public court upper viewing gallery',cx,10,-1)
        supported_stair(v,sx,7,sx,-3,0,9,3,CUT)
    # North city street lofts are no longer empty pitched roofs. Distinct
    # higher legal and artisan wards, with actual independent stairways,
    # add a stronger urban skyline behind the grand cathedral towers.
    v.box(-35,14,-22,-25,14,-15,CUT);v.box(-35,15,-22,-25,19,-15,AIR)
    supported_stair(v,-27,-15,-27,-22,7,14,1,CUT)
    v.box(-28,14,-23,-26,14,-22,CUT);v.box(-28,15,-23,-26,17,-22,AIR)
    supported_stair(v,-27,-15,-27,-22,7,14,1,CUT)
    v.box(-30,15,-21,-28,15,-19,WOOD);v.set(-29,16,-20,BOOK)
    v.goal('Northwestern high coin guild legal archive',-30,15,-17)
    v.box(24,7,-24,36,7,-10,CUT);v.box(24,8,-24,36,12,-10,AIR)
    supported_stair(v,35,-11,35,-18,0,7,1,CUT)
    v.box(33,7,-19,35,7,-18,CUT);v.box(33,8,-19,35,10,-18,AIR)
    v.box(25,8,-23,28,8,-21,WOOD);v.set(26,9,-22,AMETHYST)
    v.goal('Northeastern Gothic artisan upper catalogue',30,8,-20)
    for cx,m,z in ((-30,TEAL,-22),(30,PURPLE,-22)):
        v.octagon(cx,z,20,20,5,CUT);v.octagon(cx,z,21,31,4,IVORY,2)
        for dx in (-4,4):pillar(v,cx+dx,z,21,32,COLUMN,m)
        v.box(cx-1,25,z-4,cx+1,28,z-4,'magenta_stained_glass')
        for y in range(32,40):
            rr=max(1,5-(y-32)//2);v.octagon(cx,z,y,y,rr,m,max(0,rr-2))
        finial(v,cx,z,40,GOLD)
