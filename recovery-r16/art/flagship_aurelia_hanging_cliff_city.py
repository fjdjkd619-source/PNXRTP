"""Aurelia Hanging Cliff City: multi-district suspended city across a
mountain gorge, connected market, homes, council district, lower secret vault."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_aurelia_hanging_cliff_city'
CHESTS={
 (-38,1,-7):('The west cliff merchant reserve',[(4,'emerald',4),(13,'bread',4),(22,'enchanted_book',1)]),
 (-17,10,7):('The hanging guild ledger',[(4,'paper',5),(13,'gold_ingot',3),(22,'spyglass',1)]),
 (24,19,-7):('The Aurelia council seal',[(4,'amethyst_shard',4),(13,'emerald',3),(22,'enchanted_book',1)]),
 (42,19,7):('The east cliff inn reserve',[(4,'bread',4),(13,'gold_ingot',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The hidden bridge builders oath',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def aurelia_hanging_cliff_city():
    v=Voxels(radius=75,low=-20,high=69)
    # Opposite rock walls with irregular local ledges and no solid bridge
    # beneath the gorge. Three independent platforms rise west to east.
    for cx,cz,r,top,phase in ((-42,-3,19,0,1.3),(-17,5,12,9,3.8),(32,-4,20,18,2.1),(49,7,13,18,4.2)):
        for y in range(-16,top+1):
            t=(y+16)/(top+16);rr=max(5,round(r*(.7+.3*t)))
            xx=cx+round(2*math.sin(phase+t*5));zz=cz+round(2*math.cos(phase+t*3))
            v.octagon(xx,zz,y,y,rr,ANDESITE if y%5 else STONE)
        v.octagon(cx,cz,top,top,r-1,CUT)
    # Actual ascending bridge streets above the ravine, supported by
    # anchored stone arch spans and stone/copper truss ribs.
    supported_stair(v,-37,12,-16,12,0,9,5,IVORY)
    supported_stair(v,-13,12,27,12,9,18,7,CUT)
    v.box(-19,9,8,-12,9,14,CUT);v.box(26,18,9,45,18,14,CUT)
    for x in range(-37,28):
        h=round((x+37)*9/21) if x<=-16 else 9+round((x+13)*9/40)
        h=max(0,min(18,h))
        for z in (8,16):
            if x%4==0:v.column(x,z,h,h+3,COLUMN);v.set(x,h+4,z,LIGHT)
        if x%7==0:v.box(x-1,h-8,11,x+1,h-1,13,STONE)
    # West market hall and distinct half-timber homes.
    v.box(-54,0,-13,-29,0,13,CUT)
    v.box(-54,1,-13,-29,12,13,LOG);v.box(-53,1,-12,-30,11,12,AIR)
    v.box(-43,1,12,-35,7,15,AIR)
    for z in (-10,-2,6):
        pillar(v,-54,z,1,12,COLUMN,COPPER);v.box(-54,5,z-2,-54,9,z+2,ICE)
        v.box(-52,1,z-1,-47,1,z+1,WOOD);v.set(-50,2,z,GOLD)
    for y in range(13,25):
        r=max(1,13-(y-13));v.box(-41-r-1,y,-14,-41-r+1,y,14,BRICK);v.box(-41+r-1,y,-14,-41+r+1,y,14,BRICK)
    v.box(-44,25,-14,-38,25,14,GOLD)
    # Mid-elevation timber guild houses on opposite corners of the street.
    for cx,cz,color in ((-21,-1,COPPER),(-11,1,TEAL)):
        v.box(cx-6,9,cz-6,cx+6,9,cz+8,CUT)
        v.box(cx-6,10,cz-6,cx+6,19,cz+8,LOG);v.box(cx-5,10,cz-5,cx+5,18,cz+7,AIR)
        v.box(cx-2,10,cz+7,cx+2,15,cz+10,AIR)
        for x in (cx-5,cx+5):
            pillar(v,x,cz+8,10,19,LOG,GOLD);v.box(x-1,14,cz+8,x+1,17,cz+8,ICE)
        for y in range(20,29):
            r=max(1,7-(y-20));v.box(cx-r-1,y,cz-7,cx-r+1,y,cz+9,color);v.box(cx+r-1,y,cz-7,cx+r+1,y,cz+9,color)
        v.box(cx-2,29,cz-7,cx+2,29,cz+9,GOLD)
        v.box(cx-3,10,cz-4,cx+3,10,cz-3,WOOD);v.set(cx,11,cz-4,BOOK)
    # East civic palace and residential inn, differing height and material.
    v.octagon(24,-7,18,18,13,CUT)
    v.octagon(24,-7,19,40,12,IVORY,10);v.octagon(24,-7,19,39,9,AIR)
    v.box(20,19,3,28,26,10,AIR)
    for k in range(12):
        a=k*math.tau/12;x=24+round(12*math.cos(a));z=-7+round(12*math.sin(a))
        pillar(v,x,z,19,40,COLUMN,TEAL);v.box(x-1,25,z-1,x+1,34,z+1,ICE)
        v.box(x-2,24,z-2,x+2,24,z+2,GOLD)
    for y in range(41,54):
        r=max(1,round(13*(1-(y-41)/13)**.7))
        v.disk(24,-7,y,y,r,TEAL,max(0,r-3))
        if y%3==0:v.disk(24,-7,y,y,r+1,IVORY,r)
    v.column(24,-7,53,55,GOLD);finial(v,24,-7,56,AMETHYST)
    v.box(40,18,-8,58,18,14,CUT);v.box(40,19,-8,58,31,14,BRICK);v.box(41,19,-7,57,30,13,AIR)
    v.box(40,19,6,43,25,10,AIR)
    for x in (43,49,55):
        pillar(v,x,14,19,31,COLUMN,COPPER);v.box(x-2,24,14,x+2,28,14,ICE)
    for y in range(32,44):
        r=max(1,10-(y-32));v.box(49-r-1,y,-9,49-r+1,y,15,SLATE);v.box(49+r-1,y,-9,49+r+1,y,15,SLATE)
    v.box(47,44,-9,51,44,15,COPPER)
    for x,z in ((20,-11),(28,-11),(45,0),(54,8)):
        v.box(x-2,19,z-1,x+2,19,z+1,WOOD);v.set(x,20,z,BOOK)
    # Hidden bridge builders' lower archive in the mid-cliff core.
    v.box(-9,-9,-21,10,-1,-5,DARK);v.box(-8,-7,-20,9,-2,-6,AIR)
    v.box(-20,0,-5,7,0,4,CUT)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    v.box(-18,1,-4,7,5,3,AIR)
    supported_stair(v,-21,1,-11,1,9,0,3,CUT)
    for x in (-6,7):v.box(x-1,-7,-19,x+1,-4,-17,BOOK);v.box(x-1,-7,-11,x+1,-7,-10,WOOD)
    # Three smaller occupied city blocks on distinct local ledges:
    # watch-post to north west, civic store to east, open central garden.
    v.box(-56,0,-29,-30,0,-13,CUT)
    v.box(-55,1,-28,-42,10,-16,LOG);v.box(-54,1,-27,-43,9,-17,AIR)
    v.box(-51,1,-16,-46,6,-14,AIR);v.box(-51,1,-14,-46,6,-11,AIR)
    for y in range(11,19):
        r=max(1,7-(y-11));v.box(-49-r-1,y,-29,-49-r+1,y,-15,COPPER);v.box(-49+r-1,y,-29,-49+r+1,y,-15,COPPER)
    v.box(-54,1,-25,-51,1,-23,WOOD);v.set(-52,2,-24,BOOK)
    v.box(-40,0,-26,-30,0,-14,CUT)
    v.box(-40,1,-26,-30,9,-14,IVORY);v.box(-39,1,-25,-31,8,-15,AIR)
    v.box(-36,1,-14,-33,5,-12,AIR)
    for x in (-38,-32):pillar(v,x,-14,1,9,COLUMN,TEAL)
    v.box(-41,10,-27,-29,10,-13,TEAL)
    v.box(-37,1,-23,-33,1,-21,WOOD);v.set(-35,2,-22,GOLD)
    v.box(43,18,-19,59,18,-8,CUT)
    v.box(43,19,-19,59,28,-8,LOG);v.box(44,19,-18,58,27,-9,AIR)
    v.box(46,19,-9,50,24,-6,AIR)
    for x in (45,51,57):
        pillar(v,x,-19,19,28,LOG,COPPER);v.box(x-1,23,-19,x+1,26,-19,ICE)
    v.box(42,29,-20,60,29,-7,BRICK);v.box(45,30,-17,57,32,-10,SLATE)
    v.box(47,19,-16,52,19,-14,WOOD);v.set(49,20,-15,BOOK)
    # Root new district ledges into the actual cliff.
    for cx,cz,y in ((-49,-21,0),(-35,-20,0),(51,-13,18)):
        for t in range(y-8,y+1):
            rr=max(2,5-(y-t)//3);v.octagon(cx,cz,t,t,rr,ANDESITE if t%2 else MOSS)
    # Final road clearance on the actual terraces.
    supported_stair(v,-37,12,-16,12,0,9,5,IVORY)
    supported_stair(v,-13,12,27,12,9,18,7,CUT)
    v.box(-19,9,8,-12,9,14,CUT);v.box(-19,10,8,-12,13,14,AIR)
    v.box(26,18,9,45,18,14,CUT);v.box(26,19,9,45,22,14,AIR)
    v.box(-43,0,9,-35,0,13,CUT);v.box(-43,1,9,-35,5,13,AIR)
    supported_stair(v,-37,12,-16,12,0,9,5,IVORY)
    v.box(-19,9,8,-11,9,14,CUT);v.box(-19,10,8,-11,13,14,AIR)
    supported_stair(v,-13,12,27,12,9,18,7,CUT)
    v.box(-22,9,4,-14,9,10,CUT);v.box(-22,10,4,-14,14,10,AIR)
    v.box(20,18,-6,32,18,12,CUT);v.box(20,19,-6,32,24,12,AIR)
    v.box(28,18,8,45,18,14,CUT);v.box(28,19,8,45,24,14,AIR)
    v.box(-33,1,14,-31,2,16,CUT);v.box(-29,3,14,-27,4,16,CUT)
    supported_stair(v,-37,12,-16,12,0,9,5,IVORY)
    supported_stair(v,-13,12,27,12,9,18,7,CUT)
    v.box(-16,9,10,-13,9,14,CUT);v.box(-16,10,10,-13,13,14,AIR)
    v.box(-51,1,-16,-46,5,-11,AIR);v.box(-36,1,-14,-33,5,-12,AIR)
    v.box(46,19,-9,50,24,-6,AIR)
    v.box(-51,0,-18,-46,0,-11,CUT);v.box(-36,0,-16,-33,0,-11,CUT)
    v.box(46,18,-12,50,18,-5,CUT)
    # Third quality pass: make the cliff city a connected settlement rather than isolated broad-roof houses.
    # Western market gains an actual second storey with colored timber bays and a continuous supported stair.
    v.box(-52,6,-11,-43,6,9,CUT);v.box(-52,7,-11,-43,10,9,AIR)
    for z in (-8,-2,4):
        v.box(-51,7,z-1,-49,7,z+1,WOOD);v.set(-50,8,z,LANTERN)
        v.box(-45,7,z-1,-45,10,z+1,BOOK)
    for z in (-10,-4,2,8):
        v.box(-55,4,z-2,-53,8,z+2,IVORY)
        v.box(-56,5,z-1,-55,7,z+1,ICE)
        v.box(-56,3,z-3,-54,3,z+3,COPPER)
        v.box(-57,9,z-2,-54,9,z+2,CUT)
        pillar(v,-55,z-3,1,11,LOG,COPPER);pillar(v,-55,z+3,1,11,LOG,GOLD)
    supported_stair(v,-51,10,-51,4,0,6,1,CUT)
    v.box(-51,6,3,-49,6,4,CUT);v.box(-51,7,3,-49,9,4,AIR)
    supported_stair(v,-51,10,-51,4,0,6,1,CUT)
    # A true southern western housing lane, two individually built dwellings on separate jagged shelves.
    for cx,cz,r in ((-48,23,9),(-33,23,8)):
        for y in range(-10,1):
            rr=max(2,r-(0-y)//3);v.octagon(cx,cz,y,y,rr,ANDESITE if (y+cx)%3 else MOSS)
        v.octagon(cx,cz,0,0,r-1,CUT)
    v.box(-51,0,14,-30,0,18,CUT);v.box(-51,1,14,-30,3,18,AIR)
    for cx,cz,w,d,h,accent in ((-48,23,5,5,8,BRICK),(-33,23,5,4,10,TEAL)):
        v.box(cx-w,0,cz-d,cx+w,0,cz+d,CUT)
        v.box(cx-w,1,cz-d,cx+w,h,cz+d,IVORY);v.box(cx-w+1,1,cz-d+1,cx+w-1,h-1,cz+d-1,AIR)
        v.box(cx-2,1,cz-d-1,cx+2,5,cz-d,AIR)
        for side in (-1,1):
            x=cx+side*w
            for z in (cz-2,cz+2):
                pillar(v,x+side,z,1,h,LOG,COPPER)
                v.box(x+side,3,z-1,x+side,h-2,z+1,ICE)
                v.box(x+side*2,2,z-2,x+side*2,2,z+2,IVORY)
                v.box(x+side*2,h-1,z-2,x+side*2,h-1,z+2,COPPER)
        for z in range(cz-d-1,cz+d+2):
            yy=h+1+round(5*(1-abs(z-cz)/(d+1)))
            v.box(cx-w-1,yy-1,z,cx+w+1,yy,z,accent);v.set(cx-w-1,yy+1,z,GOLD);v.set(cx+w+1,yy+1,z,IVORY)
        v.box(cx-3,1,cz+1,cx-1,1,cz+2,WOOD);v.set(cx-2,2,cz+2,LANTERN)
        v.box(cx+3,1,cz-2,cx+3,4,cz+1,BOOK)
        v.box(cx-2,0,16,cx+2,0,cz-d,CUT);v.box(cx-2,1,16,cx+2,3,cz-d,AIR)
    # Suspended bridge observatory balcony and small inhabited customs pavilion.
    v.box(-4,12,15,7,12,23,CUT)
    for x in (-3,6):
        v.line((x,4,12),(x,11,22),STONE,1)
        for z in (16,22):pillar(v,x,z,13,19,COLUMN,TEAL)
    for x in range(-5,9):
        yy=20+round(5*(1-abs(x-1.5)/7))
        v.box(x,yy-1,15,x,yy,24,COPPER)
        if x%3==0:v.box(x,yy,24,x,yy+1,24,IVORY)
    for z in (17,21):
        v.box(-3,15,z-1,-3,18,z+1,ICE);v.box(6,15,z-1,6,18,z+1,ICE)
    v.box(0,13,20,3,13,21,WOOD);v.set(1,14,21,LIGHT)
    v.box(-2,12,12,3,12,17,CUT);v.box(-2,13,13,3,15,17,AIR)
    # East upper city garden district, a distinct gabled inn annex and accessible covered courtyard.
    for cx,cz,r in ((35,23,10),(49,24,9)):
        for y in range(7,19):
            rr=max(3,r-(18-y)//3);v.octagon(cx,cz,y,y,rr,ANDESITE if y%3 else MOSS)
        v.octagon(cx,cz,18,18,r-1,CUT)
    v.box(33,18,12,49,18,18,CUT);v.box(33,19,12,49,21,18,AIR)
    v.box(29,18,18,42,18,29,CUT);v.box(29,19,18,42,27,29,IVORY)
    v.box(30,19,19,41,26,28,AIR)
    v.box(33,19,17,38,24,18,AIR)
    for x in (30,36,41):
        pillar(v,x,29,19,27,COLUMN,COPPER);v.box(x-1,22,29,x+1,25,30,ICE)
        v.box(x-2,21,29,x+2,21,31,TEAL);v.box(x-2,26,29,x+2,26,31,IVORY)
    for z in range(17,31):
        yy=28+round(6*(1-abs(z-24)/7))
        v.box(28,yy-1,z,43,yy,z,TEAL if z%3 else COPPER)
        if z%3==0:v.box(28,yy,z,29,yy+1,z,IVORY)
    v.box(31,19,23,33,19,25,WOOD);v.set(32,20,24,LANTERN)
    v.box(40,19,24,40,23,27,BOOK)
    for x,z in ((46,21),(49,24),(52,27)):
        v.box(x-2,18,z-2,x+2,18,z+2,GARDEN);v.column(x,z,19,24,LOG);v.disk(x,z,24,25,3,LEAF2);v.set(x,26,z,LIGHT)
    # Deep east inn wall bays and secondary projecting roof trim, differentiated from the palace dome.
    for z in (-5,1,8):
        pillar(v,59,z,19,31,COLUMN,COPPER)
        v.box(59,23,z-1,60,28,z+1,ICE)
        v.box(60,22,z-2,61,22,z+2,IVORY)
        v.box(60,29,z-2,61,29,z+2,COPPER)
        v.set(60,30,z,LANTERN)
    # Irregular cliff shelves, hanging roots and vegetation break the smooth cylindrical rock profiles.
    for cx,cz,y,r in ((-49,-13,-5,7),(-58,5,-4,5),(-35,17,-4,6),(-16,15,5,5),(27,-17,9,6),(52,-8,8,6),(58,17,9,5),(35,30,11,4)):
        v.octagon(cx,cz,y-3,y,r,ANDESITE);v.octagon(cx,cz,y,y,r-1,MOSS)
        for dx in (-2,2):v.column(cx+dx,cz,y-5,y,LOG);v.column(cx+dx,cz,y-8,y-5,LEAF2)
    # Retain exact bridge grade and all original district doors despite new local quarters.
    supported_stair(v,-37,12,-16,12,0,9,5,IVORY)
    supported_stair(v,-13,12,27,12,9,18,7,CUT)
    v.box(-19,9,8,-11,9,14,CUT);v.box(-19,10,8,-11,13,14,AIR)
    v.box(26,18,9,45,18,14,CUT);v.box(26,19,9,45,22,14,AIR)
    supported_stair(v,-37,12,-16,12,0,9,5,IVORY)
    supported_stair(v,-13,12,27,12,9,18,7,CUT)
    # Remove tiny isolated remnants from earlier bridge rail clearance.
    v.set(-36,4,16,AIR);v.box(-32,4,16,-32,6,16,AIR);v.set(0,16,16,AIR)
    v.goal('west watch house',-49,1,-20)
    v.goal('west civic store',-35,1,-19)
    v.goal('east lodging court',51,19,-12)
    v.goal('west market',-38,1,-4);v.goal('middle guild',-17,10,6);v.goal('east council',24,19,-5);v.goal('east inn',45,19,7);v.goal('lower archive',0,-7,-11)
    v.goal('west upper guild accounts',-48,7,5)
    v.goal('west southern potter house',-48,1,23)
    v.goal('west southern weaver house',-33,1,23)
    v.goal('central bridge customs pavilion',1,13,19)
    v.goal('east garden civic annex',35,19,23)
    v.goal('east upper garden walk',48,19,17)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
