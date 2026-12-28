"""Study05 original architecture: fortress, viaduct, monastery, port and underground labyrinth."""
from architecture import *
from architecture_study03 import supported_stair, study_tower
from architecture_study04 import pointed_span

def gabled_hall(v,x0,x1,z0,z1,floor,wall,roof,stone=STONE,accent=TEAL):
    """Long-axis hall shell, actual interior and framed stained openings."""
    v.box(x0,floor,z0,x1,floor,z1,stone)
    v.box(x0,floor+1,z0,x1,wall,z1,stone)
    v.box(x0+1,floor+1,z0+1,x1-1,wall-1,z1-1,AIR)
    mid=(x0+x1)//2;half=(x1-x0)//2
    for z in range(z0+4,z1-3,6):
        for x in (x0,x1):
            v.box(x,floor+3,z-1,x,wall-2,z+1,ICE)
            pillar(v,x,z-3,floor+1,wall,IVORY,stone)
    for x in range(x0-1,x1+2):
        yy=wall+1+round((roof-wall-1)*(1-min(1,abs(x-mid)/max(1,half+1))))
        v.box(x,yy-1,z0-1,x,yy,z1+1,accent if (x-mid)%4 else CUT)
    for z in (z0,z1):
        for x in range(x0,x1+1):
            yy=wall+round((roof-wall)*(1-abs(x-mid)/max(1,half)))
            v.column(x,z,wall,yy,stone)
        v.box(mid-2,floor+1,z,mid+2,floor+6,z,AIR)

