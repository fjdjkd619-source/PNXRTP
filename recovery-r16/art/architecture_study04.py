"""Study04 hand-authored architectural landmarks; original block models."""
from architecture import *
from architecture_study03 import supported_stair, study_tower

def pointed_span(v,z,center,base,half,height,material=IVORY,thickness=2):
    # Two interlocking voussoir ribs, a pointed arch with an open interior.
    for sign in (-1,1):
        for i in range(height+1):
            x=center+sign*round(half*(1-i/height)**0.75)
            v.box(x-thickness+1,base+i,z-1,x+thickness-1,base+i,z+1,material)
            if i:
                old=center+sign*round(half*(1-(i-1)/height)**0.75)
                v.box(min(x,old)-thickness+1,base+i-1,z-1,max(x,old)+thickness-1,base+i,z+1,material)

def crystal_cathedral():
    """Prismatic Choir: double-aisled Gothic church, transepts, rose windows, vaulted nave, crossing tower."""
    v=Voxels(radius=65,low=-9,high=94)
    # Cruciform stone plinth with broad approach and projecting transepts.
    v.box(-29,-3,-43,29,0,43,DARK);v.box(-40,-3,-11,40,0,11,DARK)
    v.box(-27,1,-41,27,1,41,STONE);v.box(-38,1,-9,38,1,9,STONE)
    # Carved clear interior, including nave, side aisles and transepts.
    v.box(-24,2,-39,24,31,37,AIR);v.box(-37,2,-8,37,29,8,AIR)
    v.box(-25,1,-40,25,1,39,SLATE)
    # Nave inlaid procession path and lateral crossings.
    v.box(-3,1,-42,3,1,38,IVORY)
    for z in range(-38,39,4):
        for x in (-5,5):v.set(x,1,z,AMETHYST)
    v.box(-37,1,-3,37,1,3,IVORY)
    # Aisle exterior pilasters and full-depth lancet windows behind.
    for sign in (-1,1):
        x=sign*25
        for z in range(-36,37,12):
            if abs(z)<12:continue
            v.box(x-1,2,z-4,x+1,21,z+4,DARK)
            for k in (-2,0,2):
                v.box(x-1,5,z+k,x+1,17-abs(k),z+k,PURPLE if k else ICE)
                v.set(x,18-abs(k),z+k,LIGHT)
            pillar(v,x+sign*2,z-5,2,23,IVORY,CUT)
            # Flying buttress springs from pier to clerestory, with attached solid diagonal rib.
            v.box(sign*31-2,2,z-7,sign*31+2,12,z-3,DARK)
            v.box(sign*31-3,12,z-8,sign*31+3,13,z-2,CUT)
            for yy in range(13,28):
                xx=sign*round(31-(yy-13)*13/14)
                v.box(xx-1,yy-1,z-6,xx+1,yy,z-4,CUT)
            finial(v,sign*31,z-5,14,AMETHYST)
        for z in (-40,-24,24,40):
            v.box(sign*25-1,2,z-2,sign*25+1,22,z+2,STONE)
        # Side aisle pitched roof, rising toward clerestory.
        for x0 in range(18,28):
            yy=22+(27-x0)//2
            v.box(sign*x0,yy-1,-40,sign*x0,yy,40,AMETHYST if x0%3 else DARK)
        # Clerestory walls, alternating panes and stone spandrels.
        v.box(sign*17,23,-39,sign*17,35,39,DARK)
        for z in range(-35,36,7):
            v.box(sign*17,26,z-2,sign*17,32,z+2,PURPLE)
            v.column(sign*17,z,26,34,IVORY)
            v.set(sign*17,33,z,LIGHT)
        # Internal clustered columns run from aisle floor to vault spring.
        for z in range(-32,33,8):
            if abs(z)<9:continue
            pillar(v,sign*15,z,2,25,IVORY,CUT)
            v.box(sign*15-1,24,z-2,sign*15+1,26,z+2,CUT)
    # Main ribs north/south, high steep nave roof.
    for z in range(-32,33,8):
        if abs(z)<9:continue
        pointed_span(v,z,0,25,15,19,CUT)
    for x in range(-18,19):
        yy=36+round((18-abs(x))*0.9)
        v.box(x,yy-1,-40,x,yy,40,AMETHYST if abs(x)%4 else DARK)
        if abs(x)%4==0:v.box(x,yy+1,-40,x,yy+1,40,CUT)
    # Transept endpoints: rose tracery, porticos and crossing roof.
    for sign in (-1,1):
        x=sign*37
        v.box(x-1,2,-9,x+1,28,9,CUT)
        v.box(x-1,2,-3,x+1,8,3,AIR)
        for yy in range(12,26):
            for z in range(-7,8):
                r=(yy-19)**2+z*z
                if r<=49:v.box(x-1,yy,z,x+1,yy,z,IVORY if r>=36 or z==0 or yy==19 or abs(z)==abs(yy-19) else PURPLE)
        for z in range(-10,11):
            yy=28+(10-abs(z))
            v.box(sign*18,yy-1,z,x,yy,z,DARK if z%3==0 else AMETHYST)
        pillar(v,x, -10,2,30,IVORY,CUT);pillar(v,x,10,2,30,IVORY,CUT)
    # Front screen, great portal and dramatic twin octagonal steeples.
    v.box(-17,2,-41,17,34,-39,DARK)
    v.box(-5,2,-43,5,11,-38,AIR)
    pointed_span(v,-42,0,10,6,9,IVORY)
    for yy in range(19,34):
        for x in range(-8,9):
            r=(yy-26)**2+x*x
            if r<=64:v.box(x,yy,-41,x,yy,-39,IVORY if r>=49 or x==0 or yy==26 or abs(x)==abs(yy-26) else ICE if (x+yy)%2 else PURPLE)
    for x in (-20,20):
        study_tower(v,x,-34,1,42,7,70,AMETHYST,'east' if x<0 else 'west')
        # Exterior portal directly into each steeple.
        v.box(x-1,2,-42,x+1,6,-39,AIR)
    # Crossing lantern rises above the central roofs, joined by its stone drum.
    v.octagon(0,0,45,51,12,CUT,8)
    for z in range(-8,9,4):
        for x in (-10,10):v.column(x,z,48,53,PURPLE)
    for y in range(52,68):
        r=max(1,round(12*(1-(y-52)/15)**0.7))
        v.octagon(0,0,y,y,r,AMETHYST if y%3 else CUT,max(0,r-2))
    finial(v,0,0,68,AMETHYST)
    # Rear sanctuary, three luminous shrines and accessible crypt vestibule.
    v.box(-17,2,39,17,28,41,DARK)
    for x in (-11,0,11):
        v.box(x-2,7,39,x+2,21,41,PURPLE);v.column(x,39,7,21,IVORY)
    for x in (-11,11):
        v.box(x-2,2,29,x+2,3,33,CUT);v.column(x,31,4,8,AMETHYST);v.set(x,9,31,LIGHT)
    v.box(-4,2,32,4,2,35,IVORY);v.box(-3,3,33,3,3,35,CUT)
    for z in (-26,-14,14,26):
        for x in (-9,9):v.box(x-3,2,z-1,x+3,2,z+1,WOOD)
    # Approach stairs and two open transept paths.
    supported_stair(v,0,-48,0,-41,0,1,7,STONE)
    for sign in (-1,1):v.box(sign*38,1,-3,sign*42,1,3,STONE)
    for label,x,y,z in [('portal',0,2,-39),('central aisle',0,2,-23),('crossing',0,2,0),('west transept',-33,2,0),('east transept',33,2,0),('altar approach',0,2,29),('left shrine',-11,2,28),('right shrine',11,2,28)]:
        v.goal(label,x,y,z)
    return v

