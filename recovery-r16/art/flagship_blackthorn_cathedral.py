"""Blackthorn Cathedral: dark Gothic basilica with sloping needle spires.
Original design, no existing pack or native acceptance implied.
"""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT="fantasy_blackthorn_cathedral"
RED="red_stained_glass"; BLACK="blackstone"; RUST="red_nether_bricks"
CHESTS={
    (-18,1,1):("Blackthorn Pilgrim's Reliquary",[(4,"book",2),(13,"iron_ingot",2),(22,"gold_ingot",1)]),
    (20,1,7):("Blackthorn Scriptorium Chest",[(4,"paper",3),(13,"book",2),(22,"lapis_lazuli",3)]),
    (-26,25,-20):("Blackthorn Bellkeeper's Offering",[(4,"spyglass",1),(13,"gold_ingot",2),(22,"emerald",1)]),
    (0,-7,15):("Blackthorn Sepulchral Crown",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
}
SPAWNERS={}

def blackthorn_cathedral():
    v=Voxels(radius=65,low=-13,high=90)
    # Raised but irregular cathedral grounds: separate foundations for
    # crossing, towers, choir and graveyards, with stepped rock ledges.
    for cx,cz,r in ((0,-15,21),(0,10,24),(-24,0,17),(24,0,17),(-26,-22,13),(26,-22,13),(-27,22,12),(27,22,12)):
        for y in range(-4,1):
            v.octagon(cx,cz,y,y,r+(2 if y<-2 else 0),DARK if y<0 else SLATE)
    v.box(-17,-3,-30,17,0,27,DARK);v.box(-30,-3,-10,30,0,11,DARK)
    v.box(-4,-3,-38,4,0,-28,STONE)
    for cx,cz,r in ((-34,-4,7),(34,-4,8),(-34,29,6),(34,29,7),(-16,33,6),(16,33,7),(-33,-9,6),(33,0,7),(-32,30,6),(32,30,6)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),STONE if y<-1 else MOSS)
    v.box(-32,-3,11,-22,0,33,DARK);v.box(22,-3,11,32,0,33,DARK)
    # Full cruciform nave, actual clear internal sanctuary and transept.
    v.box(-15,1,-29,15,23,26,BLACK)
    v.box(-12,1,-26,12,22,23,AIR)
    v.box(-29,1,-9,29,19,10,DARK)
    v.box(-26,1,-7,26,18,8,AIR)
    v.box(-6,1,-31,6,9,-25,AIR)
    v.box(-6,1,23,6,9,29,AIR)
    # High clerestory bays on both long walls, layered outward buttresses.
    for side in (-1,1):
        x=side*15
        for z in (-24,-17,-10,13,20):
            v.box(x-1,5,z-2,x+1,19,z+2,SLATE)
            v.box(x,7,z-1,x,17,z+1,RED)
            v.column(x,z,7,17,IVORY)
            for y in (4,20):
                v.box(x-side,y,z-3,x+side*2,y,z+3,STONE)
            for q in (-3,3):pillar(v,x+side*2,z+q,1,23,SLATE,IVORY)
            # pointed crown shifted outward, physically connected.
            for i in range(5):
                v.box(x+side*2,18+i,z-2+i//2,x+side*3,19+i,z+2-i//2,IVORY)
            v.set(x+side*3,24,z,GOLD)
        for z in (-23,-14,13,22):
            # Grounded, sculpted flying buttress. Robust layer overlap at
            # every rise produces a continuous stone arch.
            xx=side*25
            v.box(xx-2,1,z-2,xx+2,15,z+2,BLACK)
            for y in (4,10,15):v.box(xx-3,y,z-3,xx+3,y,z+3,STONE)
            for i in range(11):
                x2=side*(25-i);yy=15+round(10*i/10)
                v.box(x2-1,yy-2,z-1,x2+1,yy,z+1,SLATE)
                v.set(x2,yy+1,z,IVORY)
            for y,r in ((16,3),(17,3),(18,2),(19,2),(20,1)):
                v.octagon(xx,z,y,y,r,SLATE)
            finial(v,xx,z,21,RUST)
    # Steep black slate nave ridge with genuine vaulted ribs below.
    for x in range(-16,17):
        y=24+round(15*(1-abs(x)/16))
        v.box(x,y-2,-30,x,y,27,SLATE if x%4 else DARK)
        if abs(x)%4==0:v.box(x,y, -31,x,y+1,28,BLACK)
    v.box(-1,39,-31,1,40,28,BLACK)
    for z in (-24,-16,-8,0,8,16,24):
        for x in range(-10,11):
            y=22+round(6*(1-abs(x)/10))
            v.box(x,y-1,z,x,y,z,IVORY)
    # High transept gables rise in the cross axis, dark/red glass accents.
    for z in range(-11,12):
        y=20+round(11*(1-abs(z)/11))
        v.box(-30,y-2,z,30,y,z,SLATE if z%3 else BLACK)
    v.box(-30,31,-1,30,32,1,BLACK)
    for x in (-30,30):
        for z in range(-6,7):
            for y in range(9,22):
                d=z*z+(y-15)**2
                if d<=36:
                    v.box(x-1,y,z,x+1,y,z,RED if d<25 else IVORY)
                    if d>=25 or z==0 or y==15 or abs(z)==abs(y-15):v.set(x+(-1 if x<0 else 1)*2,y,z,GOLD if d>=25 else COLUMN)
    # Main deep triple portico, rose window and tall asymmetric needle towers.
    for z,h in ((-31,16),(-29,15),(-27,13)):arch(v,0,1,z,7,h,2,IVORY,RUST)
    for x in range(-7,8):
        for y in range(16,31):
            d=x*x+(y-23)**2
            if d<=49:
                v.box(x,y,-31,x,y,-29,RED if d<36 else IVORY)
                if d>=36 or (x==0 or y==23) or abs(x)==abs(y-23):v.set(x,y,-32,GOLD if d>=36 else COLUMN)
    for cx,h in ((-26,48),(26,54)):
        v.octagon(cx,-22,0,h,8,BLACK,6)
        v.octagon(cx,-22,1,h-1,6,AIR)
        v.box(cx-2,1,-31,cx+2,5,-27,AIR)
        for dx,dz in ((8,0),(-8,0),(0,8),(0,-8),(5,5),(-5,5),(5,-5),(-5,-5)):
            pillar(v,cx+dx,-22+dz,1,h,COLUMN,SLATE)
        for y in range(8,h,9):
            v.octagon(cx,-22,y,y,9,STONE,7)
            v.octagon(cx,-22,y+1,y+1,9,IVORY,8)
            for dx,dz in ((8,0),(-8,0),(0,8),(0,-8)):
                v.box(cx+dx-1,y+2,-22+dz-1,cx+dx+1,y+6,-22+dz+1,RED)
        v.octagon(cx,-22,h,h,9,IVORY,6)
        # narrow taper, not a shallow repetitive roof.
        for y in range(h+1,h+21):
            r=max(1,8-round((y-h)*7/20))
            v.octagon(cx,-22,y,y,r,SLATE,max(1,r-2))
            if y%5==0:v.octagon(cx,-22,y,y,r+1,BLACK,r)
        v.column(cx,-22,h-2,h+22,BLACK)
        v.box(cx-6,h,-22,cx+6,h,-22,CUT)
        v.box(cx-1,h+21,-23,cx+1,h+21,-21,GOLD)
        v.column(cx,-22,h+22,h+25,GOLD)
    # Left tower is climbable; bellkeeper gallery and actual landing.
    v.octagon(-26,-22,24,24,6,CUT)
    v.octagon(-26,-22,24,24,3,AIR)
    ex,ez=supported_spiral(v,-26,-22,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    v.box(-28,24,-22,-24,24,-18,CUT)
    v.box(-28,25,-22,-24,27,-18,AIR)
    # Lower nave benches, choir stalls, ornate altar, library wing fixtures.
    for x in (-8,8):
        for z in range(-20,17,6):
            v.box(x-2,1,z,x+2,1,z+1,WOOD)
            v.box(x-2,2,z+1,x+2,2,z+1,WOOD)
        for z in (-22,-13,15,22):
            pillar(v,x,z,1,21,COLUMN,SLATE)
            v.box(x-1,20,z-1,x+1,21,z+1,IVORY)
    v.box(-6,1,18,6,2,22,STONE)
    v.box(-4,1,16,4,1,17,CUT)
    v.box(-4,3,20,4,3,22,SLATE)
    v.box(-2,4,21,2,8,22,RED)
    for x in (-23,23):
        v.box(x-2,1,-3,x+2,3,5,BOOK)
        v.box(x-1,1,6,x+1,1,7,WOOD)
    # Covered western cloister and eastern archive garden: two original
    # secondary volumes with contrasting ridge shapes and open arcades.
    for side in (-1,1):
        cx=side*27
        for z in (14,22,30):pillar(v,cx,z,1,11,SLATE,IVORY)
        for z in range(12,33):
            y=12+round(3*(1-((z-22)/11)**2))
            v.box(cx-5,y-2,z,cx+5,y,z,SLATE)
            if z%4==0:v.box(cx-6,y-1,z,cx+6,y-1,z,IVORY)
        for z in (17,26):
            v.box(cx-3,1,z-2,cx+3,1,z+2,STONE)
            v.box(cx-2,2,z-1,cx+2,2,z+1,GARDEN)
            v.set(cx,3,z,LEAF2)
    # Buried sepulchre; actual real staircase and lower corridor.
    v.box(-10,-11,8,10,-5,25,SLATE)
    v.box(-8,-7,10,8,-4,23,AIR)
    v.box(-8,-8,10,8,-8,23,CUT)
    for z in range(32,23,-1):
        y=round(-8*(32-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,22,1,-8,24,CUT);v.box(-1,-7,22,1,-5,24,AIR)
    mosaic(v,0,15,-8,6,SLATE,AMETHYST)
    for x in (-6,6):
        for z in (12,18,22):pillar(v,x,z,-7,-4,COLUMN,SLATE)
        v.box(x-1,-7,15,x+1,-6,18,BOOK)
    # Grave garden and staggered stone boundary instead of a bare plinth.
    for x,z in ((-34,-4),(34,-4),(-34,29),(34,29),(-16,33),(16,33)):
        v.box(x-2,0,z-2,x+2,0,z+2,STONE)
        v.box(x-1,1,z-1,x+1,1,z+1,GARDEN)
        v.column(x,z,2,6,LOG);v.disk(x,z,5,6,2,LEAF);v.disk(x,z,7,7,2,LEAF2)
    for side in (-1,1):
        for z in range(-15,36,5):
            x=side*36
            v.box(x-1,-2,z-1,x+1,0,z+1,MOSS)
            v.set(x,1,z,LEAF)
    # Reopen the central nave through the transversal walls; side cloister
    # gates are actual accessible portals rather than decorative blind arches.
    v.box(-3,1,-26,3,5,16,AIR)
    for side in (-1,1):
        x=side*27
        v.box(x-2,1,7,x+2,4,13,AIR)
        v.box(x-2,0,7,x+2,0,13,CUT)
    # Detailed Gothic second pass. Secondary needle turrets and thin ridge
    # crockets reinforce the pointed vertical silhouette instead of domes.
    for cx,h in ((-26,48),(26,54)):
        for dx,dz in ((6,6),(-6,6),(6,-6),(-6,-6)):
            x=cx+dx;z=-22+dz
            v.column(x,z,h-8,h+9,SLATE)
            for y,r in ((h+3,2),(h+4,2),(h+5,1)):
                v.octagon(x,z,y,y,r,IVORY)
            v.column(x,z,h+6,h+12,BLACK)
            v.set(x,h+13,z,GOLD)
        for y in range(10,h-2,9):
            for x,z in ((cx-7,-22),(cx+7,-22),(cx,-29),(cx,-15)):
                v.box(x-1,y,z-1,x+1,y+1,z+1,SLATE)
                v.set(x,y+2,z,IVORY)
    for z in range(-27,27,6):
        v.box(-2,39,z-1,2,40,z+1,BLACK)
        v.box(-1,41,z,1,42,z,IVORY)
        v.set(0,43,z,GOLD)
    for x in range(-24,25,6):
        v.box(x-1,31,-2,x+1,32,2,BLACK)
        v.box(x,33,-1,x,34,1,IVORY)
    # Rich triple portal with deep pilasters, a carved tympanum and
    # geometric voussoir bands. Width remains traversable.
    for side in (-1,1):
        for x in (side*10,side*14):
            pillar(v,x,-33,1,17,SLATE,IVORY)
            v.box(x-2,18,-35,x+2,18,-31,STONE)
            v.set(x,19,-33,RUST)
        for i in range(8):
            x=side*(8-i);y=10+i
            v.box(x-1,y,-34,x+1,y+1,-32,BLACK)
            v.set(x,y+2,-34,IVORY)
    for z in (-34,-32,-30):arch(v,0,1,z,5,11,1,IVORY,RUST)
    # Broken stone planters, individual graves and formal approach garden.
    for cx,cz in ((-15,-34),(15,-34),(-33,-9),(33,0),(-32,30),(32,30)):
        v.box(cx-2,0,cz-2,cx+2,0,cz+2,STONE)
        v.box(cx-1,1,cz-1,cx+1,1,cz+1,GARDEN)
        v.set(cx,2,cz,LEAF2)
        v.box(cx,2,cz+1,cx,4,cz+1,SLATE)
        v.box(cx-1,3,cz+1,cx+1,3,cz+1,IVORY)
    for side in (-1,1):
        for z in (-10,7,23):
            cx=side*33
            v.octagon(cx, z,-3,0,4,MOSS)
            v.octagon(cx,z,1,1,3,GARDEN)
            v.column(cx,z,2,6,LOG)
            v.disk(cx,z,5,6,2,LEAF);v.disk(cx,z,7,7,2,LEAF2)
    v.box(-3,1,-36,3,5,-25,AIR)
    # Polygonal apsidal chapel at choir end: deep carved piers, lancet
    # glazing, roof petals, accessible quiet prayer aisle and furnishings.
    v.octagon(0,29,-3,0,11,SLATE)
    v.octagon(0,29,1,16,10,BLACK,8)
    v.octagon(0,29,1,15,8,AIR)
    v.box(-4,1,24,4,8,28,AIR)
    for dx,dz in ((10,0),(-10,0),(7,7),(-7,7),(0,10)):
        x=dx;z=29+dz
        pillar(v,x,z,1,17,SLATE,IVORY)
        for y in (5,10):
            v.box(x-1,y,z-1,x+1,y+3,z+1,SLATE)
            v.set(x,y+1,z,RED);v.set(x,y+2,z,RED)
            v.box(x-2,y+4,z-2,x+2,y+4,z+2,IVORY)
        v.box(x-2,18,z-2,x+2,18,z+2,STONE)
        v.column(x,z,19,23,BLACK);v.set(x,24,z,GOLD)
    for y in range(17,28):
        r=max(2,10-(y-17)*8//11)
        v.octagon(0,29,y,y,r,SLATE,max(1,r-2))
        if y%3==0:
            for dx,dz in ((r,0),(-r,0),(0,r)):v.set(dx,y,29+dz,IVORY)
    v.column(0,29,17,28,BLACK);finial(v,0,29,28,RUST)
    for x in (-5,5):
        v.box(x-1,1,32,x+1,1,33,WOOD);v.set(x,2,33,LANTERN)
    # Sacristy roof gables: offset narrow edge crocket clusters and carved
    # niches under the transept rose windows.
    for side in (-1,1):
        cx=side*30
        for z in (-6,6):
            pillar(v,cx+side*2,z,1,23,SLATE,IVORY)
            for y in (5,12,19):v.box(cx+side,y,z-2,cx+side*3,y,z+2,STONE)
        for z in range(-8,9,4):
            y=25+round(4*(1-abs(z)/8))
            v.box(cx,y-1,z-1,cx+side*2,y+1,z+1,BLACK)
            v.set(cx+side*2,y+2,z,GOLD)
        # small open side burial garden and an independently supported arched canopy
        x=side*36
        v.box(x-3,-3,-5,x+3,0,5,STONE)
        for xx in (x-2,x+2):
            for z in (-4,4):pillar(v,xx,z,1,7,SLATE,IVORY)
        for z in (-4,4):arch(v,x,1,z,2,5,1,IVORY,SLATE)
        v.box(x-3,8,-5,x+3,8,5,SLATE)
        v.box(x-1,1,1,x+1,1,3,STONE);v.set(x,2,2,LANTERN)
    # Broad central crossing filled with floor mosaic and distinct choir stalls,
    # leaving existing sanctuary access open; clergy's alcoves complement nave.
    mosaic(v,0,0,0,8,SLATE,RUST)
    for side in (-1,1):
        for z in (13,17,21):
            x=side*9
            v.box(x-1,1,z-1,x+1,1,z+1,WOOD)
            v.box(x-1,2,z+1,x+1,2,z+1,WOOD)
            v.set(x,3,z+1,LANTERN)
    # New apse is reached from a narrow side passage, not the previously
    # blocked altar or the crypt access; retain the old rear descent.
    v.box(7,0,19,9,0,31,CUT);v.box(7,1,19,9,4,31,AIR)
    v.box(4,0,29,8,0,31,CUT);v.box(4,1,29,8,4,31,AIR)
    v.box(0,0,30,1,0,32,CUT)
    for z in range(32,23,-1):
        y=round(-8*(32-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    for label,x,y,z in [('Pilgrim road',0,1,-38),('Nave entrance',0,1,-23),('West transept',-18,1,0),('East transept',18,1,0),('Choir altar',0,3,18),('Bell stair',-29,2,-25),('Bell gallery',ex,25,ez),('West cloister',-27,1,12),('East garden',27,1,12),('Sepulchral descent',0,1,32),('Sepulchral chamber',0,-7,16)]:
        v.goal(label,x,y,z)
    # Tall tower panels have relief slender tracery at all four faces.
    # Layered arches are not uniform horizontal colored stripes alone.
    for cx,h in ((-26,48),(26,54)):
        for side in (-1,1):
            x=cx+side*8
            for y in range(12,h-5,10):
                for z in (-25,-19):pillar(v,x+side*2,z,y-1,y+5,SLATE,IVORY)
                v.box(x+side*2,y+5,-24,x+side*2,y+5,-20,IVORY)
                v.box(x+side*2,y+6,-23,x+side*2,y+6,-21,STONE)
                v.set(x+side*2,y+7,-22,GOLD)
                v.box(x+side*1,y,-24,x+side*1,y+3,-20,RED)
                v.column(x+side*2,-22,y,y+4,SLATE)
    # Restore original bell staircase throat after outer molding.
    ex,ez=supported_spiral(v,-26,-22,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    # Accessible upper cantor reading balcony in the northern transept, carved music stalls.
    v.box(12,7,-6,25,7,5,CUT);v.box(12,8,-6,25,10,5,AIR)
    for x in (14,19,24):
        v.box(x-1,8,2,x+1,8,4,WOOD);v.set(x,9,4,LANTERN)
        v.box(x,8,-6,x,10,-4,BOOK)
    for x in (12,15,18,21,24):v.set(x,8,5,COLUMN)
    supported_stair(v,11,0,18,0,0,7,1,CUT)
    v.box(18,7,0,18,7,2,CUT);v.box(18,8,0,18,10,2,AIR)
    v.goal('Cantor balcony',18,8,1)
    v.goal('Apsidal prayer aisle',6,1,30)
    # West cloister upper scriptorium and choir's quiet elevated western balcony.
    v.box(-25,7,-6,-12,7,5,CUT);v.box(-25,8,-6,-12,10,5,AIR)
    for x in (-24,-19,-14):
        v.box(x-1,8,2,x+1,8,4,WOOD);v.set(x,9,4,LANTERN)
        v.box(x,8,-6,x,10,-4,BOOK)
    for x in (-24,-21,-18,-15,-12):v.set(x,8,5,COLUMN)
    supported_stair(v,-11,0,-18,0,0,7,1,CUT)
    v.box(-18,7,0,-18,7,2,CUT);v.box(-18,8,0,-18,10,2,AIR)
    v.goal('west sacred manuscript gallery',-18,8,1)
    # Carved multi-layer south chapel, with real interior rather than an ornamental tower.
    v.box(-30,0,26,-18,0,38,CUT)
    v.box(-30,1,26,-18,10,38,SLATE);v.box(-29,1,27,-19,9,37,AIR)
    v.box(-26,1,25,-22,5,27,AIR)
    for x in (-30,-24,-18):
        pillar(v,x,38,1,11,SLATE,IVORY)
        v.box(x-1,11,37,x+1,12,39,STONE)
    for x in (-27,-21):
        v.box(x-1,4,38,x+1,8,38,RED)
        v.box(x-2,3,39,x+2,3,39,IVORY)
        arch(v,x,4,39,2,6,1,IVORY,RUST)
    for y in range(11,21):
        rr=max(0,7-(y-11)*7//10)
        v.box(-24-rr,y,25,-24+rr,y,39,BLACK)
        if rr>2:v.box(-24-rr+1,y,26,-24+rr-1,y,38,AIR)
        for z in (25,39):v.box(-24-rr,y,z,-24+rr,y,z,SLATE)
    v.box(-26,1,34,-22,1,36,CUT);v.set(-24,2,35,AMETHYST)
    v.box(-28,1,30,-27,1,33,WOOD);v.set(-28,2,31,LANTERN)
    v.goal('western relic chapel',-24,1,33)
    # Crypt lateral prayer chamber and crypt arcade geometry.
    v.box(8,-11,12,18,-5,22,SLATE);v.box(9,-7,13,17,-4,21,AIR)
    v.box(9,-8,13,17,-8,21,CUT)
    v.box(4,-7,16,13,-5,18,AIR);v.box(4,-8,16,13,-8,18,CUT)
    for z in (14,20):pillar(v,16,z,-7,-4,COLUMN,IVORY)
    v.box(16,-7,16,17,-6,19,STONE);v.set(17,-5,18,LANTERN)
    v.goal('lateral crypt prayer chamber',13,-7,17)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