def dark_citadel():
    """Nightfall Bastion: terraced military fortress with a fortified axial ascent and angular bastions."""
    v=Voxels(radius=82,low=-18,high=103)
    v.box(-62,-5,-56,62,0,56,DARK)
    v.box(-60,1,-54,60,1,54,SLATE)
    # Large courtyard intentionally paved, long approach and ramp to elevated stronghold.
    v.box(-6,1,-63,6,1,48,CUT)
    for z in range(-48,43,9):
        v.box(-60,1,z,60,1,z,STONE)
    # Polygonal outer curtain with angled buttresses and angular bastions.
    for sign in (-1,1):
        v.box(-58,2,sign*52-2,58,18,sign*52+2,DARK)
        v.box(-59,18,sign*52-3,59,20,sign*52+3,CUT)
        for x in range(-55,56,8):
            v.box(x-2,20,sign*52-3,x+2,23,sign*52+3,STONE)
            v.box(x-3,2,sign*55-1,x+3,16,sign*55+1,SLATE)
            v.box(x-4,2,sign*56-2,x+4,3,sign*56+2,STONE)
        v.box(sign*58-2,2,-50,sign*58+2,18,50,DARK)
        v.box(sign*58-3,18,-51,sign*58+3,20,51,CUT)
        for z in range(-48,49,8):
            v.box(sign*58-3,20,z-2,sign*58+3,23,z+2,STONE)
            v.box(sign*61-1,2,z-3,sign*61+1,16,z+3,SLATE)
    # Hexagonal corner bastions, deep stone stepped footings and arrow slit galleries.
    for sx,sz in ((-1,-1),(1,-1),(-1,1),(1,1)):
        cx,cz=sx*56,sz*49
        for y,r in [(-8,13),(-7,13),(-6,12),(-5,12),(-4,11),(-3,11),(-2,10),(-1,10),(0,10),(1,11)]:
            v.octagon(cx,cz,y,y,r,STONE)
        v.octagon(cx,cz,2,29,11,DARK,8)
        v.octagon(cx,cz,2,28,8,AIR)
        for y in (10,19,29):v.octagon(cx,cz,y,y,10,SLATE)
        for dy in (5,13,22):
            for dx,dz in ((11,0),(-11,0),(0,11),(0,-11)):
                v.box(cx+dx-1,dy,cz+dz-1,cx+dx+1,dy+3,cz+dz+1,ICE)
        for x,z in circle_points(cx,cz,10)[::4]:
            v.column(x,z,30,34,STONE)
        # Bastions crowned by angular stacked parapets, not reused conical towers.
        v.octagon(cx,cz,34,34,10,STONE,7);v.octagon(cx,cz,35,35,8,CUT,4);v.octagon(cx,cz,36,36,5,SLATE,2);v.octagon(cx,cz,37,37,5,SLATE)
        v.box(cx-2,38,cz-2,cx+2,39,cz+2,DARK);v.column(cx,cz,40,44,AMETHYST)
        v.set(cx,45,cz,LIGHT)
        v.box(cx-sx*11-1,2,cz-2,cx-sx*11+1,7,cz+2,AIR)
    # Front gate: high fortified arch, flanking gate towers, accessible portcullis passage.
    v.box(-8,2,-60,8,12,-49,AIR)
    pointed_span(v,-55,0,13,9,10,CUT)
    for x in (-17,17):
        v.box(x-7,1,-61,x+7,2,-44,STONE);v.box(x-7,3,-61,x+7,24,-44,DARK)
        v.box(x-5,3,-59,x+5,22,-46,AIR)
        v.box(x-8,25,-62,x+8,26,-43,CUT)
        for xx in range(x-7,x+8,4):
            for z in (-61,-44):v.column(xx,z,27,32,STONE)
        v.box(x-5,27,-59,x+5,29,-46,SLATE)
        v.box(x-3,30,-57,x+3,32,-48,DARK)
        v.box(x-2,33,-55,x+2,33,-50,CUT)
        v.box(x-1,34,-53,x+1,37,-52,AMETHYST)
        v.box(x-2,2,-45,x+2,6,-42,AIR)
    v.box(-13,24,-57,13,26,-52,SLATE)
    # Barracks/workshop wings and courtyards, independent internal layout.
    for sign in (-1,1):
        x0=min(sign*30,sign*50);x1=max(sign*30,sign*50)
        gabled_hall(v,x0,x1,-35,-5,1,14,25,DARK,SLATE)
        gabled_hall(v,x0,x1,4,36,1,14,23,STONE,SLATE)
        for z0,z1 in ((-34,-6),(5,35)):
            v.box(sign*31,2,z0+2,sign*31,7,z0+6,AIR)
            for z in range(z0+5,z1-3,8):
                v.box(sign*43,2,z-2,sign*48,2,z+2,WOOD)
                v.box(sign*44,3,z,sign*48,4,z,BOOK)
                v.column(sign*39,z,5,13,DARK);v.set(sign*39,5,z,LIGHT)
        # Outer wall traversable staircase and upper patrol gallery.
        supported_stair(v,sign*54,-31,sign*54,-8,1,18,3,STONE)
        v.box(sign*52,18,-9,sign*57,18,18,CUT)
    # Raised inner keep courtyard and broad central stairs.
    v.box(-25,1,15,25,11,45,DARK);v.box(-24,12,16,24,12,44,SLATE)
    supported_stair(v,0,-8,0,16,1,12,9,CUT)
    # Monumental throne chamber with ribbed walls and crenellated roof.
    v.box(-22,13,19,22,44,44,DARK);v.box(-20,13,21,20,40,42,AIR)
    v.box(-5,13,16,5,25,23,AIR);pointed_span(v,20,0,25,6,9,CUT)
    for x in (-18,18):
        for z in (23,30,37):pillar(v,x,z,13,39,STONE,CUT)
        v.box(x-1,19,24,x+1,34,28,PURPLE);v.box(x-1,19,34,x+1,34,38,PURPLE)
    for z in (24,30,36,41):pointed_span(v,z,0,34,18,9,CUT)
    v.box(-24,44,17,24,46,46,SLATE)
    for x in range(-23,24,6):
        for z in (18,45):v.column(x,z,47,51,STONE)
    for z in range(21,44,6):
        for x in (-23,23):v.column(x,z,47,51,STONE)
    v.box(-15,47,23,15,52,40,DARK);v.box(-13,53,25,13,55,38,SLATE)
    v.octagon(0,31,56,64,10,DARK,7)
    for y in range(65,82):
        r=max(1,round(10*(1-(y-65)/16)**0.65));v.octagon(0,31,y,y,r,SLATE if y%3 else CUT,max(0,r-2))
    finial(v,0,31,82,AMETHYST)
    v.box(-4,13,37,4,13,41,CUT);v.box(-3,14,39,3,17,41,STONE);v.box(-2,18,40,2,20,41,AMETHYST)
    for x in (-10,10):
        for z in (26,36):lantern(v,x,z,12)
    for label,x,y,z in [('main gate',0,2,-57),('lower court',0,2,-29),('west barracks',-40,2,-30),('east barracks',40,2,-30),('west workshop',-40,2,10),('east workshop',40,2,10),('inner stair landing',0,13,17),('throne aisle',0,13,29),('western patrol',-54,19,-7),('eastern patrol',54,19,-7)]:
        v.goal(label,x,y,z)
    return v

