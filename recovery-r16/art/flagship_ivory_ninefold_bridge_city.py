from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_ivory_ninefold_bridge_city'
CHESTS={(-28,1,18):('West Canal Merchant Chest',[]),(28,1,18):('East Bridge Architect Chest',[]),(-28,1,-18):('Northern Scholar Chest',[]),(28,1,-18):('Northern Harbor Guard Chest',[]),(0,17,-4):('High Ninefold Council Chest',[]),(-28,9,-18):('Upper Mapmaker Chest',[]),(0,-11,6):('Secret Canal Survey Chest',[]),(0,-23,14):('Ivory City Treasury',[])}
SPAWNERS={}
def ivory_ninefold_bridge_city():
    v=Voxels(radius=72,low=-35,high=69)
    blue='blue_terracotta';azure='blue_stained_glass';white='white_terracotta';jade='oxidized_copper';dark='polished_deepslate'
    # Four waterfront quarters separated by orthogonal canal arms, central island and irregular bank shoulders.
    for cx,cz,r in ((-28,-18,20),(28,-18,20),(-28,18,21),(28,18,21),(0,0,17),(-17,32,12),(18,-31,13)):
        v.disk(cx,cz,-4,0,r,DARK);v.disk(cx,cz,0,0,r,CUT)
    v.box(-46,-3,-35,46,-1,35,STONE);v.box(-46,0,-35,46,0,35,CUT)
    # Canal arms physically contain the entire water row; central island is dry, all shore rings are solid.
    for z0,z1 in ((-34,-13),(13,34)):
        v.box(-6,-1,z0,6,-1,z1,PRISM);v.box(-5,0,z0,5,0,z1,WATER)
        v.box(-6,0,z0,-6,0,z1,IVORY);v.box(6,0,z0,6,0,z1,IVORY)
    for x0,x1 in ((-45,-13),(13,45)):
        v.box(x0,-1,-6,x1,-1,6,PRISM);v.box(x0,0,-5,x1,0,5,WATER)
        v.box(x0,0,-6,x1,0,-6,IVORY);v.box(x0,0,6,x1,0,6,IVORY)
    # Four cardinal dry bridge plazas plus four smaller cross-canals, and one central elevated council approach.
    # Eight distinct rows of actual graded crossing treads, two orthogonal directions.
    for zz,lev in ((-28,3),(-22,3),(-17,2),(17,2),(28,3)):
        for x in range(-9,10):
            y=min(lev,max(0,9-abs(x)))
            v.box(x,y-1,zz-1,x,y,zz+1,CUT);v.box(x,y+1,zz-1,x,y+3,zz+1,AIR)
            for z in (zz-2,zz+2):
                v.box(x,y-1,z,x,y,z,IVORY);v.set(x,y+1,z,COLUMN if x%3 else COPPER)
        for x in (-7,7):v.box(x-1,1,zz-3,x+1,2,zz+3,STONE)
    for xx,lev in ((-36,3),(-19,2),(19,2),(36,3)):
        for z in range(-9,10):
            y=min(lev,max(0,9-abs(z)))
            v.box(xx-1,y-1,z,xx+1,y,z,CUT);v.box(xx-1,y+1,z,xx+1,y+3,z,AIR)
            for x in (xx-2,xx+2):
                v.box(x,y-1,z,x,y,z,IVORY);v.set(x,y+1,z,COLUMN if z%3 else jade)
        for z in (-7,7):v.box(xx-3,1,z-1,xx+3,2,z+1,STONE)
    # Four architectural districts: distinct massing, corner pinnacles, deep blue-glazed side bays, arched porticoes.
    for ind,(cx,cz,w,d,h) in enumerate(((-28,18,10,9,13),(28,18,9,10,16),(-28,-18,11,8,15),(28,-18,8,11,12))):
        v.box(cx-w,1,cz-d,cx+w,h,cz+d,white);v.box(cx-w+1,1,cz-d+1,cx+w-1,h-1,cz+d-1,AIR)
        v.box(cx-3,1,cz+d,cx+3,7,cz+d+1,AIR);v.box(cx-3,1,cz-d-1,cx+3,7,cz-d,AIR)
        for side in (-1,1):
            x=cx+side*w
            for z in range(cz-d+3,cz+d-1,6):
                pillar(v,x+side,z,1,h,COLUMN,PRISM)
                v.box(x+side,4,z-1,x+side,h-3,z+1,azure)
                v.box(x+side*2,3,z-2,x+side*2,3,z+2,PRISM)
                v.box(x+side*2,h-2,z-2,x+side*2,h-2,z+2,CUT)
                v.box(x+side,h-1,z-1,x+side*2,h,z+1,blue);v.set(x+side*2,h+1,z,GOLD)
            z=cz+side*d
            for x in (cx-w+3,cx,cx+w-3):
                arch(v,x,1,z,2,8,2,IVORY,PRISM)
                pillar(v,x,z+side,1,h,COLUMN,blue)
                v.box(x-1,h,z+side,x+1,h+1,z+side,PRISM);v.set(x,h+2,z+side,LIGHT)
        if ind%2==0:
            for z in range(cz-d-1,cz+d+2):
                yy=h+1+round(8*(1-abs(z-cz)/(d+1)))
                v.box(cx-w-1,yy-1,z,cx+w+1,yy,z,blue if z%3 else jade)
                if z%4==0:v.box(cx-w-2,yy,z,cx+w+2,yy+1,z,PRISM)
        else:
            for k in range(7):v.box(cx-w-1+k,h+1+k,cz-d-1+k,cx+w+1-k,h+1+k,cz+d+1-k,blue if k%2 else jade)
        for x in (cx-w+2,cx+w-2):
            for z in (cz-d+1,cz+d-1):
                v.column(x,z,h,h+5,COLUMN);v.box(x-1,h+4,z-1,x+1,h+5,z+1,blue);v.set(x,h+6,z,GOLD)
        for x in (cx-w+4,cx+w-4):
            v.box(x-2,1,cz-4,x+2,1,cz-2,WOOD);v.set(x,2,cz-3,LIGHT);v.box(x,1,cz+3,x,5,cz+5,BOOK)
        # One distinct side arcade porch per neighborhood, nonuniform heights.
        sx=1 if cx<0 else -1;ax=cx+sx*(w+4)
        v.box(ax-4,0,cz-4,ax+4,0,cz+4,CUT)
        for x in (ax-3,ax+3):
            for z in (cz-3,cz+3):pillar(v,x,z,1,7+ind,COLUMN,PRISM)
        for k in range(4):v.box(ax-4+k,8+ind+k,cz-5+k,ax+4-k,8+ind+k,cz+5-k,jade if k%2 else blue)
        v.box(ax-1,1,cz-1,ax+1,1,cz+1,WOOD);v.set(ax,2,cz,LANTERN)
    # Sculpted waterfront corner lantern towers and distinct garden lodges break the uniform outline.
    for i,(cx,cz,h) in enumerate(((-41,-29,24),(41,-29,19),(-41,29,18),(41,29,26))):
        v.disk(cx,cz,-2,0,4,MOSS);v.octagon(cx,cz,1,h,3,white,2)
        for t in (0,90,180,270):
            a=math.radians(t);x=cx+round(3*math.cos(a));z=cz+round(3*math.sin(a))
            pillar(v,x,z,1,h,COLUMN,PRISM)
            for y in range(5,h-3,6):
                v.box(x-1,y,z-1,x+1,y+2,z+1,azure);v.box(x-1,y+3,z-1,x+1,y+3,z+1,CUT)
        v.octagon(cx,cz,h,h,4,PRISM)
        for k in range(5):v.octagon(cx,cz,h+k+1,h+k+1,max(1,4-k),jade if i%2 else blue)
        v.column(cx,cz,h+4,h+7,COLUMN);v.set(cx,h+8,cz,GOLD)
        x=cx-3 if cx>0 else cx+3
        v.disk(x,cz,0,0,2,GARDEN);v.column(x,cz,1,6,LOG);v.disk(x,cz,6,7,2,LEAF2);v.set(x,8,cz,LANTERN)
    # Central island civic keep and two unequal high blue spires, open deep pointed gate.
    v.box(-12,1,-12,12,25,12,white);v.box(-10,1,-10,10,24,10,AIR)
    v.box(-4,1,12,4,10,14,AIR);v.box(-4,1,-14,4,10,-12,AIR)
    for z in (-14,-12,12,14):arch(v,0,1,z,5,13,2,IVORY,PRISM)
    for side in (-1,1):
        for z in (-8,-2,4,9):
            x=side*12
            pillar(v,x+side,z,1,25,COLUMN,blue)
            v.box(x+side,6,z-1,x+side,19,z+1,azure)
            v.box(x+side*2,4,z-2,x+side*2,5,z+2,PRISM)
            v.box(x+side*2,20,z-2,x+side*2,21,z+2,CUT)
            v.line((x+side*3,3,z),(x+side*3,10,z),PRISM,1);v.line((x+side*3,10,z),(x,24,z),IVORY,1)
    for cx,h in ((-10,52),(10,46)):
        v.octagon(cx,-10,1,h,6,white,4);v.octagon(cx,-10,1,h-1,4,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(6*math.cos(a));z=-10+round(6*math.sin(a))
            pillar(v,x,z,1,h,COLUMN,PRISM)
            for y in range(10,h-4,9):
                v.box(x-1,y,z-1,x+1,y+4,z+1,azure);v.box(x-2,y+5,z-2,x+2,y+5,z+2,CUT)
        v.octagon(cx,-10,h,h,7,PRISM)
        for k in range(10):
            rr=max(1,6-k//2);v.octagon(cx,-10,h+k+1,h+k+1,rr,blue,max(1,rr-2))
        v.column(cx,-10,h,h+12,COLUMN);v.set(cx,h+13,-10,GOLD)
    for x in range(-13,14):
        yy=26+round(10*(1-abs(x)/13))
        v.box(x,yy-1,-13,x,yy,13,blue if x%3 else jade)
    # Deep rose glazing in council front gable, functional upper balcony and high approach bridge.
    for x in range(-7,8):
        for y in range(13,28):
            d=x*x+(y-20)**2
            if d<=49:
                v.box(x,y,13,x,y,14,azure if d<36 else PRISM)
                if d>=36 or x==0 or y==20 or abs(x)==abs(y-20):v.set(x,y,15,IVORY)
    v.box(-9,16,-7,9,16,8,CUT);v.box(-9,17,-7,9,23,8,AIR)
    for x in (-6,0,6):
        v.box(x-2,17,-5,x+2,17,-3,WOOD);v.set(x,18,-4,LIGHT)
        v.box(x,17,3,x,20,5,BOOK)
    supported_stair(v,0,25,0,9,0,16,3,CUT)
    v.box(-1,16,7,1,16,9,CUT);v.box(-1,17,7,1,20,9,AIR)
    # Independent northwestern mapmaker second storey.
    v.box(-35,8,-23,-22,8,-14,CUT);v.box(-35,9,-23,-22,12,-14,AIR)
    v.box(-25,9,-21,-23,9,-19,WOOD);v.set(-24,10,-20,LIGHT)
    supported_stair(v,-34,-10,-34,-18,0,8,1,CUT)
    v.box(-34,8,-18,-32,8,-17,CUT);v.box(-34,9,-18,-32,11,-17,AIR)
    supported_stair(v,-34,-10,-34,-18,0,8,1,CUT)
    # Canal surveys and safe dry buried treasury, real separate descending routes.
    v.box(-27,-13,-10,27,-1,24,DARK);v.box(-25,-11,-8,25,-2,22,AIR);v.box(-25,-12,-8,25,-12,22,CUT)
    supported_stair(v,7,18,7,6,0,-12,3,CUT)
    for x in (-21,-13,13,21):
        for z in (-4,6,16):pillar(v,x,z,-11,-2,COLUMN,PRISM);v.box(x-1,-11,z-1,x+1,-10,z+1,BOOK);v.set(x,-9,z,LIGHT)
    v.box(-22,-25,-2,22,-13,24,SLATE);v.box(-20,-23,0,20,-14,22,AIR);v.box(-20,-24,0,20,-24,22,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    for x in (-16,-10,10,16):
        for z in (4,16):pillar(v,x,z,-23,-14,COLUMN,AMETHYST);v.box(x-1,-23,z-1,x+1,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.box(-3,-23,18,3,-22,20,PRISM);v.set(0,-21,19,GOLD)
    # Dry island edge paths, ensure lower water lining even under bridges.
    v.box(2,0,9,4,0,25,CUT);v.box(2,1,9,4,3,25,AIR);v.box(0,0,25,4,0,26,CUT);v.box(1,1,25,4,3,26,AIR)
    # Processional plazas at bridge landings; these replace water only with solid floor.
    for cx,cz in ((-28,18),(28,18),(-28,-18),(28,-18)):
        v.box(cx-2,0,cz-12,cx+2,0,cz+12,CUT);v.box(cx-2,1,cz-11,cx+2,3,cz+11,AIR)
    # Continuous dry quays and plaza connectors to all nine authored raised canal bridges.
    v.box(-28,0,25,28,0,26,CUT);v.box(-28,1,25,28,3,26,AIR)
    for side in (-1,1):
        x=side*28
        v.box(x-1,0,9,x+1,0,25,CUT);v.box(x-1,1,9,x+1,3,25,AIR)
        v.box(x-1,0,-25,x+1,0,-9,CUT);v.box(x-1,1,-25,x+1,3,-9,AIR)
        for z in (-9,9):
            v.box(side*19,0,z-1,side*28,0,z+1,CUT);v.box(side*19,1,z-1,side*28,3,z+1,AIR)
        v.box(side*9,0,-23,side*28,0,-21,CUT);v.box(side*9,1,-23,side*28,3,-21,AIR)
    v.box(5,0,18,8,0,25,CUT);v.box(5,1,18,8,3,25,AIR)
    supported_stair(v,7,18,7,6,0,-12,3,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    v.box(-9,-24,12,-7,-24,14,CUT);v.box(-9,-23,12,-7,-20,14,AIR)
    for z in (-26,-10):v.box(27,4,z,27,6,z,AIR)
    for x in (-6,6):v.column(x,26,1,4,PRISM)
    v.box(6,0,15,6,0,17,IVORY)
    # Nine crossings receive individually readable stone arch ribs and
    # carved archivolts ABOVE their side rails. No water cell is filled
    # and the original grade/headroom and route goals stay exact.
    for zz,lev in ((-28,3),(-22,3),(-17,2),(17,2),(28,3)):
        for sg in (-1,1):
            z=zz+sg*2
            for x in range(-7,8):
                y=lev+2+round(4*(1-abs(x)/7))
                v.box(x,y-1,z,x,y,z,IVORY)
                if x%3==0:v.set(x,y+1,z,PRISM)
            for x in (-7,7):
                v.column(x,z,1,lev+3,COLUMN)
                v.box(x-1,lev+3,z,x+1,lev+3,z,PRISM)
    for xx,lev in ((-36,3),(-19,2),(19,2),(36,3)):
        for sg in (-1,1):
            x=xx+sg*2
            for z in range(-7,8):
                y=lev+2+round(4*(1-abs(z)/7))
                v.box(x,y-1,z,x,y,z,IVORY)
                if z%3==0:v.set(x,y+1,z,PRISM)
            for z in (-7,7):
                v.column(x,z,1,lev+3,COLUMN);v.box(x,lev+3,z-1,x,lev+3,z+1,PRISM)
    # South-west waterfront gallery has a distinctive crescent-shaped rear
    # arcade and an occupied raised merchant archive; north-east becomes a
    # narrow asymmetrical waterside watch lodge, not another square keep.
    v.box(-26,0,29,-12,0,38,CUT);v.box(-26,-2,31,-12,-1,38,SLATE)
    v.box(-24,1,34,-14,8,39,white);v.box(-23,1,35,-15,7,38,AIR)
    v.box(-21,1,34,-18,4,34,AIR)
    for x in (-24,-19,-14):
        pillar(v,x,39,1,9,COLUMN,PRISM);v.box(x-1,8,39,x+1,9,40,IVORY)
    for x in (-22,-16):v.box(x-1,4,39,x+1,6,39,azure)
    for x in range(-25,-12):
        y=10+round(6*(1-abs(x+19)/6));v.box(x,y-2,33,x,y,40,jade)
    v.box(-23,1,37,-21,1,38,BOOK);v.box(-17,1,36,-15,1,38,WOOD);v.set(-16,2,37,LANTERN)
    v.box(-25,7,31,-13,7,34,IVORY)
    for x in (-24,-19,-14):
        pillar(v,x,31,1,6,COLUMN,blue);v.box(x-1,6,30,x+1,7,32,CUT)
    v.box(-24,8,31,-14,10,32,AIR)
    supported_stair(v,-26,24,-26,31,0,7,1,CUT)
    v.box(-26,7,30,-23,7,32,CUT);v.box(-26,8,30,-23,10,32,AIR)
    supported_stair(v,-26,24,-26,31,0,7,1,CUT)
    v.box(-21,0,25,-18,0,35,CUT);v.box(-21,1,25,-18,3,35,AIR)
    v.box(12,0,-38,24,0,-30,CUT);v.box(12,-2,-37,24,-1,-31,SLATE)
    v.box(13,1,-37,23,11,-31,white);v.box(14,1,-36,22,10,-32,AIR)
    v.box(18,1,-31,20,4,-31,AIR)
    for z in (-36,-32):
        pillar(v,13,z,1,11,COLUMN,PRISM);v.box(12,4,z-1,13,7,z+1,azure)
        v.box(12,3,z-1,13,3,z+1,COPPER)
    for y in range(12,21):
        rr=max(1,5-(y-12)//2);v.octagon(18,-34,y-1,y,rr,blue,max(0,rr-2))
    finial(v,18,-34,21,GOLD)
    v.box(20,1,-36,22,1,-33,WOOD);v.set(21,2,-35,BOOK)
    v.box(18,0,-31,20,0,-23,CUT);v.box(18,1,-31,20,3,-23,AIR)
    # Quay overlook deep balustrade on the district banks, rather than a
    # full slab concealing the canal. Each block is above dry bank.
    for z in (-32,-25,-14,14,22,32):
        for x in (-7,7):
            if v.at(x,0,z)>1:
                v.box(x,1,z,x,2,z,CUT);v.set(x,3,z,GOLD)
    # Restore the actual central council stair and exact nine crossing lanes after facade ribs.
    supported_stair(v,0,25,0,9,0,16,3,CUT)
    v.box(-1,16,7,1,16,9,CUT);v.box(-1,17,7,1,20,9,AIR)
    for xx,lev in ((-36,3),(-19,2),(19,2),(36,3)):
        for z in range(-9,10):
            yy=min(lev,max(0,9-abs(z)))
            v.box(xx-1,yy-1,z,xx+1,yy,z,CUT);v.box(xx-1,yy+1,z,xx+1,yy+3,z,AIR)
    v.goal('ninefold city court',0,1,25);v.goal('west canal merchant',-28,1,20);v.goal('east bridge architect',28,1,20);v.goal('northwest scholar',-28,1,-16);v.goal('northeast harbor guard',28,1,-16);v.goal('upper mapmaker',-30,9,-17);v.goal('high ninefold council',0,17,0);v.goal('secret canal survey',0,-11,9);v.goal('ivory city treasury',0,-23,13)
    for z,lev in ((-28,3),(-22,3),(-17,2),(17,2),(28,3)):v.goal('North/south bridge '+str(z),0,lev+1,z)
    for x,lev in ((-36,3),(-19,2),(19,2),(36,3)):v.goal('East/west bridge '+str(x),x,lev+1,0)
    v.goal('Southwest quay merchant archive',-20,1,36)
    v.goal('Southwest raised quay loggia',-19,8,32)
    v.goal('Northeast canal watch lodge',19,1,-35)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