def amphitheatre():
    """Sunspire amphitheatre: elliptical arena, true tiered seats, radial stairs, outer arcade and podium."""
    v=Voxels(radius=66,low=-7,high=45)
    # Ellipse, with a rectangular stage on the north side and a ring of stands.
    for z in range(-43,44):
        for x in range(-53,54):
            q=math.sqrt((x/53)**2+(z/43)**2)
            if q<=1:v.column(x,z,-3,0,STONE)
            if q<=.49:v.set(x,1,z,SAND)
            elif q<=1:
                tier=max(1,min(11,round((q-.49)/.51*11)))
                # Outer gallery supported by solid concentric layers with radial aisles cut into them.
                v.column(x,z,1,tier,DARK if tier%2 else STONE)
                v.set(x,tier+1,z,IVORY if tier%2 else SAND)
    # Full ellipse perimeter arcades, monumental pillars, colonnaded high promenade.
    for i in range(32):
        a=math.tau*i/32;x=round(52*math.cos(a));z=round(42*math.sin(a))
        pillar(v,x,z,2,18,IVORY,CUT)
        v.box(x-2,18,z-2,x+2,20,z+2,CUT);finial(v,x,z,21,TEAL)
        b=math.tau*(i+1)/32;j=round(52*math.cos(b));k=round(42*math.sin(b))
        v.line((x,18,z),(j,18,k),CUT,1);v.line((x,19,z),(j,19,k),STONE,1)
    # Stage: broad backdrop with sculptural bays, raised orchestra platform.
    v.box(-19,1,-27,19,3,-16,CUT)
    v.box(-21,4,-28,21,15,-26,SAND)
    for x in range(-18,19,6):
        pillar(v,x,-25,4,15,IVORY,CUT)
        v.box(x-1,7,-28,x+1,12,-26,TEAL);v.set(x,13,-26,LIGHT)
    v.box(-22,15,-29,22,17,-24,CUT)
    for x in (-18,18):study_tower(v,x,-30,3,20,5,31,TEAL,'south')
    supported_stair(v,0,-12,0,-17,1,3,7,IVORY)
    # Four axial radial stairs: tread heights from explicit rising ramps.
    for a in (0,math.pi/2,math.pi,3*math.pi/2):
        sx=round(26*math.cos(a));sz=round(21*math.sin(a));ex=round(52*math.cos(a));ez=round(42*math.sin(a))
        if a==math.pi*1.5:continue
        for t in range(27):
            x=round(sx+(ex-sx)*t/26);z=round(sz+(ez-sz)*t/26);y=1+round(10*t/26)
            if abs(ex-sx)>abs(ez-sz):
                v.box(x,1,z-2,x,y,z+2,CUT);v.box(x,y+1,z-2,x,15,z+2,AIR)
            else:
                v.box(x-2,1,z,x+2,y,z,CUT);v.box(x-2,y+1,z,x+2,15,z,AIR)
    # Wide southern entrance: lower approach and dedicated gallery ascend.
    v.box(-4,1,29,4,12,44,AIR);v.box(-5,0,29,5,0,46,CUT)
    for sign in (-1,1):
        v.box(sign*6-1,1,40,sign*6+1,14,44,CUT)
    v.box(-8,13,39,8,15,44,CUT)
    # Entrance tunnel transitions into level arena with explicit clear path.
    v.box(-4,1,19,4,1,46,CUT);v.box(-4,2,19,4,10,46,AIR)
    # Ornamental sand mosaic and contestant gates.
    mosaic(v,0,0,1,9,SAND,TEAL)
    for x in (-14,14):
        v.box(x-2,1,-8,x+2,1,-4,CUT)
    for label,x,y,z in [('south entry',0,2,42),('arena throat',0,2,22),('arena centre',0,2,0),('stage foot',0,2,-11),('stage',0,4,-21),('east aisle',38,7,0),('west aisle',-38,7,0)]:
        v.goal(label,x,y,z)
    return v