def mountain_viaduct():
    """Cloudspine viaduct: monumental multi-span masonry bridge, diagonal ribs and road access."""
    v=Voxels(radius=88,low=-40,high=40)
    # Actual elevated road across the ravine, end plinths with stepped approaches.
    v.box(-74,7,-5,74,8,5,STONE);v.box(-72,9,-4,72,9,4,CUT)
    for sx in (-1,1):
        v.box(sx*72-9,-6,-10,sx*72+9,6,10,STONE)
        supported_stair(v,sx*84,0,sx*73,0,0,9,5,CUT)
        for sz in (-1,1):
            v.box(sx*69-5,6,sz*8-4,sx*69+5,19,sz*8+4,DARK)
            v.box(sx*68-3,10,sz*8-2,sx*68+3,17,sz*8+2,AIR)
            v.box(sx*69-6,20,sz*8-5,sx*69+6,21,sz*8+5,CUT)
            for x in range(sx*69-5,sx*69+6,3):
                for z in (sz*8-4,sz*8+4):v.column(x,z,22,25,STONE)
            v.box(sx*69-3,24,sz*8-3,sx*69+3,25,sz*8+3,TEAL)
            finial(v,sx*69,sz*8,26,TEAL)
        v.box(sx*70-4,20,-7,sx*70+4,21,7,CUT)
    # Seven true piers with stepped footings down 30 blocks, arches between spans.
    for x in (-54,-36,-18,0,18,36,54):
        v.box(x-5,-35,-7,x+5,-30,7,DARK);v.box(x-4,-29,-6,x+4,-23,6,STONE)
        v.box(x-3,-22,-5,x+3,3,5,STONE)
        for z in (-5,5):v.box(x-4,-20,z-1,x+4,3,z+1,CUT)
        v.box(x-5,4,-7,x+5,6,7,SLATE)
    for a,b in zip((-72,-54,-36,-18,0,18,36,54),(-54,-36,-18,0,18,36,54,72)):
        center=(a+b)//2
        # Thick arches have real open space under the crown.
        for x in range(a,b+1):
            t=(x-center)/9;yy=-5+round(10*math.sqrt(max(0,1-t*t)))
            for z in (-5,5):v.box(x,yy-2,z-1,x,yy,z+1,CUT)
            v.box(x,yy+1,-6,x,7,6,STONE)
        # Recessed road parapet and ornamental lamp posts.
        for z in (-5,5):
            v.box(a,10,z,b,10,z,IVORY)
            for x in range(a+3,b,4):v.column(x,z,11,12,CUT)
        for z in (-6,6):lantern(v,center,z,9)
    # Continuous pedestrian avenue that stays unobstructed; rest bays.
    for x in (-45,-9,27,63):
        v.box(x-2,9,-7,x+2,9,7,STONE)
        v.box(x-2,10,-7,x+2,10,-7,TEAL);v.box(x-2,10,7,x+2,10,7,TEAL)
    for label,x,y,z in [('west approach',-77,7,0),('west portal',-69,10,0),('west span',-45,10,0),('central bridge',0,10,0),('east span',45,10,0),('east portal',69,10,0),('east approach',77,7,0)]:
        v.goal(label,x,y,z)
    return v

