"""Study 03: five independent regional architectures. Drafts, not accepted structures."""
from architecture import (Voxels,AIR,IVORY,CUT,COLUMN,STONE,ANDESITE,DARK,SLATE,BASALT,BLUE,CYAN,ICE,TEAL,PRISM,LIGHT,GOLD,AMETHYST,GARDEN,LEAF,LEAF2,WOOD,LOG,WATER,SAND,COPPER,WHITE,BOOK,BRICK,MOSS,GLASS,SNOW,LANTERN,pillar,finial,lantern,stair,arch,tower,garden,basin,mosaic,house)
import math


def supported_stair(v,x0,z0,x1,z1,y0,y1,width=3,m=IVORY):
    stair(v,x0,z0,x1,z1,y0,y1,width,m)
    dx=x1-x0;dz=z1-z0;distance=max(abs(dx),abs(dz))
    for t in range(distance+1):
        x=round(x0+dx*t/distance);z=round(z0+dz*t/distance);y=round(y0+(y1-y0)*t/distance)
        offsets=[(x+j,z) for j in range(-width//2+1,width//2+1)] if dx==0 else [(x,z+j) for j in range(-width//2+1,width//2+1)]
        for xx,zz in offsets:
            if v.at(xx,y-1,zz)<=1:v.set(xx,y-1,zz,m)


def study_tower(v,cx,cz,base,wall_top,r,roof_top,accent,entry):
    # Keep the authored facade and stair; use a two-course interlocked roof shell.
    tower(v,cx,cz,base,wall_top,r,None,accent,entry)
    # Interlocking risers connect each spiral tread to the previous one.
    rad=r-3;route=[]
    for x in range(-rad,rad+1):route.append((x,-rad))
    for z in range(-rad+1,rad+1):route.append((rad,z))
    for x in range(rad-1,-rad-1,-1):route.append((x,rad))
    for z in range(rad-1,-rad,-1):route.append((-rad,z))
    for i,y in enumerate(range(base+1,wall_top+1)):
        x,z=route[i%len(route)]
        if v.at(cx+x,y-1,cz+z)<=1:v.set(cx+x,y-1,cz+z,STONE)
    for y in range(wall_top+3,roof_top+1):
        t=(y-(wall_top+3))/max(1,roof_top-(wall_top+3));rr=max(1,round((r+1)*(1-t)**.78))
        v.octagon(cx,cz,y,y,rr,accent if y%4 else IVORY,max(0,rr-2))
    finial(v,cx,cz,roof_top+1,accent)


def castle_keep():
    """Frost-Crown: a fortified palace, curtain walkway, four keeps, throne and gallery."""
    v=Voxels(radius=61,low=-8,high=87)
    v.box(-48,-3,-40,48,0,40,STONE);v.box(-44,1,-36,44,1,36,ANDESITE)
    v.box(-4,1,-49,4,1,39,IVORY);v.box(-44,1,-3,44,1,3,IVORY)
    # Waterless stepped stone moat and massive buttressed curtain walls.
    for z in (-36,36):
        v.box(-44,2,z-1,44,14,z+1,SLATE);v.box(-45,2,z-2,45,3,z+2,STONE)
        v.box(-45,14,z-2,45,14,z+2,IVORY)
        for x in range(-39,40,6):
            v.box(x-1,4,z-2,x+1,11,z+2,DARK);v.box(x,7,z-2,x,9,z+2,ICE)
            v.box(x-1,15,z-2,x+1,17,z+2,CUT)
        v.box(-42,14,z+(-3 if z>0 else 3),42,14,z+(-3 if z>0 else 3),IVORY)
    for x in (-44,44):
        v.box(x-1,2,-36,x+1,14,36,SLATE);v.box(x-2,2,-37,x+2,3,37,STONE)
        v.box(x-2,14,-37,x+2,14,37,IVORY)
        for z in range(-30,31,6):
            v.box(x-2,4,z-1,x+2,11,z+1,DARK);v.box(x-2,7,z,x+2,9,z,ICE)
            v.box(x-2,15,z-1,x+2,17,z+1,CUT)
    # Six actual towers; four defensive corners and twin gatehouse spires.
    for x,z in ((-44,-36),(44,-36),(-44,36),(44,36)):
        study_tower(v,x,z,1,30,7,48,TEAL,'east' if x<0 else 'west')
    for x in (-10,10):study_tower(v,x,-36,1,32,6,52,BLUE,'east' if x<0 else 'west')
    v.box(-5,2,-40,5,11,-32,AIR);v.box(-6,12,-40,6,14,-32,IVORY);arch(v,0,2,-38,5,11,2,IVORY,GOLD)
    v.box(-4,2,-40,4,10,-32,AIR)
    # Main palace on raised plinth, not a featureless cube. Three wings and layered roof.
    v.box(-23,1,-14,23,3,25,CUT);v.box(-20,4,-12,20,28,23,STONE);v.box(-18,4,-10,18,27,21,AIR)
    v.box(-4,4,-15,4,12,-9,AIR);arch(v,0,4,-12,5,12,2,IVORY,GOLD);v.box(-3,4,-15,3,11,-9,AIR)
    supported_stair(v,0,-20,0,-13,1,3,7,IVORY)
    for z in (-12,23):
        for x in (-18,-12,-6,6,12,18):
            pillar(v,x,z,4,27,IVORY,CUT)
            v.box(x-2,9,z,x+2,20,z,DARK);v.box(x-1,10,z,x+1,19,z,BLUE)
            for yy in (12,16):v.box(x-2,yy,z,x+2,yy,z,IVORY)
    for x in (-20,20):
        for z in (-8,-1,6,13,20):
            pillar(v,x,z,4,27,IVORY,STONE);v.box(x,9,z-2,x,19,z+2,BLUE)
    for y in (8,15,23,28):
        v.box(-21,y,-13,21,y,-12,IVORY);v.box(-21,y,23,21,y,24,IVORY)
        v.box(-21,y,-12,-20,y,23,IVORY);v.box(20,y,-12,21,y,23,IVORY)
    # A reachable raised upper gallery, throne on three-level dais, side tables and bookcases.
    v.box(-18,15,-10,18,15,21,WOOD);v.box(-9,15,-8,9,15,17,AIR)
    v.box(-15,15,-8,-11,15,10,AIR)
    supported_stair(v,-13,10,-13,-2,3,15,3,CUT);v.box(-16,15,-6,-10,15,-2,IVORY)
    v.box(-8,4,15,8,4,20,IVORY);v.box(-5,5,17,5,5,20,TEAL);v.box(-2,6,18,2,10,20,BLUE)
    for x in (-15,15):
        for z in (-5,1,7,13):v.box(x-1,4,z-1,x+1,4,z+1,WOOD);v.set(x,5,z+1,BOOK);v.set(x,5,z,LIGHT)
    for x in range(-9,10):v.set(x,3,8,BLUE if x%3 else GOLD)
    for z in (-8,0,8,16):
        v.set(-10,16,z,IVORY);v.set(10,16,z,IVORY)
    # Tiered double-gable and four corner pinnacles; central lantern crown.
    for k in range(13):
        xx=21-k;zz=25-k//2;yy=29+k
        v.box(-xx,yy,-13+k//2,xx,yy,-12+k//2,TEAL);v.box(-xx,yy,zz-1,xx,yy,zz,TEAL)
        v.box(-xx,yy,-12+k//2,-xx+1,yy,zz,BLUE);v.box(xx-1,yy,-12+k//2,xx,yy,zz,BLUE)
        if k%3==0:
            v.box(-xx,yy+1,-13+k//2,xx,yy+1,-13+k//2,IVORY);v.box(-xx,yy+1,zz,xx,yy+1,zz,IVORY)
    v.box(-9,42,-5,9,42,18,IVORY);v.octagon(0,7,43,51,7,ICE,5);v.octagon(0,7,52,52,8,IVORY,0)
    for k in range(8):v.octagon(0,7,53+k,53+k,max(1,8-k),TEAL,max(0,5-k))
    finial(v,0,7,61,AMETHYST)
    for x,z in ((-8,-4),(8,-4),(-8,18),(8,18)):finial(v,x,z,43,BLUE)
    # Distinct courtyard roles: herb garden, barracks, forge, water trough and central banners.
    garden(v,-29,-10,1,5);basin(v,29,-10,1,5)
    for x in (-29,29):house(v,x,23,7,8,1,8,SAND if x<0 else STONE,TEAL if x<0 else DARK,'north',1)
    for x in (-32,32):
        lantern(v,x,-24,1);v.column(x,-17,2,10,DARK);v.box(x,7,-17,x+5,9,-17,BLUE)
    for sign in (-1,1):
        supported_stair(v,sign*40,-24,sign*40,-9,1,14,3,IVORY);v.box(sign*40,14,-9,sign*43,14,-6,IVORY)
    for label,x,y,z in [('outer drawbridge',0,2,-47),('gate',0,2,-35),('courtyard',0,2,-25),('keep entry',0,4,-12),('throne aisle',0,4,13),('upper gallery',-11,16,-4),('west rampart',-40,15,-7),('east courtyard',25,2,-4),('garden walkway',-24,2,-10)]:v.goal(label,x,y,z)
    return v


def royal_archive():
    """Sapphire Codex: split-level library, open atrium, octagonal vault and gardens."""
    v=Voxels(radius=46,low=-5,high=65)
    v.box(-35,-2,-27,35,0,27,STONE);v.box(-32,1,-24,32,1,24,IVORY)
    mosaic(v,0,-18,1,7,IVORY,TEAL)
    # Main reading nave and two full side wings, clearly delineated volumes.
    v.box(-27,2,-16,27,24,22,CUT);v.box(-25,2,-14,25,23,20,AIR)
    for x in (-27,27):
        for z in range(-12,21,5):
            pillar(v,x,z,2,24,IVORY,DARK);v.box(x,6,z-1,x,18,z+1,BLUE);v.set(x,12,z,LIGHT)
    for z in (-16,22):
        for x in (-22,-15,-8,8,15,22):
            pillar(v,x,z,2,24,IVORY,CUT);v.box(x-2,7,z,x+2,18,z,DARK);v.box(x-1,8,z,x+1,17,z,CYAN)
    arch(v,0,2,-16,5,12,2,IVORY,GOLD);v.box(-4,2,-18,4,11,-13,AIR)
    for x in (-25,25):
        for y in (5,13,22):v.box(x-1,y,-15,x+1,y,21,IVORY)
    # Central atrium open to a long ribbed glass roof; wings have mezzanine galleries.
    for s in (-1,1):
        v.box(s*24,12,-14,s*9,12,20,WOOD)
        for z in range(-12,20):v.set(s*9,13,z,CUT if z%3 else GOLD)
        for z in range(-11,20,5):
            v.box(s*21,2,z,s*24,5,z+2,BOOK);v.box(s*21,13,z,s*24,16,z+2,BOOK)
            v.box(s*14,2,z,s*12,2,z+2,WOOD);v.set(s*13,3,z,LIGHT)
        # Flights are wide enough for a player, cut around the floor then bridge to balcony.
        v.box(s*18,12,-10,s*14,12,2,AIR);supported_stair(v,s*16,3,s*16,-9,1,12,3,IVORY)
        v.box(s*18,12,-13,s*14,12,-9,IVORY)
    for x in range(-24,25,6):
        for z in (-14,20):pillar(v,x,z,2,23,IVORY,TEAL)
    for z in (-9,-2,5,12,19):
        for t in range(16):
            x=t-15;y=26+round(12*math.sqrt(max(0,1-(x/15)**2)))
            v.box(x,y,z-1,x,y+1,z+1,CUT);v.box(-x,y,z-1,-x,y+1,z+1,CUT)
    roof_y=lambda x:26+round(12*math.sqrt(max(0,1-(x/15)**2)))
    for x in range(-15,16):
        y=roof_y(x);near=roof_y(x+1) if x<0 else roof_y(x-1) if x>0 else y
        v.box(x,y,-17,x,max(y,near),23,ICE if x%5 else CYAN)
    for x in (-15,15):v.box(x,24,-17,x,26,23,CUT)
    for s in (-1,1):
        for k in range(8):v.box(s*(27-k),25+k,-17,s*(16+k),25+k,23,TEAL)
        for z in (-14,-2,10,20):finial(v,s*26,z,26,COPPER)
    # Substantial octagonal restricted archive at rear and its star-mosaic reading dais.
    v.octagon(0,23,1,2,12,STONE);v.octagon(0,23,3,23,11,IVORY,9);v.octagon(0,23,3,22,9,AIR)
    v.box(-3,2,12,3,10,24,AIR);v.box(-7,2,17,7,2,29,CUT);mosaic(v,0,24,2,6,IVORY,BLUE)
    for x,z in ((-6,23),(6,23),(-3,28),(3,28)):v.box(x,3,z,x,8,z+1,BOOK)
    for k in range(8):v.octagon(0,23,24+k,24+k,11-k,BLUE,max(0,8-k))
    v.disk(0,23,32,32,4,IVORY);finial(v,0,23,33,AMETHYST)
    for x in (-30,30):garden(v,x,-18,1,4);lantern(v,x,0,1)
    for label,x,y,z in [('forecourt',0,2,-23),('main reading aisle',0,2,-7),('west reading wing',-13,2,8),('east reading wing',13,2,8),('west mezzanine',-16,13,-12),('east mezzanine',16,13,-12),('archive vault',0,3,24)]:v.goal(label,x,y,z)
    return v


def pilgrim_hospice():
    """Wayfarer's Rest: two residential wings around a sheltered herb cloister, refectory and chapel."""
    v=Voxels(radius=40,low=-6,high=46)
    v.box(-29,-2,-23,29,0,23,STONE);v.box(-26,1,-20,26,1,20,SAND)
    v.box(-3,1,-25,3,1,19,IVORY);garden(v,0,0,1,6);basin(v,0,0,1,3,TEAL)
    # U-shaped open colonnaded court, soft honey timber and cream plaster.
    for x in (-10,10):
        v.box(x-2,1,-15,x+2,1,15,WOOD);v.box(x-3,8,-16,x+3,8,16,WOOD)
        for z in range(-14,15,7):pillar(v,x,z,2,8,LOG,SAND)
        for y in range(8,12):v.box(x-(11-y),y,-16,x+(11-y),y,16,TEAL)
    for z in (14,):
        v.box(-13,1,z-2,13,1,z+2,WOOD);v.box(-13,8,z-3,13,8,z+3,WOOD)
        for x in range(-12,13,6):pillar(v,x,z,2,8,LOG,STONE)
    # Six individual bedrooms, two inns at the corners, dedicated refectory at the rear.
    for side in (-1,1):
        for i,z in enumerate((-11,0,11)):
            house(v,side*20,z,7,5,1,8,wall=SAND,roof=TEAL if i!=1 else COPPER,entry='east' if side<0 else 'west',style=i+1)
            v.box(side*24,2,z-2,side*23,2,z+1,WOOD);v.set(side*24,3,z-2,SNOW);v.set(side*24,3,z,ICE)
    house(v,0,19,12,6,1,10,wall=IVORY,roof=TEAL,entry='north',style=3)
    for x in (-8,8):
        v.box(x-2,2,17,x+2,2,23,WOOD)
        for z in (18,21):v.set(x-2,3,z,LANTERN)
    # Free-standing small sanctuary in forecourt with tall arched window and spire.
    v.box(-6,1,-23,6,2,-15,CUT);v.box(-5,3,-23,5,12,-15,IVORY);v.box(-4,3,-22,4,11,-16,AIR)
    v.box(-2,3,-24,2,8,-22,AIR);v.box(-2,3,-16,2,8,-14,AIR);v.box(-3,6,-23,3,10,-23,ICE)
    for k in range(6):v.box(-5+k,13+k,-24,5-k,13+k,-14,TEAL)
    study_tower(v,0,-19,18,26,3,34,BLUE,'south')
    for x,z in ((-6,-8),(6,-8),(-6,8),(6,8)):lantern(v,x,z,1)
    for label,x,y,z in [('arrival',0,2,-25),('court entry',0,2,-12),('west cloister',-8,2,2),('east cloister',8,2,2),('west guest room',-19,2,0),('east guest room',19,2,0),('refectory',0,2,18),('chapel',0,3,-19)]:v.goal(label,x,y,z)
    return v


def charcoal_kiln():
    """Emberwright's Yard: two differently shaped masonry kilns, dry wood store and work shelter."""
    v=Voxels(radius=27,low=-4,high=25)
    v.box(-20,-2,-17,20,0,17,STONE);v.box(-18,1,-15,18,1,15,ANDESITE)
    v.box(-3,1,-19,3,1,17,WOOD)
    for i,(cx,cz,r) in enumerate(((-9,5,7),(9,7,5))):
        v.disk(cx,cz,2,2,r+1,BRICK);v.disk(cx,cz,3,3,r,DARK)
        for h in range(1,10-i*2):
            R=max(2,round(r*math.sqrt(max(0,1-(h/(11-i*2))**2))))
            v.disk(cx,cz,3+h,3+h,R,BRICK if h%3 else STONE,max(0,R-2))
        v.disk(cx,cz,12-i*2,12-i*2,2,DARK,1);v.octagon(cx,cz,13-i*2,16-i*2,2,BRICK,1)
        v.box(cx-1,3,cz-r-1,cx+1,7,cz-r+2,AIR);arch(v,cx,3,cz-r-1,2,5,1,STONE,COPPER)
        v.box(cx-1,3,cz-r-1,cx+1,6,cz-r+1,AIR);v.set(cx,4,cz+1,LIGHT)
        for x in range(cx-r-1,cx+r+2,2):v.set(x,2,cz+r,COPPER)
    # Open timber work shed, visible stacks of wood and a sheltered workbench.
    v.box(-17,1,-13,-5,1,-4,WOOD)
    for x,z in ((-17,-13),(-5,-13),(-17,-4),(-5,-4)):pillar(v,x,z,2,9,LOG,STONE)
    for k in range(7):v.box(-18+k,9+k,-14,-4-k,9+k,-3,WOOD)
    for x in (-15,-12,-9):
        for z in (-12,-9):v.box(x,2,z,x+1,4,z,LOG)
    v.box(-12,2,-5,-9,2,-5,WOOD);v.set(-10,3,-5,STONE)
    v.box(6,1,-14,17,1,-4,WOOD)
    for x,z in ((6,-14),(17,-14),(6,-4),(17,-4)):pillar(v,x,z,2,8,LOG,STONE)
    v.box(5,8,-15,18,8,-3,SAND);v.box(7,2,-12,15,3,-10,LOG);v.box(9,4,-12,13,4,-10,LOG)
    for x in (-18,18):lantern(v,x,-16,1)
    for label,x,y,z in [('cart lane',0,2,-18),('central work yard',0,2,0),('west kiln door',-9,3,-3),('east kiln door',9,3,1),('wood store',-11,2,-7),('loading platform',13,2,-6)]:v.goal(label,x,y,z)
    return v


def alpine_chapel():
    """Snowbell Chapel: a narrow alpine nave, projecting stone apse, rose window and bell tower."""
    v=Voxels(radius=28,low=-6,high=65)
    v.box(-18,-3,-24,18,0,24,STONE);v.box(-16,1,-22,16,1,22,SNOW);v.box(-4,1,-25,4,1,22,IVORY)
    v.box(-12,1,-15,12,2,15,CUT);v.box(-11,3,-15,11,17,15,STONE);v.box(-9,3,-13,9,16,13,AIR)
    v.box(-2,3,-17,2,10,-13,AIR);arch(v,0,3,-15,4,12,1,IVORY,GOLD);v.box(-2,3,-17,2,10,-13,AIR)
    for z in (-10,-4,2,8):
        for x in (-11,11):
            pillar(v,x,z,3,17,IVORY,CUT);v.box(x,7,z-2,x,14,z+2,DARK);v.box(x,8,z-1,x,13,z+1,ICE);v.column(x,z,8,13,CYAN)
    for k in range(13):
        xx=12-k;yy=18+k
        for x in (-xx,xx):v.box(x,yy,-16,x,yy,16,DARK if k%3 else TEAL)
        for z in (-15,15):v.box(-xx,yy,z,xx,yy,z,STONE)
        if k%3==0:
            for z in (-16,16):v.box(-xx,yy,z,xx,yy,z,IVORY)
    v.disk(0,15,2,2,8,IVORY);v.octagon(0,15,3,15,7,CUT,5);v.octagon(0,15,3,14,5,AIR)
    v.box(-3,3,7,3,10,16,AIR)
    for k in range(7):v.octagon(0,15,16+k,16+k,7-k,TEAL,max(0,4-k))
    v.box(-3,3,15,3,3,18,IVORY);v.box(-1,4,17,1,5,18,GOLD);v.column(0,18,6,8,LIGHT)
    for side in (-1,1):
        for z in (-9,-5,-1,3,7):v.box(side*3,3,z,side*7,3,z,WOOD);v.set(side*7,4,z,LOG)
    for x in (-7,7):v.column(x,0,13,16,LIGHT)
    # Taller square/octagonal bell tower offset from the nave, accessible at base.
    study_tower(v,14,-13,1,32,5,50,TEAL,'west');v.box(9,2,-15,14,2,-11,CUT);v.box(9,3,-14,14,8,-12,AIR)
    for x,z in ((-15,-19),(4,-20),(-15,18),(15,19)):lantern(v,x,z,1)
    v.box(-6,17,-16,6,17,-15,DARK);v.box(-4,18,-16,4,24,-15,BLUE)
    for dx in range(-4,5):
        for dy in range(-3,4):
            if dx*dx+dy*dy<=10 and (dx==0 or dy==0 or abs(dx)==abs(dy)):v.set(dx,21+dy,-16,IVORY)
    for label,x,y,z in [('pilgrim approach',0,2,-24),('porch',0,3,-15),('nave aisle',0,3,-5),('altar aisle',0,3,10),('apse',4,3,15),('bell tower access',13,3,-13)]:v.goal(label,x,y,z)
    return v

STUDY03={
 'fantasy_castle_keep':castle_keep,'fantasy_royal_archive':royal_archive,
 'fantasy_pilgrim_hospice':pilgrim_hospice,'fantasy_charcoal_kiln':charcoal_kiln,
 'fantasy_alpine_chapel':alpine_chapel,
}
