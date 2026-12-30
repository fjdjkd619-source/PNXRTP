"""Golden Scarab Tomb City: monumental beetle-shaped necropolis, two crypt strata and court."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_golden_scarab_tomb_city"
CHESTS={
(-25,1,7):("Scarab embalmer guild",[(4,"gold_ingot",3),(13,"glass_bottle",3),(22,"enchanted_book",1)]),
(25,1,7):("Scarab offering guild",[(4,"emerald",2),(13,"lapis_lazuli",3),(22,"enchanted_book",1)]),
(0,-7,-13):("Scarab upper sarcophagus",[(4,"gold_ingot",4),(13,"echo_shard",3),(22,"enchanted_book",1)]),
(0,-18,15):("Scarab hidden royal tomb",[(4,"diamond",2),(13,"echo_shard",3),(22,"enchanted_book",1)]),
(0,20,2):("Scarab solar observatory",[(4,"quartz",4),(13,"gold_ingot",2),(22,"spyglass",1)])}
SPAWNERS={}
def golden_scarab_tomb_city():
    v=Voxels(radius=65,low=-27,high=87)
    for x in range(-46,47):
        for z in range(-39,40):
            d=(x/46)**2+(z/39)**2
            if d<1+.08*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,SAND if (x+z)%4 else 'red_sandstone')
    # stepped processional hill, four side terraces and monumental beetle shell
    for y in range(1,34):
        rx=max(3,round(25*math.sqrt(max(.035,1-((y-16)/18)**2))))
        rz=max(4,round(29*math.sqrt(max(.035,1-((y-16)/18)**2))))
        for x in range(-rx,rx+1):
            for z in range(-rz,rz+1):
                d=(x/rx)**2+(z/rz)**2
                if .72<d<=1.05 or y==1:
                    mat= TEAL if (abs(x)>3 and (z//4)%2==0) else GOLD if (x+y+z)%7==0 else CUT
                    v.set(x,y,z,mat)
    for y in range(12,35):
        rr=round(8*math.sqrt(max(.04,1-((y-23)/12)**2)))
        v.box(-2,y,-rr-15,2,y,rr+15,GOLD)
    # sculptural head with six curved legs, horn crest and raised eye inlays
    for x in range(-11,12):
        for y in range(10,28):
            for z in range(-36,-16):
                if (x/11)**2+((y-19)/9)**2+((z+25)/12)**2<=1.05:
                    v.set(x,y,z,CUT if (x+y+z)%6 else GOLD)
    for side in (-1,1):
        for i,cz in enumerate((-16,0,16)):
            p=(side*16,15,cz)
            for k in range(1,11):
                q=(side*(16+2*k),15+round(5*math.sin(math.pi*k/10))-k,cz+(i-1)*k//2);v.line(p,q,IVORY,2 if k<6 else 1);p=q
            v.line(p,(p[0],0,p[2]),SAND,1)
            v.box(p[0]-2,0,p[2]-2,p[0]+2,2,p[2]+2,GOLD)
        v.box(side*7,20,-34,side*10,23,-32,DARK);v.set(side*9,22,-35,GOLD)
        # gilded ribs following beetle carapace with alternating stone and enamel
        for z in range(-22,23,5):
            for y in range(16,30):
                rr=round(25*math.sqrt(max(.035,1-((y-16)/18)**2))*math.sqrt(max(.03,1-(z/29)**2)))
                x=side*rr
                v.box(x-1,y,z-1,x+1,y,z+1,GOLD if y%3 else CUT)
    # varied carved shell glyphs and segmented leg-joint bands
    for side in (-1,1):
        for i,cz in enumerate((-16,0,16)):
            x=side*24;y=16+round(5*math.sin(math.pi*4/10))-4
            v.box(x-2,y-1,cz-2,x+2,y,cz+2,GOLD)
            for z in range(cz-2,cz+3):v.set(x+side,y+1,z,CUT)
        for z in (-15,-5,5,15):
            for y in range(9,18):
                rr=round(25*math.sqrt(max(.035,1-((y-16)/18)**2))*math.sqrt(max(.03,1-(z/29)**2)))
                x=side*rr
                v.box(x-1,y,z-1,x+1,y,z+1,CUT)
                if y%3==0:v.set(x+side,y,z,GOLD)
    # solar disk framed by beetle antennae
    for side in (-1,1):
        p=(side*8,25,-25)
        for k in range(1,17):
            q=(side*(8+k//2),25+k,-25-k//5);v.line(p,q,GOLD,1);p=q
    for x in range(-10,11):
        for y in range(31,52):
            d=x*x+(y-41)**2
            if d<=104:v.box(x,y,-28,x,y,-25,GOLD if d>70 else 'orange_stained_glass')
    v.box(-3,27,-28,3,33,-25,CUT)
    # front processional nave and two independent chambers
    v.box(-13,0,-13,13,9,13,SAND);v.box(-11,1,-12,11,8,12,AIR)
    v.box(-5,1,13,5,6,16,AIR);v.box(-4,0,13,4,0,29,CUT)
    arch(v,0,1,15,6,10,2,CUT,GOLD)
    for x in (-10,10):
        for z in (-8,0,8):pillar(v,x,z,1,8,COLUMN,GOLD)
        v.box(x-1,1,-3,x+1,1,0,WOOD);v.set(x,2,-1,LIGHT)
    for side in (-1,1):
        cx=side*26
        v.box(cx-8,0,-4,cx+8,8,15,SAND);v.box(cx-7,1,-3,cx+7,7,14,AIR)
        v.box(cx-4,1,15,cx+4,5,19,AIR)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,15,1,9,COLUMN,GOLD)
        v.box(cx-9,9,-5,cx+9,9,16,CUT)
        for y in range(10,18):
            r=max(1,8-(y-10))
            v.box(cx-r,y,-4,cx+r,y,15,TEAL if y%3 else CUT)
        for z in (0,10):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,3,z+2,BOOK)
        v.box(min(cx,0),0,19,max(cx,0),0,22,CUT);v.box(min(cx,0),1,19,max(cx,0),3,22,AIR)
    # carved exterior trade halls, ceremonial obelisks and planted local courts
    for side in (-1,1):
        cx=side*26
        for z in (0,7,14):
            x=cx+side*8
            v.box(x,3,z-1,x,6,z+1,BLUE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,8,COLUMN,GOLD)
            v.box(x+side,7,z-2,x+side,7,z+2,CUT)
        for z,h in ((-21,15),(24,12)):
            x=side*34
            v.box(x-3,0,z-3,x+3,1,z+3,CUT)
            for y in range(2,h+1):
                r=max(0,2-(y-2)//6);v.box(x-r,y,z-r,x+r,y,z+r,SAND)
            v.set(x,h+1,z,GOLD)
    # upper observatory within the carapace and graded stair
    v.box(-10,19,-13,10,19,10,CUT);v.box(-10,20,-13,10,24,10,AIR)
    for x in (-9,9):
        for z in (-9,3):pillar(v,x,z,20,24,COLUMN,GOLD)
        v.box(x-1,20,-3,x+1,20,0,WOOD);v.set(x,21,-1,LIGHT)
    supported_stair(v,-6,25,-6,6,0,19,3,CUT)
    v.box(-7,19,5,-5,19,6,CUT);v.box(-7,20,5,-5,22,6,AIR)
    # first subterranean chamber with sarcophagi, axial staircase
    v.box(-13,-10,-20,13,-1,7,DARK);v.box(-11,-7,-18,11,-2,5,AIR);v.box(-11,-8,-18,11,-8,5,CUT)
    supported_stair(v,7,6,7,-10,0,-8,3,CUT)
    for x in (-9,9):
        for z in (-15,-7,1):pillar(v,x,z,-7,-2,COLUMN,GOLD)
        v.box(x-1,-7,-14,x+1,-6,-12,SLATE);v.set(x,-5,-13,IVORY)
    # independently accessible deep royal burial level, axial descent and four chambers
    v.box(-15,-21,5,15,-11,28,SLATE);v.box(-13,-18,7,13,-12,26,AIR);v.box(-13,-19,7,13,-19,26,CUT)
    supported_stair(v,-9,0,-9,18,-8,-19,3,CUT)
    for x in (-10,10):
        for z in (12,21):
            pillar(v,x,z,-18,-12,COLUMN,GOLD)
            v.box(x-2,-18,z-1,x+2,-17,z+1,CUT);v.set(x,-16,z,AMETHYST)
    v.box(-4,-18,21,4,-17,24,GOLD);v.box(-3,-16,22,3,-16,23,IVORY);v.set(0,-15,23,LIGHT)
    for x in (-7,7):v.box(x,-18,24,x,-14,25,BOOK)
    v.box(-8,-19,17,-6,-19,20,CUT);v.box(-8,-18,17,-6,-16,20,AIR)
    v.goal('processional road',0,1,26);v.goal('embalmer workshop',-26,1,12);v.goal('offering hall',26,1,12);v.goal('central nave',0,1,-3);v.goal('solar observatory',0,20,5);v.goal('upper crypt',0,-7,-11);v.goal('deep burial hall',0,-18,18)
    # An external mortuary temple at the west leg and open eastern funerary garden.
    v.box(-39,0,-12,-29,0,1,CUT);v.box(-39,1,-12,-29,9,1,SAND)
    v.box(-38,1,-11,-30,8,0,AIR);v.box(-36,1,1,-32,5,3,AIR)
    v.box(-35,0,1,-33,0,19,CUT);v.box(-35,1,1,-33,3,19,AIR)
    for x in (-39,-35,-29):
        pillar(v,x,1,1,10,COLUMN,GOLD)
        v.box(x-1,10,0,x+1,11,2,CUT)
    for z in (-10,-6,-2):
        v.box(-39,4,z-1,-39,7,z+1,BLUE)
        v.box(-40,3,z-2,-38,3,z+2,GOLD)
        for zz in (z-2,z+2):pillar(v,-40,zz,3,9,COLUMN,GOLD)
    for y in range(10,18):
        r=max(1,6-(y-10)//2);v.box(-34-r,y,-13,-34+r,y,2,TEAL if y%2 else CUT)
    v.box(-37,1,-10,-35,1,-7,WOOD);v.set(-36,2,-9,LIGHT)
    v.box(-32,1,-9,-31,3,-7,BOOK)
    v.box(29,0,-13,39,0,0,CUT)
    for x,z,h in ((30,-11,11),(37,-11,8),(30,-3,6),(37,-3,9)):
        pillar(v,x,z,1,h,COLUMN,GOLD)
        v.box(x-1,h,z-1,x+1,h,z+1,TEAL)
    v.box(29,8,-11,38,8,-10,CUT)
    v.box(29,8,-4,38,8,-3,CUT)
    v.box(30,0,1,35,0,19,CUT);v.box(30,1,1,35,3,19,AIR)
    for z in (-9,-5):
        v.box(32,0,z-1,35,0,z+1,GARDEN);v.set(33,1,z,LEAF)
    # Radial funerary chapels added on the deepest stratum; no new identical chest.
    for side in (-1,1):
        cx=side*20
        v.box(cx-6,-21,10,cx+6,-11,23,SLATE)
        v.box(cx-5,-18,11,cx+5,-12,22,AIR)
        v.box(cx-5,-19,11,cx+5,-19,22,CUT)
        v.box(min(side*12,side*17),-18,15,max(side*12,side*17),-14,18,AIR)
        for z in (12,21):
            pillar(v,cx+side*4,z,-18,-12,COLUMN,GOLD)
            v.box(cx-2,-18,z-1,cx+2,-17,z+1,CUT)
            v.set(cx,-16,z,AMETHYST if side<0 else BLUE)
        v.box(cx+side*3,-18,15,cx+side*4,-16,18,BOOK)
    v.goal('western mortuary chapel',-34,1,-4);v.goal('eastern sunset garden',34,1,-7)
    v.goal('deep funerary inscription chapel',-20,-18,17);v.goal('deep offering chapel',20,-18,17)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
