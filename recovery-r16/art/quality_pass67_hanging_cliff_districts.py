"""P67: major inhabited urban districts on opposite cliff elevations.
Rooted existing bearings, actual graded paths and different civic functions.
"""
from architecture import *
from architecture_study03 import supported_stair

def aurelia(v):
    # The western market becomes three inhabited architectural levels
    # rather than one low roof: a new covered street/market floor rises
    # to an enclosed narrow records quarter and a separately towered roof.
    v.box(-52,12,-10,-30,12,10,CUT);v.box(-52,13,-10,-30,18,10,AIR)
    v.box(-52,13,-10,-52,18,10,IVORY);v.box(-30,13,-10,-30,18,10,IVORY)
    v.box(-52,13,-10,-30,18,-10,IVORY)
    for x in (-50,-42,-34):
        pillar(v,x,10,13,20,COLUMN,TEAL)
        v.box(x-2,16,10,x+2,18,10,ICE)
        v.box(x-3,15,11,x+3,15,12,COPPER)
        v.box(x-3,19,10,x+3,20,12,CUT)
        v.box(x-2,13,7,x+2,13,8,WOOD);v.set(x,14,7,BOOK)
    supported_stair(v,-48,-8,-48,-1,6,12,3,CUT)
    v.box(-49,12,-2,-46,12,-1,CUT);v.box(-49,13,-2,-46,15,-1,AIR)
    v.box(-51,12,-7,-45,12,-2,CUT)
    supported_stair(v,-48,-8,-48,-1,6,12,3,CUT)
    v.goal('West third-level covered civic merchant street',-44,13,0)
    # Different vertical districts: western magistrates tower rises above
    # the street, eastern tall guild house has an asymmetrical uphill roof.
    v.box(-52,19,-9,-41,19,0,CUT);v.box(-52,20,-9,-41,35,0,IVORY)
    v.box(-51,20,-8,-42,34,-1,AIR)
    for x in (-52,-41):
        for z in (-9,0):pillar(v,x,z,19,36,COLUMN,TEAL)
        for y in (22,28,33):
            v.box(x,y,-7,x,y+2,-3,ICE);v.box(x-1,y-1,-8,x+1,y-1,-2,COPPER)
    for yy in range(36,46):
        rr=max(1,6-(yy-36)//2);v.octagon(-46,-5,yy,yy,rr,TEAL, max(0,rr-2))
    v.column(-46,-5,35,46,COLUMN);finial(v,-46,-5,46,GOLD)
    v.box(-40,19,0,-30,19,10,CUT);v.box(-40,20,0,-30,29,10,BRICK)
    v.box(-39,20,1,-31,28,9,AIR)
    for z in (0,10):
        for x in (-39,-34,-31):pillar(v,x,z,20,30,COLUMN,COPPER)
        for x in range(-39,-30):
            yy=30+round(6*(1-abs(x+35)/5));v.box(x,yy-1,z-1,x,yy,z+1,SLATE);v.set(x,yy+1,z,GOLD)
    v.box(-39,20,4,-35,20,6,WOOD);v.set(-37,21,5,AMETHYST)
    # Raised inside stair to actual two distinct upper civic rooms.
    supported_stair(v,-50,0,-42,0,12,19,1,CUT)
    v.box(-43,19,-1,-41,19,1,CUT);v.box(-43,20,-1,-41,22,1,AIR)
    v.box(-45,19,-4,-41,19,0,CUT);v.box(-45,20,-4,-41,22,0,AIR)
    v.box(-50,20,-7,-47,20,-5,WOOD);v.set(-49,21,-6,BOOK)
    v.box(-41,19,1,-39,19,4,CUT);v.box(-41,20,1,-39,22,4,AIR)
    v.goal('West magistrates upper judicial records chamber',-46,20,-3)
    v.goal('West upper guild artisans covered workroom',-35,20,3)
    supported_stair(v,-50,0,-42,0,12,19,1,CUT)
    v.box(-42,20,-3,-42,22,0,AIR);v.box(-44,19,-3,-42,19,-1,CUT);v.box(-44,20,-3,-42,22,-1,AIR)
    v.box(-41,19,0,-39,19,4,CUT);v.box(-41,20,0,-39,22,4,AIR)
    # A bridge-level pedestrian frontage with two actual projecting high
    # loggias flanks the winding gorge street, tied into existing piers.
    for cx in (-23,-9):
        y=9 if cx< -13 else 10
        for x in (cx-4,cx+4):v.line((x,y,7),(x,y+6,10),COLUMN,1)
        v.box(cx-5,y+5,7,cx+5,y+5,11,CUT)
        for x in (cx-4,cx,cx+4):pillar(v,x,11,y+6,y+12,COLUMN,TEAL if cx< -13 else COPPER)
        for x in range(cx-5,cx+6):
            yy=y+13+round(4*(1-abs(x-cx)/5));v.box(x,yy-1,8,x,yy,12,TEAL if cx< -13 else SLATE)
    # Eastern civic rotunda is articulated into a cathedralesque city
    # skyline, with two distinct angular flying stone supports leading to
    # upper connected library terraces, not a featureless circular shell.
    for x in (12,36):
        for z in (-18,0):
            v.line((x,19,z),(x+(-3 if x<24 else 3),31,z),COLUMN,1)
            v.line((x+(-3 if x<24 else 3),31,z),(24+(-9 if x<24 else 9),42,z),IVORY,1)
    v.box(17,30,-15,31,30,-2,CUT);v.box(17,31,-15,31,36,-2,AIR)
    supported_stair(v,18,5,18,-7,18,30,1,CUT)
    v.box(18,30,-8,20,30,-7,CUT);v.box(18,31,-8,20,33,-7,AIR)
    v.box(25,31,-13,28,31,-11,WOOD);v.set(26,32,-12,BOOK)
    v.box(30,31,-13,31,34,-8,BOOK)
    v.goal('East upper council constitutional library',24,31,-6)
    # The previously bare western cliff-side city base becomes a genuine
    # lower residential lane carved into the rock at negative elevation.
    # Its facing house doors, arched window recesses, and stair run beneath
    # the existing market (no suspended platform independent of rock).
    v.box(-56,-7,-13,-35,-7,11,CUT);v.box(-55,-6,-12,-36,-2,10,AIR)
    v.box(-56,-6,-13,-56,-2,11,IVORY)
    for z in (-10,-4,2,8):
        pillar(v,-57,z,-6,-1,COLUMN,COPPER)
        v.box(-57,-5,z-1,-56,-3,z+1,ICE)
        v.box(-58,-6,z-2,-56,-6,z+2,CUT)
        v.box(-58,-2,z-2,-56,-1,z+2,TEAL)
        v.box(-54,-6,z-1,-51,-6,z+1,WOOD);v.set(-52,-5,z,BOOK)
    supported_stair(v,-39,6,-39,-2,0,-7,1,CUT)
    v.box(-40,-7,-4,-38,-7,-2,CUT);v.box(-40,-6,-4,-38,-4,-2,AIR)
    v.box(-42,0,6,-39,0,8,CUT);v.box(-42,1,6,-39,3,8,AIR)
    supported_stair(v,-39,6,-39,-2,0,-7,1,CUT)
    v.goal('West carved lower cliff residential lane',-47,-6,-2)
    # On the eastern side, create a visible middle rock-cut trade street
    # at y=9, with large colorful arched windows and projecting balconies.
    # This materially changes the cliff skyline and makes city settlement
    # read as multi-level habitation rather than buildings atop cylinders.
    v.box(27,8,7,48,8,20,CUT);v.box(28,9,8,47,15,19,AIR)
    v.box(26,8,19,49,8,21,IVORY)
    for x in (29,35,41,47):
        for z in (19,21):pillar(v,x,z,9,16,COLUMN,TEAL)
        v.box(x-2,12,20,x+2,14,20,ICE)
        v.box(x-2,11,20,x+2,11,22,COPPER)
        v.box(x-2,15,20,x+2,16,22,IVORY)
        v.box(x-1,9,16,x+1,9,17,WOOD);v.set(x,10,16,LIGHT)
        v.line((x,3,18),(x,8,21),COLUMN,1)
    supported_stair(v,43,13,43,23,18,8,1,CUT)
    v.box(42,8,21,44,8,23,CUT);v.box(42,9,21,44,11,23,AIR)
    v.box(42,8,18,44,8,21,CUT);v.box(42,9,18,44,11,21,AIR)
    supported_stair(v,43,13,43,23,18,8,1,CUT)
    v.goal('East carved middle cliff merchant lane',38,9,18)
    # Exposed outer east rock wall is genuinely developed as two deep
    # metres of carved palace architecture at the existing side boundary.
    # The formerly blank platform beneath the inn now has an inhabited
    # arcaded street, with real lighting and stepped lower retaining ribs.
    v.box(47,8,-2,61,8,17,CUT);v.box(48,9,-1,60,15,16,AIR)
    v.box(61,8,-2,62,8,17,IVORY)
    for z in (0,5,10,15):
        pillar(v,62,z,9,16,COLUMN,TEAL)
        v.line((59,2,z),(62,8,z),IVORY,1)
        v.box(61,11,z-1,62,14,z+1,ICE)
        v.box(61,10,z-2,63,10,z+2,COPPER)
        v.box(61,15,z-2,63,16,z+2,IVORY)
        v.box(58,9,z-1,59,9,z+1,WOOD);v.set(59,10,z,BOOK)
    v.box(47,8,12,52,8,16,CUT);v.box(47,9,12,52,12,16,AIR)
    # A true broad ribbed sky bridge elevation along the original market
    # road keeps both city platforms visually interconnected.
    for x in range(-13,26):
        y=9+round((x+13)*9/40)
        for z in (9,15):
            dy=6+round(4*(1-abs(x-6)/20))
            v.box(x,y+dy-1,z,x,y+dy,z,COPPER)
            if x%5==0:v.line((x,y,z),(x,y+dy,z),COLUMN,1)
        if x%5==0:v.box(x,y+dy,9,x,y+dy,15,TEAL)
    # West and east cliff street routes remain physically supported;
    # new decorative arcades leave the main bridge walking corridor open.
    v.goal('Outer east cliff terraced courier and merchant gallery',55,9,12)

def emberwadi(v):
    # City now has an urban rear cliff face, not just a solid ochre hill:
    # a real connected two-tier caravan street with vaulted shop groups,
    # four differently pitched roof silhouettes and deep carved arcades.
    for cx,h,mat in ((-31,20,TEAL),(-18,24,COPPER),(18,24,TEAL),(31,20,PURPLE)):
        v.box(cx-5,h,30,cx+5,h,38,CUT)
        v.box(cx-4,h+1,31,cx+4,h+7,37,AIR)
        for x in (cx-5,cx+5):
            v.line((x,h-5,33),(x,h+7,38),COLUMN,1)
            pillar(v,x,38,h+1,h+8,CUT,COPPER)
        for x in range(cx-5,cx+6):
            yy=h+9+round((5 if cx<0 else 8)*(1-abs(x-cx)/5));v.box(x,yy-1,36,x,yy,40,mat);v.set(x,yy+1,40,GOLD)
        v.box(cx-3,h+1,32,cx-1,h+1,34,WOOD);v.set(cx-2,h+2,33,BOOK if cx<0 else AMETHYST)
    # Actual public lane connects east rear galleries to upper shrine
    # and into the old central stair for the first time. No water changes.
    supported_stair(v,34,24,34,32,12,20,3,CUT)
    v.box(30,20,31,35,20,39,CUT);v.box(30,21,31,35,24,39,AIR)
    v.box(23,20,35,31,20,38,CUT);v.box(23,21,35,31,24,38,AIR)
    supported_stair(v,23,36,17,36,20,24,3,CUT)
    v.box(16,24,32,19,24,36,CUT);v.box(16,25,32,19,28,36,AIR)
    supported_stair(v,34,24,34,32,12,20,3,CUT)
    v.goal('Eastern rear caravanserai records hall',32,21,36)
    v.goal('Upper east rear astronomer teaching porch',18,25,34)
    # Prior P47 private upper ledger loft remains connected to lower house.
    v.box(-35,25,34,-31,25,38,CUT);v.box(-35,26,34,-31,28,38,AIR)
    supported_stair(v,-34,33,-34,38,20,25,1,CUT)
    v.box(-34,25,38,-32,25,38,CUT);v.box(-34,26,38,-32,28,38,AIR)
    v.box(-32,26,34,-31,26,36,WOOD);v.box(-31,27,34,-31,28,35,BOOK)
    # Rear crest gets an inhabited elevated civic district in an open
    # courtyard, preserving the existing central civic tower's roof.
    for cx,cz,h,mat in ((-14,32,46,TEAL),(17,31,45,COPPER)):
        v.box(cx-5,32,cz-4,cx+5,32,cz+4,CUT)
        v.box(cx-5,33,cz-4,cx+5,h-3,cz+4,IVORY)
        v.box(cx-4,33,cz-3,cx+4,h-4,cz+3,AIR)
        v.box(cx-2,33,cz-5,cx+2,36,cz-3,AIR)
        for x in (cx-5,cx+5):
            for z in (cz-4,cz+4):pillar(v,x,z,33,h-2,COLUMN,mat)
        for x in range(cx-5,cx+6):
            y=h-2+round(5*(1-abs(x-cx)/5));v.box(x,y-1,cz-5,x,y,cz+5,mat);v.set(x,y+1,cz+5,GOLD)
        v.box(cx-3,33,cz+1,cx+2,33,cz+2,WOOD);v.set(cx,34,cz+1,BOOK if cx<0 else AMETHYST)
    # Elevated crossing around the watch tower, on a clear plaza.
    v.box(-14,32,27,17,32,28,CUT);v.box(-14,33,27,17,35,28,AIR)
    v.box(-15,32,27,-12,32,32,CUT);v.box(-15,33,27,-12,35,32,AIR)
    v.box(16,32,27,18,32,31,CUT);v.box(16,33,27,18,35,31,AIR)
    v.goal('Western crest civic records hall',-14,33,32)
    v.goal('Eastern crest scholars lecture hall',17,33,31)
    # Connect the new crest path over the actual old dwelling and porch
    # spaces with a sheltered crossing at the existing grade.
    v.box(-14,32,20,-12,32,28,CUT);v.box(-14,33,20,-12,35,28,AIR)
    v.box(12,32,20,17,32,27,CUT);v.box(12,33,20,17,35,27,AIR)
    # Connect corner reliefs whose intervening stair-clearance left
    # diagonal-only contacts; no free-floating trim is authored.
    v.box(25,20,38,27,20,39,CUT)
    for x,y,z in ((29,28,38),(33,28,38),(16,32,38),(20,32,38)):v.set(x,y,z,COPPER)
    # Rear at street elevation becomes a genuine continuous lower caravan
    # quarter, distinct from the upper scholar walk. Its deep porticoes
    # open from a real paved route connected to the existing service lane.
    v.box(-37,-3,34,37,0,42,CUT)
    v.box(-35,1,34,35,5,39,AIR)
    for cx,m in ((-27,TEAL),(-10,COPPER),(12,PURPLE),(29,TEAL)):
        v.box(cx-6,0,34,cx+6,0,42,CUT)
        v.box(cx-6,1,39,cx+6,8,42,IVORY)
        v.box(cx-5,1,40,cx+5,7,41,AIR)
        v.box(cx-4,1,38,cx+4,4,40,AIR)
        for x in (cx-6,cx+6):pillar(v,x,42,1,10,COLUMN,GOLD)
        for x in range(cx-6,cx+7):
            h=10+round((5 if cx<0 else 7)*(1-abs(x-cx)/6));v.box(x,h-1,39,x,h,44,m);v.set(x,h+1,44,GOLD)
        v.box(cx-4,1,40,cx-2,1,41,WOOD);v.set(cx-3,2,40,BOOK if cx<0 else AMETHYST)
        v.box(cx+3,1,40,cx+4,3,41,BOOK if cx<0 else WOOD)
        v.goal('West rear lower caravan records' if cx==-27 else 'Lower spice trading hall' if cx==-10 else 'Lower mineral sampling hall' if cx==12 else 'East rear lower craftsmen market',cx,1,40)
    v.box(8,0,32,12,0,37,CUT);v.box(8,1,32,12,3,37,AIR)
