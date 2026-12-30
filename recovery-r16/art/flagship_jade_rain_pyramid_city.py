"""Jade Rain Pyramid City: inhabited ceremonial terraces, serpent stair, two buried archives."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_jade_rain_pyramid_city"
CHESTS={
(-30,1,14):("Jade Rain western jade guild",[(4,"emerald",3),(13,"amethyst_shard",3),(22,"enchanted_book",1)]),
(30,1,14):("Jade Rain eastern obsidian guild",[(4,"obsidian",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(-24,17,-4):("Jade Rain west terrace priest",[(4,"gold_ingot",3),(13,"paper",3),(22,"enchanted_book",1)]),
(0,39,-6):("Jade Rain rain shrine",[(4,"lapis_lazuli",4),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,-7,-13):("Jade Rain upper offering vault",[(4,"echo_shard",3),(13,"gold_ingot",2),(22,"enchanted_book",1)]),
(0,-18,15):("Jade Rain hidden dynasty chamber",[(4,"diamond",2),(13,"echo_shard",3),(22,"enchanted_book",1)])}
SPAWNERS={}
def jade_rain_pyramid_city():
    v=Voxels(radius=76,low=-27,high=87)
    for x in range(-52,53):
        for z in range(-48,49):
            d=(x/52)**2+(z/49)**2
            if d<1+.10*math.sin(x*.71+z*.43):v.box(x,-5,z,x,0,z,STONE if (x+z)%4 else MOSS)
    # nine distinct stepped terraces with deep carved shadow courses and corner reliefs
    for i in range(9):
        y=1+i*4;r=39-i*4
        v.box(-r,y,-r-6,r,y+3,r-6,STONE)
        v.box(-r-1,y+3,-r-7,r+1,y+3,r-5,CUT)
        for side in (-1,1):
            z=-6+side*r
            for x in range(-r+4,r-3,6):
                v.box(x-2,y,z,x+2,y+2,z,MOSS)
                v.box(x-1,y+1,z+side,x+1,y+2,z+side,PRISM)
                v.set(x,y+3,z+side,GOLD)
            x=side*r
            for zz in range(-r-2,r-9,6):
                v.box(x,y,zz-2,x,y+2,zz+2,MOSS)
                v.box(x+side,y+1,zz-1,x+side,y+2,zz+1,PRISM)
                v.set(x+side,y+3,zz,GOLD)
    # grand processional stairs across forward terrace, flanking sculpted serpent reliefs
    supported_stair(v,0,45,0,-1,0,38,7,CUT)
    for side in (-1,1):
        p=(side*5,1,40)
        for z in range(40,-3,-1):
            y=1+round((40-z)*37/42)
            q=(side*5,y,z)
            v.line(p,q,PRISM,1);v.box(side*5-1,y,z,side*5+1,y,z,GOLD if z%5==0 else TEAL);p=q
        v.box(side*5-2,2,39,side*5+2,6,43,PRISM)
        v.box(side*5-1,4,43,side*5+1,5,44,DARK);v.set(side*5,6,44,GOLD)
        for z in range(38,1,-7):
            y=round((45-z)*38/46)
            v.box(side*7-1,y, z-1,side*7+1,y+2,z+1,COLUMN)
    # carved accessible upper rain shrine and surrounding astronomical relief
    v.box(-9,38,-14,9,38,0,CUT);v.box(-8,39,-13,8,47,0,PRISM)
    v.box(-7,39,-12,7,46,-1,AIR);v.box(-4,39,0,4,45,1,AIR)
    for x in (-8,-3,3,8):
        pillar(v,x,0,39,48,COLUMN,GOLD)
        v.box(x-1,47,-1,x+1,48,1,CUT)
    for y in range(48,57):
        r=max(0,8-(y-48)//2)
        v.box(-r,y,-13,r,y,0,TEAL if y%3 else CUT)
    v.box(-4,57,-12,4,58,-1,GOLD)
    for x in (-3,3):
        v.box(x-1,39,-10,x+1,39,-8,WOOD);v.set(x,40,-9,LIGHT)
    # two accessible lateral terrace priest galleries, large deep ceremonial carved portals
    for side in (-1,1):
        cx=side*24
        v.box(cx-6,16,-12,cx+6,25,5,STONE);v.box(cx-5,17,-11,cx+5,24,4,AIR)
        v.box(cx-3,17,5,cx+3,22,6,AIR)
        for dx in (-6,-2,2,6):pillar(v,cx+dx,5,17,26,COLUMN,TEAL)
        v.box(cx-7,26,-13,cx+7,27,6,CUT)
        for y in range(28,34):
            r=max(1,7-(y-28))
            v.box(cx-r,y,-12,cx+r,y,5,PRISM if y%3 else CUT)
        for z in (-8,0):
            v.box(cx-4,17,z,cx-2,17,z+2,WOOD);v.set(cx-3,18,z+1,LIGHT)
            v.box(cx+3,17,z,cx+4,20,z+2,BOOK)
    # lower civic districts, local carved courtyard guild rooms and independent side stairs
    for side in (-1,1):
        cx=side*30
        v.box(cx-8,0,9,cx+8,10,26,STONE);v.box(cx-7,1,10,cx+7,9,25,AIR)
        v.box(cx-4,1,26,cx+4,6,28,AIR)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,26,1,11,COLUMN,GOLD)
        v.box(cx-9,11,8,cx+9,12,27,CUT)
        for y in range(13,20):
            r=max(1,8-(y-13))
            v.box(cx-r,y,9,cx+r,y,26,TEAL if y%3 else CUT)
        for z in (12,21):
            v.box(cx-5,1,z,cx-3,1,z+2,WOOD);v.set(cx-4,2,z+1,LIGHT)
            v.box(cx+5,1,z,cx+6,4,z+2,BOOK)
        v.box(min(cx,0),0,29,max(cx,0),0,32,CUT);v.box(min(cx,0),1,29,max(cx,0),3,32,AIR)
        supported_stair(v,cx+side*2,30,cx+side*2,9,0,16,3,CUT)
        v.box(min(cx,cx+side*2),16,6,max(cx,cx+side*2),16,9,CUT)
        v.box(min(cx,cx+side*2),17,6,max(cx,cx+side*2),19,9,AIR)
    # Rear sanctuary façade: deep stone niches, carved rain-mask plaques and planted terrace gardens.
    for i in range(7):
        y=1+i*4;r=39-i*4;z=-r-6
        for x in range(-r+5,r-3,7):
            v.box(x-2,y,z-1,x+2,y+2,z,CUT)
            v.box(x-1,y+1,z-2,x+1,y+2,z-1,PRISM)
            v.set(x-1,y+2,z-3,GOLD);v.set(x+1,y+2,z-3,GOLD)
            v.box(x-1,y,z-2,x+1,y,z-2,TEAL)
        if i in (0,2,4):
            for x in (-r+4,r-4):
                v.box(x-2,y+4,z+1,x+2,y+4,z+4,GARDEN)
                v.column(x,z+3,y+5,y+8,LOG);v.disk(x,z+3,y+8,y+9,3,LEAF)
    # Secondary residential/temple side pavilions, asymmetric relief walls.
    for cx,cz,h in ((-40,-6,9),(40,-6,12),(-33,-27,11),(33,-27,14)):
        v.box(cx-5,0,cz-4,cx+5,h,cz+4,STONE);v.box(cx-4,1,cz-3,cx+4,h-1,cz+3,AIR)
        v.box(cx-2,1,cz+4,cx+2,5,cz+4,AIR)
        for dx in (-5,5):pillar(v,cx+dx,cz+4,1,h+1,COLUMN,GOLD)
        v.box(cx-6,h+1,cz-5,cx+6,h+1,cz+5,CUT)
        for y in range(h+2,h+6):
            rr=max(1,5-(y-h-2))
            v.box(cx-rr,y,cz-4,cx+rr,y,cz+4,TEAL if y%3 else CUT)
        v.box(cx-3,1,cz-2,cx-1,1,cz,WOOD);v.set(cx-2,2,cz-1,LIGHT)
        v.box(cx+2,1,cz-2,cx+3,3,cz,BOOK)
    # actual dry subterranean corridor and lower royal room, detached from above terrain
    v.box(-13,-10,-20,13,-1,7,DARK);v.box(-11,-7,-18,11,-2,5,AIR);v.box(-11,-8,-18,11,-8,5,CUT)
    # separate stone stair tunnel from plaza along side of pyramid, not surface assumptions
    supported_stair(v,13,33,13,14,0,-8,3,CUT)
    v.box(10,-8,-7,14,-8,14,CUT);v.box(10,-7,-7,14,-5,14,AIR)
    for x in (-9,9):
        for z in (-15,-7,1):pillar(v,x,z,-7,-2,COLUMN,GOLD)
        v.box(x-1,-7,-14,x+1,-6,-12,SLATE);v.set(x,-5,-13,IVORY)
    v.box(-15,-21,5,15,-11,28,SLATE);v.box(-13,-18,7,13,-12,26,AIR);v.box(-13,-19,7,13,-19,26,CUT)
    supported_stair(v,-9,0,-9,18,-8,-19,3,CUT)
    for x in (-10,10):
        for z in (12,21):
            pillar(v,x,z,-18,-12,COLUMN,GOLD);v.box(x-2,-18,z-1,x+2,-17,z+1,CUT);v.set(x,-16,z,AMETHYST)
    v.box(-4,-18,21,4,-17,24,GOLD);v.box(-3,-16,22,3,-16,23,IVORY);v.set(0,-15,23,LIGHT)
    for x,z in ((-40,30),(40,30),(-44,-16),(44,-16)):
        v.octagon(x,z,0,0,5,CUT);v.octagon(x,z,1,1,4,GARDEN)
        v.column(x,z,2,7,LOG);v.disk(x,z,6,8,4,LEAF);v.set(x,9,z,LEAF2)
    # Ground processional junction routes around the great stair and into both guild courts.
    v.box(-33,0,42,33,0,45,CUT);v.box(-33,1,42,33,3,45,AIR)
    for x in (-30,30):
        v.box(x-2,0,29,x+2,0,43,CUT);v.box(x-2,1,29,x+2,3,43,AIR)
    v.box(12,0,34,14,0,43,CUT);v.box(12,1,34,14,3,43,AIR)
    # Re-cut last tread and shrine entry after upper walls/floor were authored.
    supported_stair(v,0,45,0,-1,0,38,7,CUT)
    v.box(-4,39,-2,4,43,1,AIR);v.box(-4,38,-2,4,38,-1,CUT)
    # Secondary residential pavilions connect via explicit outer footpaths.
    for side in (-1,1):
        x=side*45
        v.box(x-1,0,-23,x+1,0,31,CUT);v.box(x-1,1,-23,x+1,3,31,AIR)
        v.box(min(x,side*30),0,29,max(x,side*30),0,31,CUT);v.box(min(x,side*30),1,29,max(x,side*30),3,31,AIR)
        for cx,cz in ((side*40,-6),(side*33,-27)):
            v.box(min(cx,x),0,cz+5,max(cx,x),0,cz+6,CUT);v.box(min(cx,x),1,cz+5,max(cx,x),3,cz+6,AIR)
            v.box(cx-2,0,cz+3,cx+2,0,cz+6,CUT);v.box(cx-2,1,cz+3,cx+2,4,cz+6,AIR)
    for x in (-47,47):
        v.column(x,-16,0,8,LOG);v.box(min(x,(-44 if x<0 else 44)),7,-16,max(x,(-44 if x<0 else 44)),7,-16,LOG)
    # Relief on the eastern/western sloping facades becomes deep
    # carved rain-mask architecture. Different masks and crenellated
    # profiles, inset cheek plates, layered cornices and recessed eyes.
    for side in (-1,1):
        for i in (0,2,4,6):
            y=1+i*4;r=39-i*4;x=side*r;z=-14+(i%3)*3
            v.box(x,y,z-4,x+side*2,y+3,z+4,CUT)
            v.box(x+side*2,y+1,z-3,x+side*3,y+2,z+3,PRISM)
            for zz in (z-2,z+2):
                v.box(x+side*3,y+2,zz-1,x+side*4,y+3,zz+1,DARK)
                v.set(x+side*4,y+3,zz,GOLD)
            v.box(x+side*2,y,z-1,x+side*4,y+1,z+1,TEAL)
            v.box(x,y+3,z-5,x+side*3,y+4,z+5,STONE)
            v.box(x+side*2,y+4,z-3,x+side*3,y+5,z+3,GOLD)
    # A true inhabited raised west civic gallery above the lower guild:
    # platform is a sculpted extension of the stepped pyramid, with
    # independent angular classroom, deep decorative portal and balcony.
    v.box(-39,13,-8,-25,16,6,STONE)
    v.box(-39,16,-8,-24,16,6,CUT)
    v.box(-39,17,-8,-30,25,5,PRISM)
    v.box(-38,17,-7,-31,24,4,AIR)
    v.box(-30,17,-2,-29,21,2,AIR)
    for x in (-39,-35,-30):
        pillar(v,x,5,17,26,COLUMN,GOLD)
        v.box(x-1,24,5,x+1,26,6,CUT)
    for z in (-5,0,3):
        v.box(-39,19,z-1,-40,22,z+1,TEAL)
        v.box(-40,18,z-2,-39,18,z+2,GOLD)
    for y in range(26,35):
        rr=max(1,5-(y-26)//2);v.box(-35-rr,y,-2-rr,-35+rr,y,-2+rr,TEAL if y%3 else CUT)
    v.box(-36,17,-6,-32,17,-5,WOOD);v.set(-34,18,-6,LIGHT)
    v.box(-38,17,-4,-38,20,2,BOOK)
    v.box(-30,16,-2,-24,16,2,CUT);v.box(-30,17,-2,-24,19,2,AIR)
    # Elevated eastern open astronomical garden, genuine terraces with
    # an observatory pavilion and planting beds, nonmatching silhouette.
    v.box(25,12,-10,38,16,7,STONE);v.box(25,16,-10,38,16,7,CUT)
    for x in (29,37):
        for z in (-9,-1):pillar(v,x,z,17,24,COLUMN,TEAL)
    for z in (-9,-1):arch(v,33,17,z,4,7,1,IVORY,GOLD)
    v.box(28,25,-10,38,25,0,CUT)
    for y in range(26,35):
        rr=max(1,5-(y-26)//2);v.octagon(33,-5,y-1,y,rr,PRISM,max(0,rr-2))
    finial(v,33,-5,35,GOLD)
    v.box(31,17,-8,35,17,-6,STONE);v.set(33,18,-7,AMETHYST)
    for x,z in ((30,5),(36,4)):
        v.box(x-1,17,z-1,x+1,17,z+1,GARDEN);v.set(x,18,z,LEAF2)
    v.box(24,16,-2,31,16,2,CUT);v.box(24,17,-2,31,19,2,AIR)
    v.box(31,16,-4,33,16,2,CUT);v.box(31,17,-4,33,19,2,AIR)
    v.goal('pyramid causeway',0,1,45);v.goal('west jade guild',-30,1,21);v.goal('east obsidian guild',30,1,21);v.goal('west terrace priest house',-24,17,1);v.goal('east terrace priest house',24,17,1);v.goal('rain sanctuary',0,39,-3);v.goal('upper crypt',0,-7,-11);v.goal('deep dynasty chamber',0,-18,18)
    for i,(cx,cz) in enumerate(((-40,-6),(40,-6),(-33,-27),(33,-27))):
        v.goal('side pavilion '+str(i),cx,1,cz+1)
    v.goal('West raised priest classroom',-34,17,0)
    v.goal('East upper astronomical pavilion',33,17,-4)
    v.goal('East botanical terrace',33,17,4)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