def high_pass_monastery():
    """Cloudbell cloister: stepped mountain retreat with chapel, cells, gardens and upper observatory."""
    v=Voxels(radius=65,low=-15,high=65)
    v.box(-38,-6,-32,38,0,32,STONE);v.box(-36,1,-30,36,1,30,CUT)
    # Lower cloister and open garden terraces.
    v.box(-34,2,-28,34,16,28,AIR)
    for x in (-30,30):
        for z in range(-24,25,8):pillar(v,x,z,2,12,STONE,CUT)
        v.box(x-3,12,-26,x+3,13,26,TEAL)
    for z in (-26,26):
        for x in range(-26,27,8):pillar(v,x,z,2,12,IVORY,CUT)
        v.box(-28,12,z-3,28,13,z+3,TEAL)
    for x,z in ((-15,-11),(15,-11),(-15,11),(15,11)):garden(v,x,z,1,5)
    mosaic(v,0,0,1,6,IVORY,TEAL)
    # Separate lower dormitory wings under warm roofs.
    for x0,x1 in ((-36,-20),(20,36)):
        gabled_hall(v,x0,x1,-24,24,1,11,20,STONE,WOOD)
        sign=-1 if x1<0 else 1
        for z in (-17,-6,5,16):
            v.box(sign*24,2,z-3,sign*33,7,z+3,AIR)
            v.box(sign*20,2,z-1,sign*24,5,z+1,AIR)
            v.box(sign*31,2,z-2,sign*33,2,z,WOOD);v.column(sign*25,z,6,10,WOOD);v.set(sign*25,6,z,LIGHT)
    # Elevated sanctuary at rear with grand stair and upper attached library.
    v.box(-18,1,9,18,8,33,DARK);v.box(-17,9,10,17,9,32,CUT)
    supported_stair(v,0,-2,0,12,1,9,7,STONE)
    gabled_hall(v,-14,14,13,32,9,24,39,CUT,TEAL)
    for x in (-10,10):
        for z in (18,25):pillar(v,x,z,10,23,IVORY,CUT)
    for z in (18,25,30):pointed_span(v,z,0,20,10,10,CUT)
    v.box(-4,10,28,4,10,31,STONE);v.box(-2,11,29,2,13,31,AMETHYST)
    # Upper library and octagonal bell/sky reading tower built at the mountain's back.
    v.box(-15,9,34,15,10,43,STONE)
    gabled_hall(v,-15,15,34,43,10,19,28,STONE,TEAL)
    for x in (-11,11):
        for z in range(35,42,3):v.box(x-1,11,z,x+1,16,z,BOOK)
    v.box(-4,10,31,4,15,36,AIR)
    study_tower(v,0,40,10,33,6,51,TEAL,'north')
    # Exterior pilgrim stair to raised monastery terrace and entry arches.
    supported_stair(v,0,-39,0,-31,0,1,5,CUT)
    for x in (-5,5):lantern(v,x,-29,1)
    pointed_span(v,-27,0,8,5,6,CUT)
    for label,x,y,z in [('entry',0,2,-29),('lower court',0,2,-12),('west dormitory',-27,2,-17),('east dormitory',27,2,-17),('garden walkway',-8,2,0),('upper chapel',0,10,16),('shrine',0,10,26),('library',0,11,35)]:
        v.goal(label,x,y,z)
    return v