def caravanserai():
    """Saffron Court: desert trading compound with twin guest wings, roof walkways and market courtyard."""
    v=Voxels(radius=61,low=-8,high=48)
    v.box(-44,-3,-34,44,0,34,SAND);v.box(-42,1,-32,42,1,32,STONE)
    v.box(-41,2,-31,41,19,31,AIR)
    # Exterior load-bearing sandstone circuit, colored banding and crenellations.
    for z in (-32,32):
        v.box(-43,2,z-1,43,13,z+1,SAND)
        for x in range(-40,41,5):
            v.box(x-1,12,z-2,x+1,15,z+2,CUT)
    for x in (-42,42):
        v.box(x-1,2,-33,x+1,13,33,SAND)
        for z in range(-29,30,5):v.box(x-2,12,z-1,x+2,15,z+1,CUT)
    for x,z in ((-40,-30),(40,-30),(-40,30),(40,30)):study_tower(v,x,z,1,18,5,30,TEAL,'east' if x<0 else 'west')
    # Gatehouse pair and high pointed portal.
    for x in (-11,11):study_tower(v,x,-29,1,20,5,33,TEAL,'east' if x<0 else 'west')
    v.box(-6,13,-33,6,18,-25,CUT)
    v.box(-5,2,-34,5,12,-25,AIR)
    pointed_span(v,-32,0,10,6,7,IVORY)
    # Guest wings on both sides: two levels, eight suites, continuous roof gallery.
    for sign in (-1,1):
        x0=sign*25;x1=sign*39
        v.box(x0,2,-22,x1,18,26,SAND)
        for z in (-17,-6,5,16):
            v.box(sign*27,2,z-4,sign*37,7,z+4,AIR)
            v.box(sign*27,10,z-4,sign*37,15,z+4,AIR)
            v.box(sign*24,2,z-1,sign*27,5,z+1,AIR)
            v.box(sign*24,10,z-1,sign*27,13,z+1,AIR)
            for yy in (5,13):v.box(sign*38,yy,z-1,sign*39,yy+2,z+1,CYAN)
            v.box(sign*35,2,z-3,sign*37,2,z-1,WOOD)
            v.box(sign*35,10,z-3,sign*37,10,z-1,WOOD)
            v.set(sign*30,7,z,LIGHT);v.set(sign*30,15,z,LIGHT)
        v.box(sign*24,9,-22,sign*15,9,26,CUT)
        v.box(sign*24,10,-22,sign*15,16,26,AIR)
        for z in range(-21,26,7):
            pillar(v,sign*16,z,2,9,SAND,CUT);pillar(v,sign*16,z,10,18,SAND,CUT)
        v.box(sign*15,17,-23,sign*25,18,27,CUT)
        for z in range(-22,27,3):
            v.set(sign*15,10,z,IVORY);v.set(sign*15,19,z,IVORY)
        supported_stair(v,sign*20,-25,sign*20,-13,1,9,3,CUT)
        v.box(sign*22,19,-22,sign*38,19,26,SAND)
        # Roof terrace: glazed tile ribbons, alternating shaded loggias, broad clear walk.
        for z in range(-19,24):
            for x in range(24,37):
                if z%8 in (0,1) or x in (24,36):
                    v.set(sign*x,19,z,TEAL if z%8==0 else CUT)
        for z in (-12,10):
            for xx in (sign*25,sign*36):
                for zz in (z-4,z+4):
                    pillar(v,xx,zz,20,24,SAND,CUT)
            for zz in range(z-5,z+6):
                if zz%2==0:v.box(sign*25,25,zz,sign*36,25,zz,WOOD)
            v.box(sign*24,25,z-5,sign*24,25,z+5,COPPER)
            v.box(sign*37,25,z-5,sign*37,25,z+5,COPPER)
        # External facade banding and recessed windows break the long curtain wall.
        for z in range(-24,25,8):
            v.box(sign*42-1,5,z-2,sign*42+1,9,z+2,CUT)
            v.box(sign*42-1,6,z-1,sign*42+1,8,z+1,TEAL)
            v.set(sign*42,10,z,LIGHT)
        v.box(sign*42-2,11,-26,sign*42+2,11,26,COPPER)
    # Inner bazaar arcades, a reflective blue fountain, shaded merchant stalls.
    basin(v,0,4,1,7,CYAN)
    for x,z in ((-10,-9),(10,-9),(-10,17),(10,17)):
        v.box(x-4,2,z-3,x+4,2,z+3,WOOD)
        for xx in (x-4,x+4):
            for zz in (z-3,z+3):v.column(xx,zz,3,6,LOG)
        for yy in range(7,10):
            rx=4-(yy-7);v.box(x-rx,yy,z-3,x+rx,yy,z+3,COPPER if yy%2 else TEAL)
        v.box(x-2,2,z+4,x+2,2,z+4,CUT)
    # Rear stable hall with stalls and roof vents.
    v.box(-23,2,23,23,12,31,SAND);v.box(-22,2,24,22,10,30,AIR)
    for x in range(-18,19,6):
        v.box(x,2,27,x,5,30,WOOD);v.box(x-2,2,30,x+2,2,30,WOOD)
    for x in (-16,-8,0,8,16):v.box(x-1,2,22,x+1,7,24,AIR)
    v.box(-24,13,22,24,14,32,CUT)
    for x in range(-20,21,10):v.box(x-1,15,25,x+1,17,28,TEAL)
    # Raised exterior lanterns and entry approach.
    for x in (-7,7):lantern(v,x,-36,0)
    v.box(-5,0,-39,5,0,-33,CUT);supported_stair(v,0,-39,0,-33,0,1,5,SAND)
    for label,x,y,z in [('caravan gate',0,2,-30),('court',0,2,-19),('fountain approach',0,2,-5),('west merchant wing',-30,2,-17),('east merchant wing',30,2,-17),('west gallery',-20,10,-12),('east gallery',20,10,-12),('rear stable',0,2,26)]:
        v.goal(label,x,y,z)
    return v

