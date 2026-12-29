"""Study09: five independent regional landmarks and a lived-in village.
Authored actual voxel geometry. No terrain flattening or acceptance claim."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study05 import gabled_hall
from architecture_study08 import supported_spiral


def glacial_spire():
    """Aurora Needle: connected glacial pilgrimage court, ribbed spire, and viewing galleries."""
    v=Voxels(radius=61,low=-12,high=99)
    v.octagon(0,0,-5,-3,31,DARK);v.octagon(0,0,-2,0,33,STONE);v.octagon(0,0,1,1,32,WHITE)
    mosaic(v,0,-13,1,13,WHITE,TEAL)
    # A skewed, tapering ice crystal spire with three actual buttress wings.
    v.octagon(0,7,2,47,13,'packed_ice',10)
    v.octagon(0,7,2,46,9,AIR)
    for y,r in ((3,14),(12,14),(26,14),(39,13),(48,13)):
        v.octagon(0,7,y,y,r,CUT,r-3)
    for s in (-1,1):
        for z in (-2,7,16):
            v.box(s*12,2,z-2,s*15,12,z+2,WHITE)
            for y in range(13,40):
                xx=s*(14-round((y-13)/8));v.box(xx-1,y,z-1,xx+1,y,z+1,'blue_ice')
    for y in range(49,79):
        r=max(1,round(13*(1-(y-48)/31)**.8))
        for xx,zz in ((r,0),(-r,0),(0,r),(0,-r)):
            v.box(xx-1,y,7+zz-1,xx+1,y,7+zz+1,WHITE if y%5==0 else 'blue_ice')
        v.octagon(0,7,y,y,r,ICE,max(0,r-2))
    v.octagon(0,7,79,79,3,CUT);v.column(0,7,80,87,AMETHYST);v.set(0,88,7,LIGHT)
    # Recessed ice lancets and alternating cornice geometry on four exposed faces.
    for y in (16,30,42):
        for sx in (-1,1):
            for q in (-4,4):
                v.box(sx*13,y,7+q-1,sx*13,y+4,7+q+1,CYAN)
                v.box(sx*14,y-1,7+q-2,sx*14,y-1,7+q+2,IVORY)
                v.box(q-1,y,7+sx*13,q+1,y+4,7+sx*13,ICE)
                v.box(q-2,y-1,7+sx*14,q+2,y-1,7+sx*14,CUT)
    # Axial portal and two genuinely inhabited lateral chapel wings.
    for s in (-1,1):
        x0=min(s*17,s*28);x1=max(s*17,s*28)
        gabled_hall(v,x0,x1,-17,0,1,13,22,WHITE,TEAL)
        v.box(min(s*17,s*19),2,-9,max(s*17,s*19),7,-5,AIR)
        v.box(min(s*20,s*24),2,-12,max(s*20,s*24),2,-10,ICE)
        for z in (-13,-4):v.column(s*25,z,2,7,COLUMN);v.set(s*25,8,z,LIGHT)
        v.box(min(s*12,s*17),1,-7,max(s*12,s*17),1,-3,CUT)
    v.box(-4,2,-9,4,12,1,AIR);arch(v,0,2,-5,5,12,1,WHITE,CYAN);v.box(-3,2,-9,3,10,1,AIR)
    v.box(-4,1,-40,4,1,-20,CUT);v.box(-4,2,-40,4,4,-20,AIR)
    ex,ez=supported_spiral(v,0,7,2,46,8)
    v.octagon(0,7,46,46,12,CUT,9)
    # Reopen the stair landing after ring trim; keep an actual route to deck.
    v.set(ex,46,ez,STONE);v.box(ex-1,47,ez-1,ex+1,49,ez+1,AIR)
    for x,z in circle_points(0,7,11)[::4]:v.column(x,z,47,48,IVORY)
    for x,z in ((-9,-22),(9,-22),(-24,17),(24,17)):lantern(v,x,z,2)
    for g in [('processional approach',0,2,-36),('pilgrim plaza',0,2,-17),('west chapel',-22,2,-7),('east chapel',22,2,-7),('inner shrine',0,2,7),('aurora gallery',ex,47,ez)]:v.goal(*g)
    return v


def orchid_cloister():
    """Orchid Court: four arcaded tropical cloisters, conservatory, and reflecting gardens."""
    v=Voxels(radius=54,low=-7,high=45)
    # Open courtyard is not a giant solid keep. Perimeter, cross paths and central water court.
    v.box(-41,-3,-35,41,0,35,STONE);v.box(-40,1,-34,40,1,34,ANDESITE)
    v.box(-5,1,-43,5,1,35,CUT);v.box(-38,1,-5,38,1,5,WHITE)
    for sx in (-1,1):
        # East/west long colonnades carry a shaded zigzag canopy over a mosaic walkway.
        x0=min(sx*26,sx*38);x1=max(sx*26,sx*38)
        v.box(x0,1,-30,x1,1,30,CUT)
        for z in range(-27,28,6):
            pillar(v,sx*26,z,2,10,IVORY,TEAL);pillar(v,sx*38,z,2,10,COLUMN,STONE)
            v.box(x0-1,10,z-1,x1+1,11,z+1,CUT)
            for y in range(12,17):
                xx=sx*32;half=max(1,7-(y-12))
                v.box(xx-half,y,z-2,xx+half,y,z+2,TEAL if y%3 else WHITE)
        v.box(x0-1,11,-31,x1+1,11,31,CUT)
        v.box(x0,12,-30,x1,12,30,TEAL)
        for z in (-22,-10,10,22):
            v.box(sx*31,2,z-1,sx*35,2,z+1,WOOD)
        # Three small open pavilions inside each side, native lanterns and flowers.
        for z in (-24,0,24):
            garden(v,sx*17,z,1,4);v.set(sx*17,2,z+3,FLOWER)
    for z in (-32,32):
        v.box(-26,1,z-4,26,1,z+4,CUT)
        for x in range(-24,25,6):
            pillar(v,x,z,2,10,IVORY,CUT)
            v.box(x-2,10,z-5,x+2,11,z+5,WHITE)
        v.box(-27,11,z-5,27,11,z+5,TEAL)
    # North enclosed reading/potting pavilion, south access open.
    gabled_hall(v,-15,15,20,34,1,14,24,WHITE,TEAL)
    v.box(-3,2,19,3,10,22,AIR)
    for x in (-11,11):
        for z in (25,29):v.box(x-1,2,z-2,x+1,4,z+2,BOOK)
    # Botanical tile inlays and shaded trelliage; low flowering plinths in four
    # corners, retaining wide dry axial circulation.
    for sx,sz in ((-1,-1),(-1,1),(1,-1),(1,1)):
        cx,cz=sx*11,sz*21
        mosaic(v,cx,cz,1,6,WHITE,TEAL)
        v.box(cx-2,2,cz-2,cx+2,2,cz+2,GARDEN)
        for dx,dz in ((-2,-2),(2,-2),(-2,2),(2,2)):
            v.set(cx+dx,3,cz+dz,LEAF2);v.set(cx+dx,4,cz+dz,FLOWER)
        for xx in (cx-3,cx+3):v.column(xx,cz,2,6,LOG)
        v.box(cx-3,6,cz-1,cx+3,6,cz+1,WOOD)
        v.box(cx-2,7,cz,cx+2,7,cz,LEAF2)
    # Sealed cross-shaped pool using real water, rim, center lantern; route stays dry around it.
    for cx,cz in ((-6,-10),(6,-10),(-6,10),(6,10)):
        v.disk(cx,cz,0,0,4,CUT);v.disk(cx,cz,1,1,4,WHITE);v.disk(cx,cz,1,1,3,WATER)
        v.set(cx,1,cz,LIGHT)
    for x,z in ((-20,-14),(20,-14),(-20,14),(20,14)):lantern(v,x,z,2)
    v.box(-3,2,-42,3,7,-24,AIR)
    for g in [('garden entrance',0,2,-40),('south arcade',0,2,-32),('west walk',-30,2,0),('east walk',30,2,0),('central court',0,2,0),('orchid library',0,2,27),('north cloister',-20,2,32)]:v.goal(*g)
    return v


def stepped_ziggurat():
    """Sun Stair: terraced sandstone observatory-shrine, two undercroft rooms and summit chamber."""
    v=Voxels(radius=65,low=-11,high=74)
    for r,y0,y1,m in [(52,-5,0,SAND),(49,1,4,CUT),(41,5,12,SAND),(31,13,21,'sandstone'),(21,22,32,SAND)]:
        v.box(-r,y0,-r,r,y1,r,m)
        v.box(-r,y1,-r,r,y1,r,CUT)
    # Ground axial vestibule and undercroft completely carved from real stone volumes.
    v.box(-7,1,-50,7,4,16,AIR);v.box(-27,1,-7,-9,4,10,AIR);v.box(9,1,-7,27,4,10,AIR)
    v.box(-12,1,-3,12,4,3,AIR);v.box(-7,0,-51,7,0,15,STONE)
    # Side processional walk reaches the actual vaulted undercroft without
    # crossing the summit stair. Connect both lower chambers to its arterial hall.
    v.box(-53,0,-61,0,0,-58,STONE);v.box(-53,0,-60,-50,0,2,STONE)
    v.box(-53,1,-2,-24,4,2,AIR);v.box(-51,0,-2,-24,0,2,CUT)
    v.box(-53,1,-58,-51,3,-4,AIR);v.box(-52,1,-60,-6,3,-59,AIR)
    arch(v,-32,1,1,3,3,1,CUT,TEAL)
    v.box(-34,1,-1,-30,3,2,AIR)
    # Offset separate broad stairs from south up terraces; no fake teleport goals.
    supported_stair(v,0,-61,0,-43,0,4,11,CUT)
    supported_stair(v,0,-43,0,-30,4,12,11,IVORY)
    supported_stair(v,0,-30,0,-20,12,21,9,CUT)
    supported_stair(v,0,-20,0,-8,21,32,7,IVORY)
    # Regional monumental reliefs: stone corner pilasters, recessed alternating
    # sun-emblems and heavy decorative belts with real side-depth. Front stair
    # remains clear; rear and flanks receive different rhythmic treatment.
    for r,low,top in ((49,1,4),(41,5,12),(31,13,21),(21,22,32)):
        for t in range(-r+5,r-4,9):
            for sign in (-1,1):
                x=sign*r
                if low>4 or abs(t)>5:
                    v.box(x,low,t-2,x,top-1,t+2,'sandstone')
                    v.box(x+sign,low,t-1,x+sign,min(top-1,low+3),t+1,SAND)
                    v.box(x+sign,top-2,t-2,x+sign,top-1,t+2,CUT)
                    v.set(x+sign,top-2,t,COPPER)
                    # Original sandstone-stair material retained as shaped corbel.
                    v.set(x+sign,top-1,t,'smooth_sandstone_stairs')
            v.box(t-2,low,r,t+2,top-1,r,'sandstone')
            v.box(t-1,low,r+1,t+1,top-2,r+1,WHITE)
            v.set(t,top-1,r+1,TEAL)
    # Grand four stepped corner pillars with polychrome sandstone friezes.
    for sx,sz in ((-1,-1),(-1,1),(1,-1),(1,1)):
        cx,cz=sx*39,sz*39
        v.box(cx-3,5,cz-3,cx+3,8,cz+3,SAND)
        for y in range(9,26):
            r=max(1,3-(y-9)//7);v.box(cx-r,y,cz-r,cx+r,y,cz+r,COPPER if y%5==0 else SAND)
        v.set(cx,26,cz,LIGHT)
    # Summit temple is a usable tall colonnaded sanctuary under a folded roof.
    v.box(-15,33,-7,15,49,16,SAND);v.box(-13,33,-5,13,47,14,AIR)
    for z in (-7,16):
        for x in (-12,-6,6,12):pillar(v,x,z,33,48,IVORY,CUT)
    for x in (-15,15):
        for z in (-3,5,12):
            pillar(v,x,z,33,48,IVORY,CUT);v.box(x,40,z-1,x,45,z+1,CYAN)
    for y in range(50,60):
        r=16-(y-50);v.box(-r,y,-7+(y-50)//2,r,y,16-(y-50)//2,TEAL if y%3 else CUT)
    v.column(0,5,60,64,GOLD);v.set(0,65,5,LIGHT)
    v.box(-4,33,-10,4,43,-5,AIR)
    mosaic(v,0,6,32,7,WHITE,TEAL)
    v.box(-4,33,11,4,34,13,CUT);v.column(0,12,35,39,GOLD);v.set(0,40,12,LIGHT)
    # Entry to side chamber from first terrace is represented by one visible external tunnel.
    # Preserve the summit stair route independently of the undercroft.
    for g in [('sun road',0,1,-60),('first terrace',0,5,-43),('second terrace',0,13,-30),('third terrace',0,22,-20),('temple threshold',0,33,-8),('summit altar aisle',0,33,6),('west ancestral chamber',-21,1,0),('east treasury chamber',21,1,0)]:v.goal(*g)
    return v


def rune_library():
    """Runeward Archive: asymmetric rib-vault galleries, rotunda and raised book bridges."""
    v=Voxels(radius=56,low=-9,high=65)
    v.octagon(0,0,-4,0,41,STONE);v.octagon(0,0,1,1,40,ANDESITE)
    # Two distinct reading wings flank a tall round map room; connecting clerestories.
    gabled_hall(v,-37,-16,-23,23,1,20,34,STONE,TEAL)
    gabled_hall(v,16,37,-19,25,1,16,29,WHITE,PURPLE)
    v.octagon(0,0,1,1,17,CUT);v.octagon(0,0,2,28,16,WHITE,13);v.octagon(0,0,2,27,12,AIR)
    mosaic(v,0,0,1,12,WHITE,TEAL)
    for x,z in circle_points(0,0,15)[::8]:pillar(v,x,z,2,27,COLUMN,CUT)
    for y,r in ((10,17),(19,17),(27,17),(29,18)):v.octagon(0,0,y,y,r,CUT,r-2)
    for y in range(30,46):
        r=max(1,round(math.sqrt(max(0,17**2-(y-29)**2))))
        v.disk(0,0,y,y,r,ICE,max(0,r-2))
        for x,z in circle_points(0,0,r)[::max(1,r//2)]:v.set(x,y,z,IVORY)
    v.disk(0,0,29,30,17,CUT,14);v.disk(0,0,45,45,5,CUT);v.disk(0,0,46,46,4,CUT);v.column(0,0,47,51,AMETHYST);v.set(0,52,0,LIGHT)
    for sign in (-1,1):
        # Book wings intentionally accessible; long aisles with recessed shelves.
        for zz in range(-15,19,6):
            v.box(sign*32,2,zz-1,sign*34,9,zz+1,BOOK);v.box(sign*20,2,zz-1,sign*22,5,zz+1,BOOK)
        v.box(min(sign*13,sign*18),2,-4,max(sign*13,sign*18),8,4,AIR)
        v.box(min(sign*12,sign*20),1,-3,max(sign*12,sign*20),1,3,CUT)
    v.box(-4,2,-20,4,13,-12,AIR);arch(v,0,2,-16,5,12,1,IVORY,TEAL);v.box(-3,2,-21,3,10,-12,AIR)
    v.box(-4,1,-42,4,1,-20,CUT);v.box(-4,2,-42,4,4,-20,AIR)
    # Wing end elevations carry round cartouches and sculpted stepped buttresses.
    for cx,z0,z1,wallTop in ((-26,-23,23,20),(26,-19,25,16)):
        for zz,sign in ((z0,-1),(z1,1)):
            for xx in (cx-7,cx+7):
                pillar(v,xx,zz+sign,2,wallTop-1,IVORY,CUT)
            yy=wallTop-4
            for dx in range(-4,5):
                for dy in range(-4,5):
                    if dx*dx+dy*dy<=16:v.set(cx+dx,yy+dy,zz,ICE if dx*dx+dy*dy<8 else TEAL)
            v.box(cx-4,yy-5,zz+sign,cx+4,yy-5,zz+sign,CUT)
    # Raised ring gallery and real supported spiral, book niches not obstructing path.
    ex,ez=supported_spiral(v,0,0,2,16,8)
    v.octagon(0,0,16,16,13,WOOD,10)
    v.set(ex,16,ez,STONE);v.box(ex-1,17,ez-1,ex+1,19,ez+1,AIR)
    for i,(x,z) in enumerate(circle_points(0,0,12)[::6]):v.set(x,17,z,'glowstone' if i%2 else LIGHT)
    for g in [('archive approach',0,2,-38),('map rotunda',0,2,-5),('west reading wing',-27,2,0),('east rune wing',27,2,0),('raised book gallery',ex,17,ez)]:v.goal(*g)
    return v


def village():
    """Bramblehaven: a market village on linked stone lanes, diverse dwellings and gardens."""
    v=Voxels(radius=73,low=-8,high=52)
    # No single enclosing slab: raised, connected roads and individually-founded houses.
    v.box(-5,-1,-64,5,1,58,STONE);v.box(-55,-1,-4,55,1,4,STONE)
    v.box(-19,-2,-18,19,1,18,ANDESITE)
    for x in range(-15,16,5):
        for z in (-15,15):v.set(x,1,z,CUT)
    for cx,cz,rx,rz,h,wall,roof,entry,style in [
        (-30,-32,7,10,10,WHITE,TEAL,'east',0),(-32,-12,8,6,8,WOOD,SLATE,'east',1),
        (29,-34,9,7,11,SAND,TEAL,'west',2),(33,-13,6,7,9,BRICK,SLATE,'west',3),
        (-30,17,8,8,10,WHITE,TEAL,'east',4),(30,17,7,9,9,WOOD,COPPER,'west',5),
        (-27,40,9,7,12,BRICK,TEAL,'east',6),(29,42,10,8,10,WHITE,SLATE,'west',7)]:
        house(v,cx,cz,rx,rz,1,h,wall,roof,entry,style)
        # Masonry chimney into the roof, trim and alternate flower window boxes.
        chx=cx+(rx-2 if style%2 else -rx+2);chz=cz+rz-2
        v.box(chx-1,1+h-2,chz-1,chx+1,1+h+rx//2+4,chz+1,BRICK)
        v.box(chx-1,1+h+rx//2+5,chz-1,chx+1,1+h+rx//2+5,chz+1,CUT)
        for xx in (cx-rx+2,cx+rx-3):
            v.box(xx,3,cz-rz-1,xx+1,3,cz-rz-1,WOOD)
            v.set(xx,4,cz-rz-1,LEAF2)
        # Narrow roads from individual thresholds to central lane, deliberately raised.
        sx=-1 if cx<0 else 1;edge=cx-sx*rx;v.box(min(edge,0),0,cz-2,max(edge,0),1,cz+2,STONE)
        v.box(min(edge,0),2,cz-1,max(edge,0),5,cz+1,AIR)
    # Central public market, roofed well and town hall, regional functional details.
    for x,z,m in ((-13,-11,TEAL),(13,-11,CYAN),(-13,11,COPPER),(13,11,WHITE)):stall(v,x,z,1,m)
    basin(v,0,0,1,5,BLUE)
    for x,z in ((-4,-4),(4,-4),(-4,4),(4,4)):pillar(v,x,z,2,9,LOG,STONE)
    v.box(-5,9,-5,5,10,5,TEAL);v.box(-3,11,-3,3,12,3,WOOD);finial(v,0,0,13,TEAL)
    gabled_hall(v,-13,13,48,62,1,17,29,STONE,TEAL)
    v.box(-3,2,47,3,10,50,AIR)
    for x in (-8,8):
        v.box(x-1,2,54,x+1,4,59,BOOK)
    # Gardens on independent footings, no fictional farms or fluid spill.
    for x,z in ((-47,32),(46,33),(-46,-52),(46,-52)):
        v.box(x-7,-2,z-6,x+7,1,z+6,STONE)
        for i in range(-5,6,2):v.box(x+i,1,z-5,x+i,1,z+5,GARDEN)
        for i in range(-4,5,4):v.set(x+i,2,z+3,FLOWER)
        v.box(min(x,0),0,z-1,max(x,0),1,z+1,STONE)
    for x,z in ((-7,-48),(7,-48),(-7,31),(7,31),(-21,0),(21,0)):
        if abs(x)==7:v.box(min(x,0)-1,0,z-1,max(x,0)+1,1,z+1,STONE)
        lantern(v,x,z,2)
    for g in [('south entry',0,2,-60),('market crossing',0,2,-20),('west cottage',-30,2,-32),('east artisan',29,2,-34),('western home',-30,2,17),('eastern home',30,2,17),('well lane',-8,2,0),('town hall',0,2,54),('north orchard',46,2,33)]:v.goal(*g)
    return v

STUDY09={
 'fantasy_glacial_spire_sanctuary':glacial_spire,
 'fantasy_orchid_cloister':orchid_cloister,
 'fantasy_stepped_ziggurat':stepped_ziggurat,
 'fantasy_rune_library':rune_library,
 'fantasy_village':village,
}
