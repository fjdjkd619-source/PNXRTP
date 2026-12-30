"""P119: broken archeological shrine, ridge fortress, rose maze and solar arena."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass107_dragon_architecture import keep
from quality_pass82_obsidian_lapis_skylines import restore
JADE='green_terracotta';MOSSY='mossy_stone_bricks';SANDSTONE='smooth_sandstone';ROSE='pink_terracotta';CHERRY='cherry_planks';PATINA='oxidized_copper';BRONZE='cut_copper'
def jadefall(v):
    import flagship_jadefall_ruins as m
    p=keep(v,m)
    # Upper pyramid becomes a real fractured sun observatory chamber
    # with a broken arch crown and two weathered manuscript benches.
    v.box(-8,14,7,8,14,13,CUT);v.box(-7,15,7,7,19,12,AIR)
    for x,h in ((-7,25),(-3,22),(3,21),(7,24)):
        pillar(v,x,13,15,h,COLUMN,JADE)
        v.line((x,14,13),(x,8,15),MOSSY,1)
    for x in range(-8,9):
        y=24+round(5*(1-((x)/8)**2));
        if x not in (-2,-1,0,1):v.box(x,y-1,12,x,y,14,MOSSY if x%3 else JADE)
        if x%3==0:v.line((x,23,13),(x,y,13),STONE,1)
    for x in (-5,5):
        v.box(x-1,15,10,x+1,15,11,SANDSTONE);v.set(x,16,11,BOOK)
    v.box(-2,14,5,2,14,8,CUT);v.box(-2,15,5,2,17,8,AIR)
    v.goal('Broken sun temple upper inscription chamber',0,15,10)
    # Weathered geometric relief/rib patterns on terrace walls, not
    # indiscriminate decoration. No light added in any guardian chamber.
    for side in (-1,1):
        for z in (2,8,14):
            x=side*16
            v.line((x,1,z),(side*13,8,z),MOSSY,1)
            v.line((side*13,8,z),(side*10,12,z),SANDSTONE,1)
            v.box(side*13-1,7,z-1,side*13+1,8,z+1,JADE)
    restore(v,p)

def rook(v):
    import flagship_rookscar_bastion as m
    p=keep(v,m)
    # Upper command loggia gains a real side rampart gallery with
    # furnished sentry alcoves, tied to the rocky keep's existing parapet.
    v.box(22,38,4,36,38,12,CUT);v.box(23,39,4,35,42,11,AIR)
    for x in (23,29,35):
        pillar(v,x,12,39,45,COLUMN,TEAL)
        v.line((x,38,12),(x,29,8),IVORY,1)
    for x in range(21,38):
        y=45+round(5*(1-((x-29)/8.5)**2));v.box(x,y-1,10,x,y,13,PATINA);v.set(x,y+1,13,GOLD)
    v.box(31,39,10,34,39,11,WOOD);v.set(33,40,11,BOOK)
    v.box(27,38,6,29,38,9,CUT);v.box(27,39,6,29,41,9,AIR)
    v.goal('Upper rookscar sheltered sentry observation gallery',25,39,9)
    # Real rugged stone defensive buttresses along the main cliff, with
    # no change to lower hidden escape approach or enormous stair.
    for z in (-19,-9,1,11):
        v.line((40,10,z),(38,24,z),SLATE,1)
        v.line((38,24,z),(35,31,z),IVORY,1)
        v.box(38,23,z-1,40,24,z+1,TEAL)
    # The lower western gatehouse receives one angular roof crown unique
    # to the lower guard court instead of the two round roof profiles.
    for x in range(-32,-12):
        y=19+round(6*(1-((x+22)/10)**2));v.box(x,y-1,5,x,y,9,COPPER);v.set(x,y+1,9,IVORY)
    for x in (-30,-14):v.line((x,11,8),(x,20,8),COLUMN,1)
    restore(v,p)

def rosethorn(v):
    import flagship_rosethorn_labyrinth as m
    p=keep(v,m)
    # High moon balcony opens to a short raised floral walkway and an
    # actual hidden-garden overlook, preserving original hedge maze routes.
    for x in range(-11,11):
        y=6;z=6+round(2*(1-(x/11)**2))
        v.box(x,y,z-1,x,y,z+1,CHERRY);v.box(x,y+1,z-1,x,y+3,z+1,AIR)
        if x%4==0:
            for dz in (-2,2):
                pillar(v,x,z+dz,7,11,LOG,IVORY)
                v.line((x,6,z+dz),(x,1,z+dz),LOG,1)
        if x%2==0:v.box(x,12,z-2,x,12,z+2,ROSE)
        else:v.box(x,12,z-1,x,12,z+1,'cherry_leaves')
    v.box(-1,6,4,1,6,8,CUT);v.box(-1,7,4,1,9,8,AIR)
    v.box(-9,7,8,-8,7,9,WOOD);v.set(-9,8,9,BOOK)
    v.goal('High rose garden sheltered hidden path',-6,7,7)
    # Deliberately asymmetric vine-covered arches at the two garden ends,
    # physically connected to hedges; not broad shortcut around the maze.
    for cx,cz,h in ((-19,-5,9),(16,24,10)):
        for x in range(cx-4,cx+5):
            y=h-abs(x-cx)//2;v.box(x,y-1,cz,x,y,cz,ROSE if x%3 else IVORY)
            v.set(x,y+1,cz,'cherry_leaves')
        for x in (cx-4,cx+4):v.column(x,cz,2,h-2,LOG)
    restore(v,p)

def sunring(v):
    import flagship_sunring_trials as m
    p=keep(v,m)
    # Upper spectator ring receives an actual elevated processional
    # shade canopy with royal seating boxes, attached to existing arena piers.
    for t in range(10,171,4):
        a=math.radians(t);x=round(29*math.cos(a));z=round(29*math.sin(a))
        v.disk(x,z,15,15,2,CUT);v.disk(x,z,16,18,1,AIR)
        if t%12==2:
            v.line((x,16,z),(x,23,z),COLUMN,1)
            v.line((x,23,z),(round(x*.92),25,round(z*.92)),IVORY,1)
        v.box(x-1,25,z-1,x+1,25,z+1,TEAL if t%8 else BRONZE)
    for x,z in ((25,14),(-25,14)):
        v.box(x-1,16,z-1,x+1,16,z+1,WOOD);v.set(x,17,z,BOOK)
    v.box(26,15,0,28,15,8,CUT);v.box(26,16,0,28,18,8,AIR)
    v.goal('Upper curved solar grandstand sheltered approach',27,16,7)
    # Layered outer arena arches gain deeper contrast, asymmetric tall
    # corner caps and distinct spandrel relief. Original stair exits preserved.
    for t in range(0,360,30):
        a=math.radians(t);x=round(28*math.cos(a));z=round(28*math.sin(a))
        v.line((x,3,z),(x,13,z),IVORY,1)
        v.box(x-1,11,z-1,x+1,12,z+1,BRONZE)
        v.set(x,13,z,GOLD)
    restore(v,p)