STUDY04={'fantasy_crystal_cathedral':crystal_cathedral,'fantasy_amphitheatre':amphitheatre,'fantasy_caravanserai':caravanserai}

def ancient_rib_vault():
    """Ossuary of the First Tide: buried ribbed nave with two crypts, descending entry, memorial and upper ossuary galleries."""
    v=Voxels(radius=65,low=-35,high=24)
    # Continuous retaining shell, internal chambers cut explicitly through natural rock.
    v.box(-30,-27,-34,30,-4,34,DARK)
    v.box(-28,-24,-32,28,-6,32,AIR)
    v.box(-29,-25,-33,29,-25,33,STONE)
    # Central processional aisle and raised crypt walkways.
    v.box(-5,-25,-33,5,-25,33,CUT)
    for z in range(-28,29,4):
        for x in (-7,7):v.set(x,-25,z,AMETHYST)
    for sign in (-1,1):
        v.box(sign*18,-24,-31,sign*27,-23,31,SLATE)
        for z in (-24,-12,0,12,24):
            pillar(v,sign*15,z,-24,-11,IVORY,CUT)
            # Crypt walls, individual arched doorway and recessed memorial alcove.
            v.box(sign*19,-22,z-4,sign*28,-11,z+4,DARK)
            v.box(sign*20,-22,z-3,sign*27,-13,z+3,AIR)
            v.box(sign*18,-22,z-1,sign*20,-16,z+1,AIR)
            v.box(sign*24,-22,z-2,sign*27,-21,z+2,STONE)
            v.box(sign*25,-20,z-1,sign*27,-19,z+1,IVORY)
            v.set(sign*27,-18,z,LIGHT)
            # A rib leading from the lateral crypt into the great nave.
            v.box(sign*16,-12,z-2,sign*28,-11,z+2,CUT)
        # Separate upper gallery extends through side chambers, accessible by stair.
        v.box(sign*18,-10,-31,sign*27,-10,31,CUT)
        v.box(sign*18,-9,-31,sign*27,-6,31,AIR)
        v.box(sign*18,-9,-31,sign*18,-9,31,IVORY)
        supported_stair(v,sign*23,-32,sign*23,-18,-23,-10,3,CUT)
        # Reach crypt upper plateau using two-step lateral stairs.
        supported_stair(v,sign*14,28,sign*20,28,-25,-23,3,CUT)
    for z in range(-28,29,8):
        pointed_span(v,z,0,-12,15,8,IVORY)
        for x in (-15,15):v.box(x-1,-11,z-2,x+1,-9,z+2,STONE)
    # Door at the rear reveals a memorial dais with monumental ribbed sculpture.
    v.box(-8,-24,24,8,-23,29,CUT);v.box(-5,-24,23,5,-24,23,CUT)
    v.box(-7,-22,27,7,-21,29,DARK)
    v.column(0,28,-20,-12,AMETHYST)
    for sign in (-1,1):
        v.line((sign*7,-22,28),(sign*2,-13,28),IVORY,1)
        v.box(sign*2-1,-13,27,sign*2+1,-10,29,CUT)
    v.set(0,-11,28,LIGHT)
    # Actual descending stair tunnel from surface. Clear all overhead at each tread
    # after shell construction so it is passable when surrounded by raw terrain.
    v.box(-5,-4,-57,5,0,-31,STONE)
    for z in range(-57,-30):
        y=-min(25,z+57)
        v.box(-3,y-1,z,3,y,z,CUT)
        v.box(-3,y+1,z,3,max(3,y+4),z,AIR)
        for x in (-4,4):v.column(x,z,y,-1 if y<=-1 else y,STONE)
    v.box(-3,-23,-33,3,-18,-33,AIR);v.box(-3,-24,-32,3,-18,-30,AIR)
    # Ruined surface entry pavilion, not a fully aboveground duplicate.
    for x in (-7,7):
        pillar(v,x,-55,0,12,IVORY,DARK);pillar(v,x,-45,0,12,IVORY,DARK)
    v.box(-8,12,-56,8,13,-44,DARK)
    pointed_span(v,-56,0,4,7,8,CUT)
    for x in (-7,7):v.box(x-1,-1,-56,x+1,-1,-44,STONE)
    for label,x,y,z in [('surface entry',0,1,-57),('lower stair',0,-24,-32),('main nave',0,-24,-20),('memorial dais',0,-22,25),('left crypt',-23,-22,24),('right crypt',23,-22,24),('left upper',-23,-9,10),('right upper',23,-9,10)]:
        v.goal(label,x,y,z)
    return v