def harbor_guildhall():
    """Tideglass Guild: waterfront market hall, trading galleries and two landing piers."""
    v=Voxels(radius=68,low=-22,high=48)
    # Broad quayside raised platform, support piers below the docks rather than a floating slab.
    v.box(-33,-5,-27,33,0,27,STONE);v.box(-32,1,-26,32,1,26,CUT)
    for x in (-23,23):
        for z in range(28,55,9):
            v.box(x-2,-15,z-2,x+2,-11,z+2,DARK);v.box(x-1,-10,z-1,x+1,1,z+1,LOG)
        v.box(x-4,1,26,x+4,2,57,WOOD)
        for z in range(29,57,6):
            for xx in (x-4,x+4):v.column(xx,z,3,5,LOG)
        v.box(x-5,2,55,x+5,2,60,STONE)
    # Broad open marketplace with colonnade, central gabled guild hall.
    for z in (-17,17):
        for x in range(-28,29,7):pillar(v,x,z,2,12,IVORY,STONE)
        v.box(-30,12,z-2,30,13,z+2,TEAL)
    gabled_hall(v,-15,15,-18,7,1,20,34,CUT,TEAL)
    for x in (-13,13):
        for z in (-12,-5,2):pillar(v,x,z,2,19,IVORY,CUT)
    v.box(-10,10,-15,10,10,5,CUT);v.box(-9,11,-14,9,16,4,AIR)
    v.box(-3,10,-12,3,10,3,AIR)
    # Side stair reaches merchant gallery.
    supported_stair(v,-11,5,-11,-7,1,10,3,CUT)
    for x in (-8,8):
        for z in (-10,-4,2):v.box(x-2,2,z-1,x+2,2,z+1,WOOD)
    # Distinct warehouse wings, loading doors and stained clerestory.
    for sign in (-1,1):
        x0=min(sign*19,sign*31);x1=max(sign*19,sign*31)
        gabled_hall(v,x0,x1,-8,21,1,12,21,STONE,WOOD)
        v.box(sign*22,2,20,sign*28,7,23,AIR)
        for z in (-5,2,9):
            v.box(sign*28,2,z-2,sign*29,5,z+2,WOOD)
            v.column(sign*24,z,6,11,WOOD);v.set(sign*24,6,z,LIGHT)
    # Harbor signal tower and lantern mast framing the central quay.
    study_tower(v,0,-23,1,22,6,40,TEAL,'south')
    v.box(-3,2,-17,3,6,-15,AIR)
    for x in (-10,10):
        v.box(x-2,1,22,x+2,1,26,STONE);v.column(x,24,2,13,LOG)
        v.box(x-2,12,22,x+2,12,26,CUT);v.set(x,13,24,LIGHT)
    # Entry and quay ramps.
    for x in (-23,23):supported_stair(v,x,23,x,28,1,2,5,CUT)
    supported_stair(v,0,-32,0,-27,0,1,5,CUT)
    for label,x,y,z in [('entry',0,2,-26),('central hall',0,2,-8),('upper gallery',-8,11,-6),('west warehouse',-24,2,13),('east warehouse',24,2,13),('quay',0,2,20),('west berth',-23,3,56),('east berth',23,3,56)]:
        v.goal(label,x,y,z)
    return v

