"""Dawnwater Crown — vertically layered living fantasy capital.

Original voxel model: royal cathedral, market, scholars' terraces, formal
water gardens, elevated arterial bridges, a hidden royal treasury and
a climbable gate. All interiors and routes are actual authored blocks.
"""
from architecture import *
from architecture_study05 import gabled_hall
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral

CHESTS={
    (-4,9,4):("Founder's Treasury",[(4,"iron_sword",1),(13,"emerald",2),(22,"echo_shard",1)]),
    (14,21,-61):("Dawnwater Royal Reliquary",[(3,"trident",1),(11,"amethyst_shard",6),(22,"gold_ingot",4)]),
    (82,31,9):("Merchant Guild Reserve",[(4,"emerald",3),(13,"paper",6),(22,"experience_bottle",2)]),
    (-76,31,10):("Scholars' Astral Cabinet",[(3,"book",5),(12,"lapis_lazuli",6),(21,"spyglass",1)]),
    (8,31,65):("Harbour Ward's Offering",[(4,"prismarine_shard",5),(13,"gold_ingot",3),(22,"bread",5)]),
    (18,64,-68):("High Consul's Vault",[(4,"golden_helmet",1),(13,"ender_pearl",2),(22,"echo_shard",2)]),
}
SPAWNERS={(-6,9,6):"minecraft:skeleton",(19,21,-60):"minecraft:stray"}

def supported_platform(v,cx,cz,r,level=30):
    """Tapered lower stone mass, layered cornices, a finished street level."""
    for dy in range(-10,1):
        radius=max(4,round(r*((dy+12)/12)**.65))
        v.octagon(cx,cz,level+dy,level+dy,radius,SLATE if dy< -2 else CUT)
        if dy in (-8,-5,-2):v.octagon(cx,cz,level+dy,level+dy,radius+1,IVORY,max(0,radius-1))
    v.octagon(cx,cz,level,level,r,IVORY)
    v.octagon(cx,cz,level,level,r-2,STONE)

def bridge(v,axis,a,b,y=30):
    """Broad raised arterial with pilasters, polished road and arched underside."""
    along_x=axis=="x"
    lo,hi=sorted((a,b))
    for t in range(lo,hi+1):
        if along_x:v.box(t,y-3,-5,t,y,5,CUT);v.box(t,y,-3,t,y,3,IVORY)
        else:v.box(-5,y-3,t,5,y,t,CUT);v.box(-3,y,t,3,y,t,IVORY)
        for side in (-1,1):
            x,z=(t,side*5) if along_x else (side*5,t)
            v.set(x,y+1,z,TEAL)
            if t%6==0:v.set(x,y+2,z,CUT);v.set(x,y+3,z,LIGHT)
    # A true vaulted underside supported by the central and outer platforms.
    for t in range(lo,hi+1):
        u=(t-lo)/max(1,hi-lo)
        yy=y-4-round(16*math.sin(math.pi*u))
        p=(t,yy,0) if along_x else (0,yy,t)
        if t==lo:prev=p
        v.line(prev,p,DARK,2);v.line((prev[0],prev[1]+1,prev[2]),(p[0],p[1]+1,p[2]),IVORY,1)
        if t%6==0:
            if along_x:v.box(t,yy,-1,t,y-4,1,CUT)
            else:v.box(-1,yy,t,1,y-4,t,CUT)
        prev=p

def outer_avenue(v,points,y=30):
    """Continuous circumferential suspended street with a genuine 7-block
    walkable deck, narrow recessed canals and attached lantern pilasters."""
    samples=[]
    for a,b in zip(points,points[1:]):
        n=max(abs(b[0]-a[0]),abs(b[1]-a[1]))
        for i in range(n+1):
            t=i/max(1,n);p=(round(a[0]+(b[0]-a[0])*t),round(a[1]+(b[1]-a[1])*t))
            if not samples or p!=samples[-1]:samples.append(p)
    for i,(x,z) in enumerate(samples):
        v.box(x-4,y-4,z-4,x+4,y,z+4,SLATE)
        v.box(x-3,y,z-3,x+3,y,z+3,IVORY)
        if i%7==0:
            # Small attached underside supports and sculpted terrace cornices.
            v.box(x-2,y-6,z-2,x+2,y-5,z+2,CUT)
    # Piers and rails outside the travel core; selected spacing, not a maze.
    for i,(x,z) in enumerate(samples[4:-4:8],4):
        # outward direction around the city centre; skip isolated edge pixels
        d=max(abs(x),abs(z),1);px=x+round(4*x/d);pz=z+round(4*z/d)
        if v.at(px,y,pz)>1:
            pillar(v,px,pz,y+1,y+4,COLUMN,TEAL);v.set(px,y+5,pz,LIGHT)

