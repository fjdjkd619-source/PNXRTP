from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_moonmoth_hatchery'
CHESTS={(0,1,-13):('Moonmoth Nectar Chest',[(0,'honeycomb',3)]),(-13,1,6):('Keeper Silk Chest',[(0,'string',3)]),(13,1,6):('Lunar Cocoon Chest',[(0,'glowstone_dust',4)]),(0,-7,-4):('Hidden Metamorphosis Chest',[(0,'diamond',1)])}
SPAWNERS={(0,-7,7):'minecraft:spider'}
def moonmoth_hatchery():
    v=Voxels(radius=42,low=-13,high=40)
    lavender='purple_terracotta';pale='white_terracotta';pink='pink_terracotta';stem='stripped_birch_log';silk='white_stained_glass'
    v.octagon(0,0,-10,-8,26,STONE)
    v.octagon(0,0,-7,0,24,lavender);v.octagon(0,0,-7,-1,21,AIR)
    v.octagon(0,0,0,0,25,GARDEN)
    v.octagon(0,-5,0,0,13,pale)
    v.box(-2,0,7,2,0,24,pink)
    for side in (-1,1):v.box(min(side*4,side*21),0,6,max(side*4,side*21),0,10,pale)
    # central luminous ovoid greenhouse, layered open skeletal ribs
    # tall, tapered lantern greenhouse: narrow leaded ribs and transparent panes
    last=None
    for y in range(1,30):
        r=round(13*math.sqrt(max(.018,1-((y-12)/18)**2)))
        r=max(2,r)
        v.disk(0,-5,y,y,r,silk,max(1,r-2))
        if last is not None and r<last:v.disk(0,-5,y,y,last,silk,r)
        for x,z in circle_points(0,-5,r):
            angle=math.atan2(z+5,x)
            # alternating eight major ribs and eight minor diagonal lead tracery ribs
            strong=abs(math.sin(angle*4))<.23
            minor=abs(math.sin(angle*8))<.20
            if strong or minor:
                v.set(x,y,z,pale if strong else pink)
                if strong and y%4==0:v.set(x,y,z,LIGHT)
            elif (y+round(angle*8))%7==0:v.set(x,y,z,'pink_stained_glass')
        if y in (1,9,20):v.disk(0,-5,y,y,r+1,pale,r)
        last=r
    v.disk(0,-5,28,30,4,pale);v.column(0,-5,31,34,AMETHYST)
    # external arcing buttresses, cut crystals and glass petal flutes
    for t in range(0,360,45):
        a=math.radians(t);prev=(round(15*math.cos(a)),1,-5+round(15*math.sin(a)))
        for y in range(2,27):
            rr=round(15*math.cos((y-1)*math.pi/60))+1
            q=(round(rr*math.cos(a)),y,-5+round(rr*math.sin(a)))
            v.line(prev,(prev[0],y,prev[2]),pale);v.line((prev[0],y,prev[2]),(q[0],y,prev[2]),pale);v.line((q[0],y,prev[2]),q,pale)
            if y%6==0:v.box(q[0]-1,y,q[2]-1,q[0]+1,y,q[2]+1,pink)
            prev=q
        v.line(prev,(prev[0],29,prev[2]),pale);v.line((prev[0],29,prev[2]),(0,29,prev[2]),pale);v.line((0,29,prev[2]),(0,29,-5),pale)
    # real floral interior, petal-shaped cultivation beds and hanging lanterns
    for x,z in ((-8,-10),(8,-10),(-8,0),(8,0)):
        v.disk(x,z,0,0,3,GARDEN)
        for dx,dz in ((-2,0),(2,0),(0,2),(0,-2)):
            v.set(x+dx,1,z+dz,'allium')
        v.column(x,z,1,6,stem);v.disk(x,z,6,7,3,LEAF2);v.disk(x,z,8,8,2,LEAF)
        v.set(x,5,z,LIGHT)
    v.box(-2,1,3,2,6,12,AIR);v.box(-2,1,-20,2,4,-12,AIR)
    # lateral translucent wing nurseries, each composed as a leaf-shaped vaulted pod
    for side in (-1,1):
        cx=side*16
        last=None
        top=20 if side>0 else 17
        for y in range(1,top):
            r=max(2,round(10*math.sqrt(max(.04,1-((y-5)/(top-4))**2))))
            v.disk(cx,8,y,y,r,silk,max(1,r-2))
            if last is not None and r<last:v.disk(cx,8,y,y,last,silk,r)
            for x,z in circle_points(cx,8,r):
                angle=math.atan2(z-8,x-cx)
                if abs(math.sin(angle*5))<.25:v.set(x,y,z,pale if abs(math.sin(angle*2.5))<.3 else pink)
                elif y%6==0:v.set(x,y,z,'pink_stained_glass')
            if y in (1,8):v.disk(cx,8,y,y,r+1,pale,r)
            last=r
        v.disk(cx,8,top-2,top,5,pale);v.column(cx,8,top+1,top+4,AMETHYST)
        v.box(min(side*6,cx),1,6,max(side*6,cx),4,10,AIR)
        v.box(cx-6,1,10,cx-3,1,13,WOOD)
        v.box(cx+3,1,10,cx+6,1,13,WOOD)
        for z in (3,12):
            v.column(cx,z,1,4,stem);v.disk(cx,z,4,5,2,LEAF2);v.set(cx,6,z,LIGHT)
        v.goal('nursery '+str(side),cx,1,8)
    # inner flowering columns, patterned radial floor, nectar trough
    mosaic(v,0,-5,0,9,pale,pink)
    for x,z in ((-6,-10),(6,-10),(-6,0),(6,0)):
        v.column(x,z,1,7,stem)
        v.disk(x,z,7,8,3,LEAF2);v.disk(x,z,9,9,2,LEAF);v.set(x,10,z,LIGHT)
    for x in range(-4,5):
        v.set(x,0,-15,AMETHYST)
    # downward guarded metamorphosis chamber; spiral access in back garden
    stair(v,-20,16,-20,0,0,-8,width=3,m=pale)
    for z in range(0,17):
        y=round((16-z)*-8/16)
        v.box(-21,y+1,z,-19,3,z,AIR)
    v.box(-20,-8,-2,0,-8,2,pale)
    v.box(-20,-7,-2,0,-4,2,AIR)
    v.box(-8,-8,-9,8,-8,10,lavender)
    v.box(-7,-7,-8,7,-4,9,AIR)
    for x in (-5,5):
        for z in (-6,0,6):
            pillar(v,x,z,-7,-2,stem,pink)
            v.set(x,-3,z,LIGHT)
    # winged lattice, static silk cocoons and concealed crystal dais
    for x in (-13,13):
        for z in (-14,-8,0,14):
            v.column(x,z,1,4,stem);v.disk(x,z,4,5,2,LEAF2);v.set(x,6,z,pink)
    v.box(-2,-8,-6,2,-8,-3,AMETHYST)
    v.set(0,-7,7,'mob_spawner');v.goal('guardian approach',0,-7,6)
    # organic wing-shaped entrance garden, spoked silk canopy and ornamental ribs
    for side in (-1,1):
        for t in range(13):
            x=side*(3+t);z=17-round(t*.35);y=5+round(5*math.sin(math.pi*t/13))
            v.line((x,y,z),(x,y,z+3),pale)
            if t:
                px=side*(2+t);pz=17-round((t-1)*.35);py=5+round(5*math.sin(math.pi*(t-1)/13))
                v.line((px,py,pz),(x,y,pz),pink,1);v.line((x,y,pz),(x,y,z),pale,1)
            if t%3==0:
                v.column(x,z,1,y,stem);v.set(x,y+1,z,LIGHT)
            v.box(x-1,0,z-3,x+1,0,z-1,GARDEN)
        for x,z in ((side*19,-10),(side*20,-1),(side*14,-19)):
            v.column(x,z,1,5,stem);v.disk(x,z,5,6,3,LEAF2);v.disk(x,z,7,7,2,LEAF)
        # scalloped wing lattice with articulated outer ribs
        for x,z in ((side*23,8),(side*20,13),(side*20,3)):
            v.column(x,z,1,8,stem);v.disk(x,z,8,9,2,pink);v.set(x,10,z,LIGHT)
    for z in (19,21):
        v.box(-2,0,z,2,0,z,pink);v.set(0,0,z,LIGHT)
    # staggered natural root terraces (not flat white platform) and ornamental living wing gardens
    for side in (-1,1):
        for x,z,h in ((side*22,-14,3),(side*20,-1,2),(side*18,19,3)):
            for y in range(1,h+1):v.octagon(x,z,y,y,max(2,5-y),GARDEN if y==h else lavender)
            v.column(x,z,h+1,h+5,stem);v.disk(x,z,h+5,h+6,3,LEAF2)
            for dx,dz in ((-1,-1),(1,-1),(-1,1),(1,1)):v.set(x+dx,h+1,z+dz,'allium')
        for z in range(-19,18,6):
            x=side*23
            v.box(x-1,0,z-2,x+1,0,z+2,GARDEN)
            v.column(x,z,1,3,stem);v.set(x,4,z,LIGHT)
        # entrance wings overhead with real cutwork and transparent panes between ribs
        for t in range(1,11):
            x=side*(3+t);z=17-round(t*.35);y=5+round(5*math.sin(math.pi*t/13))
            v.box(x,y,z+1,x,y,z+3,'pink_stained_glass')
            if t%2==0:v.box(x,y+1,z+1,x,y+1,z+3,pale)
    for x in (-5,5):
        for z in (13,19):
            v.box(x-2,0,z-2,x+2,0,z+2,GARDEN)
            for dx,dz in ((-1,0),(1,0),(0,-1),(0,1)):v.set(x+dx,1,z+dz,'pink_petals')
    # raised leaf-canopy cupola gardens and hanging ornamental external trellises
    for side in (-1,1):
        for z in (-12,3):
            x=side*18
            for y in range(1,11):v.column(x,z,1,10,stem)
            for dx in range(-5,6):
                yy=10+round(3*(1-abs(dx)/5))
                v.box(x+dx,yy,z-1,x+dx,yy,z+1,pale)
                v.box(x+dx,yy,z-2,x+dx,yy,z-2,'pink_stained_glass')
                if dx:
                    p=10+round(3*(1-abs(dx-(1 if dx>0 else -1))/5))
                    v.box(x+dx,min(yy,p),z,x+dx,max(yy,p),z,pale)
                if dx%2==0:v.box(x+dx,yy-2,z,x+dx,yy-1,z,LEAF2)
            v.set(x,14,z,LIGHT)
    # a real concealed undercroft floor decoration and benches beside routes
    for x in (-5,5):
        v.box(x-2,-7,-4,x-1,-7,-2,WOOD)
        v.set(x-2,-6,-2,LANTERN)
        v.box(x,-8,-2,x,-8,2,pink)
    # Reachable upper keeper gallery, guarded leaf railing, cultivation chart shelves.
    v.box(-6,8,2,6,8,5,pale);v.box(-6,9,2,6,11,5,AIR)
    for x in (-5,5):v.box(x,9,3,x,10,5,BOOK);v.set(x,11,5,LIGHT)
    for x in (-6,-4,4,6):v.set(x,9,2,pink)
    supported_stair(v,-8,2,0,2,0,8,1,pale)
    v.box(0,8,2,0,8,4,pale);v.box(0,9,2,0,11,4,AIR)
    v.goal('keeper upper silk chart gallery',0,9,4)
    v.goal('entry',0,1,23);v.goal('greenhouse',0,1,-5);v.goal('underground gallery',0,-7,0)
    # Asymmetric open botanical wing, a living conservatory with
    # curved glass ribs, herb beds and a rooted irregular shelf rather
    # than another round pod. A clear path joins the old greenhouse.
    v.octagon(-25,-13,-2,0,9,lavender);v.octagon(-25,-13,0,0,8,GARDEN)
    v.box(-30,0,-18,-20,0,-7,pale)
    for x,z in ((-30,-17),(-21,-17),(-30,-8),(-21,-8)):
        pillar(v,x,z,1,7,stem,pink)
    for z in (-17,-13,-8):
        for x in range(-31,-19):
            y=8+round(5*(1-abs(x+25.5)/6))
            v.box(x,y-1,z,x,y,z,pale)
            if x%3==0:v.set(x,y+1,z,pink)
    for x in range(-30,-20,2):
        for z in range(-17,-8):
            y=8+round(5*(1-abs(x+25.5)/6))
            v.set(x,y,z,'pink_stained_glass')
    for x in (-29,-22):
        for z in (-16,-12):
            v.box(x-1,1,z-1,x+1,1,z+1,GARDEN)
            v.set(x,2,z,'allium');v.set(x+1,2,z,LEAF2)
    v.box(-29,1,-9,-27,1,-8,WOOD);v.set(-28,2,-9,LANTERN)
    v.box(-25,0,-10,-13,0,-8,pale);v.box(-25,1,-10,-13,3,-8,AIR)
    # East nursery has a true elevated cocoon observation gallery, a
    # continuous winding access stair and open floral balustrade.
    v.box(12,7,2,21,7,13,pale)
    v.box(12,8,2,21,11,13,AIR)
    for x in (12,21):
        for z in (2,12):
            pillar(v,x,z,1,7,stem,pink)
            v.box(x-1,7,z-1,x+1,7,z+1,pale)
    for z in (3,7,11):
        v.set(12,8,z,pink);v.set(21,8,z,pink)
        v.box(19,8,z,20,8,z+1,WOOD);v.set(20,9,z,'glowstone')
    v.box(14,8,11,17,8,12,WOOD);v.set(16,9,12,BOOK)
    supported_stair(v,17,-4,17,3,0,7,1,pale)
    v.box(16,7,3,18,7,4,pale);v.box(16,8,3,18,10,4,AIR)
    v.box(16,0,-6,18,0,-4,pale);v.box(16,1,-6,18,3,-4,AIR)
    supported_stair(v,17,-4,17,3,0,7,1,pale)
    # Decorative open petal arches form a varied perimeter and natural
    # plant pockets. They are anchored to the surrounding shelf with
    # leaf/wood roots, not pasted onto the central translucent dome.
    for cx,cz,r in ((-31,-15,4),(30,14,4),(23,-19,4)):
        v.octagon(cx,cz,-2,0,r,lavender)
        v.disk(cx,cz,0,0,r-1,GARDEN)
        v.line((round(cx*.78),-2,round(cz*.78)),(cx,-2,cz),stem,1)
        v.column(cx,cz,1,7,stem);v.disk(cx,cz,6,7,3,LEAF2);v.set(cx,8,cz,pink)
        for t in (0,90,180,270):
            a=math.radians(t);x=cx+round(2*math.cos(a));z=cz+round(2*math.sin(a))
            v.set(x,1,z,'allium')
    # Restore the original ground entry and the keeper's historic stair
    # envelope, preserving every chest/spider position.
    v.box(-2,1,3,2,6,12,AIR)
    supported_stair(v,-8,2,0,2,0,8,1,pale)
    v.box(0,8,2,0,8,4,pale);v.box(0,9,2,0,11,4,AIR)
    v.box(-25,0,-15,-24,0,-8,pale);v.box(-25,1,-15,-24,3,-8,AIR)
    v.goal('West open petal herbarium',-25,1,-14)
    v.goal('East upper cocoon keeper gallery',17,8,9)
    for (x,y,z),(name,_) in CHESTS.items():
        v.set(x,y-1,z,pale);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
