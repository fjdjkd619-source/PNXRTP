from architecture import *
ROOT='fantasy_moonmoth_hatchery'
CHESTS={(0,1,-13):('Moonmoth Nectar Chest',[(0,'honeycomb',3)]),(-13,1,6):('Keeper Silk Chest',[(0,'string',3)]),(13,1,6):('Lunar Cocoon Chest',[(0,'glowstone_dust',4)]),(0,-7,-4):('Hidden Metamorphosis Chest',[(0,'diamond',1)])}
SPAWNERS={(0,-7,7):'minecraft:spider'}
def moonmoth_hatchery():
    v=Voxels(radius=42,low=-13,high=40)
    lavender='purple_terracotta';pale='white_terracotta';pink='pink_terracotta';stem='stripped_birch_log';silk='white_stained_glass'
    v.octagon(0,0,-10,-8,26,STONE)
    v.octagon(0,0,-7,0,24,lavender);v.octagon(0,0,-7,-1,21,AIR)
    v.octagon(0,0,0,0,25,pale)
    # central luminous ovoid greenhouse, layered open skeletal ribs
    for y in range(1,23):
        r=round(14*math.sqrt(max(0.06,1-((y-10)/14)**2)))
        v.disk(0,-5,y,y,r,lavender,max(1,r-1))
        for x,z in circle_points(0,-5,r):
            angle=math.atan2(z+5,x)
            v.set(x,y,z,pale if abs(math.sin(angle*5))<.32 else silk)
        if y%5==1:v.disk(0,-5,y,y,r+1,pink,r)
    v.disk(0,-5,21,23,7,pale);v.column(0,-5,24,27,AMETHYST)
    v.box(-2,1,3,2,6,12,AIR);v.box(-2,1,-20,2,4,-12,AIR)
    # lateral translucent wing nurseries, each composed as a leaf-shaped vaulted pod
    for side in (-1,1):
        cx=side*16
        for y in range(1,13):
            r=round(10*math.sqrt(max(.08,1-((y-4)/9)**2)))
            v.octagon(cx,8,y,y,r,pink,max(1,r-2))
            if y>=3:
                for x in range(cx-r+2,cx+r-1):
                    for z in (8-r,8+r):
                        if v.at(x,y,z)>1:v.set(x,y,z,silk)
        v.box(cx-3,13,5,cx+3,13,11,pale);v.column(cx,8,14,17,AMETHYST)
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
    v.goal('entry',0,1,23);v.goal('greenhouse',0,1,-5);v.goal('underground gallery',0,-7,0)
    for (x,y,z),(name,_) in CHESTS.items():
        v.set(x,y-1,z,pale);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
