"""R16 Study10: practical fantasy settlement and ritual architecture.
Original voxel geometry, not client/natural placement acceptance."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study04 import pointed_span
from architecture_study05 import gabled_hall

def apothecary_hall():
    """Ivory & Herb: timber apothecary, rooftop greenhouse, herb court and brewing loft."""
    v=Voxels(radius=50,low=-9,high=40)
    v.box(-30,-2,-23,10,0,20,STONE);v.box(-29,1,-22,9,1,19,WOOD)
    v.box(11,-2,-16,33,1,18,STONE);v.box(12,1,-15,32,1,17,ANDESITE)
    # Front and rear gables, timber frames and alternating flower boxes.
    gabled_hall(v,-28,8,-20,17,1,17,29,WHITE,'dark_oak_planks')
    v.box(-27,2,-19,7,15,16,AIR)
    for x in (-28,8):
        for z in range(-19,18,6):
            v.box(x-1,2,z-1,x+1,17,z+1,LOG)
            v.box(x,7,z+1,x,7,z+4,WOOD)
            v.box(x,10,z+1,x,10,z+4,WOOD)
        for z in range(-15,14,6):
            v.box(x,4,z-1,x,7,z+1,GLASS)
            v.box(x,11,z-1,x,14,z+1,ICE)
            v.box(x-1,3,z-1,x+1,3,z+1,WOOD)
            v.set(x-1,4,z,FLOWER);v.set(x+1,4,z,FLOWER)
    for zz in (-20,17):
        for x in (-27,-18,-9,0,7):v.box(x,2,zz,x,17,zz,LOG)
        v.box(-28,9,zz,8,9,zz,LOG)
        for x in (-22,-13,4):
            v.box(x-1,5,zz,x+1,8,zz,GLASS);v.box(x-1,12,zz,x+1,15,zz,ICE)
        # Diagonal braces, not a featureless wall.
        for x in (-24,-15,-6,3):
            v.line((x,10,zz),(x+3,16,zz),LOG)
    v.box(-13,2,-22,-7,7,-19,AIR)
    v.box(-17,1,-26,-3,1,-20,STONE)
    # Apothecary counter and real ingredient storeroom behind the retail space.
    v.box(-25,2,-4,-16,3,7,WOOD);v.box(-25,4,-4,-16,4,7,'smooth_sandstone')
    v.box(-26,2,11,-18,7,15,BOOK);v.box(-5,2,14,5,6,16,BOOK)
    for x in (-25,-20,-15,0,5):
        v.column(x,10,2,4,LOG);v.set(x,5,10,LANTERN)
    # Upper loft spans only the western side; clear two-storey atrium and stair.
    v.box(-27,9,-18,-8,9,16,WOOD);v.box(-11,10,-18,-11,11,16,STONE)
    for z in range(-18,17,5):v.set(-11,12,z,LIGHT)
    supported_stair(v,-22,-14,-22,-1,1,9,5,STONE)
    v.box(-25,9,0,-13,9,12,WOOD);v.box(-26,10,13,-13,13,15,BOOK)
    # East herbarium has a distinctive curved transparent roof and stone colonnade.
    v.box(12,1,-15,32,1,17,STONE);v.box(12,2,-15,32,10,17,WHITE)
    v.box(13,2,-14,31,9,16,AIR)
    for z in range(-13,16,5):
        for x in (12,32):pillar(v,x,z,2,11,COLUMN,STONE)
        for x in range(11,34):
            yy=11+round(8*max(0,1-((x-22)/12)**2))
            v.set(x,yy,z,CUT)
    for x in range(11,34):
        yy=11+round(8*max(0,1-((x-22)/12)**2))
        v.box(x,yy,-15,x,yy,17,GLASS)
        for z in range(-15,18,5):v.set(x,yy,z,CUT)
    for z in (-15,17):
        for x in range(12,33):
            yy=11+round(8*max(0,1-((x-22)/12)**2))
            v.column(x,z,11,yy,GLASS)
    for x in (12,32):
        for z in range(-12,16,5):v.box(x,4,z-1,x,9,z+1,GLASS)
    v.box(19,2,-16,25,7,-14,AIR);v.box(19,1,-23,25,1,-16,STONE)
    v.box(-7,1,-23,31,1,-21,STONE)
    v.box(8,2,0,13,7,4,AIR);v.box(8,1,0,13,1,4,WOOD)
    for x in (16,28):
        for z in (-9,2,12):
            v.box(x-2,2,z-2,x+2,2,z+2,GARDEN)
            for dx,dz in ((-1,-1),(1,-1),(-1,1),(1,1)):v.set(x+dx,3,z+dz,FLOWER)
            v.set(x,3,z,'flowering_azalea_leaves')
    # Chimneys, dormers and ridge finials create a lived-in silhouette without
    # making a country apothecary the scale of a capital.
    for cx,cz in ((-23,13),(3,12)):
        v.box(cx-1,20,cz-1,cx+1,32,cz+1,BRICK);v.box(cx-2,32,cz-2,cx+2,33,cz+2,STONE)
        v.set(cx,34,cz,BRICK)
    for sx in (-1,1):
        cx=-10+sx*12
        for cz in (-11,4):
            v.box(cx-2,21,cz-3,cx+2,25,cz+3,WHITE)
            v.box(cx+sx*2,22,cz-1,cx+sx*2,24,cz+1,ICE)
            for zz in range(cz-4,cz+5):
                yy=26+round(3*(1-min(1,abs(zz-cz)/4)))
                v.box(cx-3,yy-1,zz,cx+3,yy,zz,TEAL)
                if abs(zz-cz)>=3:v.box(cx-2,24,zz,cx+2,yy-1,zz,WHITE)
            v.box(cx-2,21,cz-3,cx+2,21,cz+3,WOOD)
    for x in (-17,-3):
        v.column(x,-24,2,7,LOG);v.box(x-1,7,-25,x+1,8,-23,WOOD)
    for z in range(-25,-20):v.box(-18,7+round((z+25)/2),z,-2,8+round((z+25)/2),z,TEAL)
    v.box(-12,10,-21,-8,12,-21,WOOD);v.set(-10,11,-22,AMETHYST)
    # Functional brewers' cauldrons and crops keep the prior native identities;
    # all plants stay in beds rather than on the pedestrian route.
    for x in (-24,-20):v.set(x,5,0,'cauldron')
    for z in (-9,2,12):
        v.set(16,2,z,'farmland');v.set(16,3,z,'wheat')
        v.set(28,3,z,'sweet_berry_bush')
    v.box(12,5,-11,12,8,-11,'glass_pane')
    # Courtyard well and two covered entrances, flowers shouldn't block circulation.
    for x in (-20,0,15,29):
        v.box(x-2,1,-25,x+2,1,-23,GARDEN);v.set(x,2,-24,FLOWER)
    v.disk(22,6,1,1,3,STONE);v.disk(22,6,2,2,2,STONE,1);v.set(22,2,6,WATER);v.set(22,2,7,STONE);v.set(21,2,6,STONE);v.set(23,2,6,STONE);v.set(22,2,5,STONE)
    for g in [('street entrance',-10,2,-24),('retail hall',-10,2,-10),('ingredient archive',-10,2,10),
              ('brewing loft',-21,10,6),('covered link',10,2,2),('herbarium entrance',22,2,-12),('herb court',22,2,13)]:
        v.goal(*g)
    return v

def canyon_station():
    """Red Mesa caravan station, split-level fortification, quarry-stone arches and lookout."""
    v=Voxels(radius=68,low=-17,high=78)
    RED='red_sandstone';TRIM='cut_red_sandstone';OCHRE='smooth_sandstone'
    # Separate terraces; open front court instead of a giant solid plate.
    v.box(-42,-4,-34,42,0,-5,RED);v.box(-41,1,-33,41,1,-6,TRIM)
    v.box(-29,-6,-5,29,8,27,RED);v.box(-28,9,-4,28,9,26,TRIM)
    v.box(-15,-8,23,15,18,41,RED);v.box(-14,19,24,14,19,40,OCHRE)
    for z in (2,25):
        for x in range(-26,27,8):v.box(x-2,2,z-1,x+2,8,z+1,TRIM)
    supported_stair(v,0,-24,0,-3,1,9,9,TRIM)
    supported_stair(v,0,12,0,25,9,19,9,OCHRE)
    # Lower trading yard with two really separate long stalls, water and cargo.
    for sx in (-1,1):
        cx=sx*24
        v.box(cx-12,1,-30,cx+12,1,-14,TRIM)
        for x in range(cx-10,cx+11,5):
            for z in (-29,-15):pillar(v,x,z,2,8,RED,TRIM)
        for x in range(cx-13,cx+14):
            y=9+round(4*(1-min(1,abs(x-cx)/13)))
            v.box(x,y,-31,x,y,-13,'dark_oak_planks' if (x-cx)%4 else TRIM)
        for x in (cx-8,cx,cx+8):v.box(x-1,2,-24,x+1,3,-22,WOOD)
        v.box(cx-9,2,-30,cx+9,4,-30,STONE)
        v.box(cx-12,2,-28,cx-12,4,-17,STONE)
    # Front gate and two detailed flank lookouts with accessible platforms.
    for sx in (-1,1):
        cx=sx*35;cz=-30
        v.octagon(cx,cz,2,20,7,RED,5);v.octagon(cx,cz,2,19,4,AIR)
        v.octagon(cx,cz,12,12,6,TRIM);v.octagon(cx,cz,21,21,7,OCHRE)
        for yy,r in ((22,7),(23,6),(24,5),(25,4),(26,3)):
            v.octagon(cx,cz,yy,yy,r,TRIM)
        v.column(cx,cz,27,30,GOLD)
        for yy in (6,15):
            for dx,dz in ((6,0),(-6,0),(0,6),(0,-6)):v.box(cx+dx-1,yy,cz+dz-1,cx+dx+1,yy+3,cz+dz+1,ICE)
        v.box(cx-2,2,cz+5,cx+2,6,cz+8,AIR)
    for sx in (-1,1):
        v.box(min(sx*9,sx*29),2,-34,max(sx*9,sx*29),12,-32,RED)
        v.box(min(sx*9,sx*29),13,-35,max(sx*9,sx*29),14,-31,TRIM)
        for x in range(11,29,5):v.column(sx*x,-33,15,17,OCHRE)
    pointed_span(v,-33,0,14,9,9,OCHRE)
    v.box(-4,2,-35,4,7,-31,AIR);v.box(-5,0,-39,5,1,-34,TRIM)
    # Middle stables and guild rooms align around a raised public plaza.
    for sx in (-1,1):
        x0,x1=sorted((sx*14,sx*27))
        gabled_hall(v,x0,x1,1,17,9,21,30,RED,TRIM)
        v.box(min(sx*13,sx*15),10,7,max(sx*13,sx*15),15,11,AIR)
        for z in (5,13):v.box(min(sx*20,sx*23),10,z-1,max(sx*20,sx*23),12,z+1,WOOD)
    mosaic(v,0,6,9,8,OCHRE,TRIM)
    # Top travellers' hall, tall silhouette, internal lantern-lit aisle and gallery.
    gabled_hall(v,-13,13,26,39,19,37,48,RED,OCHRE)
    v.box(-4,20,24,4,27,28,AIR)
    for x in (-9,9):
        for z in (29,35):
            pillar(v,x,z,20,36,OCHRE,RED)
            v.box(x-2,20,z-1,x+2,21,z+1,WOOD)
    v.box(-7,30,37,7,30,38,TRIM)
    v.box(-13,37,26,13,38,39,TRIM)
    # Separate twin lookout spires frame the terraced station to the rear.
    for sx in (-1,1):
        x=sx*20;z=28
        v.box(x-6,9,z-6,x+6,10,z+6,RED)
        v.octagon(x,z,11,34,6,RED,4);v.octagon(x,z,11,33,3,AIR)
        v.octagon(x,z,35,35,6,OCHRE)
        for yy,r in ((36,6),(37,5),(38,5),(39,4),(40,3),(41,2)):
            v.octagon(x,z,yy,yy,r,TRIM)
        v.column(x,z,42,49,GOLD);v.box(min(x-sx*7,x-sx*4),10,z-2,max(x-sx*7,x-sx*4),16,z+2,AIR)
        v.box(min(sx*13,sx*15),9,22,max(sx*13,sx*15),9,30,TRIM)
        v.box(min(sx*14,sx*20),9,25,max(sx*14,sx*20),9,31,TRIM)
    # Cool stone cellar below the upper terraces, genuine ground-level service route.
    v.box(-15,2,-6,-10,6,32,AIR);v.box(-15,1,-6,-10,1,32,STONE)
    v.box(-12,2,29,12,9,39,AIR);v.box(-12,1,29,12,1,39,TRIM)
    v.box(-4,2,38,4,8,42,AIR);v.box(-4,1,39,4,1,42,TRIM)
    pointed_span(v,41,0,10,5,7,OCHRE);v.box(-3,2,40,3,7,42,AIR)
    for sx in (-1,1):
        for z in (1,9,17,25):
            v.box(sx*29,2,z-1,sx*31,7,z+1,TRIM);v.box(sx*29,7,z-2,sx*31,8,z+2,OCHRE)
        for z in (27,34,39):
            v.box(sx*15,2,z-1,sx*17,17,z+1,TRIM);v.box(sx*14,8,z-2,sx*16,9,z+2,OCHRE)
            v.box(sx*14,15,z-2,sx*16,16,z+2,OCHRE)
        for x in range(5,14,4):
            v.column(sx*x,41,2,17,TRIM)
            v.box(sx*x-1,8,41,sx*x+1,9,42,OCHRE)
        v.box(min(sx*16,sx*22),33,32,max(sx*16,sx*22),34,33,OCHRE)
    for x in (-10,7):
        v.box(x-1,2,31,x+1,3,35,WOOD);v.column(x,36,2,7,RED);v.set(x,8,36,LIGHT)
    for x in (-8,0,8):v.box(x-1,28,39,x+1,35,39,ICE);v.box(x-2,27,40,x+2,27,40,OCHRE)
    # Lanterns and buttresses on the visible outer terrace retaining walls.
    for y,z,w in ((2,-4,29),(10,22,15)):
        for x in range(-w+2,w,6):
            v.box(x-1,y,z-1,x+1,y+5,z+1,TRIM);v.set(x,y+5,z-2,LIGHT)
    for g in [('caravan gate',0,2,-37),('trade court',0,2,-29),('west stalls',-24,2,-20),('east stalls',24,2,-20),
              ('upper mosaic',0,10,6),('west stable',-20,10,8),('east guild',20,10,8),
              ('summit entrance',0,20,25),('travellers hall',0,20,34),('service cellar',-6,2,32)]:
        v.goal(*g)
    return v

def crystal_choir():
    """Amethyst Choir: a carved underworld sanctuary with rib vault, galleries and resonant organ."""
    v=Voxels(radius=65,low=-12,high=56)
    # Tall compact cave sanctuary: stepped stone podium, enclosed nave and side aisles.
    v.box(-32,-4,-36,32,1,36,DARK);v.box(-30,1,-34,30,1,34,SLATE)
    # Carve only the planned indoor envelope, preserving surrounding rock.
    v.box(-29,2,-33,29,25,33,STONE);v.box(-27,2,-31,27,24,31,AIR)
    v.box(-12,2,-43,12,13,-30,STONE);v.box(-9,2,-42,9,10,-29,AIR)
    v.box(-9,0,-45,9,1,-35,SLATE)
    # Raised axial choir dais and sanctuary, two stone stairways to the altar.
    v.box(-15,2,17,15,7,30,DARK);v.box(-14,8,18,14,8,29,CUT)
    supported_stair(v,0,9,0,19,1,8,7,WHITE)
    mosaic(v,0,1,1,10,SLATE,AMETHYST)
    v.octagon(0,27,9,9,6,CUT);v.octagon(0,27,10,10,4,AMETHYST);v.set(0,11,27,LIGHT)
    # Long nave ribs and gem-set columns, rise into a real stepped vaulted ceiling.
    for z in range(-27,28,9):
        for x in (-12,12):
            pillar(v,x,z,2,24,WHITE,SLATE)
            v.box(x-1,4,z-1,x+1,7,z+1,AMETHYST)
            v.set(x,8,z+1,LIGHT);v.box(x-1,9,z-1,x+1,10,z+1,CUT)
        pointed_span(v,z,0,28,12,12,IVORY)
        for x in (-27,27):
            v.box(x,3,z-1,x,8,z+1,PURPLE)
            v.box(x-1,9,z-2,x+1,10,z+2,AMETHYST)
            v.box(x-1,2,z-2,x+1,2,z+2,CUT)
        # Repeated high gallery bays, with structural stone supports to the walls.
        for sx in (-1,1):
            v.box(min(sx*14,sx*27),19,z-1,max(sx*14,sx*27),19,z+1,CUT)
    for sx in (-1,1):
        for x in range(13,28):
            xx=sx*x;v.box(xx,19,-29,xx,19,28,DARK)
        for z in range(-29,29,4):v.column(sx*14,z,20,21,IVORY)
        # Actual stair access from the floor into the overhanging choir gallery.
        supported_stair(v,sx*22,-29,sx*22,-5,1,19,3,CUT)
        v.box(min(sx*16,sx*26),20,-4,max(sx*16,sx*26),23,-1,AIR)
        # Side chapels are carved off the aisles, with independent entrances.
        for cz in (-16,5):
            x0,x1=sorted((sx*26,sx*36))
            v.box(x0,1,cz-7,x1,14,cz+7,STONE)
            v.box(x0+1,2,cz-6,x1-1,12,cz+6,AIR)
            v.box(min(sx*25,sx*29),2,cz-2,max(sx*25,sx*29),7,cz+2,AIR)
            v.box(min(sx*32,sx*34),2,cz-3,max(sx*32,sx*34),3,cz+3,CUT)
            for x in (sx*32,sx*34):v.column(x,cz,4,7,AMETHYST);v.set(x,8,cz,LIGHT)
    # Ceiling vault with carved interior and colored ribs (no disconnected floating crystals).
    for x in range(-30,31):
        y=25+round(14*max(0,1-(abs(x)/30)**1.4))
        v.box(x,y,-32,x,y+1,32,SLATE)
        if abs(x)%5==0:v.box(x,y-1,-31,x,y-1,31,AMETHYST)
        for z in (-32,32):v.column(x,z,25,y,STONE)
    # connect outer wall top to every row of vault; narrow transverse ribs reach the wall
    for z in range(-27,28,9):
        for x in range(-30,31):
            y=25+round(14*max(0,1-(abs(x)/30)**1.4))
            v.set(x,y-2,z,IVORY);v.set(x,y-1,z,IVORY)
    # Visible rib buttresses and faceted crystalline relief on the entrance
    # envelope, while the actual cavern still owns the outside terrain.
    for z in range(-27,28,9):
        if any(abs(z-cz)<=8 for cz in (-16,5)):continue # keep chapel entrances open
        for sx in (-1,1):
            v.box(sx*29,2,z-2,sx*32,22,z+2,DARK)
            for yy,w in ((3,3),(12,2),(21,2)):
                v.box(sx*28,yy,z-w,sx*33,yy+1,z+w,CUT)
    for x in (-24,-12,0,12,24):
        v.box(x-1,2,33,x+1,24,35,DARK)
        v.box(x-2,10,33,x+2,11,35,AMETHYST)
        v.box(x-2,23,33,x+2,24,35,CUT)
    for x in range(-9,10):
        for yy in range(14,33):
            d=(x*x+(yy-23)**2)
            if 49<=d<=81:v.set(x,yy,32,IVORY)
            elif d<49:v.set(x,yy,32,PURPLE if abs(x)!=abs(yy-23) else AMETHYST)
    pointed_span(v,-43,0,13,10,9,IVORY);v.box(-3,2,-44,3,7,-31,AIR)
    for sx in (-1,1):
        for cz in (-16,5):v.box(min(sx*25,sx*30),2,cz-2,max(sx*25,sx*30),7,cz+2,AIR)
    # Choir organ / gemstone pipe wall. Distinct from an ordinary throne room.
    for x in range(-10,11,2):
        height=15-abs(x)//2
        v.column(x,30,9,9+height,AMETHYST);v.set(x,10+height,30,LIGHT)
        v.box(x-1,9,30,x+1,10,32,CUT)
    v.box(-7,10,23,7,10,23,WOOD)
    v.box(-6,11,23,6,11,23,BOOK)
    v.box(-3,2,-43,3,7,-31,AIR)
    for g in [('descent portal',0,2,-41),('nave mosaic',0,2,0),('west chapel',-31,2,-16),('east chapel',31,2,5),
              ('choir dais',0,9,20),('west high gallery',-22,20,6),('east high gallery',22,20,6)]:
        v.goal(*g)
    return v

STUDY10={'fantasy_apothecary_hall':apothecary_hall,'fantasy_canyon_station':canyon_station,'fantasy_crystal_choir':crystal_choir}
