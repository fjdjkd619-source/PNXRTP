from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_amber_seven_gate_labyrinth'
CHESTS={(-25,1,16):('West First Gate Cache',[]),(25,1,16):('East Third Gate Cache',[]),(-25,1,-17):('Northern Gate Archivist Chest',[]),(25,1,-17):('East Gate Merchant Chest',[]),(0,17,-4):('High Seventh Gate Chest',[]),(0,-11,6):('Secret Labyrinth Map Chest',[]),(0,-23,14):('Amber Heart Treasury',[])}
SPAWNERS={}
def amber_seven_gate_labyrinth():
    v=Voxels(radius=65,low=-35,high=69)
    amber='orange_stained_glass';ochre='yellow_terracotta';dark='polished_deepslate';white='white_terracotta'
    # Concentric octagonal labyrinth courts, outer rock shelves, staggered opening positions.
    for cx,cz,r in ((0,0,39),(-26,18,17),(25,-18,17),(-22,-19,14),(23,19,15)):
        v.disk(cx,cz,-4,0,r,DARK);v.disk(cx,cz,0,0,r,CUT)
    for r,h in ((35,8),(25,10),(15,12)):
        v.octagon(0,0,1,h,r,dark,r-2)
        v.octagon(0,0,h+1,h+1,r+1,CUT,r-2)
        # Ornament carved in each ring, varying heights, four pointed corner turrets.
        for t in range(0,360,45):
            a=math.radians(t);x=round((r-1)*math.cos(a));z=round((r-1)*math.sin(a))
            pillar(v,x,z,1,h,COLUMN,ochre)
            v.box(x-1,h,z-1,x+1,h+1,z+1,SLATE);v.set(x,h+2,z,GOLD)
        for t in range(0,360,15):
            a=math.radians(t);x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.box(x-1,h-3,z-1,x+1,h-2,z+1,amber)
    # Buttress relief rises in vertical stone ribs on the outer and middle rings.
    for r,h in ((35,8),(25,10)):
        for t in (25,70,115,160,205,250,295,340):
            a=math.radians(t);x=round((r-1)*math.cos(a));z=round((r-1)*math.sin(a))
            pillar(v,x,z,1,h+1,COLUMN,ochre)
            v.box(x-1,h-2,z-1,x+1,h-1,z+1,amber)
            v.box(x-2,h,z-2,x+2,h,z+2,IVORY)
            v.column(x,z,h+1,h+4,SLATE);v.set(x,h+5,z,GOLD)
    # Seven distinct penetrations constitute actual different turns through the rings.
    # Outer south/north, middle west/east, inner south/east/north.
    for z in (-35,35):
        v.box(-3,1,z-3,3,7,z+3,AIR)
        for zz in (z-2,z,z+2):arch(v,0,1,zz,3,6,1,IVORY,ochre)
        v.box(-5,8,z-2,5,8,z+2,CUT)
    for x in (-25,25):
        v.box(x-3,1,-3,x+3,7,3,AIR)
        for z in (-3,3):pillar(v,x,z,1,10,COLUMN,ochre)
        v.box(x-3,8,-4,x+3,10,4,CUT)
    for z in (-15,15):
        v.box(-3,1,z-3,3,8,z+3,AIR)
        for zz in (z-2,z,z+2):arch(v,0,1,zz,3,8,1,IVORY,ochre)
    v.box(12,1,-3,18,8,3,AIR)
    # Occupied gatekeeper guild neighborhoods inside outer wall, each separate roof and bay styling.
    for ind,(cx,cz,w,d,h) in enumerate(((-25,16,6,6,8),(25,16,7,5,9),(-25,-17,6,6,10),(25,-17,7,5,8))):
        v.box(cx-w,1,cz-d,cx+w,h,cz+d,dark);v.box(cx-w+1,1,cz-d+1,cx+w-1,h-1,cz+d-1,AIR)
        v.box(cx-2,1,cz+d,cx+2,5,cz+d+1,AIR);v.box(cx-2,1,cz-d-1,cx+2,5,cz-d,AIR)
        for side in (-1,1):
            x=cx+side*w
            for z in (cz-3,cz+3):
                pillar(v,x+side,z,1,h,COLUMN,ochre)
                v.box(x+side,3,z-1,x+side,h-2,z+1,amber)
                v.box(x+side*2,2,z-2,x+side*2,2,z+2,white)
                v.box(x+side*2,h-1,z-2,x+side*2,h-1,z+2,CUT)
        for x in (cx-w+2,cx+w-2):
            for z in (cz-d,cz+d):pillar(v,x,z,1,h,COLUMN,ochre)
        if ind%2==0:
            for z in range(cz-d-1,cz+d+2):
                yy=h+1+round(6*(1-abs(z-cz)/(d+1)))
                v.box(cx-w-1,yy-1,z,cx+w+1,yy,z,SLATE);v.set(cx-w-1,yy+1,z,ochre);v.set(cx+w+1,yy+1,z,ochre)
        else:
            for k in range(5):v.box(cx-w-1+k,h+1+k,cz-d-1+k,cx+w+1-k,h+1+k,cz+d+1-k,SLATE if k%2 else ochre)
        for x in (cx-w+2,cx+w-2):
            v.box(x-1,1,cz-4,x+1,1,cz-2,WOOD);v.set(x,2,cz-3,LIGHT)
            v.box(x,1,cz+2,x,4,cz+3,BOOK)
    # Distinct route garden pedestals, two sheltered side gate shrines with deep vaulted openings.
    for side in (-1,1):
        cx=side*18;cz=side*4
        v.box(cx-3,0,cz-4,cx+3,0,cz+4,CUT)
        for x in (cx-2,cx+2):
            for z in (cz-3,cz+3):pillar(v,x,z,1,7,COLUMN,ochre)
        for z in range(cz-4,cz+5):
            y=8+round(3*(1-abs(z-cz)/4))
            v.box(cx-3,y-1,z,cx+3,y,z,SLATE);v.set(cx-3,y+1,z,ochre);v.set(cx+3,y+1,z,ochre)
    # Central seventh gate archive rises on its own octagonal keep, carved stone fins and glass.
    v.octagon(0,0,1,32,12,dark,10);v.octagon(0,0,1,31,10,AIR)
    v.box(-3,1,10,3,9,13,AIR)
    for t in range(0,360,45):
        a=math.radians(t);x=round(12*math.cos(a));z=round(12*math.sin(a))
        pillar(v,x,z,1,32,COLUMN,ochre)
        for y in (8,18,27):
            v.box(x-1,y-1,z-1,x+1,y,z+1,CUT);v.box(x-1,y+1,z-1,x+1,y+4,z+1,amber)
            v.box(x-2,y+5,z-2,x+2,y+5,z+2,white);v.set(x,y+6,z,GOLD)
    for y in (14,24,32):
        v.octagon(0,0,y,y,13,CUT,11);v.octagon(0,0,y+1,y+1,13,ochre,12)
    v.octagon(0,0,33,33,12,CUT)
    for k in range(12):
        rr=max(1,12-k)
        v.octagon(0,0,34+k,34+k,rr,SLATE if k%2 else ochre,max(1,rr-2))
    v.column(0,0,33,48,IVORY);v.set(0,49,0,LIGHT)
    for dx,dz in ((8,8),(-8,8),(8,-8),(-8,-8)):
        v.column(dx,dz,29,39,SLATE);v.box(dx-1,38,dz-1,dx+1,39,dz+1,ochre);v.set(dx,40,dz,GOLD)
    v.octagon(0,0,16,16,10,CUT);v.octagon(0,0,17,25,9,AIR)
    for x in (-6,6):
        v.box(x-2,17,-5,x+2,17,-3,WOOD);v.set(x,18,-4,LIGHT);v.box(x,17,3,x,20,5,BOOK)
    supported_stair(v,0,25,0,9,0,16,3,CUT)
    v.box(-1,16,7,1,16,9,CUT);v.box(-1,17,7,1,20,9,AIR)
    # Contained amber courtyard pools and botanical niches away from the dry route.
    for x,z in ((-12,22),(12,-22),(-20,-8),(20,8)):
        v.disk(x,z,-1,-1,4,PRISM);v.disk(x,z,0,0,4,CUT);v.disk(x,z,0,0,3,WATER)
        for dx,dz in ((4,0),(-4,0),(0,4),(0,-4)):v.column(x+dx,z+dz,1,3,COLUMN);v.set(x+dx,4,z+dz,LIGHT)
    for x,z in ((-18,18),(18,18),(-18,-18),(18,-18)):
        v.box(x-1,0,z-1,x+1,0,z+1,GARDEN);v.column(x,z,1,5,LOG);v.disk(x,z,5,6,2,LEAF2);v.set(x,7,z,LIGHT)
    # Buried map archive and hidden heart treasury beneath the labyrinth.
    v.box(-27,-13,-10,27,-1,24,DARK);v.box(-25,-11,-8,25,-2,22,AIR);v.box(-25,-12,-8,25,-12,22,CUT)
    supported_stair(v,7,18,7,6,0,-12,3,CUT)
    for x in (-21,-13,13,21):
        for z in (-4,6,16):pillar(v,x,z,-11,-2,COLUMN,ochre);v.box(x-1,-11,z-1,x+1,-10,z+1,BOOK);v.set(x,-9,z,LIGHT)
    v.box(-22,-25,-2,22,-13,24,SLATE);v.box(-20,-23,0,20,-14,22,AIR);v.box(-20,-24,0,20,-24,22,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    for x in (-16,-10,10,16):
        for z in (4,16):pillar(v,x,z,-23,-14,COLUMN,AMETHYST);v.box(x-1,-23,z-1,x+1,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.box(-3,-23,18,3,-22,20,AMETHYST);v.set(0,-21,19,GOLD)
    # Authored floor passages between ring gates, no unsupported route through water.
    v.box(2,0,9,4,0,36,CUT);v.box(2,1,9,4,3,36,AIR);v.box(0,0,35,4,0,36,CUT);v.box(1,1,35,4,3,36,AIR)
    for cx,cz in ((-25,16),(25,16),(-25,-17),(25,-17)):
        v.box(cx-2,0,cz-8,cx+2,0,cz+8,CUT);v.box(cx-2,1,cz-7,cx+2,3,cz+7,AIR)
    v.box(-1,10,19,1,10,19,AIR)
    # Formal seven different gateway identities, no longer one repeated
    # low wall: outer gate twins have stepped pylons and gatekeeper lofts,
    # middle gates deep double arches, inner three distinct relief crowns.
    for z,cap in ((-35,amber),(35,ochre)):
        for cx in (-6,6):
            v.box(cx-3,0,z-3,cx+3,0,z+3,CUT)
            v.box(cx-3,1,z-3,cx+3,13,z+3,dark)
            v.box(cx-2,1,z-2,cx+2,12,z+2,AIR)
            for x in (cx-3,cx+3):
                pillar(v,x,z-3,1,14,COLUMN,ochre)
                v.box(x-1,5,z-4,x+1,9,z-4,cap)
            for y in range(14,22+(z>0)*2):
                rr=max(1,4-(y-14)//3)
                v.octagon(cx,z,y-1,y,rr,SLATE,max(0,rr-2))
            finial(v,cx,z,22+(z>0)*2,GOLD)
        for zz in (z-3,z+3):
            arch(v,0,1,zz,3,7,2,IVORY,ochre)
            v.box(-2,1,zz-1,2,4,zz+1,AIR)
    # Middle western gate has a raised chart office running along the
    # ramparts, not a bypass through the maze. Actual stair from inside
    # the western gatekeeper neighborhood; nonidentical eastern porch.
    v.box(-31,8,-8,-24,8,7,CUT)
    v.box(-31,9,-8,-24,15,7,dark);v.box(-30,9,-7,-25,14,6,AIR)
    v.box(-27,9,7,-25,12,8,AIR)
    for z in (-7,-2,4):
        pillar(v,-31,z,9,16,COLUMN,ochre)
        v.box(-32,11,z-1,-31,13,z+1,amber)
        v.box(-33,10,z-2,-31,10,z+2,IVORY)
    for x in range(-32,-22):
        y=17+round(5*(1-abs(x+27.5)/5))
        v.box(x,y-2,-9,x,y,8,SLATE)
    v.box(-29,9,-6,-26,9,-5,WOOD);v.set(-28,10,-6,BOOK)
    v.box(-30,9,3,-29,12,5,BOOK)
    supported_stair(v,-27,16,-27,8,0,8,1,CUT)
    v.box(-28,8,7,-26,8,8,CUT);v.box(-28,9,7,-26,11,8,AIR)
    supported_stair(v,-27,16,-27,8,0,8,1,CUT)
    for z in (-4,4):
        arch(v,25,1,z,3,7,1,IVORY,ochre)
    v.box(20,10,-5,30,10,5,CUT)
    for y in range(11,19):
        rr=max(1,5-(y-11)//2);v.octagon(25,0,y-1,y,rr,ochre,max(0,rr-2))
    finial(v,25,0,19,GOLD)
    # Deep relief at the three interior gates. Open gate throat stays
    # traversable; each roof/portal frame distinct from the outer gates.
    for z in (-15,15):
        for x in (-5,5):
            pillar(v,x,z,1,13,COLUMN,ochre)
            v.box(x-1,9,z-2,x+1,11,z+2,amber)
            v.box(x-2,12,z-2,x+2,13,z+2,IVORY)
        arch(v,0,1,z,4,9,2,IVORY,ochre)
        v.box(-2,1,z-2,2,4,z+2,AIR)
    for z in (-4,4):pillar(v,15,z,1,14,COLUMN,ochre)
    v.box(12,13,-5,18,14,5,IVORY)
    v.box(14,15,-3,16,19,3,amber)
    v.box(12,1,-2,18,4,2,AIR)
    # Restore central seventh gate stair and the original southern axis.
    supported_stair(v,0,25,0,9,0,16,3,CUT)
    v.box(-1,16,7,1,16,9,CUT);v.box(-1,17,7,1,20,9,AIR)
    v.box(-1,11,18,1,11,18,AIR)
    v.goal('first south gate',0,1,36);v.goal('west gatekeeper',-25,1,18);v.goal('east third gatekeeper',25,1,18);v.goal('northwest archivist',-25,1,-16);v.goal('northeast merchant',25,1,-16);v.goal('high seventh gate archive',0,17,0);v.goal('secret map vault',0,-11,9);v.goal('amber heart treasury',0,-23,13)
    v.goal('Outer northern gate',0,1,-35)
    v.goal('Middle west gate',-25,1,0)
    v.goal('Middle east gate',25,1,0)
    v.goal('Inner northern gate',0,1,-15)
    v.goal('Inner eastern gate',15,1,0)
    v.goal('West rampart map loft',-27,9,0)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
