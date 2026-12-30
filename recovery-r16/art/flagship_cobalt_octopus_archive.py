from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_cobalt_octopus_archive'
CHESTS={(-20,1,-2):('Coral Cartographer Chest',[]),(20,1,-2):('Tidal Scribe Chest',[]),(0,17,-4):('Upper Crown Archive Chest',[]),(0,-11,6):('Secret Submarine Chart Chest',[]),(0,-23,10):('Abyssal Ink Treasury',[])}
SPAWNERS={}
def cobalt_octopus_archive():
    v=Voxels(radius=65,low=-35,high=69)
    cobalt='blue_terracotta';cyan='cyan_terracotta';shell='white_terracotta';deep='polished_deepslate'
    # Separate rock lobes, connected paths; two dry library wings and elevated central crown.
    for cx,cz,r in ((0,0,20),(-20,-2,13),(20,-2,13),(0,20,13),(0,-19,10)):
        v.disk(cx,cz,-4,0,r,DARK);v.disk(cx,cz,0,0,r,CUT)
    # Thick sinuous tentacles with independent curves and curled ends, gill-like relief.
    for i in range(8):
        a=i*math.pi/4;prev=None
        for t in range(26):
            r=10+t;angle=a+.28*math.sin(t/25*math.pi)+.5*(t/25)**3
            x=round(r*math.cos(angle));z=round(r*math.sin(angle));y=8+round(4*math.sin(t/25*math.pi))+t//7
            rr=max(1,4-t//7)
            cur=(x,y,z)
            if prev is not None:v.line(prev,cur,cobalt,rr)
            else:v.line((round(9*math.cos(a)),1,round(9*math.sin(a))),cur,cobalt,rr)
            if t%4==0:
                v.disk(x,z,y-rr-1,y-rr,rr,shell)
                v.disk(x,z,y+rr-1,y+rr,rr,PRISM)
                v.set(x,y+rr+1,z,GOLD)
                v.set(x,y-rr-2,z,LIGHT)
            if t in (12,20):
                v.column(x,z,1,y-rr-1,cyan)
                v.disk(x,z,0,0,3,STONE)
            prev=cur
        x,y,z=prev
        v.column(x,z,y,y+5,cobalt);v.disk(x,z,y+5,y+5,2,PRISM);v.set(x,y+6,z,LIGHT)
    # Sculpted octopus mantle with layered tapered profile, big eyes, crown and visible frieze.
    for y in range(12,48):
        r=max(3,round(14*math.sqrt(max(.035,1-((y-28)/21)**2))))
        v.disk(0,0,y,y,r,cobalt,max(1,r-3))
        if y%5==0:v.disk(0,0,y,y,r+1,cyan,r)
        for t in range(0,360,45):
            a=math.radians(t);x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.set(x,y,z,PRISM if y%4 else GOLD)
    v.disk(0,0,47,49,6,PRISM);v.column(0,0,50,59,GOLD);v.set(0,60,0,LIGHT)
    for x in (-7,7):
        v.box(x-3,26,10,x+3,33,14,shell)
        v.box(x-2,27,15,x+2,32,15,'cyan_stained_glass')
        v.box(x-1,29,16,x+1,31,16,DARK);v.set(x,30,17,LIGHT)
        v.box(x-4,33,13,x+4,34,14,PRISM)
    # Lower open crown chamber with independently reachable upper archive.
    v.disk(0,0,1,16,10,PRISM);v.disk(0,0,1,15,8,AIR)
    v.box(-3,1,8,3,7,10,AIR)
    v.disk(0,0,16,16,12,CUT);v.disk(0,0,17,24,11,shell,9);v.disk(0,0,17,23,9,AIR)
    for i in range(8):
        a=i*math.pi/4;x=round(11*math.cos(a));z=round(11*math.sin(a))
        pillar(v,x,z,17,24,COLUMN,PRISM)
        v.box(x-1,19,z-1,x+1,22,z+1,'blue_stained_glass')
    v.box(-2,17,9,2,21,11,AIR)
    supported_stair(v,0,26,0,10,0,16,3,CUT)
    v.box(-1,16,9,1,16,11,CUT);v.box(-1,17,9,1,20,11,AIR)
    for x in (-6,6):
        v.box(x-2,17,-5,x+2,17,-3,WOOD);v.set(x,18,-4,LIGHT)
        v.box(x,17,3,x,20,5,BOOK)
    # Two distinct side libraries, double pilasters, deep recessed bay windows and pinnacles.
    for side in (-1,1):
        cx=side*20
        v.box(cx-8,1,-9,cx+8,12,9,shell);v.box(cx-7,1,-8,cx+7,11,8,AIR)
        v.box(cx-3,1,9,cx+3,6,9,AIR)
        for z in (-6,0,6):
            x=cx+side*8
            pillar(v,x+side,z,1,12,COLUMN,PRISM)
            v.box(x+side,4,z-1,x+side,9,z+1,'blue_stained_glass')
            v.box(x+side*2,3,z-2,x+side*2,3,z+2,PRISM)
            v.box(x+side*2,10,z-2,x+side*2,10,z+2,PRISM)
            v.box(x+side,12,z-1,x+side*2,12,z+1,COPPER)
        for x in (cx-6,cx+6):
            for z in (-9,9):
                pillar(v,x,z,1,14,COLUMN,PRISM);v.column(x,z,15,19,cobalt);v.set(x,20,z,GOLD)
        for z in (-10,10):
            arch(v,cx,1,z,4,9,1,PRISM,cyan)
            v.box(cx-8,12,z,cx+8,12,z,PRISM)
        # Recessed double gable in each side wing, side roof ribs and gold finials.
        for z in (-8,8):
            for x in (cx-5,cx+5):
                v.box(x-2,12,z-1,x+2,13,z+1,PRISM)
                v.column(x,z,14,18,cyan);v.set(x,19,z,LIGHT)
        for k in range(6):
            if side<0:v.octagon(cx,0,13+k,13+k,max(2,8-k),cobalt)
            else:v.box(cx-9+k,13+k,-10+k,cx+9-k,13+k,10-k,cyan if k%2 else PRISM)
        for x in (cx-5,cx+5):
            v.box(x-2,1,-5,x+2,1,-3,WOOD);v.set(x,2,-4,LIGHT);v.box(x,1,3,x,5,5,BOOK)
        v.box(min(cx,0),0,4,max(cx,0),0,6,CUT);v.box(cx-2,1,5,cx+2,4,9,AIR)
    # Connected dry corridors on two subterranean archive strata.
    v.box(-27,-13,-10,27,-1,22,deep);v.box(-25,-11,-8,25,-2,20,AIR);v.box(-25,-12,-8,25,-12,20,CUT)
    supported_stair(v,7,12,7,0,0,-12,3,CUT)
    for x in (-22,-13,13,22):
        for z in (-4,6,16):
            pillar(v,x,z,-11,-2,COLUMN,PRISM);v.box(x-2,-11,z-1,x+2,-10,z+1,BOOK);v.set(x,-9,z,LIGHT)
    v.box(-23,-25,-2,23,-13,24,deep);v.box(-21,-23,0,21,-14,22,AIR);v.box(-21,-24,0,21,-24,22,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    for x in (-17,-10,10,17):
        for z in (4,16):
            pillar(v,x,z,-23,-14,COLUMN,AMETHYST);v.box(x-1,-23,z-1,x+1,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.disk(0,17,-23,-21,3,PRISM);v.set(0,-20,17,AMETHYST)
    v.box(2,0,6,4,0,26,CUT);v.box(2,1,6,4,3,26,AIR);v.box(0,0,26,4,0,27,CUT);v.box(1,1,26,4,3,27,AIR)
    # Anchored rear piers meet the tentacle body and attached rock pads.
    for x,z in ((-11,-28),(12,-27)):
        v.column(x,z,1,17,cyan);v.line((x,0,z),(x,0,-18),STONE,1)
    supported_stair(v,0,26,0,10,0,16,3,CUT)
    v.box(-1,16,8,1,16,10,CUT);v.box(-1,17,8,1,20,10,AIR)
    v.set(2,13,13,PRISM)
    v.goal('archive approach',0,1,26);v.goal('west coral charts',-20,1,1);v.goal('east tidal scribe',20,1,1);v.goal('upper crown archive',0,17,0);v.goal('secret submarine chart',0,-11,9);v.goal('abyssal ink treasury',0,-23,9)
    # Crown learns two actual higher reading levels instead of a hollow sculpture.
    v.disk(0,0,26,26,10,CUT);v.disk(0,0,27,34,9,AIR)
    supported_stair(v,-7,7,-7,-5,16,26,3,CUT)
    v.box(-8,26,-6,-6,26,-5,CUT);v.box(-8,27,-6,-6,29,-5,AIR)
    v.disk(0,0,36,36,9,CUT);v.disk(0,0,37,42,8,AIR)
    supported_stair(v,6,-5,6,7,26,36,3,CUT)
    v.box(5,36,6,7,36,8,CUT);v.box(5,37,6,7,39,8,AIR)
    for y in (27,37):
        for x,z in ((-5,-5),(5,-5),(-5,4),(5,4)):
            v.box(x-1,y,z-1,x+1,y,z+1,WOOD);v.set(x,y+1,z,LIGHT)
            v.box(x+1,y,z-1,x+1,y+3,z+1,BOOK)
        mosaic(v,0,0,y-1,3,PRISM,AMETHYST if y==37 else cyan)
    v.goal('mantle navigators collection',0,27,2);v.goal('upper mantle celestial chart chamber',0,37,2)
    # Two distinct chambers cut in the archive's existing below-world strata.
    v.box(-36,-13,-6,-25,-1,12,deep);v.box(-34,-11,-4,-26,-2,10,AIR)
    v.box(-34,-12,-4,-26,-12,10,CUT);v.box(-27,-11,2,-24,-8,5,AIR)
    v.box(-27,-12,2,-24,-12,5,CUT)
    for z in (-2,4,8):
        pillar(v,-33,z,-11,-2,COLUMN,PRISM)
        v.box(-33,-11,z-1,-31,-9,z+1,BOOK);v.set(-32,-8,z,LANTERN)
        v.box(-29,-11,z-1,-28,-11,z+1,WOOD);v.set(-28,-10,z,LIGHT)
    v.goal('western coral specimen chamber',-30,-11,3)
    v.box(22,-25,6,33,-13,18,deep);v.box(23,-23,7,31,-14,17,AIR)
    v.box(23,-24,7,31,-24,17,CUT)
    v.box(20,-23,10,25,-20,13,AIR);v.box(20,-24,10,25,-24,13,CUT)
    for z in (8,13,16):
        pillar(v,30,z,-23,-14,COLUMN,AMETHYST)
        v.box(28,-23,z-1,29,-21,z+1,BOOK);v.set(29,-20,z,LIGHT)
    v.box(25,-23,8,26,-23,10,WOOD);v.set(26,-22,9,LANTERN)
    v.goal('eastern abyssal pigment conservatory',27,-23,12)
    # Mantle relief panels contrast the round shell with upward carved ribs.
    for i in range(8):
        a=i*math.pi/4
        for y in (25,33,40):
            r=max(3,round(14*math.sqrt(max(.035,1-((y-28)/21)**2))))
            x=round(r*math.cos(a));z=round(r*math.sin(a))
            v.box(x-2,y,z-2,x+2,y+1,z+2,PRISM)
            v.box(x-1,y+2,z-1,x+1,y+3,z+1,shell)
            v.set(x,y+4,z,GOLD)
    # Connect the two new upper stair landings without overwriting the final treads.
    v.box(5,26,-6,9,26,-4,CUT);v.box(5,27,-6,9,29,-4,AIR)
    supported_stair(v,6,-5,6,7,26,36,3,CUT)
    v.box(4,36,7,7,36,8,CUT);v.box(4,37,7,7,39,8,AIR)
    v.box(6,30,-6,6,30,-5,AIR)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