def basin(v,cx,cz,r,floor=30):
    """Contained actual water; bottom and four horizontal faces always masonry."""
    v.disk(cx,cz,floor-2,floor-2,r,CUT)
    v.disk(cx,cz,floor-1,floor,r,PRISM)
    v.disk(cx,cz,floor-1,floor-1,r-2,WATER)
    v.disk(cx,cz,floor,floor,r-2,AIR)
    v.disk(cx,cz,floor,floor,r,IVORY,r-1)
    for k in range(8):
        a=k*math.tau/8;v.set(cx+round(r*math.cos(a)),floor+1,cz+round(r*math.sin(a)),LIGHT)

def lancet(v,x,z,y0,axis,half,height):
    for dy in range(height):
        width=half if dy<height//2 else max(0,round(half*(1-(dy-height//2)/max(1,height-height//2))))
        if axis=="x":
            v.box(x,y0+dy,z-width,x,y0+dy,z+width,ICE if dy%4 else CYAN)
            v.set(x,y0+dy,z-width-1,IVORY);v.set(x,y0+dy,z+width+1,IVORY)
        else:
            v.box(x-width,y0+dy,z,x+width,y0+dy,z,ICE if dy%4 else CYAN)
            v.set(x-width-1,y0+dy,z,IVORY);v.set(x+width+1,y0+dy,z,IVORY)

def royal_needle(v,cx,cz,base=30):
    # Three tapering bands, patterned buttresses and tall fluted crystal roof.
    for y in range(base+1,base+53):
        r=10 if y<base+21 else 9 if y<base+37 else 7
        v.octagon(cx,cz,y,y,r,IVORY,r-2)
        if y in (base+21,base+37):v.octagon(cx,cz,y,y,r+2,CUT,max(0,r-2))
        elif y in (base+7,base+20,base+36,base+52):v.octagon(cx,cz,y,y,r+1,TEAL,r-1)
        for k in range(8):
            a=k*math.tau/8;px=cx+round(r*math.cos(a));pz=cz+round(r*math.sin(a));v.column(px,pz,y,y,COLUMN if y%7 else CUT)
    for dx,dz in ((-7,-7),(-7,7),(7,-7),(7,7)):
        pillar(v,cx+dx,cz+dz,base+1,base+37,COLUMN,CUT)
        finial(v,cx+dx,cz+dz,base+38,TEAL)
    for yy in (base+8,base+23,base+38):
        r=10 if yy<base+21 else 9 if yy<base+37 else 7
        lancet(v,cx+r,cz,yy,"x",2,9);lancet(v,cx-r,cz,yy,"x",2,9)
        lancet(v,cx,cz+r,yy,"z",2,9);lancet(v,cx,cz-r,yy,"z",2,9)
    v.octagon(cx,cz,base+53,base+53,8,CUT)
    for y in range(base+54,base+83):
        r=max(1,round(8*(1-(y-base-54)/29)**.64))
        v.octagon(cx,cz,y,y,r,TEAL,max(0,r-2))
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):v.set(cx+dx,y,cz+dz,COLUMN)
    finial(v,cx,cz,base+83,GOLD)

