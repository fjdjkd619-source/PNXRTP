"""Violet Geode Mountain Academy: a hollow crystalline mountain academy,
giant cut amethyst spires, actual stacked magical halls and secret library."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_violet_geode_mountain_academy'
CHESTS={
 (-26,1,-7):('The geode lapidary stock',[(4,'amethyst_shard',4),(13,'iron_ingot',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The crystal cartographer notes',[(4,'paper',5),(13,'emerald',3),(22,'spyglass',1)]),
 (0,15,-18):('The high geode faculty seal',[(4,'book',3),(13,'amethyst_shard',4),(22,'enchanted_book',1)]),
 (5,-7,-13):('The hidden arcane geode',[(4,'echo_shard',2),(13,'gold_ingot',3),(22,'enchanted_book',1)])
}
def violet_geode_mountain_academy():
    v=Voxels(radius=65,low=-12,high=87)
    # Broad underground geode shell, three exposed neighboring prisms
    # shape the skyline rather than a uniform tower roof.
    for cx,cz,r,high,phase in ((-27,-7,19,33,.6),(0,-14,24,52,2.4),(27,-7,20,37,4.2)):
        for y in range(-4,high+1):
            t=(y+4)/(high+4);rr=max(5,round(r*(1-.65*t)))
            xx=cx+round(2*math.sin(phase+t*4));zz=cz+round(2*math.cos(phase+t*5))
            v.octagon(xx,zz,y,y,rr,SLATE if y%5 else BASALT)
        # jagged faceted amethyst growths rooted into natural shell
    for cx,cz,r,top,dx,dz in ((-31,-9,10,57,-4,2),(0,-18,12,76,3,-4),(29,-12,9,65,4,0),(-13,-20,7,60,-2,-2),(15,-25,7,62,2,2)):
        start=18
        for y in range(start,top+1):
            t=(y-start)/(top-start);rr=max(1,round(r*(1-t)**.7))
            x=cx+round(dx*t);z=cz+round(dz*t)
            v.octagon(x,z,y,y,rr,AMETHYST)
            if rr>3:
                v.octagon(x,z,y,y,rr,WHITE if y%5==0 else AMETHYST,rr-1)
                v.box(x-1,y,z-rr,x+1,y,z-rr,PURPLE)
    # Carved classrooms at ground level, center high faculty gallery,
    # large entry with crystalline ribs.
    v.box(-43,0,-18,43,0,15,CUT);v.box(-6,0,14,6,0,32,CUT)
    v.box(-37,1,-17,-17,13,9,AIR);v.box(17,1,-17,37,13,9,AIR)
    v.box(-14,1,-28,14,24,8,AIR)
    for cx in (-27,0,27):
        for x in (cx-9,cx+9):
            pillar(v,x,10,1,16,COLUMN,TEAL)
            v.box(x-2,15,8,x+2,16,12,WHITE)
            v.box(x-1,17,9,x+1,19,11,AMETHYST)
        arch(v,cx,1,12,7,14,3,IVORY,GOLD);v.box(cx-4,1,9,cx+4,7,17,AIR)
        v.box(cx-11,19,8,cx+11,20,14,CUT)
    # Huge crystal-front stained mosaic lunette on central chamber.
    for x in range(-12,13):
        for dy in range(-9,10):
            d=(x/12)**2+(dy/9)**2
            if d<=1:
                v.box(x,30+dy,8,x,30+dy,10,PURPLE if d<.78 else IVORY)
                if (abs(x)%5==0 or abs(dy)%5==0) and d<.78:v.set(x,30+dy,11,AMETHYST)
    v.box(-2,20,8,2,22,10,CUT)
    # Giant exposed mineral seams and buttress crystals frame the portal
    # complex. Lighter carved rails stand away from the raw dark rock.
    for side in (-1,1):
        for i in range(12):
            x=side*(15+i);y=20+i*2;z=8-round(i*.45)
            v.box(x-1,y,z-1,x+1,y+1,z+1,AMETHYST)
            if i%3==0:v.set(x,y+1,z+2,IVORY)
        for x in (side*18,side*35):
            pillar(v,x,13,1,18,COLUMN,TEAL)
            v.box(x-2,19,11,x+2,20,15,IVORY)
    # West and east classroom furnishings, specialized lapidary benches
    # and atlas shelves plus ceremonial specimen displays.
    for side in (-1,1):
        cx=side*27
        for z in (-13,-5,4):
            v.box(cx-5,1,z-1,cx-2,1,z+1,WOOD);v.set(cx-3,2,z,AMETHYST if side<0 else BOOK)
            v.box(cx+5,1,z-1,cx+7,5,z+1,BOOK);v.set(cx+6,6,z,LIGHT)
    # Elevated faculty library with real staircase and broad central gallery.
    v.box(-14,14,-28,14,14,8,CUT);v.box(-14,15,-27,14,24,7,AIR)
    supported_stair(v,-12,7,-12,-12,0,14,3,IVORY)
    for x in (-10,10):
        for z in (-23,-14,-5):
            v.box(x-1,15,z-1,x+1,19,z+1,BOOK);v.set(x,20,z,AMETHYST)
    v.box(-4,15,-22,4,15,-19,WOOD);v.set(0,16,-20,GOLD)
    v.box(-8,14,7,8,14,12,CUT)
    for x in range(-7,8,3):v.set(x,15,12,GOLD)
    # Below the hollow core, a concealed dry crystal vault.
    v.box(-12,-9,-22,12,-1,-5,DARK);v.box(-11,-7,-21,11,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    # Courtyard mineral gardens, organic crystal shards anchored on base.
    for x,z in ((-32,18),(-17,25),(17,25),(32,18)):
        v.octagon(x,z,0,0,5,CUT);v.disk(x,z,1,1,4,WHITE)
        for dx,dz in ((-1,-1),(1,1),(0,0)):
            v.column(x+dx,z+dz,2,5+abs(dx),AMETHYST)
    v.box(-31,0,15,31,0,20,CUT);v.box(-31,1,15,31,4,20,AIR)
    for cx in(-27,27):v.box(cx-4,0,8,cx+4,0,20,CUT);v.box(cx-4,1,8,cx+4,7,20,AIR)
    for side in (-1,1):v.box(side*17-2,0,18,side*17+2,0,25,CUT)
    v.goal('academy road',0,1,30);v.goal('lapidary classroom',-26,1,-4);v.goal('cartography classroom',26,1,-4);v.goal('faculty gallery',0,15,-15);v.goal('secret crystal vault',0,-7,-11)
    # Two inhabited upper cliff guilds, cut into the violet mountain.
    # Their whole load-bearing benches and connecting sky galleries
    # are explicit. West lapidary hall and east geomancy observatory
    # have deliberately different silhouettes and furnishings.
    v.box(-39,12,-16,-15,14,2,SLATE)
    v.box(-37,15,-14,-18,25,0,AIR)
    v.box(-38,14,-15,-17,14,1,CUT)
    v.box(-38,15,1,-17,24,2,CUT)
    for x in (-34,-28,-22):
        pillar(v,x,2,15,24,COLUMN,AMETHYST)
        v.box(x-1,18,3,x+1,22,3,PURPLE)
        v.box(x-2,17,3,x+2,17,4,IVORY)
        v.box(x-2,23,3,x+2,24,4,CUT)
    for x in range(-39,-15):
        y=25+round(7*(1-abs(x+27)/12))
        v.box(x,y-2,0,x,y,3,SLATE)
        if x%4==0:v.box(x,y+1,1,x,y+1,3,AMETHYST)
    v.box(-35,15,-12,-30,15,-10,WOOD);v.set(-32,16,-11,AMETHYST)
    v.box(-35,15,-3,-33,19,-2,BOOK)
    v.box(-23,15,-12,-20,16,-10,CUT);v.set(-21,17,-11,GOLD)
    v.box(-21,14,-8,-11,14,-5,CUT);v.box(-21,15,-8,-11,17,-5,AIR)
    # The east school has a curved projecting glazed observatory, with
    # radial supports and a visible mineral analysis table.
    v.box(15,12,-17,39,14,3,SLATE)
    v.octagon(28,-6,14,14,10,CUT)
    v.octagon(28,-6,15,25,10,IVORY,8)
    v.octagon(28,-6,15,24,8,AIR)
    v.box(17,15,-9,20,19,-4,AIR)
    for x,z in circle_points(28,-6,10)[::4]:
        pillar(v,x,z,15,25,COLUMN,TEAL)
        v.box(x,18,z,x,22,z,CYAN)
        v.box(x-1,17,z-1,x+1,17,z+1,CUT)
        v.box(x-1,23,z-1,x+1,24,z+1,AMETHYST)
    for y in range(26,39):
        r=max(1,10-(y-26)//2);v.octagon(28,-6,y-1,y,r,AMETHYST,max(0,r-2))
    finial(v,28,-6,39,GOLD)
    v.box(25,15,-11,31,15,-9,WOOD);v.set(28,16,-10,LIGHT)
    v.box(31,15,-4,33,18,-2,BOOK)
    v.box(13,14,-8,22,14,-5,CUT);v.box(13,15,-8,22,17,-5,AIR)
    # Higher faculty floor inside central crystalline mountain, reachable
    # by its own stair and actual space behind a high facade window.
    v.box(-12,25,-20,12,25,3,SLATE);v.box(-11,26,-19,11,34,2,AIR)
    for x in (-10,10):
        for z in (-18,-8,1):pillar(v,x,z,26,34,COLUMN,AMETHYST)
    for x in (-7,0,7):
        v.box(x-1,29,3,x+1,32,4,PURPLE)
        v.box(x-2,28,4,x+2,28,5,IVORY)
        v.box(x-2,33,4,x+2,34,5,CUT)
    v.box(-10,26,-15,-8,30,-12,BOOK);v.box(7,26,-15,10,26,-12,WOOD);v.set(8,27,-13,AMETHYST)
    supported_stair(v,7,3,7,-8,14,25,3,CUT)
    v.box(6,25,-9,8,25,-8,CUT);v.box(6,26,-9,8,28,-8,AIR)
    supported_stair(v,7,3,7,-8,14,25,3,CUT)
    for x in (-7,0,7):v.box(x,25,3,x,28,3,COLUMN)
    supported_stair(v,-12,7,-12,-12,0,14,3,IVORY)
    v.box(-13,14,-13,-11,14,-12,CUT);v.box(-13,15,-13,-11,17,-12,AIR)
    supported_stair(v,-12,7,-12,-12,0,14,3,IVORY)
    v.goal('West upper lapidary workshop',-27,15,-6)
    v.goal('East upper geomancy observatory',28,15,-6)
    v.goal('High faculty crystal lecture chamber',0,26,-5)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