def glasshouse():
    """Wisteria Crown: formal conservatory with a long glazed barrel vault, side pavilions, botanical beds, service walkways."""
    v=Voxels(radius=58,low=-8,high=56)
    v.box(-37,-3,-30,37,0,30,STONE)
    v.box(-35,1,-28,35,1,28,IVORY)
    v.box(-34,2,-27,34,20,27,AIR)
    # Central nave, two rectangular low galleries and two octagonal end pavilions.
    for sign in (-1,1):
        x=sign*34
        v.box(x-1,2,-26,x+1,14,26,CUT)
        for z in range(-23,24,6):
            v.box(x-1,4,z-2,x+1,12,z+2,GLASS)
            v.column(x,z,4,13,COPPER)
        for z in range(-24,25,8):
            pillar(v,sign*32,z,2,15,CUT,STONE)
            pillar(v,sign*17,z,2,22,IVORY,CUT)
        # Gallery glass lean-to, clear inner path and copper mullions.
        for x0 in range(18,36):
            yy=15+round((35-x0)*0.45)
            v.box(sign*x0,yy-1,-27,sign*x0,yy,27,COPPER if x0%5==0 else CYAN)
        v.box(sign*33,15,-28,sign*35,16,28,COPPER)
        v.box(sign*31,10,-24,sign*21,10,24,CUT)
        v.box(sign*31,11,-24,sign*21,14,24,AIR)
        for z in range(-24,25,4):v.set(sign*21,11,z,COPPER)
        sx=-30 if sign<0 else 26
        supported_stair(v,sx,-29,sx,-18,1,10,3,CUT)
    # Barrel vault with arch ribs and alternating translucent panes.
    for y in range(21,40):
        r=max(1,round(math.sqrt(max(0,18**2-(y-21)**2))))
        for x in range(-r,r+1):
            if x*x+(y-21)**2<16**2:continue
            for z in range(-27,28):
                m=COPPER if z%7==0 or abs(x)%6==0 else ICE if (z//7)%2 else GLASS
                v.set(x,y,z,m)
    for z in (-28,28):
        v.box(-35,2,z-1,35,15,z+1,CUT)
        for x in range(-30,31,5):
            v.box(x-1,4,z-1,x+1,12,z+1,GLASS)
        v.box(-17,16,z-1,17,21,z+1,CUT);v.box(-15,16,z-1,15,20,z+1,CYAN)
        for y in range(22,39):
            r=max(0,round(math.sqrt(max(0,18**2-(y-21)**2))))
            v.box(-r,y,z-1,r,y,z+1,GLASS)
            v.set(0,y,z,COPPER)
        v.box(-4,2,z-2,4,8,z+2,AIR)
        # Fan tracery on each end wall, visible even with an opaque technical render.
        for yy in range(24,36):
            for x in range(-12,13):
                rr=x*x+(yy-29)**2
                if rr<=49:
                    v.box(x,yy,z-1,x,yy,z+1,COPPER if rr>=35 or x==0 or yy==29 or abs(x)==abs(yy-29) else ICE if (x+yy)%2 else GLASS)
        for x in (-34,-18,18,34):pillar(v,x,z-1,2,16,IVORY,CUT)
    # Reopen the two actual service stair throats through the south screen.
    for sign in (-1,1):
        for z in range(-29,-25):
            yy=1+round(9*(z+29)/11)
            sx=-30 if sign<0 else 26
            v.box(sx-1,yy+1,z,sx+1,yy+3,z,AIR)
    # Botanical pavilions with scalloped roof, a central decorative cistern.
    for cx,cz in ((-21,-16),(21,16)):
        v.octagon(cx,cz,1,1,9,CUT)
        v.octagon(cx,cz,2,2,7,GARDEN)
        for x,z in circle_points(cx,cz,8)[::5]:v.column(x,z,3,7,COPPER)
        v.octagon(cx,cz,8,8,8,CUT,6)
        for y in range(9,15):
            r=max(1,round(8*(1-(y-9)/6)**.7))
            v.octagon(cx,cz,y,y,r,GLASS if y%2 else CYAN,max(0,r-3))
        finial(v,cx,cz,15,TEAL)
        garden(v,cx,cz,2,5)
    # Diverse planting beds and central ornamental water glass.
    for x,z in ((-10,-12),(10,-12),(-10,12),(10,12)):
        v.box(x-4,1,z-4,x+4,1,z+4,CUT)
        v.box(x-3,2,z-3,x+3,2,z+3,GARDEN)
        for xx in range(x-2,x+3,2):
            for zz in range(z-2,z+3,2):v.set(xx,3,zz,LEAF2 if (xx+zz)%4==0 else LEAF)
        v.column(x,z,3,6,LOG);v.disk(x,z,7,8,2,LEAF2);v.disk(x,z,9,9,1,LEAF)
    basin(v,0,0,1,6,CYAN)
    for x,z in ((-13,-5),(13,-5),(-13,5),(13,5)):lantern(v,x,z,1)
    # Curved ornamental entrance ribs and exterior step.
    for z in (-29,29):
        pointed_span(v,z,0,5,5,7,COPPER)
        v.box(-4,1,z-2,4,1,z+2,IVORY)
    for label,x,y,z in [('south entry',0,2,27),('main aisle',0,2,17),('west botany court',-7,2,4),('east botany court',7,2,-4),('north entry',0,2,-27),('west service gallery',-28,11,-22),('east service gallery',28,11,-22)]:
        v.goal(label,x,y,z)
    return v

STUDY04.update({'fantasy_ancient_rib_vault':ancient_rib_vault,'fantasy_glasshouse':glasshouse})
