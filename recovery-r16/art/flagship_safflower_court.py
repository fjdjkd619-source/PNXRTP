from architecture import *
ROOT='fantasy_safflower_court'
CHESTS={(-25,1,16):('Safflower Market Ledger',[(0,'emerald',3)]),(25,1,16):('Court Artisan Chest',[(0,'gold_ingot',2)]),(0,4,-29):('Rain Hall Gifts',[(0,'lapis_lazuli',4)]),(0,13,-25):('Safflower Crown Reliquary',[(0,'diamond',1)])}
SPAWNERS={}
def safflower_court():
    v=Voxels(radius=65,low=-10,high=58)
    ochre='yellow_terracotta';red='red_terracotta';jade='green_terracotta';ebony='dark_oak_planks';cream=SAND
    # staggered rocky base, inset retaining walls, patterned warm stone terraces
    for y,r in ((-9,43),(-7,46),(-5,49),(-3,50)):
        v.octagon(0,0,y,y+1,r,STONE if y<-5 else SAND)
    v.box(-47,-1,-40,47,0,40,cream)
    for x in (-44,44):
        for z in range(-38,40,7):
            v.box(x-3,-4,z-2,x+3,-2,z+2,cream)
    for z in (-38,38):
        for x in range(-37,39,7):v.box(x-2,-4,z-3,x+2,-2,z+3,cream)
    for x in range(-46,47):
        for z in range(-39,40):
            if (abs(x)%8 in (0,1) and abs(z)%8 in (0,1)):v.set(x,0,z,red)
            elif (x*7+z*13)%17==0:v.set(x,0,z,ochre)
    # sunken garden courts, axial boulevard and raised palatial terrace
    for x in (-19,19):
        v.box(x-9,0,-12,x+9,0,7,GARDEN)
        v.box(x-2,-1,-8,x+2,-1,3,cream);v.box(x-1,0,-7,x+1,0,2,WATER)
        for z in range(-10,7,5):
            for dx in (-6,6):
                v.column(x+dx,z,1,4,LOG);v.disk(x+dx,z,4,5,2,LEAF);v.set(x+dx,6,z,LEAF2)
    for z in range(-13,40):
        v.box(-3,0,z,3,0,z,cream)
        if z%4==0:v.box(-2,0,z,2,0,z,red)
    # two asymmetrical artisan districts, individual rooms under colonnades
    for side in (-1,1):
        for i,z in enumerate((-25,-9,7,23)):
            x=side*(34+(i%2)*2);w=8+(i%2);h=7+(i%3)
            v.box(x-w,0,z-6,x+w,h,z+6,ochre if i%2 else cream)
            v.box(x-w+1,1,z-5,x+w-1,h-1,z+5,AIR)
            v.box(x-3,1,z-6,x+3,4,z-6,AIR)
            for u in (-w+2,-4,4,w-2):
                v.box(x+u,2,z-6,x+u,4,z-6,'orange_stained_glass')
                v.column(x+u+1,z-7,1,h,red)
            # high asymmetrical curving roof with eave ribs, carved corners and stepped gable
            for j in range(7):
                rr=round(7*math.sqrt(max(.05,1-(j/7)**2)))
                rr=max(1,rr-j//3)
                v.box(x-w-2+j//3,h+j,z-rr,x+w+2-j//3,h+j,z+rr,red)
                for zz in (-rr,rr):
                    v.box(x-w-2+j//3,h+j,z+zz,x+w+2-j//3,h+j,z+zz,red)
                    if j%2==0:v.box(x-w-2+j//3,h+j,z+zz,x-w-1+j//3,h+j,z+zz,ebony);v.box(x+w+1-j//3,h+j,z+zz,x+w+2-j//3,h+j,z+zz,ebony)
                if j==0:v.box(x-w-1,h,z-rr,x+w+1,h,z+rr,ebony)
            for xx in range(x-w,x+w+1):
                v.box(xx,h+7,z-1,xx,h+7,z+1,jade)
            for xx in (x-w-2,x+w+2):
                for zz in (z-7,z+7):
                    v.column(xx,zz,h,h+2,red);v.set(xx,h+3,zz,GOLD)
            for zz in (z-6,z+6):
                for xx in range(x-w+1,x+w,3):
                    v.column(xx,zz,h-2,h,ebony);v.set(xx,h-1,zz,cream)
            # actual carved edge gallery supported by columns
            sidez=z-8
            v.box(x-w,0,sidez,x+w,0,sidez,red)
            for xx in (x-w+2,x+w-2):
                v.column(xx,sidez,1,h-1,LOG)
                v.box(xx-1,h-1,sidez-1,xx+1,h-1,sidez+1,cream)
            v.box(x-w-1,h,sidez-1,x+w+1,h,sidez+1,red)
            v.box(x-5,1,z+3,x+4,1,z+4,WOOD)
            v.box(x-5,2,z+4,x-2,3,z+4,BOOK)
            v.set(x+5,1,z+4,WOOD);v.set(x+5,2,z+4,LANTERN)
            v.box(x-2,1,z+6,x+2,3,z+6,AIR)
            v.goal('guild interior '+str(side)+str(i),x,1,z)
    # throne pavilion: elevated arcaded wings, central nine-tier roof
    v.box(-24,0,-40,24,3,-14,cream)
    stair(v,0,-7,0,-17,0,3,width=7,m=cream)
    v.box(-23,4,-39,23,11,-15,ochre);v.box(-22,4,-38,22,10,-16,AIR)
    for x in range(-18,20,6):
        arch(v,x,4,-15,2,6,1,cream,red)
        pillar(v,x-3,-17,4,11,COLUMN,red)
        v.box(x-1,6,-39,x+1,8,-39,'orange_stained_glass')
    v.box(-3,4,-16,3,7,-13,AIR)
    v.box(-20,11,-37,20,12,-17,red)
    for side in (-1,1):
        for i in range(4):
            v.box(side*15-8+i,12+i,-39+i,side*15+8-i,12+i,-15-i,ebony if i%2==0 else red)
        v.column(side*15,-27,16,19,red)
    v.box(-10,12,-35,10,20,-21,cream);v.box(-9,13,-34,9,19,-22,AIR)
    for x in (-7,-3,3,7):
        v.box(x,15,-35,x,18,-35,'yellow_stained_glass')
    for j in range(8):
        v.box(-11+j,20+j,-36+j,11-j,20+j,-20-j,red if j%2 else jade)
        v.set(0,20+j,-36+j,GOLD)
    v.column(0,-28,28,36,GOLD)
    # multi-tiered side pagodas with exposed balconies and carved eaves
    for side in (-1,1):
        cx=side*17
        for y,r in ((16,6),(23,5),(30,4)):
            v.box(cx-r,y,-27-r,cx+r,y+1,-27+r,red)
            v.box(cx-r+1,y+2,-27-r+1,cx+r-1,y+6,-27+r-1,cream)
            v.box(cx-r+2,y+2,-27-r+2,cx+r-2,y+5,-27+r-2,AIR)
            for dx in (-r+1,r-1):
                for dz in (-r+1,r-1):v.column(cx+dx,-27+dz,y+2,y+6,LOG)
            for xx in range(cx-r+2,cx+r-1,2):v.column(xx,-27-r+1,y+3,y+4,'orange_stained_glass')
            v.box(cx-r-1,y+6,-28-r,cx+r+1,y+6,-26+r,red)
            v.box(cx-r,y+7,-27-r,cx+r,y+7,-27+r,jade)
            for dx in (-r-1,r+1):
                for dz in (-r-1,r+1):v.set(cx+dx,y+7,-27+dz,GOLD);v.set(cx+dx,y+6,-27+dz,red)
        v.box(cx-3,38,-30,cx+3,38,-24,red);v.column(cx,-27,39,43,GOLD)
    # aligned outer colonnade, deep crenellated garden wall and relief pilasters
    for side in (-1,1):
        x=side*46
        v.box(x-1,1,-37,x+1,4,36,cream)
        for z in range(-36,37,8):
            pillar(v,x,z,1,7,cream,red)
            v.box(x-2,7,z-2,x+2,7,z+2,red)
    for x in range(-45,46,9):
        if abs(x)<10:continue
        pillar(v,x,36,1,8,cream,red);v.box(x-3,8,34,x+3,8,38,red)
    # public courtyards, stalls and terraced orchard outskirts
    for x in (-17,17):
        for z in (26,32):
            v.box(x-4,0,z-2,x+4,0,z+2,GARDEN)
            for dx in (-3,3):
                v.column(x+dx,z,1,4,LOG);v.disk(x+dx,z,4,5,2,LEAF);v.set(x+dx,6,z,LEAF2)
        v.box(x-4,1,22,x+4,1,23,WOOD)
        v.set(x-3,2,22,'flower_pot');v.set(x+3,2,22,LANTERN)
    # individual roof accents and external window relief
    for side in (-1,1):
        for i,z in enumerate((-25,-9,7,23)):
            x=side*(34+(i%2)*2);w=8+(i%2);h=7+(i%3)
            for dx in (-w,w):
                for zz in range(z-5,z+6,4):
                    v.box(x+dx,2,zz,x+dx,4,zz,'orange_stained_glass')
                    v.column(x+dx+(1 if dx>0 else -1),zz+1,1,h,red)
            if i==1:
                v.box(x-4,h+7,z-3,x+4,h+11,z+3,cream)
                v.box(x-5,h+12,z-4,x+5,h+12,z+4,red);v.box(x-3,h+13,z-2,x+3,h+13,z+2,jade)
                v.box(x-2,h+9,z-3,x+2,h+10,z-3,'orange_stained_glass')
            if i==3:
                v.column(x,z,h+7,h+11,red);v.box(x-2,h+11,z-2,x+2,h+11,z+2,cream);v.column(x,z,h+12,h+14,GOLD)
    # side stair to upper treasury, independent exterior access from palace floor
    stair(v,-22,-19,-22,-36,3,12,width=3,m=cream)
    v.box(-23,12,-37,-9,12,-33,cream);v.box(-23,13,-37,-10,15,-33,AIR)
    v.box(-10,13,-34,-10,16,-32,AIR);v.box(-11,13,-34,-9,16,-33,AIR)
    v.box(-10,12,-34,0,12,-32,cream)
    v.box(-9,13,-34,0,15,-32,AIR)
    v.box(0,12,-33,0,12,-24,cream)
    stair(v,-22,-19,-22,-36,3,12,width=3,m=cream)
    v.goal('crown interior',0,13,-26);v.goal('stair head',-22,13,-36);v.goal('upper bridge',-12,13,-35)
    # market canopy, trade goods and exterior gate
    for x in (-25,25):
        for z in (12,20):
            for dx in (-3,3):v.column(x+dx,z,1,5,LOG)
        for z in range(11,22):v.box(x-4,5,z,x+4,5,z,red if z%2 else cream)
        v.box(x-3,1,20,x+3,1,21,WOOD)
    for x in (-10,10):
        pillar(v,x,37,1,13,cream,red)
        v.box(x-3,12,34,x+3,13,40,red)
    v.box(-11,14,35,11,15,39,ebony)
    for x in range(-9,10,3):v.set(x,16,37,red)
    # densely programmed garden courtyards: open teahouses, roofed market booths, stone relief gates
    for side in (-1,1):
        cx=side*17
        for z in (12,34):
            for x in (cx-6,cx+6):
                for zz in (z-3,z+3):
                    pillar(v,x,zz,1,7,LOG,red)
            v.box(cx-7,7,z-4,cx+7,7,z+4,red)
            for j in range(1,5):
                v.box(cx-7+j//2,7+j,z-4+j,cx+7-j//2,7+j,z+4-j,jade if j%2 else red)
            v.box(cx-2,1,z-1,cx+2,1,z+1,WOOD)
            v.set(cx-3,1,z,BOOK);v.set(cx+3,1,z,LANTERN)
            v.goal('garden pavilion '+str(side)+str(z),cx,1,z-2)
        for z in range(-5,7,4):
            x=side*10
            v.box(x-1,0,z-1,x+1,0,z+1,cream)
            v.column(x,z,1,3,LOG);v.set(x,4,z,LANTERN)
        for x in (side*8,side*27):
            for z in (28,36):
                v.box(x-2,0,z-2,x+2,0,z+2,GARDEN)
                v.column(x,z,1,5,LOG);v.disk(x,z,5,7,3,LEAF2);v.set(x,8,z,LEAF)
    # central paired monumental stair gates, overhanging high roof and carved walls
    for x in (-10,10):
        for z in (37,31):pillar(v,x,z,1,15,cream,red)
        v.box(x-4,15,30,x+4,16,39,red)
        v.box(x-3,17,31,x+3,17,38,jade)
        v.box(x-2,18,32,x+2,18,37,red)
        v.column(x,34,19,23,GOLD)
    v.box(-11,15,33,11,16,35,ebony)
    for x in range(-9,10,3):v.column(x,34,17,18,red);v.set(x,19,34,GOLD)
    # downturned outer cliff gardens and stair approach, varying the exposed edge's elevation
    for side in (-1,1):
        for z,r,h in ((-26,7,3),(-7,8,2),(18,9,4),(30,5,3)):
            cx=side*49
            for y in range(-8,h-4):v.octagon(cx,z,y,y,max(2,r-(y+8)//2),STONE if y<-5 else cream)
            yy=h-4
            v.octagon(cx,z,yy,yy,max(2,r-(yy+8)//2),GARDEN)
            v.column(cx,z,yy+1,yy+5,LOG);v.disk(cx,z,yy+5,yy+6,3,LEAF);v.set(cx,yy+7,z,LEAF2)
    stair(v,0,50,0,39,-5,0,width=7,m=cream)
    for z in range(39,51):
        y=round((50-z)*5/11)-5
        v.box(-3,-8,z,3,y-1,z,STONE);v.box(-3,y+1,z,3,y+3,z,AIR)
    v.goal('lower stair arrival',0,-4,50)
    # lively façades: merchant displays, ledgers, indoor counters and balconies in actual rooms
    for side in (-1,1):
        for i,z in enumerate((-25,-9,7,23)):
            x=side*(34+(i%2)*2)
            v.box(x-5,1,z-2,x-3,1,z+1,WOOD)
            v.set(x-4,2,z-1,LANTERN)
            v.box(x+3,1,z+1,x+5,1,z+2,WOOD)
            if i%2==0:v.box(x+4,2,z+2,x+5,3,z+2,BOOK)
            else:v.set(x+4,2,z+2,'flower_pot')
    v.goal('arrival',0,1,39);v.goal('garden west',-11,1,11);v.goal('garden east',11,1,11);v.goal('rain hall',0,4,-28)
    # Accessible second floor of the western textile district: looms, ledgers and carved dividers.
    v.box(-40,7,-29,-28,7,-21,ebony);v.box(-40,8,-29,-28,11,-21,AIR)
    stair(v,-36,-20,-36,-28,0,7,width=3,m=cream)
    for z in range(-28,-19):
        y=round((-20-z)*7/8)
        if y>0:v.box(-37,y-1,z,-35,y-1,z,cream)
    v.box(-37,7,-29,-35,7,-28,cream);v.box(-37,8,-29,-35,10,-28,AIR)
    v.box(-39,8,-27,-38,10,-24,BOOK);v.box(-30,8,-27,-29,8,-24,WOOD)
    v.set(-29,9,-25,LANTERN)
    v.goal('western artisan ledger loft',-33,8,-25)
    for (x,y,z),(name,_) in CHESTS.items():
        # gifts are an outdoor shrine; crown in the palace gallery
        v.set(x,y-1,z,cream);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
