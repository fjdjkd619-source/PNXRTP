"""Dragon's Last Oath: a colossal dragon-shaped funerary palace.
The head is a high gate, spread wings are a roof, spine is a traversable
gallery, and two subterranean floors are actual challenge/treasure spaces.
This is authored block geometry, not a reskin or a fantasy concept render.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_dragon_roost'
BONE='bone_block';ONYX='polished_blackstone_bricks';BRONZE='cut_copper';EMBER='orange_stained_glass';RUBY='red_stained_glass';GARNET='red_nether_brick'
CHESTS={
 (-38,-10,-20):('Oathkeeper Archive',[(4,'enchanted_book',1),(13,'echo_shard',4),(22,'gold_ingot',4)]),
 (38,-10,-20):('The Buried Wyrm',[(4,'diamond_sword',1),(13,'blaze_rod',6),(22,'diamond',2)]),
 (-25,-23,10):('The Hidden Scale',[(4,'diamond_chestplate',1),(13,'echo_shard',5),(22,'amethyst_shard',9)]),
 (29,-23,-17):('Keeper of the Last Egg',[(4,'diamond_pickaxe',1),(13,'obsidian',12),(22,'emerald',7)]),
 (-32,1,7):('The Ash Pilgrim',[(4,'bow',1),(13,'golden_carrot',8),(22,'arrow',16)]),
 (0,25,-36):('The High Spine',[(4,'spyglass',1),(13,'phantom_membrane',3),(22,'gold_ingot',6)]),
 (0,55,61):('The Dragon Oath',[(4,'diamond_helmet',1),(13,'diamond',3),(22,'echo_shard',4)]),
}
SPAWNERS={(-35,-10,2):'minecraft:skeleton',(29,-23,11):'minecraft:magma_cube'}
TRIAL=(18,-23,3);VAULT=(31,-23,-8)

def ellipsoid(v,c,axes,m,inner=0):
    cx,cy,cz=c;rx,ry,rz=axes
    x=np.arange(cx-rx,cx+rx+1);y=np.arange(cy-ry,cy+ry+1);z=np.arange(cz-rz,cz+rz+1)
    d=((x[None,None,:]-cx)/rx)**2+((y[:,None,None]-cy)/ry)**2+((z[None,:,None]-cz)/rz)**2
    mask=(d<=1)&(d>=inner*inner)
    a=v.a[cy-ry-v.low:cy+ry-v.low+1,cz-rz+v.radius:cz+rz+v.radius+1,cx-rx+v.radius:cx+rx+v.radius+1]
    a[mask]=v.idx(m)

def tapered(v,a,b,r0,r1,mat,trim=None):
    """Continuous curved rib built of overlapping ellipsoid rings."""
    dist=max(abs(b[i]-a[i]) for i in range(3));assert dist
    for i in range(dist+1):
        t=i/dist;x,y,z=(round(a[j]+(b[j]-a[j])*t) for j in range(3));r=max(1,round(r0+(r1-r0)*t))
        ellipsoid(v,(x,y,z),(r,r,r),trim if trim and i%7==0 else mat)

def membrane(v,a,b,c,phase):
    # Rasterized three-dimensional triangular wing panel with articulated ribs.
    # Multiple trilinear samples remove diagonal holes without blocky flat disks.
    for i in range(85):
        f=i/84
        for j in range(85-i):
            g=j/84;h=1-f-g
            x,y,z=[round(f*a[k]+g*b[k]+h*c[k]) for k in range(3)]
            # Woven dragon-scale sail: staggered garnet/ruby plates with
            # fine bronze diagonal seams, rather than a flat two-colour sheet.
            material=RUBY if ((i//8+j//8+phase)%2)==0 else GARNET
            if ((i+j+phase*3)%18 in (0,1)) or ((i-j+phase*5)%18 in (0,1)):
                material=BRONZE
            if i%18 in (8,9) and j%18 in (8,9):
                material=EMBER
            if (i==0 or j==0 or i+j>=82):material=BRONZE
            v.box(x,y,z,x,y+1,z,material)

def dragon_oath():
    v=Voxels(radius=105,low=-27,high=107)
    # Main citadel is a low, broad hexagonal carved stone mantle, not a box.
    v.octagon(0,0,-26,-25,41,ONYX)
    v.octagon(0,0,-24,-14,41,SLATE,38);v.octagon(0,0,-24,-14,38,AIR)
    v.octagon(0,0,-13,-12,47,ONYX)
    v.octagon(0,0,-11,-2,47,DARK,44);v.octagon(0,0,-11,-2,44,AIR)
    v.octagon(0,0,-1,0,49,CUT);v.octagon(0,0,0,0,48,ONYX,45)
    mosaic(v,0,0,0,37,DARK,BRONZE)
    # Long procession to the creature's mouth, paired ash-lantern pylons.
    v.box(-11,-1,47,11,0,78,ONYX);v.box(-8,0,47,8,0,77,CUT)
    for z in range(49,77,5):
        v.box(-8,0,z,8,0,z,BRONZE)
        for x in (-10,10):pillar(v,x,z,1,11,ONYX,GOLD);v.set(x,12,z,LIGHT)
    for z in (50,67):
        arch(v,0,1,z,9,24,2,CUT,GOLD)
    # Wing buttresses and round outer sentry plazas.
    for side in (-1,1):
        cx=side*57
        v.disk(cx,0,-1,0,17,ONYX);v.disk(cx,0,0,0,16,CUT)
        v.box(min(cx,side*40),-1,-6,max(cx,side*40),0,6,ONYX)
        for k in range(10):
            ang=k*math.tau/10;xx=cx+round(14*math.cos(ang));zz=round(14*math.sin(ang))
            pillar(v,xx,zz,1,10,ONYX,BRONZE);v.set(xx,11,zz,LIGHT)
        v.octagon(cx,0,10,11,16,BRONZE,14)
        # Wing load traverses the six giant oblique piers rather than hovering.
        for z in (-18,0,18):
            tapered(v,(side*47,1,z),(side*37,35,z),4,3,ONYX,CUT)
            tapered(v,(side*37,35,z),(side*24,46,z),3,3,BRONZE)
    # Curved armored dragon body, horizontal orientation nose to +z.
    for z in range(-43,25):
        t=(z+43)/67;rx=round(12+15*math.sin(math.pi*t));ry=round(12+10*math.sin(math.pi*t))
        cy=33+round(4*math.sin(math.pi*t))
        for y in range(cy-ry,cy+ry+1):
            for x in range(-rx,rx+1):
                d=(x/rx)**2+((y-cy)/ry)**2
                if .72<d<=1.02:
                    material=ONYX if ((z//4+x//5)%3==0) else DARK
                    if (z%8==0 or abs(x)<1 and y>cy): material=BRONZE
                    if y>cy+ry-3 and z%6==0:material=GOLD
                    v.set(x,y,z,material)
                elif d<=.72:v.set(x,y,z,AIR)
    # Cathedral ribs of ivory and copper, internal side galleries and lit nave.
    for z in range(-35,24,9):
        for theta in range(0,181,4):
            a=theta*math.pi/180;x=round(20*math.cos(a));y=29+round(25*math.sin(a))
            v.box(x-1,y-1,z-1,x+1,y+1,z+1,BONE if theta%12 else BRONZE)
        for x in (-20,20):
            pillar(v,x,z,1,28,ONYX,CUT)
            v.set(x,29,z,LIGHT)
    v.box(-16,24,-42,16,24,28,SLATE)
    v.box(-4,24,-42,4,24,28,CUT)
    for z in range(-40,28,6):
        v.box(-4,24,z,4,24,z,BRONZE)
        for x in (-13,13):
            v.box(x-1,24,z-1,x+1,24,z+1,GOLD);v.set(x,25,z,LIGHT)
    # Furnished basilica galleries: archivists' desks, backed benches, and
    # alternating amber/ivory inlay frame a clear central nave route.
    for side in (-1,1):
        for z in (-32,-20,-8,4,16):
            # Tall carved side bays stay outside the four-block procession.
            x=side*14
            v.box(x,25,z-3,x,29,z+3,ONYX)
            v.box(x-side,26,z-2,x-side,28,z+2,BOOK)
            v.box(x-side*2,25,z-2,x-side*2,25,z+2,CUT)
            v.set(x-side*2,26,z,LIGHT)
            # Reading desks and paired seats make the galleries usable spaces.
            v.box(side*8,25,z-2,side*10,25,z+2,BRONZE)
            v.set(side*9,26,z,BOOK)
            for dz in (-2,2):
                v.box(side*11,25,z+dz,side*12,25,z+dz,ONYX)
                v.box(side*11,26,z+dz,side*12,26,z+dz,CUT)
            # Small inscribed floor medallions mark each bay without blocking it.
            v.box(side*6,25,z-1,side*6,25,z+1,GOLD)
            v.set(side*6,26,z,LIGHT)
    # Oath dais under the dragon's throat: layered plinth, kneeling rails and
    # paired candle pylons, distinct from the navigable center aisle.
    v.box(-7,25,18,7,25,22,ONYX)
    v.box(-5,26,18,5,27,22,CUT)
    v.box(-3,28,19,3,28,21,GOLD)
    for x in (-7,-5,5,7):
        pillar(v,x,20,1,29,ONYX,BRONZE)
        v.set(x,30,20,LIGHT)
    # Elaborate neck rises to a predatory hollow head and jaw.
    tapered(v,(0,42,18),(0,56,28),12,11,ONYX,BRONZE)
    tapered(v,(0,56,28),(0,64,39),11,9,DARK,BRONZE)
    ellipsoid(v,(0,64,47),(17,12,16),ONYX)
    ellipsoid(v,(0,61,59),(12,7,18),DARK)
    ellipsoid(v,(0,54,57),(11,4,17),ONYX)
    # Carve the actual open mouth and sky chamber; jaw and angular fangs.
    v.box(-8,55,49,8,59,76,AIR)
    v.box(-8,60,44,8,65,58,AIR)
    v.box(-6,45,25,6,63,46,AIR)
    v.box(-8,44,25,8,44,56,CUT)
    v.box(-6,45,46,6,52,55,AIR)
    for x in (-9,9):
        for z in (51,57,63,69):
            v.box(x-1,60,z-1,x+1,62,z+1,BONE);v.set(x,59,z,BONE)
            v.box(x-1,53,z-1,x+1,55,z+1,BONE)
    # Expressive eye sockets, bright pupils, layered cheek armor, curved horns.
    for side in (-1,1):
        for dy in range(-3,4):
            for dz in range(-5,6):
                if (dy/3)**2+(dz/5)**2<=1:
                    x=side*(15-abs(dy)//2)
                    v.set(x,66+dy,51+dz,EMBER if abs(dz)>1 else LIGHT)
                    v.set(x-side,66+dy,51+dz,GOLD)
        tapered(v,(side*11,71,38),(side*17,83,27),4,3,BONE,BRONZE)
        tapered(v,(side*17,83,27),(side*21,94,15),3,1,BONE)
        tapered(v,(side*11,62,38),(side*23,56,36),3,1,BRONZE)
        for z in (33,38,43,48):
            v.line((side*12,68,z),(side*17,62,z+1),BRONZE,1)
    # Spine plates and long sculpted curled tail wrapping the exterior.
    for z in range(-40,24,8):
        v.line((0,55,z),(0,66,z-4),BRONZE,1);v.set(0,67,z-4,LIGHT)
    v.line((0,47,-39),(0,56,-40),BRONZE,1)
    for side in (-1,1):v.line((side*12,65,41),(side*13,66,34),BRONZE,1)
    tail=[(0,39,-40),(-8,32,-55),(-23,23,-68),(-44,15,-75),(-65,8,-66),(-76,5,-45),(-70,4,-28)]
    for i,(a,b) in enumerate(zip(tail,tail[1:])):
        tapered(v,a,b,max(2,8-i),max(2,7-i),ONYX,BRONZE)
        if i<4:v.line((a[0],a[1]+6-i,a[2]),(a[0]-2,a[1]+13-i,a[2]-3),BONE,1)
    # Wings: two massive non-horizontal wing roofs, visible triangular sails
    # with six separate fingers and sculpted copper bones.
    for side in (-1,1):
        root=(side*17,48,9);elbow=(side*48,91,-2);tip=(side*91,65,-42)
        fingers=[(side*85,50,-65),(side*70,40,-71),(side*51,33,-57),(side*32,36,-32),(side*20,42,-19)]
        points=[tip,*fingers,root]
        for j,(a,b) in enumerate(zip(points,points[1:])):
            membrane(v,elbow,a,b,j)
        tapered(v,root,elbow,6,4,ONYX,BRONZE);tapered(v,elbow,tip,4,2,BRONZE,GOLD)
        for j,p in enumerate(fingers):
            tapered(v,elbow,p,3,1,BRONZE,BONE)
            if j<len(fingers)-1:tapered(v,p,fingers[j+1],2,1,ONYX)
        ellipsoid(v,elbow,(5,5,5),GOLD)
        for j,p in enumerate(fingers[:-1]):v.set(p[0],p[1]+2,p[2],LIGHT)
    # Ground cathedral procession and grand staircase to spine.
    for x in (-30,30):
        for z in (-28,-7,14,35):
            pillar(v,x,z,1,23,ONYX,CUT);v.set(x,24,z,LIGHT)
    supported_stair(v,-6,36,-6,5,0,24,5,CUT)
    v.box(-8,24,3,8,24,9,CUT);v.box(-8,25,3,8,28,9,AIR)
    # Upper route climbs from spine to chamber in the neck; separate bridges.
    supported_stair(v,6,2,6,25,24,44,3,CUT)
    v.box(-6,44,24,7,44,48,CUT);v.box(-6,45,24,7,48,48,AIR)
    # Lower archive / armory, secret lower floor via a dogleg behind screen.
    for x in (-35,35):
        for z in (-26,-12,2,16):
            pillar(v,x,z,-11,-2,CUT,BRONZE);v.set(x,-3,z,LIGHT)
    v.box(-43,-11,-30,43,-11,28,SLATE)
    v.box(-6,-11,-30,6,-11,28,IVORY)
    for z in (-25,-15,-5,5,15,25):v.box(-6,-11,z,6,-11,z,BRONZE)
    for sx in (-1,1):
        for z in (-24,-10,8,22):
            v.box(sx*41-1,-10,z-3,sx*41+1,-4,z+3,BOOK if sx<0 else ONYX)
            arch(v,sx*27,-10,z,4,8,1,CUT,BRONZE)
    supported_stair(v,22,32,22,16,0,-11,3,CUT)
    v.box(20,-11,13,24,-11,17,CUT);v.box(20,-10,13,24,-6,18,AIR)
    # Two-part lower dungeon: vaulted memorial, bend into arena plus keyed alcove.
    v.box(-37,-24,-30,37,-24,31,SLATE)
    for x in (-28,28):
        for z in (-25,-8,9,24):
            pillar(v,x,z,-23,-14,CUT,BRONZE);v.set(x,-15,z,LIGHT)
    for z in (-20,-4,12,27):
        arch(v,0,-23,z,9,10,1,CUT,BRONZE)
    v.box(-8,-24,-27,8,-24,27,CUT)
    v.box(-5,-24,-19,5,-24,19,BRONZE)
    v.disk(20,5,-24,-24,14,ONYX);v.disk(20,5,-24,-24,13,CUT,11)
    v.disk(20,5,-24,-24,7,BRONZE,6)
    # Arena seats, split entry and a separate carved key vault.
    for z in (16,-6):
        v.box(10,-23,z,29,-22,z,ONYX);v.box(14,-23,z,18,-22,z,AIR)
    v.box(24,-23,-23,36,-15,-12,ONYX);v.box(26,-23,-21,34,-16,-14,AIR)
    v.box(28,-23,-14,31,-19,-12,AIR)
    # Secret narrow screen room at left; entrance hidden behind two bends.
    v.box(-33,-23,4,-18,-15,19,ONYX);v.box(-31,-23,6,-20,-16,17,AIR)
    v.box(-20,-23,13,-17,-19,15,AIR);v.box(-17,-23,13,-13,-19,13,AIR)
    v.box(-31,-24,6,-20,-24,17,IVORY)
    v.box(-28,-23,7,-24,-21,8,CUT);v.set(-26,-20,7,LIGHT)
    supported_stair(v,-12,-12,-12,4,-11,-24,3,CUT)
    v.box(-14,-24,3,-10,-24,7,CUT);v.box(-14,-23,3,-10,-19,7,AIR)
    # Four corner gatehouses articulate the lower palace silhouette. Their
    # recessed terraces, ruby windows and carved basalt spires are load-bearing.
    for sx in (-1,1):
        for sz in (-1,1):
            cx,cz=sx*33,sz*30
            v.octagon(cx,cz,0,1,8,ONYX)
            v.octagon(cx,cz,2,17,7,ONYX,5);v.octagon(cx,cz,2,17,5,AIR)
            for y in (4,10,16):v.octagon(cx,cz,y,y,8,BRONZE,7)
            for z in (cz-7,cz+7):
                for x in range(cx-2,cx+3):
                    v.box(x,8,z,x,13,z,RUBY if (x+z)%2 else EMBER)
                arch(v,cx,2,z,3,7,1,CUT,BRONZE)
            for x in (cx-7,cx+7):
                v.box(x,9,cz-2,x,13,cz+2,RUBY)
                for z in (cz-4,cz+4):v.box(x-1,2,z-1,x+1,19,z+1,CUT)
            v.octagon(cx,cz,18,19,9,CUT,6)
            for y in range(20,34):
                rr=max(1,8-(y-20)//2)
                v.octagon(cx,cz,y,y,rr,ONYX if y%3 else BRONZE,max(0,rr-2))
            finial(v,cx,cz,34,GOLD)
            # Ground lanes through each gatehouse, no blind sealed door.
            v.box(cx-2,2,cz-8,cx+2,5,cz+8,AIR)
            # Outward wing wall panels join adjacent columns with arches.
            if sz==1:
                for z in (13,24):
                    x=sx*29;v.box(x,1,z-1,x,14,z+1,ONYX)
                    v.box(x,6,z-1,x,11,z+1,RUBY)
                    v.box(x-1,15,z-2,x+1,16,z+2,BRONZE)
    # Continuous sculptural floor border and alternating light reliefs.
    for x in (-17,17):
        for z in range(-39,38):
            v.set(x,0,z,BRONZE if z%3 else GOLD)
            if z%7==0:v.set(x,1,z,LIGHT)
    for sx in (-1,1):
        for z in range(42,76,3):
            v.set(sx*9,1,z,ONYX);v.set(sx*9,2,z,BRONZE)
    # The upper mouth is a true accessible guard chamber, with a final stair
    # ascending under the sculpted muzzle into the jaw floor.
    supported_stair(v,0,37,0,51,44,54,3,BRONZE)
    v.box(-5,54,52,5,54,67,CUT);v.box(-5,55,52,5,58,67,AIR)
    v.box(-2,54,60,2,54,65,GOLD)
    for x in (-5,5):
        for z in (56,63):v.set(x,55,z,LIGHT)
    # Finalize the four exact stair corridors after all floor/roof shells.
    # Landings attach to endpoints, never overwrite the graded approach.
    supported_stair(v,-6,36,-6,5,0,24,5,CUT)
    v.box(-8,24,1,-4,24,4,CUT);v.box(-8,25,1,-4,28,4,AIR)
    v.box(-8,0,37,-4,0,39,CUT);v.box(-8,1,37,-4,4,39,AIR)
    supported_stair(v,6,2,6,25,24,44,3,CUT)
    v.box(5,24,-1,7,24,1,CUT);v.box(5,25,-1,7,28,1,AIR)
    v.box(-6,44,26,7,44,30,CUT);v.box(-6,45,26,7,48,30,AIR)
    supported_stair(v,22,32,22,16,0,-11,3,CUT)
    v.box(21,0,33,23,0,35,CUT);v.box(21,1,33,23,4,35,AIR)
    v.box(21,-11,13,23,-11,15,CUT);v.box(21,-10,13,23,-7,15,AIR)
    supported_stair(v,-12,-12,-12,4,-11,-24,3,CUT)
    v.box(-13,-11,-15,-11,-11,-13,CUT);v.box(-13,-10,-15,-11,-7,-13,AIR)
    v.box(-13,-24,5,-11,-24,7,CUT);v.box(-13,-23,5,-11,-20,7,AIR)
    for pos in CHESTS:v.set(*pos,'chest')
    for pos in SPAWNERS:v.set(*pos,'mob_spawner')
    v.set(*TRIAL,'trial_spawner');v.set(*VAULT,'vault')
    # Goals adjacent to contents, never standing inside a chest.
    for name,p in [('entry',(0,1,76)),('procession',(0,1,56)),('left_plaza',(-57,1,0)),('right_plaza',(57,1,0)),('central_nave',(0,1,0)),
        ('left_ash_relic',(-31,1,7)),('spine_lower',(-6,25,3)),('spine_relic',(0,25,-35)),('neck_chamber',(4,45,39)),('dragon_mouth',(0,55,57)),('oath_relic',(0,55,62)),
        ('archive_landing',(22,-10,15)),('archive',(-38,-10,-19)),('buried_wyrm',(38,-10,-19)),('guardian',(-35,-10,3)),
        ('lower_landing',(-12,-23,5)),('memorial',(-5,-23,1)),('hidden_scale',(-25,-23,11)),('lower_guardian',(29,-23,12)),('trial',(18,-23,4)),('vault',(31,-23,-7)),('egg_relic',(29,-23,-16))]:
        v.goal(name,*p)
    return v
