"""Obsidian Scorpion Bastion: ancient desert fortress formed around a massive carved scorpion."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_obsidian_scorpion_bastion"
CHESTS={
(-25,1,7):("Scorpion western armorer",[(4,"iron_ingot",3),(13,"obsidian",2),(22,"enchanted_book",1)]),
(25,1,7):("Scorpion eastern sentries",[(4,"gold_ingot",2),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,20,-7):("Scorpion carapace watch archive",[(4,"copper_ingot",3),(13,"paper",3),(22,"spyglass",1)]),
(0,-7,-13):("Scorpion upper intelligence vault",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)]),
(0,-18,15):("Scorpion stinger dynasty cache",[(4,"diamond",2),(13,"echo_shard",3),(22,"enchanted_book",1)])}
SPAWNERS={}
def obsidian_scorpion_bastion():
    v=Voxels(radius=76,low=-27,high=87)
    for x in range(-48,49):
        for z in range(-43,44):
            d=(x/48)**2+(z/44)**2
            if d<1+.09*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,SLATE if (x+z)%4 else 'red_sandstone')
    # massive armoured body, layered segmented plates with an accessible command gallery
    for y in range(1,32):
        rx=max(3,round(21*math.sqrt(max(.035,1-((y-15)/17)**2))))
        rz=max(4,round(26*math.sqrt(max(.035,1-((y-15)/17)**2))))
        for x in range(-rx,rx+1):
            for z in range(-rz,rz+1):
                d=(x/rx)**2+(z/rz)**2
                if .72<d<=1.05 or y==1:
                    v.set(x,y,z,DARK if (z//4)%2 else SLATE)
                    if abs(z)%5==0:v.set(x,y,z,COPPER if (x+y)%5 else GOLD)
    v.box(-11,29,-1,11,30,1,SLATE);v.box(-8,30,-1,8,31,1,SLATE)
    # eight angular articulated legs, exaggerated curved pincers with plated joints
    for side in (-1,1):
        for i,cz in enumerate((-16,-5,7,18)):
            p=(side*15,14,cz)
            for k in range(1,12):
                q=(side*(15+2*k),14+round(5*math.sin(math.pi*k/11))-k,cz+(i-1)*k//3)
                v.line(p,q,SLATE,2 if k<5 else 1);p=q
                if k in (3,7):v.box(q[0]-2,q[1]-1,q[2]-2,q[0]+2,q[1]+1,q[2]+2,COPPER)
            v.line(p,(p[0],0,p[2]),DARK,1);v.box(p[0]-2,0,p[2]-2,p[0]+2,2,p[2]+2,CUT)
        # actual separated claw silhouettes on shoulder
        p=(side*12,15,-18)
        for k in range(1,12):
            q=(side*(12+k),15+round(k*.25),-18-k)
            v.line(p,q,DARK,3 if k<8 else 2);p=q
        for direction in (-1,1):
            prev=p
            for j in range(1,12):
                q=(p[0]+side*direction*round(6*math.sin(math.pi*j/14)),p[1]+round(j*.5),p[2]-j)
                v.line(prev,q,SLATE,2 if j<6 else 1);v.set(q[0],q[1]+1,q[2],COPPER);prev=q
        v.set(*prev,GOLD)
    # contrasted sculpted rib ends, ancient heraldic patterns along the plated body.
    for side in (-1,1):
        for z in (-19,-12,-5,2,9,16):
            for y in range(13,25):
                rx=round(21*math.sqrt(max(.035,1-((y-15)/17)**2))*math.sqrt(max(.03,1-(z/26)**2)))
                x=side*rx
                v.box(x-1,y,z-1,x+1,y,z+1,SLATE)
                if y%3==0:v.set(x+side,y,z,IVORY)
            x=side*18
            v.box(x-2,10,z-2,x+2,11,z+2,COPPER)
            v.set(x,12,z,GOLD)
    # huge curving segmented tail and downward stinger, connected to thorax
    p=(0,22,18)
    for i in range(1,41):
        q=(round(4*math.sin(i*.15)),22+i,18+round(12*math.sin(i*math.pi/45)))
        r=4 if i<10 else 3 if i<30 else 2
        v.line(p,q,DARK,r)
        if i%5==0:v.box(q[0]-r-1,q[1],q[2]-r-1,q[0]+r+1,q[1],q[2]+r+1,COPPER)
        p=q
    for i in range(1,14):
        q=(round(4*math.sin((40+i)*.15)),62+round(6*math.sin(i*math.pi/14)),18-i*2)
        v.line(p,q,DARK,2 if i<9 else 1);p=q
    for i in range(1,7):
        q=(p[0],p[1]-1,p[2]-1);v.line(p,q,COPPER,1);p=q
    v.set(*p,GOLD)
    # fortified eye facade and accessible command gallery inside thorax
    for x in (-7,7):
        v.box(x-2,18,-23,x+2,21,-21,AMETHYST);v.set(x,20,-24,LIGHT)
        v.box(x-3,17,-24,x+3,17,-21,COPPER)
    v.box(-11,0,-13,11,0,13,CUT);v.box(-11,1,-13,11,8,13,AIR)
    v.box(-4,1,13,4,6,16,AIR);v.box(-4,0,13,4,0,30,CUT)
    arch(v,0,1,15,5,10,2,CUT,COPPER)
    for x in (-10,10):
        for z in (-8,0,8):pillar(v,x,z,1,8,COLUMN,GOLD)
        v.box(x-1,1,-3,x+1,1,0,WOOD);v.set(x,2,-1,LIGHT)
    # flank armory and sentry wings with projecting dark relief façades
    for side in (-1,1):
        cx=side*26
        v.box(cx-8,0,-3,cx+8,10,17,DARK);v.box(cx-7,1,-2,cx+7,9,16,AIR)
        v.box(cx-4,1,17,cx+4,6,20,AIR)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,17,1,11,COLUMN,COPPER)
        v.box(cx-9,11,-4,cx+9,12,18,CUT)
        for y in range(13,20):
            r=max(1,8-(y-13))
            v.box(cx-r,y,-3,cx+r,y,17,SLATE if y%3 else CUT)
        for z in (1,12):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,3,z+2,BOOK)
        for z in (0,7,14):
            x=cx+side*8
            v.box(x,3,z-1,x,6,z+1,PURPLE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,9,COLUMN,COPPER)
            v.box(x+side,7,z-2,x+side,7,z+2,CUT)
        v.box(min(cx,0),0,20,max(cx,0),0,23,CUT);v.box(min(cx,0),1,20,max(cx,0),3,23,AIR)
    # distinct front guard towers with cut angled defensive roof, armor relief and separate posts.
    for side in (-1,1):
        cx=side*19;cz=25
        v.octagon(cx,cz,0,0,5,CUT);v.octagon(cx,cz,1,16,5,SLATE,3)
        v.octagon(cx,cz,1,15,3,AIR);v.box(cx-2,1,cz-5,cx+2,5,cz+5,AIR)
        for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):pillar(v,cx+dx,cz+dz,1,16,COLUMN,COPPER)
        for y in range(17,26):
            r=max(0,5-(y-17)//2);v.octagon(cx,cz,y,y,r,DARK if y%3 else CUT)
        finial(v,cx,cz,26,GOLD)
        v.box(min(cx,0),0,26,max(cx,0),0,28,CUT);v.box(min(cx,0),1,26,max(cx,0),3,28,AIR)
    # high command gallery overlooking entrance, actual ascent
    v.box(-10,19,-13,10,19,10,CUT);v.box(-10,20,-13,10,24,10,AIR)
    for x in (-9,9):
        v.box(x-1,20,-10,x+1,20,-7,WOOD);v.set(x,21,-8,LIGHT);v.box(x,20,2,x,23,5,BOOK)
    supported_stair(v,-6,26,-6,7,0,19,3,CUT)
    v.box(-7,19,6,-5,19,7,CUT);v.box(-7,20,6,-5,22,7,AIR)
    # two connected subterranean intelligence levels
    v.box(-13,-10,-20,13,-1,7,DARK);v.box(-11,-7,-18,11,-2,5,AIR);v.box(-11,-8,-18,11,-8,5,CUT)
    supported_stair(v,7,6,7,-10,0,-8,3,CUT)
    for x in (-9,9):
        for z in (-15,-7,1):pillar(v,x,z,-7,-2,COLUMN,COPPER)
        v.box(x-1,-7,-14,x+1,-6,-12,SLATE);v.set(x,-5,-13,AMETHYST)
    v.box(-15,-21,5,15,-11,28,SLATE);v.box(-13,-18,7,13,-12,26,AIR);v.box(-13,-19,7,13,-19,26,CUT)
    supported_stair(v,-9,0,-9,18,-8,-19,3,CUT)
    for x in (-10,10):
        for z in (12,21):
            pillar(v,x,z,-18,-12,COLUMN,COPPER);v.box(x-2,-18,z-1,x+2,-17,z+1,CUT);v.set(x,-16,z,AMETHYST)
    v.box(-4,-18,21,4,-17,24,GOLD);v.box(-3,-16,22,3,-16,23,IVORY);v.set(0,-15,23,LIGHT)
    v.box(-8,-19,17,-6,-19,20,CUT);v.box(-8,-18,17,-6,-16,20,AIR)
    v.goal('bastion avenue',0,1,27);v.goal('west armory',-26,1,13);v.goal('east sentries',26,1,13);v.goal('command courtyard',0,1,0);v.goal('high watch archive',0,20,-5);v.goal('upper intelligence vault',0,-7,-11);v.goal('deep dynasty cache',0,-18,18)
    for side in (-1,1):v.goal('forward guard tower '+str(side),side*19,1,25)
    # Inhabited armoury mezzanines, contrasting observatory and heraldic lofts.
    for side in (-1,1):
        cx=side*26
        v.box(cx-6,7,-2,cx+6,7,16,CUT)
        v.box(cx-6,8,-2,cx+6,10,16,AIR)
        v.box(cx-7,8,-2,cx-7,10,16,DARK);v.box(cx+7,8,-2,cx+7,10,16,DARK)
        for z in (0,7,14):
            x=cx+side*8
            v.box(x,8,z-1,x,10,z+1,PURPLE if side<0 else ICE)
            v.box(x+side,7,z-2,x+side*2,7,z+2,COPPER)
            for dz in (-2,2):pillar(v,x+side,z+dz,7,12,COLUMN,COPPER)
            v.box(x+side,11,z-2,x+side*2,11,z+2,CUT)
            v.set(x+side,12,z,GOLD)
        for y in range(13,20):
            r=max(1,8-(y-13))
            v.box(cx-r-1,y,17,cx-r,y,18,CUT);v.box(cx+r,y,17,cx+r+1,y,18,CUT)
        v.box(cx-5,8,-1,cx-3,8,2,WOOD);v.set(cx-4,9,0,LANTERN)
        v.box(cx+3,8,12,cx+5,9,14,BOOK)
        supported_stair(v,cx-5,15,cx-5,5,0,7,3,CUT)
        v.goal('armoury heraldic loft' if side<0 else 'sentry observation loft',cx,8,3)
    # Subterranean memorial alcove off the lower dynastic cache.
    v.box(12,-21,14,20,-11,25,SLATE);v.box(13,-18,15,19,-12,24,AIR)
    v.box(12,-19,16,19,-19,23,CUT);v.box(12,-18,18,14,-14,21,AIR)
    for z in (15,24):pillar(v,19,z,-18,-12,COLUMN,COPPER)
    v.box(18,-18,18,19,-17,21,IVORY);v.set(19,-16,20,AMETHYST)
    v.goal('hidden memorial chapel',16,-18,20)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
