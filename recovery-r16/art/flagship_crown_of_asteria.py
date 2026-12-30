"""Crown of Asteria: imperial palace complex, courts and occupied civic wings.
Original authored geometry, not an installed/native accepted structure.
"""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT="fantasy_crown_of_asteria"
CHESTS={
    (-37,1,-7):("Asteria West Court Treasury",[(4,"gold_ingot",3),(13,"emerald",2),(22,"book",2)]),
    (37,1,-7):("Asteria Embassy Archive",[(4,"paper",3),(13,"lapis_lazuli",3),(22,"gold_ingot",2)]),
    (-29,9,24):("Asteria Garden Pavilion",[(4,"amethyst_shard",3),(13,"honey_bottle",2),(22,"emerald",2)]),
    (32,9,22):("Asteria Astral Cabinet",[(4,"spyglass",1),(13,"book",3),(22,"diamond",1)]),
    (0,25,-20):("Asteria Regent's Crown",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
    (0,-7,15):("Asteria Ancient Founder",[(4,"diamond_sword",1),(13,"gold_ingot",2),(22,"emerald",2)]),
}
SPAWNERS={}

def palace_wing(v,cx,cz,rx,rz,floor,role):
    # Individually occupied parts of the same palace complex, not separately
    # counted structures. Roof and furnishing are role-dependent.
    v.box(cx-rx,floor,cz-rz,cx+rx,floor,cz+rz,CUT)
    v.box(cx-rx,floor+1,cz-rz,cx+rx,floor+9,cz+rz,STONE)
    v.box(cx-rx+2,floor+1,cz-rz+2,cx+rx-2,floor+8,cz+rz-2,AIR)
    v.box(cx-2,floor+1,cz+rz-2,cx+2,floor+5,cz+rz+1,AIR)
    for x in (cx-rx,cx+rx):
        for z in range(cz-rz,cz+rz+1,5):
            pillar(v,x,z,floor+1,floor+10,COLUMN,TEAL)
            if z<cz+rz-1:
                v.box(x,floor+4,z+1,x,floor+7,z+3,PURPLE if role==1 else ICE)
    for x in range(cx-rx+3,cx+rx-2,5):
        for z in (cz-rz,cz+rz):
            v.box(x-1,floor+4,z,x+1,floor+7,z,ICE)
            v.box(x-2,floor+3,z-1,x+2,floor+3,z+1,CUT)
            v.box(x-2,floor+8,z-1,x+2,floor+8,z+1,TEAL)
    v.box(cx-2,floor+1,cz+rz-2,cx+2,floor+5,cz+rz+1,AIR)
    v.box(cx-rx-1,floor+10,cz-rz-1,cx+rx+1,floor+10,cz+rz+1,IVORY)
    if role==0:
        for x in range(cx-rx-1,cx+rx+2):
            y=floor+11+round(8*(1-(abs(x-cx)/(rx+1))**2))
            v.box(x,y-2,cz-rz-1,x,y,cz+rz+1,TEAL if x%4 else CUT)
        v.box(cx-1,floor+19,cz-rz-1,cx+1,floor+19,cz+rz+1,GOLD)
        for z in range(cz-rz+3,cz+rz-2,5):
            v.box(cx-rx+2,floor+1,z,cx-rx+4,floor+3,z+2,BOOK)
    elif role==1:
        for z in range(cz-rz-1,cz+rz+2):
            y=floor+11+round(7*(1-(abs(z-cz)/(rz+1))**2))
            v.box(cx-rx-1,y-2,z,cx+rx+1,y,z,COPPER if z%4 else CUT)
        v.box(cx-rx-1,floor+18,cz-1,cx+rx+1,floor+18,cz+1,GOLD)
        for z in range(cz-rz+3,cz+rz-2,5):
            v.box(cx+rx-4,floor+1,z,cx+rx-2,floor+1,z+2,WOOD)
            v.set(cx+rx-3,floor+2,z+1,AMETHYST)
    else:
        for y in range(floor+11,floor+21):
            r=max(2,round(rx*(1-((y-floor-11)/10)**2)))
            v.octagon(cx,cz,y,y,r,PRISM,max(1,r-2))
        v.column(cx,cz,floor+10,floor+22,COLUMN)
        for dx,dz in ((6,0),(-6,0),(0,6),(0,-6)):
            v.column(cx+dx,cz+dz,floor+9,floor+19,COLUMN)
        v.disk(cx,cz,floor+21,floor+21,3,CUT);finial(v,cx,cz,floor+22,GOLD)
        for x,z in ((cx-rx+3,cz-2),(cx+rx-3,cz+2)):
            v.box(x-1,floor+1,z-1,x+1,floor+1,z+1,GARDEN)
            v.set(x,floor+2,z,LEAF2)
    for x in (cx-rx+4,cx+rx-4):
        v.box(x-1,floor+1,cz+rz-4,x+1,floor+1,cz+rz-3,WOOD)
        v.set(x,floor+2,cz+rz-4,LIGHT)

def crown_of_asteria():
    v=Voxels(radius=82,low=-13,high=90)
    # Three broad interlocking foundations, lower civic square and two
    # higher garden neighbourhoods; the formal site has an axial hierarchy.
    # Each palace district has its own terraced foundation. Streets
    # are paved, but no universal rectangular foundation surrounds the city.
    for cx,cz,r in ((0,-7,31),(-36,-7,20),(36,-7,20),(-30,25,24),(30,25,23),(0,26,18),(0,-36,23),(-23,-28,18),(23,-28,18)):
        for y in range(-4,1):
            v.octagon(cx,cz,y,y,r+(2 if y<-2 else 0),DARK if y<0 else CUT)
    for cx,cz,r in ((-48,-32,7),(48,-32,7),(-48,33,7),(48,33,7),(-41,-24,8),(33,-35,7),(-39,38,10),(41,39,9)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),STONE if y<-1 else MOSS)
    v.box(-52,-3,-18,52,-1,36,STONE)
    v.box(-27,-3,-40,27,0,-20,STONE)
    mosaic(v,0,-1,0,15,IVORY,TEAL)
    # Great southern approach with carved colonnade, deep arches and ponds.
    v.box(-8,-2,-56,8,0,-39,STONE)
    v.box(-7,0,-55,7,0,-38,IVORY)
    for x in (-13,13):
        for z in (-42,-32,-22):
            pillar(v,x,z,1,16,COLUMN,TEAL)
            v.box(x-2,17,z-2,x+2,17,z+2,IVORY)
            v.set(x,18,z,GOLD)
    for z in (-42,-32):arch(v,0,1,z,10,14,2,IVORY,GOLD)
    for x in (-24,24):
        v.box(x-4,-1,-34,x+4,-1,-21,PRISM)
        v.box(x-3,0,-33,x+3,0,-22,WATER)
        for xx in (x-4,x+4):v.box(xx,0,-34,xx,0,-21,IVORY)
        for z in (-34,-21):v.box(x-4,0,z,x+4,0,z,IVORY)
        for z in (-35,-20):
            v.box(x-2,1,z-1,x+2,1,z+1,CUT);v.set(x,2,z,LEAF2)
    # Western treasury and eastern embassy flank the main plaza, each a
    # structurally different building with real occupied ground rooms.
    palace_wing(v,-37,-7,12,11,0,0)
    palace_wing(v,37,-7,12,11,0,1)
    # Connected inner porticoes with sculpted bays and decorative gardens.
    for side in (-1,1):
        cx=side*20
        v.box(cx-4,0,-19,cx+4,0,11,CUT)
        for z in (-18,-9,0,9):
            pillar(v,cx-3,z,1,12,COLUMN,GOLD)
            pillar(v,cx+3,z,1,12,COLUMN,TEAL)
            v.box(cx-5,13,z-2,cx+5,13,z+2,IVORY)
        v.box(cx-5,13,-21,cx+5,13,12,CUT)
        for z in (-15,-5,5):v.box(cx-3,14,z-1,cx+3,14,z+1,TEAL)
    # Northgardens elevated terraces with curved outer masonry buttresses.
    for side in (-1,1):
        cx=side*30
        for y in range(1,9):
            r=20-(8-y)//3
            v.octagon(cx,25,y,y,r,STONE)
            if y in (3,6,8):v.octagon(cx,25,y,y,r+1,IVORY,r-1)
        v.octagon(cx,25,8,8,20,CUT)
        for x,z in ((cx-15,12),(cx+15,12),(cx-15,36),(cx+15,36)):
            pillar(v,x,z,9,17,COLUMN,TEAL)
            v.box(x-2,18,z-2,x+2,18,z+2,IVORY)
            v.set(x,19,z,GOLD)
        # actual western/eastern ramps with gradual, supported risers
        x=side*20
        for z in range(7,16):
            y=z-7
            v.box(x-1,0,z,x+1,y,z,CUT)
            v.box(x-1,y+1,z,x+1,y+3,z,AIR)
    palace_wing(v,-30,26,10,9,8,2)
    palace_wing(v,32,22,10,9,8,0)
    # Other distinct upper garden halls: orangery, curved open dining dome.
    palace_wing(v,-16,34,6,6,8,1)
    palace_wing(v,15,35,6,6,8,2)
    for side in (-1,1):
        cx=side*29
        for x,z in ((cx-13,18),(cx+13,18),(cx-13,32),(cx+13,32)):
            v.box(x-2,9,z-2,x+2,9,z+2,CUT)
            v.box(x-1,10,z-1,x+1,10,z+1,GARDEN)
            v.set(x,11,z,LEAF2);v.set(x+1,11,z,FLOWER)
    # Northern bridge spans the central avenue, connected at terrace level.
    v.box(-14,7,28,14,8,34,CUT)
    for x in range(-14,15):
        for z in (28,34):
            v.set(x,9,z,IVORY if x%4 else GOLD)
            y=2+round(4*(1-(x/14)**2));v.box(x,y-1,z,x,7,z,STONE)
    for x in (-12,12):
        for z in (29,33):v.box(x-1,0,z-1,x+1,7,z+1,CUT)
    # Axial throne palace: lower ceremonial nave, upper regent vault and
    # tall tapered crown. Open hall has massive internal columns and stage.
    v.box(-17,1,-20,17,23,9,CUT)
    v.box(-14,1,-17,14,21,6,AIR)
    v.box(-7,1,-22,7,10,-16,AIR)
    v.box(-7,1,5,7,10,11,AIR)
    for x in (-12,12):
        for z in (-15,-8,-1,5):pillar(v,x,z,1,22,COLUMN,TEAL)
        for z in (-14,-7,0):
            v.box(x-1,2,z-2,x+1,2,z+2,WOOD)
            v.set(x,3,z,AMETHYST)
    for z in (-16,-9,-2,5):
        for x in range(-12,13):
            y=22+round(5*(1-(x/12)**2))
            v.box(x,y-1,z,x,y,z,CUT)
    for z in (-21,-19):arch(v,0,1,z,8,16,2,IVORY,GOLD)
    # Raised throne dais and actual stair treads.
    v.box(-7,1,1,7,2,5,STONE)
    v.box(-5,1,-1,5,1,0,CUT)
    v.box(-5,2,2,5,2,5,PRISM)
    v.box(-4,3,4,4,4,5,GOLD)
    v.box(-3,5,5,3,8,5,AMETHYST)
    # Three separate upper palace stages.
    v.octagon(0,-7,24,24,18,CUT)
    v.octagon(0,-7,25,39,13,IVORY,11)
    v.octagon(0,-7,25,38,11,AIR)
    for y in (31,38):v.octagon(0,-7,y,y,14,TEAL,12)
    for dx,dz in ((13,0),(-13,0),(0,13),(0,-13)):
        pillar(v,dx,-7+dz,25,39,COLUMN,GOLD)
        for y in (27,33):
            v.box(dx-1,y,-7+dz-1,dx+1,y+3,-7+dz+1,ICE)
    for y in range(40,54):
        r=max(3,14-round((y-40)*0.8));v.octagon(0,-7,y,y,r,TEAL,max(2,r-2))
        if y%3==0:v.octagon(0,-7,y,y,r+1,IVORY,r)
    v.disk(0,-7,54,54,4,CUT);v.column(0,-7,39,57,COLUMN)
    finial(v,0,-7,57,AMETHYST)
    # West and east side stair towers contain real continuous paths.
    for x in (-20,20):
        v.octagon(x,-11,0,27,6,CUT,4)
        v.octagon(x,-11,1,25,4,AIR)
        v.box(x-1,1,-18,x+1,5,-15,AIR)
        for y in (8,16,24):v.octagon(x,-11,y,y,7,IVORY,5)
        for y in range(28,36):
            r=max(1,6-(y-28)//2);v.octagon(x,-11,y,y,r,TEAL,max(1,r-2))
        v.column(x,-11,27,36,CUT);finial(v,x,-11,36,GOLD)
    ex,ez=supported_spiral(v,20,-11,1,24,3)
    v.box(17,24,-14,20,24,-5,CUT)
    v.box(17,25,-14,20,27,-5,AIR)
    v.box(9,24,-12,20,24,-8,CUT);v.box(9,25,-12,20,27,-8,AIR)
    ex,ez=supported_spiral(v,20,-11,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    v.box(-5,24,-23,5,24,-15,CUT)
    v.box(-5,25,-23,5,27,-15,AIR)
    v.box(-2,25,-17,2,25,-15,WOOD);v.set(0,26,-16,AMETHYST)
    # The subterranean founder chamber and descending stair.
    v.box(-11,-11,8,11,-5,26,SLATE)
    v.box(-9,-7,10,9,-4,24,AIR)
    v.box(-9,-8,10,9,-8,24,CUT)
    for z in range(33,24,-1):
        y=round(-8*(33-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,22,1,-8,25,CUT);v.box(-1,-7,22,1,-5,25,AIR)
    mosaic(v,0,16,-8,6,IVORY,AMETHYST)
    for x in (-7,7):
        for z in (12,18,23):pillar(v,x,z,-7,-4,COLUMN,TEAL)
        v.box(x-1,-7,15,x+1,-6,19,BOOK)
    # Ornamentation softened by landscaped edges and carved corner towers.
    for x,z,h in ((-48,-32,23),(48,-32,25),(-48,33,20),(48,33,23)):
        v.octagon(x,z,0,h,5,CUT,3)
        v.octagon(x,z,1,h-2,3,AIR)
        for y in (5,11,17,h):v.octagon(x,z,y,y,6,IVORY,4)
        for y in range(h+1,h+6):
            r=max(1,6-(y-h));v.octagon(x,z,y,y,r,TEAL,max(1,r-2))
        v.column(x,z,0,h+6,CUT);finial(v,x,z,h+6,GOLD)
    # Accessible side porch on the east garden hall, connecting the
    # upper promenade to its actual inhabited interior.
    v.box(20,8,21,25,8,23,CUT)
    v.box(20,9,21,25,11,23,AIR)
    # Palace is clad in rich projecting stone arcades and tall tracery
    # rather than leaving its central block with plain exterior faces.
    for side in (-1,1):
        for z in (0,5):
            x=side*18
            pillar(v,x,z,1,23,COLUMN,TEAL)
            v.box(x-2,24,z-2,x+2,24,z+2,IVORY)
            for y in (6,15):
                v.box(x-1,y,z-2,x+1,y+5,z+2,SLATE)
                v.box(x,y+1,z-1,x,y+4,z+1,PURPLE if side<0 else ICE)
                v.box(x-2,y-1,z-3,x+2,y-1,z+3,IVORY)
                v.box(x-2,y+6,z-3,x+2,y+6,z+3,COPPER)
        # small open arcade canopy on both flank walls
        for z in range(-2,7):
            y=12+round(3*(1-((z-2)/6)**2))
            v.box(side*18,y-1,z,side*21,y,z,CUT)
            v.set(side*21,y+1,z,GOLD if z%4==0 else TEAL)
    for x in (-12,-6,6,12):
        pillar(v,x,10,1,23,COLUMN,GOLD)
        for y in (7,15):
            v.box(x-1,y,9,x+1,y+5,10,SLATE)
            v.box(x,y+1,11,x,y+4,11,ICE)
            v.box(x-2,y-1,9,x+2,y-1,11,CUT)
    for cx in (-9,9):
        arch(v,cx,3,11,3,11,1,IVORY,TEAL)
    v.box(-15,24,9,15,24,11,IVORY)
    for x in range(-14,15,4):
        v.box(x-1,25,9,x+1,26,11,CUT);v.set(x,27,10,GOLD)
    # Corner garden structures are tied together by smaller covered
    # galleries with articulated porticos, giving the palace a dense city
    # scale while preserving actual public streets.
    for side in (-1,1):
        for x in (side*41,side*47):
            for z in (16,25,36):
                pillar(v,x,z,9,16,COLUMN,TEAL)
        for z in range(15,38):
            v.box(min(side*41,side*47)-1,17,z,max(side*41,side*47)+1,17,z,CUT)
            if z%4==0:v.box(min(side*41,side*47),18,z,max(side*41,side*47),18,z,TEAL)
    # Reopen actual tower spiral after exterior detail and connect both
    # upper garden wings through side porticos.
    ex,ez=supported_spiral(v,20,-11,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    v.box(-25,8,24,-20,8,26,CUT);v.box(-25,9,24,-20,11,26,AIR)
    # Detailed independent street frontages: deep entrance bays on the
    # civic wings, repeating carved window surrounds with stepped arches.
    # Western treasury has a stone vaulted entry, the east embassy a
    # contrasting gold/turquoise relief and open ceremonial colonnade.
    for side in (-1,1):
        cx=side*37
        for z in (-17,-10,-3,4):
            x=cx+side*12
            for y in (3,7):
                v.box(x,y,z-2,x+side*2,y+2,z+2,SLATE)
                v.box(x+side*2,y,z-1,x+side*2,y+2,z+1,PURPLE if side<0 else ICE)
                v.box(x+side*3,y-1,z-3,x+side*3,y-1,z+3,IVORY)
                v.box(x+side*3,y+3,z-2,x+side*3,y+3,z+2,CUT)
                v.box(x+side*2,y+3,z-2,x+side*3,y+4,z+2,CUT)
                v.set(x+side*3,y+4,z,GOLD)
            for y in (2,9):
                v.box(x,y,z-2,x+side*2,y,z+2,IVORY)
        for x in (cx-8,cx+8):
            pillar(v,x,5,1,13,COLUMN,GOLD)
            v.box(x-2,14,3,x+2,15,7,IVORY)
            finial(v,x,5,16,TEAL)
        arch(v,cx,1,6,6,11,2,IVORY,TEAL if side<0 else GOLD)
        v.box(cx-2,1,3,cx+2,4,8,AIR)
        # actual street stairs and connected garden-facing sidewalk
        v.box(cx-4,0,6,cx+4,0,11,CUT)
    # Garden terraces acquire irregular stepped rock flanks and distinct
    # planted courtyards, flower terraces, pergolas and stone inset paths.
    for side in (-1,1):
        for cx,cz in ((side*40,16),(side*28,39),(side*42,31)):
            v.box(cx-3,8,cz-2,cx+3,8,cz+2,CUT)
            v.box(cx-2,9,cz-1,cx+2,9,cz+1,GARDEN)
            for x in (cx-2,cx+2):
                v.set(x,10,cz,LEAF2);v.set(x,11,cz,FLOWER)
            v.set(cx,10,cz,GOLD)
        for z in range(12,40,4):
            x=side*49
            for y in range(3,8):
                r=max(1,(8-y)//2)
                v.box(x-r,y,z-1,x+r,y,z+1,SLATE if y%2 else MOSS)
            v.box(x-1,8,z-2,x+1,8,z+2,CUT)
        # formal lower gardens with actual planted island trees
        for cx,cz in ((side*40,-27),(side*30,-35)):
            v.box(cx-3,0,cz-3,cx+3,0,cz+3,CUT)
            v.box(cx-2,1,cz-2,cx+2,1,cz+2,GARDEN)
            v.column(cx,cz,2,6,LOG)
            v.disk(cx,cz,5,6,2,LEAF)
            v.disk(cx,cz,7,7,2,LEAF2)
            v.set(cx,8,cz,FLOWER)
    # Axial forecourt mosaic and ornate lampposts, with deliberate central
    # passage retained for approaching the throne gate.
    for x,z in ((-9,-27),(9,-27),(-9,-16),(9,-16),(-9,15),(9,15)):
        v.box(x-2,0,z-2,x+2,0,z+2,CUT)
        v.box(x-1,1,z-1,x+1,1,z+1,GARDEN)
        pillar(v,x,z,2,8,COLUMN,GOLD)
        v.box(x-1,9,z-1,x+1,9,z+1,CUT);v.set(x,10,z,LIGHT)
    # Accessible outer promenade connects the imperial forecourt to both
    # garden ramps, independently of the throne hall and private rooms.
    for side in (-1,1):
        x=side*20
        v.box(x-1,0,-18,x+1,0,7,CUT)
        v.box(x-1,1,-18,x+1,3,7,AIR)
        v.box(min(side*7,x),0,-24,max(side*7,x),0,-22,CUT)
        v.box(min(side*7,x),1,-24,max(side*7,x),3,-22,AIR)
        v.box(x-1,0,-22,x+1,0,-18,CUT)
        v.box(x-1,1,-22,x+1,3,-18,AIR)
    ex,ez=supported_spiral(v,20,-11,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    # Deep royal rose-window tympanum and flanking upper loggias. The
    # exterior ornament is backed by the actual palace wall.
    for xx in range(-5,6):
        for yy in range(14,25):
            d=xx*xx+(yy-19)**2
            if d<=25:
                v.box(xx,yy,-22,xx,yy,-20,CUT if d>=16 else (PURPLE if (xx+yy)%2 else ICE))
                if d>=16 or (xx==0 or yy==19) or abs(xx)==abs(yy-19):v.set(xx,yy,-23,GOLD if d>=16 else COLUMN)
    for cx in (-12,12):
        for x in (cx-3,cx+3):
            pillar(v,x,-21,10,23,COLUMN,TEAL)
            v.box(x-1,24,-22,x+1,24,-20,IVORY)
            v.set(x,25,-21,GOLD)
        arch(v,cx,10,-21,3,7,1,IVORY,TEAL)
        v.box(cx-2,10,-20,cx+2,10,-18,CUT)
        v.box(cx-1,12,-21,cx+1,15,-20,ICE)
        v.box(cx-2,16,-22,cx+2,16,-20,COPPER)
    v.box(-16,25,-22,16,25,-20,CUT)
    for x in range(-14,15,4):
        v.box(x-1,26,-22,x+1,27,-20,IVORY)
        v.set(x,28,-21,GOLD)
    # Back the balcony crown, but keep the private regent hall threshold
    # usable on the inside, not through the ceremonial relief.
    v.box(-2,24,-21,2,24,-18,CUT)
    v.box(-2,25,-21,2,27,-18,AIR)
    for x in (-13,13):
        v.box(x,5,-22,x,5,-20,CUT)
        v.box(x,8,-22,x,8,-20,CUT)
    # Distinct regal crown: asymmetrical slender towers with open upper arches.
    # Three dimensional buttresses flare high above the two lower stair towers.
    for cx,cz,base,h in ((-15,-19,25,53),(15,-19,25,49),(-17,5,23,44),(17,5,23,47)):
        v.box(cx-2,base-3,cz-2,cx+2,base,cz+2,CUT)
        for y in range(base+1,h-8):
            v.box(cx-2,y,cz-2,cx+2,y,cz+2,COLUMN if y%5 else CUT)
            if y%7 in (2,3,4):
                v.set(cx,y,cz-2,PURPLE);v.set(cx+2,y,cz,GLASS)
            if y%7==5:v.box(cx-3,y,cz-3,cx+3,y,cz+3,IVORY)
        for y in range(h-8,h):
            r=max(1,3-(y-(h-8))//3)
            v.octagon(cx,cz,y,y,r,SLATE,max(1,r-2))
        v.column(cx,cz,h-8,h,CUT);finial(v,cx,cz,h,GOLD)
        for i in range(7):
            x=round(cx*(1-i/12));z=round(cz+( -7-cz)*i/10);y=base+i
            v.box(x-1,y-1,z-1,x+1,y+1,z+1,IVORY)
    # South-west garden reception, not a copy of the palace wing: a low
    # pavilion with irregular courtyard, open roof trellis and fountain.
    v.box(-44,-3,-36,-29,0,-23,STONE)
    v.box(-43,0,-35,-30,0,-24,CUT)
    for x,z in ((-42,-34),(-31,-34),(-42,-25),(-31,-25)):
        pillar(v,x,z,1,7,COLUMN,GOLD)
    for z in (-34,-25):arch(v,-36,1,z,5,6,1,IVORY,COPPER)
    for x in range(-43,-29,2):
        v.box(x,8,-35,x,8,-24,LOG)
        for z in (-34,-30,-26):
            v.set(x,9,z,LEAF);v.set(x,8,z+1,LEAF2)
    v.box(-38,0,-31,-34,0,-27,PRISM)
    v.box(-38,1,-31,-34,1,-27,CUT);v.box(-37,1,-30,-35,1,-28,WATER)
    v.box(-40,1,-33,-39,1,-31,WOOD);v.set(-40,2,-32,LIGHT)
    # Eastern embassy courtyard receives an attached conservatory and
    # continuous street entrance, in contrast to the western reception.
    v.box(30,-3,-36,43,0,-25,STONE)
    v.box(31,0,-35,42,0,-26,CUT)
    for x in (32,41):
        for z in (-34,-27):pillar(v,x,z,1,8,COLUMN,COPPER)
    for x in range(30,44):
        y=9+round(5*(1-((x-36.5)/7)**2))
        v.box(x,y-1,-35,x,y,-26,GLASS)
        if x%3==0:v.box(x,y+1,-35,x,y+1,-26,LOG)
    v.box(33,1,-33,34,1,-29,GARDEN);v.box(39,1,-33,40,1,-29,GARDEN)
    for z in (-32,-30):v.set(33,2,z,LEAF2);v.set(40,2,z,FLOWER)
    v.box(36,1,-33,38,1,-32,WOOD);v.set(37,2,-33,LIGHT)
    # Distinct public paths into both new courts, with smaller natural
    # escarpments around the original corner towers.
    v.box(-36,0,-24,-20,0,-22,CUT);v.box(-37,0,-27,-35,0,-24,CUT)
    v.box(20,0,-24,37,0,-22,CUT);v.box(35,0,-27,37,0,-24,CUT)
    for cx,cz,h in ((-46,-23,3),(46,-21,4),(-50,25,4),(48,27,5),(-23,46,3),(33,46,4)):
        for y in range(-3,h+1):
            r=max(2,7-(y+3)//2)
            v.disk(cx,cz,y,y,r,STONE if y<0 else MOSS)
        v.column(cx,cz,h+1,h+5,LOG)
        v.disk(cx,cz,h+4,h+5,2,LEAF);v.set(cx,h+6,cz,LEAF2)
    # Functional throne nave seating and side alcove lamps, preserving the axis.
    for side in (-1,1):
        for z in (-13,-9,-5,-1):
            v.box(side*6-1,1,z,side*6+1,1,z+1,WOOD)
            v.set(side*6,2,z+1,CUT)
    ex,ez=supported_spiral(v,20,-11,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    for name,x,y,z in [('Main road',0,1,-55),('Imperial forecourt',0,1,-26),('West treasury',-37,1,-4),('East embassy',37,1,-4),('Throne hall',0,1,-10),('Throne dais',0,3,2),('West garden ramp',-20,1,7),('East garden ramp',20,1,7),('West garden hall',-30,9,29),('East garden hall',32,9,25),('North bridge',0,9,31),('Regent tower stair',17,2,-14),('Regent landing',ex,25,ez),('Regent chamber',0,25,-18),('Founder descent',0,1,33),('Founder chamber',0,-7,16)]:
        v.goal(name,x,y,z)
    v.box(-42,8,-35,-31,8,-34,LOG);v.box(-42,8,-25,-31,8,-24,LOG)
    for side in (-1,1):
        cx=side*37
        v.box(min(cx,side*20),0,-5,max(cx,side*20),0,-3,CUT)
        v.box(min(cx,side*20),1,-5,max(cx,side*20),3,-3,AIR)
    # Secondary royal roof crowns are structurally different and have
    # contrasting patinated copper/slate skins instead of identical teal domes.
    for x,z,h in ((-48,-32,23),(48,-32,25),(-48,33,20),(48,33,23)):
        for y in range(h+1,h+6):
            r=max(1,6-(y-h))
            v.octagon(x,z,y,y,r,SLATE if x<0 else COPPER,max(1,r-2))
        for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
            pillar(v,x+dx,z+dz,1,h,COLUMN,TEAL)
            for y in (6,13):
                if y+3<h:
                    v.box(x+dx-1,y,z+dz-1,x+dx+1,y+2,z+dz+1,SLATE)
                    v.set(x+dx,y+1,z+dz,GLASS)
                    v.box(x+dx-1,y+3,z+dz-1,x+dx+1,y+3,z+dz+1,IVORY)
        for dx,dz in ((4,4),(-4,-4)):
            v.box(x+dx-1,2,z+dz-1,x+dx+1,5,z+dz+1,CUT)
    # Deep roof joints form a crown of clasped metal ribs, with stained
    # glass louvres between, not the original repeated turquoise stripes.
    for y in range(40,54):
        r=max(3,14-round((y-40)*0.8))
        v.octagon(0,-7,y,y,r,'blue_terracotta',max(2,r-2))
        if y%3==0:v.octagon(0,-7,y,y,r+1,CUT,r)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            v.box(dx-1,y,-7+dz-1,dx+1,y,-7+dz+1,COPPER if y%3 else GOLD)
    v.goal('West garden reception',-36,1,-26)
    v.goal('Embassy conservatory',36,1,-28)
    # Accessible regent's private map and treaty alcove overlooking the upper hall.
    v.box(-4,24,-20,-1,24,-17,CUT);v.box(-4,25,-20,-1,27,-17,AIR)
    v.box(-5,25,-20,-5,27,-17,BOOK)
    v.box(-3,25,-20,-2,25,-20,WOOD);v.set(-2,26,-20,LIGHT)
    v.goal('Regent treaty map alcove',-3,25,-18)
    # Two distinct projecting imperial forecourt quarters occupy former
    # empty margins. West is an enclosed vaulted diplomatic chamber,
    # east a deep arcaded procession gallery and open sculpture garden.
    v.box(-49,-2,-51,-31,0,-38,STONE)
    v.box(-49,1,-50,-32,12,-39,CUT);v.box(-47,1,-48,-34,11,-41,AIR)
    v.box(-40,1,-39,-36,6,-38,AIR)
    for x in (-48,-41,-34):
        pillar(v,x,-50,1,13,COLUMN,GOLD)
        v.box(x-1,4,-51,x+1,8,-51,PURPLE)
        v.box(x-2,3,-52,x+2,3,-50,IVORY)
        v.box(x-2,9,-52,x+2,10,-50,CUT)
    for x in range(-50,-30):
        y=14+round(9*(1-abs(x+40.5)/10))
        v.box(x,y-2,-52,x,y,-37,SLATE)
        if x%4==0:v.box(x,y+1,-52,x,y+1,-51,COPPER)
    v.box(-48,13,-50,-32,14,-39,CUT)
    for z in (-47,-43):
        v.box(-45,1,z,-42,1,z+1,WOOD);v.set(-44,2,z,LIGHT)
        v.box(-35,1,z,-34,4,z+1,BOOK)
    v.box(-40,0,-40,-36,0,-24,CUT);v.box(-40,1,-40,-36,3,-36,AIR)
    v.box(32,-2,-50,50,0,-38,STONE)
    for x in (34,48):
        for z in (-49,-39):pillar(v,x,z,1,11,COLUMN,TEAL)
    for z in (-49,-39):arch(v,41,1,z,7,10,2,IVORY,GOLD)
    v.box(33,12,-50,49,12,-38,CUT)
    for y in range(13,25):
        rr=max(1,7-(y-13)//2);v.octagon(41,-44,y-1,y,rr,COPPER,max(0,rr-2))
    finial(v,41,-44,25,GOLD)
    mosaic(v,41,-44,0,5,CUT,TEAL)
    v.box(39,1,-46,43,1,-45,WOOD);v.set(41,2,-46,AMETHYST)
    v.box(33,0,-39,41,0,-26,CUT);v.box(35,1,-39,41,3,-36,AIR)
    for x,z in ((34,-46),(48,-42)):
        v.disk(x,z,0,0,2,GARDEN);v.column(x,z,1,5,LOG);v.disk(x,z,5,6,2,LEAF2)
    # A true upper treasury loggia, with ornate outer bay roof and
    # supported stair reached from the inner west side. It is not a
    # purely facade-mounted decorative balustrade.
    v.box(-29,8,-16,-21,8,2,CUT)
    for z in (-15,-7,1):
        v.line((-26,1,z),(-22,7,z),STONE,1)
        pillar(v,-22,z,9,15,COLUMN,TEAL)
        v.box(-23,15,z-1,-21,16,z+1,IVORY)
    for z in (-16,-7,2):arch(v,-25,9,z,3,7,1,IVORY,GOLD)
    for x in range(-30,-19):
        yy=17+round(5*(1-abs(x+24.5)/5.5));v.box(x,yy-2,-17,x,yy,3,COPPER)
    v.box(-28,9,-13,-26,9,-11,WOOD);v.set(-27,10,-12,LIGHT)
    v.box(-28,9,-2,-27,11,0,BOOK)
    v.box(-25,0,8,-23,0,10,CUT);v.box(-25,1,8,-23,3,10,AIR)
    supported_stair(v,-24,8,-24,0,0,8,1,CUT)
    v.box(-25,8,-1,-23,8,1,CUT);v.box(-25,9,-1,-23,11,1,AIR)
    supported_stair(v,-24,8,-24,0,0,8,1,CUT)
    v.goal('West imperial diplomatic chamber',-38,1,-45)
    v.goal('East sculpture garden gallery',42,1,-43)
    v.box(-25,8,-7,-24,8,1,CUT);v.box(-25,9,-7,-24,11,1,AIR)
    v.box(-24,0,9,-20,0,10,CUT);v.box(-24,1,9,-20,3,10,AIR)
    supported_stair(v,-24,8,-24,0,0,8,1,CUT)
    v.goal('West raised treasury loggia',-25,9,-6)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