def echo_labyrinth():
    """Whispering Catacombs: two distinct navigable maze floors, branch rooms, crypt and entry descent."""
    v=Voxels(radius=58,low=-28,high=20)
    # A retaining shell carves a real two-level complex in the cave.
    v.box(-34,-21,-32,34,5,32,DARK)
    v.box(-32,-18,-30,32,3,30,AIR)
    v.box(-33,-19,-31,33,-19,31,STONE)
    v.box(-33,-8,-31,33,-8,31,SLATE)
    # Lower maze: alternating independent wall bands with staggered openings.
    for i,z in enumerate(range(-24,25,8)):
        v.box(-30,-18,z,30,-10,z,DARK)
        gate=-19 if i%2==0 else 19
        v.box(gate-3,-18,z,gate+3,-13,z,AIR)
        for x in (-24,-8,8,24):v.set(x,-12,z,LIGHT)
    # Connect multiple side crypts, central court and final memorial.
    for sx in (-1,1):
        for z in (-28,-12,4,20):
            v.box(sx*24,-18,z-3,sx*30,-10,z+3,CUT)
            v.box(sx*25,-18,z-2,sx*29,-12,z+2,AIR)
            v.box(sx*22,-18,z-1,sx*26,-14,z+1,AIR)
            v.box(sx*27,-18,z-1,sx*29,-17,z+1,STONE);v.set(sx*28,-16,z,LIGHT)
    # Central lower crossing explicitly reconnects the staggered maze.
    v.box(-3,-18,-30,3,-13,30,AIR)
    mosaic(v,0,0,-19,5,DARK,AMETHYST)
    # Upper maze is a different concentric square pattern with alternating gates.
    for r in (10,18,26):
        v.box(-r,-7,-r,r,-1,-r,STONE);v.box(-r,-7,r,r,-1,r,STONE)
        v.box(-r,-7,-r,-r,-1,r,STONE);v.box(r,-7,-r,r,-1,r,STONE)
        if r==10:v.box(-2,-7,-r,2,-2,-r,AIR);v.box(r,-7,-2,r,-2,2,AIR)
        elif r==18:v.box(-r,-7,-2,-r,-2,2,AIR);v.box(-2,-7,r,2,-2,r,AIR)
        else:v.box(-2,-7,-r,2,-2,-r,AIR);v.box(r,-7,-2,r,-2,2,AIR)
        for x,z in ((-r,-r),(r,-r),(-r,r),(r,r)):
            v.column(x,z,-7,-1,IVORY)
            v.set(x,-2,z,LIGHT)
    # Upper center chamber, a broad walkable mosaic with carved memorial.
    mosaic(v,0,0,-8,8,CUT,TEAL)
    v.disk(0,0,-7,-7,3,DARK);v.column(0,0,-6,-2,AMETHYST);v.set(0,-1,0,LIGHT)
    for x,z in ((-7,-7),(7,-7),(-7,7),(7,7)):pillar(v,x,z,-7,-1,CUT,STONE)
    # Two distinct floor links cut through the upper slab.
    for sx in (-1,1):
        x=sx*29
        v.box(x-2,-8,-21,x+2,-3,-5,AIR)
        supported_stair(v,x,-22,x,-5,-19,-8,3,CUT)
        v.box(x-2,-7,-5,x+2,-2,0,AIR)
    # Entry stair from cave floor y=0 to upper maze, with real headroom.
    v.box(-5,-1,-42,5,3,-31,STONE)
    for z in range(-43,-30):
        yy=-min(8,z+43);v.box(-3,yy-1,z,3,yy,z,CUT)
        v.box(-3,yy+1,z,3,3,z,AIR)
    v.box(-3,-7,-32,3,-2,-25,AIR)
    for x in (-5,5):pillar(v,x,-41,0,10,IVORY,DARK)
    v.box(-7,10,-43,7,11,-39,DARK);pointed_span(v,-41,0,4,5,6,CUT)
    # Lower central chamber route to final altar.
    v.box(-4,-18,25,4,-18,29,CUT);v.box(-2,-17,27,2,-15,29,AMETHYST)
    for label,x,y,z in [('cave entry',0,1,-43),('upper entry',0,-7,-30),('upper maze hall',0,-7,-23),('upper center',0,-7,-7),('west descending landing',-29,-18,-23),('east descending landing',29,-18,-23),('lower crossing',0,-18,0),('lower altar',0,-17,26)]:
        v.goal(label,x,y,z)
    return v

STUDY05={'fantasy_dark_citadel':dark_citadel,'fantasy_mountain_viaduct':mountain_viaduct,'fantasy_high_pass_monastery':high_pass_monastery,'fantasy_harbor_guildhall':harbor_guildhall,'fantasy_echo_labyrinth':echo_labyrinth}