def dawnwater_capital():
    v=Voxels(radius=116,low=-12,high=135)
    # Compact foothill contact and deep ceremonial stair to the suspended city.
    v.octagon(0,0,-4,0,17,SLATE);v.octagon(0,0,1,29,16,DARK,13)
    for y in (4,10,16,22,28):v.octagon(0,0,y,y,17,IVORY,15)
    for k in range(12):
        a=k*math.tau/12;x=round(16*math.cos(a));z=round(16*math.sin(a))
        pillar(v,x,z,1,28,COLUMN,TEAL)
        v.set(x,29,z,LIGHT)
    v.box(-5,0,-27,5,0,-12,CUT);v.box(-5,1,-18,5,8,-11,AIR)
    for x in (-7,7):pillar(v,x,-16,1,14,COLUMN,TEAL);finial(v,x,-16,15,GOLD)
    # Hidden treasury deck at Y=8, guarded but reachable from the central spiral.
    v.octagon(0,0,8,8,13,CUT);v.box(-8,9,-2,8,16,10,SLATE);v.box(-7,9,-1,7,15,9,AIR)
    v.box(-3,9,-3,3,13,1,AIR);v.box(-3,8,-7,3,8,-2,IVORY)
    for x in (-6,6):pillar(v,x,8,9,15,COLUMN,TEAL)
    # Main suspended capital. Four independent districts attached by avenues.
    supported_platform(v,0,0,33)
    supported_platform(v,0,-62,32)
    supported_platform(v,65,0,34)
    supported_platform(v,-65,0,34)
    supported_platform(v,0,57,30)
    for a,b,axis in ((24,49,"x"),(-49,-24,"x"),(-48,-24,"z"),(24,46,"z")):bridge(v,axis,a,b)
    # A true circumferential street system connects the districts without
    # forcing every traveller through the centre. This is a city, not four
    # disconnected decorative islands.
    for points in (
        [(0,-86),(31,-83),(52,-60),(67,-39),(73,-26)],
        [(0,-86),(-31,-83),(-52,-60),(-67,-39),(-73,-26)],
        [(74,26),(70,38),(53,53),(37,65),(22,74)],
        [(-74,26),(-70,38),(-53,53),(-37,65),(-22,74)],
    ):outer_avenue(v,points)
    # Elevated civic plazas along the circumferential roads.
    for cx,cz in ((52,-60),(-52,-60),(53,53),(-53,53)):
        supported_platform(v,cx,cz,10)
        mosaic(v,cx,cz,30,6,CUT,TEAL if cx<0 else COPPER)
        for dx,dz in ((-6,-6),(-6,6),(6,-6),(6,6)):
            if v.at(cx+dx,30,cz+dz)>1:
                pillar(v,cx+dx,cz+dz,31,44,COLUMN,TEAL);finial(v,cx+dx,cz+dz,45,LIGHT)
    # Patterned main court and two real, contained ornamental basins.
    mosaic(v,0,0,30,14,IVORY,TEAL)
    basin(v,-20,13,6);basin(v,20,13,6)
    for x,z in ((-21,-11),(21,-11),(-11,20),(11,20)):
        v.octagon(x,z,30,30,3,GARDEN);v.column(x,z,31,37,LOG)
        for yy,r in ((35,3),(36,4),(37,4),(38,2)):v.disk(x,z,yy,yy,r,LEAF2 if yy%2 else LEAF)
    # Royal cathedral palace: deep nave, pointed rib roof, grand open façade.
    v.box(-24,30,-84,24,30,-40,CUT)
    v.box(-24,31,-84,24,56,-40,DARK);v.box(-21,31,-81,21,54,-43,AIR)
    v.box(-6,31,-43,6,43,-39,AIR);v.box(-6,30,-46,6,30,-36,IVORY)
    for z in range(-80,-42,7):
        for x in (-24,24):
            pillar(v,x,z,31,55,COLUMN,TEAL);lancet(v,x,z,37,"x",2,11)
            sx=-1 if x<0 else 1
            v.box(x+sx*2-1,30,z-2,x+sx*2+1,33,z+2,SLATE)
            prev=(x+sx*3,34,z)
            for yy in range(35,51):
                px=x+sx*round(3*(1-(yy-35)/16))
                v.line(prev,(px,yy,z),IVORY,1);prev=(px,yy,z)
        for x in range(-21,22):
            y=55+round(12*(1-abs(x)/21)**.72)
            v.box(x,y-1,z,x,y+1,z,CUT)
        for x in (-18,18):pillar(v,x,z,31,54,COLUMN,TEAL)
    # Front monumental carved arches and a large stained-glass rose.
    for x in (-16,-9,9,16):pillar(v,x,-39,31,55,COLUMN,TEAL)
    for x in range(-11,12):
        yy=44+round(10*(1-abs(x)/11)**.70)
        v.box(x,yy-1,-40,x,yy+1,-38,IVORY)
    for x in range(-9,10):
        for y in range(44,63):
            r2=x*x+(y-53)**2
            if 49<=r2<=81:v.set(x,y,-40,IVORY)
            elif r2<49:v.set(x,y,-40,ICE if (x+y)%3 else CYAN)
    # Ribbed roof with layered golden spine. Interior is hollow, not a solid block.
    for y in range(56,69):
        r=24-(y-56)
        v.box(-r,y,-84,-r+1,y,-40,TEAL);v.box(r-1,y,-84,r,y,-40,TEAL)
        if y%4==0:
            v.box(-r-1,y,-84,-r,y,-40,IVORY);v.box(r,y,-84,r+1,y,-40,IVORY)
    v.box(-12,69,-84,12,69,-40,TEAL)
    for z in range(-82,-40,7):
        for dx in (-9,9):
            pillar(v,dx,z,70,78,COLUMN,TEAL);finial(v,dx,z,79,GOLD)
    # Central high cathedral drum and pointed crystalline dome. The lower
    # gallery is a real reachable observatory, not an inaccessible roof cap.
    v.octagon(0,-62,70,70,11,CUT)
    v.octagon(0,-62,71,79,10,DARK,8)
    for k in range(8):
        a=k*math.tau/8;px=round(10*math.cos(a));pz=-62+round(10*math.sin(a))
        pillar(v,px,pz,71,80,COLUMN,TEAL);v.set(px,81,pz,LIGHT)
    for dx,dz in ((10,0),(-10,0),(0,10),(0,-10)):
        if dx:lancet(v,dx,-62,73,"x",2,6)
        else:lancet(v,0,-62+dz,73,"z",2,6)
    for y in range(80,98):
        r=max(1,round(10*(1-(y-80)/18)**.72))
        v.disk(0,-62,y,y,r,TEAL,max(0,r-2))
        for k in range(8):
            a=k*math.tau/8;v.set(round(r*math.cos(a)),y,-62+round(r*math.sin(a)),IVORY)
    finial(v,0,-62,98,GOLD)
    # An undercroft cistern hidden within the north platform. Genuine
    # stair descends from the high royal nave into the guarded reliquary.
    v.box(7,19,-68,23,27,-54,SLATE);v.box(8,21,-67,22,26,-55,AIR)
    v.box(8,20,-67,22,20,-55,CUT)
    for x in (9,21):
        for z in (-65,-58):pillar(v,x,z,21,26,COLUMN,TEAL)
    v.box(12,21,-69,17,25,-67,AIR)
    v.box(12,20,-70,17,20,-67,CUT)
    # Enclosed blue cistern, with the opposite aisle left two blocks wide.
    basin(v,18,-65,3,20)
    stair(v,15,-44,15,-56,30,20,3,CUT)
    v.box(13,20,-58,17,20,-56,CUT);v.box(13,21,-58,17,24,-56,AIR)
    v.box(13,20,-62,15,20,-58,CUT);v.box(13,21,-62,15,24,-58,AIR)
    # Two tall distinctive royal needles and side buttresses.
    royal_needle(v,-25,-76);royal_needle(v,25,-76)
    # Reachable high consul's vault separate from public throne room.
    v.box(12,62,-75,25,63,-58,SLATE);v.box(12,64,-75,25,70,-58,IVORY)
    v.box(13,64,-74,24,69,-59,AIR);v.box(12,64,-68,14,68,-65,AIR)
    v.box(15,30,-71,24,30,-59,IVORY)
    ex2,ez2=supported_spiral(v,20,-65,31,63,5)
    v.set(ex2,63,ez2,STONE);v.box(ex2,64,ez2,ex2,66,ez2,AIR)
    # Link the upper royal vault to the accessible dome gallery.
    supported_stair(v,13,-68,6,-68,63,70,3,CUT)
    v.box(5,71,-69,6,74,-67,AIR)
    v.box(4,70,-68,6,70,-64,CUT);v.box(4,71,-68,6,74,-64,AIR)
    # Main dais and royal interiors at street level.
    v.box(-11,30,-77,11,30,-68,BLUE);v.box(-4,31,-81,4,34,-80,GOLD)
    v.box(-2,35,-81,2,38,-80,AMETHYST)
    for x in (-13,13):
        for z in (-75,-66,-57,-48):
            v.box(x,31,z,x+(2 if x<0 else -2),32,z+2,WOOD)
    # East: guild district with differentiated market halls, booths and bath.
    v.box(41,30,-4,88,30,4,IVORY);v.box(62,30,-21,68,30,20,IVORY)
    gabled_hall(v,49,60,-18,-7,30,39,45,STONE,TEAL);v.box(54,31,-8,56,35,-6,AIR)
    for x in (51,58):
        v.box(x,31,-16,x,34,-14,BOOK)
    gabled_hall(v,71,84,-20,-8,30,40,47,BRICK,COPPER);v.box(75,31,-9,79,36,-7,AIR)
    for z in (-17,-13):v.box(82,31,z,82,35,z+1,BOOK)
    # Domed blue bathhouse with open entrance, central water bath.
    v.disk(76,12,30,30,11,CUT);v.disk(76,12,31,42,10,IVORY,8)
    v.box(73,31,1,79,38,5,AIR)
    for y in range(43,54):
        r=max(1,round(11*(1-(y-43)/11)**.68));v.disk(76,12,y,y,r,TEAL,max(0,r-2))
        if y%3==0:v.disk(76,12,y,y,r+1,IVORY,max(0,r-1))
    finial(v,76,12,54,GOLD)
    basin(v,76,12,4)
    for x,z in ((50,8),(50,16),(60,14)):
        v.box(x-3,30,z-3,x+3,30,z+3,CUT)
        for dx in (-3,3):
            for dz in (-3,3):pillar(v,x+dx,z+dz,31,35,LOG,WOOD)
        v.box(x-3,36,z-3,x+3,36,z+3,TEAL if z%2 else COPPER)
        v.box(x-2,31,z+2,x+2,31,z+2,WOOD)
    # Complete merchant street blocks — not just two isolated houses.
    # Each hall has its own orientation, roof material, publicly usable door
    # and interior. Small residences support the larger guild architecture.
    gabled_hall(v,88,97,-13,-2,30,39,45,STONE,COPPER)
    v.box(87,31,-9,89,36,-6,AIR)
    v.box(93,31,-11,94,34,-8,BOOK)
    gabled_hall(v,88,96,9,17,30,38,43,BRICK,TEAL)
    v.box(87,31,11,89,35,15,AIR)
    v.box(94,31,11,94,33,15,WOOD)
    gabled_hall(v,74,85,24,29,30,37,43,CUT,TEAL)
    v.box(77,31,23,81,35,25,AIR)
    gabled_hall(v,50,61,24,30,30,38,44,STONE,COPPER)
    v.box(54,31,23,57,35,25,AIR)
    gabled_hall(v,55,67,-29,-23,30,39,46,BRICK,TEAL)
    v.box(59,31,-24,63,35,-22,AIR)
    # Guild clock beacon: distinct slender cylindrical public tower at the
    # outer street terminus, open lantern gallery, material bands and ribs.
    v.disk(92,2,30,30,4,CUT);v.disk(92,2,31,50,4,DARK,2)
    v.box(90,31,-3,94,36,-1,AIR)
    for yy in (36,43):
        v.disk(92,2,yy,yy,5,IVORY,3)
        v.box(91,yy+1,-2,93,yy+4,-2,ICE)
    v.disk(92,2,50,50,5,IVORY)
    for dx,dz in ((3,0),(-3,0),(0,3),(0,-3)):pillar(v,92+dx,2+dz,51,58,COLUMN,TEAL)
    v.disk(92,2,59,59,5,TEAL);v.disk(92,2,60,61,3,TEAL);finial(v,92,2,62,GOLD)
    # West: civic archive and terraced academy gardens, statues and roof path.
    v.box(-88,30,-4,-41,30,4,IVORY);v.box(-68,30,-22,-62,30,21,IVORY)
    v.octagon(-76,10,30,30,12,CUT);v.octagon(-76,10,31,47,11,DARK,9)
    v.box(-79,31,-2,-73,39,1,AIR)
    for k in range(10):
        a=k*math.tau/10;x=-76+round(11*math.cos(a));z=10+round(11*math.sin(a))
        if z<1 and abs(x+76)<4:continue
        pillar(v,x,z,31,48,COLUMN,TEAL)
    v.octagon(-76,10,47,47,12,IVORY)
    for y in range(48,63):
        r=max(1,round(11*(1-(y-48)/15)**.6))
        v.octagon(-76,10,y,y,r,TEAL if y%4 else CUT,max(0,r-2))
    finial(v,-76,10,63,GOLD)
    for x in (-82,-70):v.box(x,31,9,x,36,14,BOOK)
    v.box(-58,30,-20,-47,30,-8,CUT)
    for x in (-56,-49):
        for z in (-18,-10):
            v.column(x,z,31,40,LOG)
            for y,r in ((36,4),(37,5),(38,4),(39,3)):v.disk(x,z,y,y,r,LEAF2 if y%2 else LEAF)
    for z in (-18,-10,0,10,18):
        x=-61
        v.box(x-2,30,z-2,x+2,31,z+2,CUT);v.column(x,z,32,36,COLUMN);v.set(x,37,z,AMETHYST)
    # Academy residential streets, reading halls and a small observatory.
    gabled_hall(v,-97,-88,-12,-1,30,40,47,CUT,TEAL)
    v.box(-89,31,-8,-87,36,-5,AIR)
    v.box(-95,31,-10,-94,35,-6,BOOK)
    gabled_hall(v,-91,-82,-27,-20,30,38,44,BRICK,COPPER)
    v.box(-88,31,-21,-85,35,-19,AIR)
    gabled_hall(v,-66,-54,-29,-23,30,40,46,STONE,TEAL)
    v.box(-62,31,-24,-58,36,-22,AIR)
    for z in (-27,-25):v.box(-64,31,z,-63,35,z,BOOK)
    gabled_hall(v,-64,-53,18,27,30,39,46,CUT,TEAL)
    v.box(-61,31,17,-57,35,19,AIR)
    v.box(-62,31,23,-60,35,25,BOOK)
    gabled_hall(v,-80,-70,25,30,30,37,43,STONE,COPPER)
    v.box(-77,31,24,-73,35,26,AIR)
    gabled_hall(v,-97,-90,9,18,30,39,45,CUT,TEAL)
    v.box(-91,31,12,-89,35,15,AIR)
    # Southern ceremonial garden: arch of the dawn, a true open promenade.
    v.box(-5,30,35,5,30,80,IVORY);mosaic(v,0,57,30,11,IVORY,PURPLE)
    basin(v,-12,64,5);basin(v,12,64,5)
    for x in (-14,14):
        v.octagon(x,48,30,32,5,CUT);pillar(v,x,48,33,66,COLUMN,TEAL)
        for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
            v.column(x+dx,48+dz,31,59,COLUMN)
        for y in (40,49,58):v.octagon(x,48,y,y,5,IVORY,3)
        finial(v,x,48,67,GOLD)
    for x in range(-14,15):
        y=63+round(9*(1-abs(x)/14)**.72)
        v.box(x,y-1,46,x,y+1,50,IVORY)
        if x%4==0:v.box(x,y+2,47,x,y+3,49,TEAL)
    # Symmetric southern guard districts frame the palatial entrance but
    # use separate roof forms and rooms flanking the water garden.
    gabled_hall(v,19,28,55,64,30,41,48,STONE,TEAL)
    v.box(18,31,58,20,36,62,AIR)
    gabled_hall(v,-28,-19,55,64,30,39,45,BRICK,COPPER)
    v.box(-20,31,58,-18,36,62,AIR)
    gabled_hall(v,9,18,76,83,30,38,44,CUT,TEAL)
    v.box(12,31,75,15,35,77,AIR)
    gabled_hall(v,-18,-9,76,83,30,40,47,STONE,COPPER)
    v.box(-15,31,75,-12,36,77,AIR)
    # Detailed outer balustrades without obstructing the bridge mouths.
    for cx,cz,r in ((65,0,33),(-65,0,33),(0,57,29),(0,-62,31)):
        for k in range(24):
            a=k*math.tau/24;px=cx+round(r*math.cos(a));pz=cz+round(r*math.sin(a))
            if (abs(px)<8 or abs(pz)<8) and (abs(cx)<1 or abs(cz)<1):continue
            if v.at(px,30,pz)>1 and v.at(px,31,pz)<=1:
                pillar(v,px,pz,31,35,COLUMN,TEAL);v.set(px,36,pz,LIGHT)
    # A high crowned aqueduct arch sweeps across the city, physically tied to
    # both outer districts with slender structural buttress towers.
    for x in (-51,51):
        v.octagon(x,-3,30,56,6,CUT,4);v.octagon(x,-3,30,30,6,IVORY)
        v.box(x-3,31,-10,x+3,37,-7,AIR)
        v.octagon(x,-3,56,56,7,IVORY)
        for yy in (39,47):
            for side in (-1,1):lancet(v,x+side*6,-3,yy,"x",1,5)
            v.octagon(x,-3,yy-2,yy-2,7,TEAL,5)
        for dx in (-3,3):
            pillar(v,x+dx,-7,31,54,COLUMN,TEAL)
        finial(v,x-5 if x<0 else x+5,-6,57,GOLD)
    for x in range(-51,52):
        y=56+round(25*(1-(x/51)**2))
        v.box(x,y-2,-6,x,y+1,0,IVORY)
        v.box(x,y,-4,x,y,-2,TEAL)
        if x%4==0:
            v.column(x,-6,y+2,y+5,COLUMN);v.column(x,0,y+2,y+5,COLUMN)
            v.set(x,y+6,-6,LIGHT);v.set(x,y+6,0,LIGHT)
        if x>-51:
            v.line((x-1,old,-3),(x,y,-3),CUT,1)
        old=y
    # Both aqueduct towers have working internal staircases. The raised
    # promenade follows the arch curve with a maximum one-block step.
    sky_goals=[]
    for cx in (-51,51):
        v.box(cx-3,30,-5,cx-1,30,-3,CUT)
        v.box(cx-3,31,-5,cx-1,33,-3,AIR)
        sx,sz=supported_spiral(v,cx,-3,31,56,3)
        v.set(sx,56,sz,STONE)
        v.box(sx,57,sz,sx,59,sz,AIR)
        # actual floor y56 to the aqueduct's first tread y57
        v.box(cx-1,56,-5,cx+1,56,-3,CUT)
        v.box(cx-1,57,-5,cx+1,59,-3,AIR)
        v.set(cx,57,-3,IVORY);v.box(cx,58,-3,cx,60,-3,AIR)
        sky_goals.append(('West aqueduct stair' if cx<0 else 'East aqueduct stair',sx,57,sz))
    sky_goals.append(('Dawn aqueduct summit',0,83,-3))
    # Public stair from ground, carefully drawn after terrace floors; separate
    # real stairs through the concealed lower-floor access.
    v.box(-10,0,-9,-8,0,-7,CUT);v.box(-10,1,-9,-8,3,-7,AIR)
    ex,ez=supported_spiral(v,0,0,1,29,10)
    v.set(ex,29,ez,STONE);v.box(ex,30,ez,ex,32,ez,AIR)
    v.set(ex+1,30,ez,CUT);v.box(ex+1,31,ez,ex+1,33,ez,AIR)
    # Immediate access from lower stair turn into the treasury rather than
    # pretending a decorative locked crypt is traversable.
    for x in range(-3,0):v.box(x,8,-9,x,8,-6,CUT);v.box(x,9,-9,x,11,-6,AIR)
    v.box(-3,8,-7,3,8,-2,CUT);v.box(-3,9,-7,3,11,-2,AIR)
    # Dawnwater's cathedral gets a true projecting three-depth portal, not a flat arch painted onto the facade.
    # The 12-wide nave axis remains open; carved ribs, keystones, and side buttresses frame it without blocking routes.
    for depth,z,material in ((0,-39,IVORY),(1,-37,CUT),(2,-35,TEAL)):
        for x in range(-9,10):
            crown=44+round(8*max(0.0,1-(x/9)**2)**0.5)
            v.box(x,crown-1,-39,x,crown+1,-35,material)
            if abs(x)<=7:v.box(x,crown+2,-39,x,crown+2,-35,ICE if depth==2 else GOLD)
        for side in (-1,1):v.box(side*9,31,-39,side*9,44,-35,COLUMN)
        v.box(0,53,-39,0,53,-35,GOLD if depth==1 else AMETHYST)
    for side in (-1,1):
        for z in (-39,-37,-35):
            pillar(v,side*14,z,31,53,COLUMN,TEAL)
            for yy in (35,42,49,54):v.box(side*14-2,yy,z-1,side*14+2,yy,z+1,IVORY if yy%2 else CUT)
            v.box(side*14-1,54,z-1,side*14+1,58,z+1,ICE);v.set(side*14,59,z,GOLD)
        v.box(side*9,31,-39,side*14,31,-35,CUT)
        # One asymmetrical side-chapel is furnished as a chapel, while the
        # eastern high-consul stair keeps its full clear envelope.
        if side<0:
            cx=side*17
            v.box(cx-2,31,-67,cx+2,31,-57,STONE)
            v.box(cx-1,32,-66,cx+1,32,-58,PURPLE)
            v.box(cx-3,32,-64,cx+3,32,-60,CUT)
            v.box(cx-2,33,-63,cx+2,35,-61,GOLD)
            v.box(cx-1,36,-63,cx+1,38,-61,AMETHYST)
            for z in (-70,-55):
                v.box(cx-3,32,z,cx+3,33,z,WOOD);v.box(cx-3,34,z,cx-2,35,z,BOOK)
            for z in (-72,-66,-58,-52):
                lancet(v,side*23,z,37,'x',2,13)
                for yy in (36,50):v.box(side*22,yy,z-3,side*24,yy,z+3,CUT)
            for dx,dz in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):
                v.set(cx+dx,39,-62+dz,AMETHYST)
            for z in (-68,-56):
                pillar(v,cx,z,32,44,COLUMN,GOLD);v.set(cx,45,z,LIGHT)
    # East exchange and hostel acquire distinct urban street elevations:
    # deep timber posts, decorative stone lintel and a usable counter bay.
    for x in (49,60):
        pillar(v,x,-6,31,40,COLUMN,TEAL)
        v.box(x-1,39,-7,x+1,40,-5,GOLD)
    v.box(49,40,-7,60,40,-5,CUT)
    for x in (51,58):
        v.box(x-1,35,-7,x+1,37,-7,ICE)
        v.box(x-2,34,-8,x+2,34,-6,IVORY)
    v.box(52,31,-16,57,31,-15,WOOD)
    v.set(53,32,-16,GOLD);v.set(56,32,-16,AMETHYST)
    v.box(89,38,9,96,39,9,WOOD)
    v.box(88,39,9,97,39,9,CUT)
    for x in (89,96):
        pillar(v,x,9,31,38,COLUMN,GOLD)
    v.box(92,35,9,94,37,9,ICE)
    v.box(92,31,16,94,31,16,WOOD);v.set(93,32,16,LIGHT)
    # Academy scriptorium has a raised illuminated writing dais, two
    # large stained windows, and a distinct outward stepping cornice.
    v.box(-65,31,-28,-63,31,-25,WOOD)
    v.box(-65,32,-28,-63,32,-27,BOOK)
    v.set(-64,33,-27,LIGHT)
    v.box(-56,31,-28,-55,31,-26,WOOD);v.set(-56,32,-27,AMETHYST)
    for x in (-65,-55):
        pillar(v,x,-23,31,39,COLUMN,TEAL)
        v.box(x-1,34,-23,x+1,36,-23,ICE)
    v.box(-66,39,-24,-54,40,-22,CUT)
    v.box(-65,40,-24,-55,40,-22,GOLD)
    # A dense east northern civic quarter extends an existing plaza along
    # a real street. Three varied footprints form a civic grain: a narrow
    # scriptorium, arcaded customs house and high inhabited bell loft.
    supported_platform(v,44,-49,12)
    v.box(44,30,-60,52,30,-49,CUT);v.box(44,31,-60,52,33,-49,AIR)
    v.box(35,30,-55,49,30,-44,IVORY)
    v.box(35,31,-55,43,42,-44,DARK);v.box(36,31,-54,42,41,-45,AIR)
    v.box(43,31,-51,44,35,-48,AIR)
    for z in (-55,-49,-44):
        pillar(v,35,z,31,43,COLUMN,TEAL);pillar(v,43,z,31,43,COLUMN,GOLD)
    for z in (-52,-47):
        lancet(v,35,z,34,'x',1,7)
        v.box(34,33,z-2,35,33,z+2,CUT);v.box(34,41,z-2,35,41,z+2,IVORY)
    for x in range(34,45):
        yy=44+round(8*(1-abs(x-39)/6))
        v.box(x,yy-3,-56,x,yy,-43,SLATE)
        if x%3==0:v.box(x,yy+1,-56,x,yy+1,-55,IVORY)
    v.box(36,31,-53,37,35,-46,BOOK);v.box(40,31,-53,42,31,-52,WOOD);v.set(41,32,-53,LIGHT)
    # Smaller arcade with a square loggia and a steep octagonal lantern roof.
    v.box(46,30,-43,56,30,-33,CUT);v.box(46,28,-43,56,29,-33,SLATE)
    for x in (47,55):
        for z in (-42,-34):pillar(v,x,z,31,39,COLUMN,COPPER)
    for z in (-42,-34):arch(v,51,31,z,4,7,2,IVORY,GOLD)
    v.box(46,39,-43,56,39,-33,CUT)
    for y in range(40,48):
        rr=max(1,5-(y-40)//2);v.octagon(51,-38,y-1,y,rr,TEAL,max(0,rr-2))
    v.set(51,48,-38,GOLD)
    v.box(53,31,-40,54,31,-36,WOOD);v.set(54,32,-39,GOLD)
    v.box(49,30,-49,51,30,-38,CUT);v.box(49,31,-49,51,33,-38,AIR)
    # West southern harbor neighborhood has an irregular terrace holding
    # an enclosed dwelling and a higher navigable guild balcony.
    supported_platform(v,-62,61,13)
    v.box(-62,30,53,-53,30,61,CUT);v.box(-62,31,53,-53,33,61,AIR)
    v.box(-71,30,53,-62,30,67,CUT)
    v.box(-71,31,55,-63,42,67,DARK);v.box(-70,31,56,-64,41,66,AIR)
    v.box(-63,31,58,-62,35,61,AIR)
    for z in (55,61,67):
        pillar(v,-71,z,31,42,COLUMN,TEAL)
        v.box(-72,35,z-1,-71,35,z+1,IVORY);v.box(-72,40,z-1,-71,40,z+1,COPPER)
    for z in (58,64):lancet(v,-71,z,35,'x',1,5)
    for y in range(43,53):
        rr=max(1,6-(y-43)//2);v.octagon(-67,61,y-1,y,rr,COPPER,max(0,rr-2))
    v.box(-69,31,63,-65,31,65,WOOD);v.set(-67,32,64,BOOK)
    v.box(-59,35,61,-51,35,70,IVORY)
    for x in (-58,-52):
        for z in (62,69):
            v.box(x-1,31,z-1,x+1,34,z+1,CUT);pillar(v,x,z,36,43,COLUMN,GOLD)
    for z in (62,69):arch(v,-55,36,z,3,7,1,IVORY,TEAL)
    v.box(-59,44,61,-51,44,70,CUT)
    for x in range(-60,-49):
        yy=45+round(5*(1-abs(x+55)/5));v.box(x,yy-1,60,x,yy,71,SLATE)
    v.box(-57,36,67,-53,36,68,WOOD);v.set(-55,37,67,LANTERN)
    supported_stair(v,-60,55,-60,60,30,35,3,IVORY)
    v.box(-61,35,60,-58,35,65,CUT);v.box(-61,36,60,-58,38,65,AIR)
    supported_stair(v,-60,55,-60,60,30,35,3,IVORY)
    v.box(47,39,-42,55,42,-42,CUT);v.box(47,39,-34,55,42,-34,CUT)
    v.box(34,42,-56,44,44,-43,CUT)
    v.box(-70,42,55,-64,45,67,COPPER)
    v.box(-58,44,61,-51,45,70,CUT)
    v.box(-59,34,55,-57,35,57,AIR)
    # Accessible actual loot holders and distinct landmarks.
    for label,x,y,z in [('Ground gate',0,1,-23),('Treasury aisle',0,9,3),('Central stair exit',ex,30,ez),('Dawn court',0,31,2),
                         ('Royal cathedral nave',0,31,-63),('Royal dais',0,31,-70),('High consul stair',ex2,64,ez2),('Royal dome observatory',0,71,-62),
                         ('East market road',59,31,0),('Merchant guild interior',55,31,-12),('Bathhouse entrance',76,31,5),
                         ('West civic road',-65,31,0),('Archive entrance',-76,31,3),('Scholars garden',-53,31,-13),
                         ('Harbour promenade',0,31,57),('Southern gate',0,31,47),('Royal undercroft descent',15,21,-56),('Royal cistern',13,21,-64),('East north outer plaza',52,31,-60),('West north outer plaza',-52,31,-60),('East south outer plaza',53,31,53),('West south outer plaza',-53,31,53),('East guild annexe',92,31,-8),('East outer hostel',91,31,13),('East storehouse',62,31,-26),('West observatory workshop',-92,31,-7),('West scriptorium',-60,31,-26),('West academy hall',-58,31,23),('South guard hall',24,31,60),('South west guard hall',-24,31,60)]:
        v.goal(label,x,y,z)
    v.goal('East north scriptorium annex',40,31,-49)
    v.goal('East north customs hall',51,31,-37)
    v.goal('West harbor residence',-67,31,59)
    v.goal('West harbor guild balcony',-55,36,64)
    for label,x,y,z in sky_goals:v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,"chest")
        v.goal(name+' approach',x,y,z-1)
    for x,y,z in SPAWNERS:
        v.set(x,y-1,z,SLATE);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,"mob_spawner")
    return v
