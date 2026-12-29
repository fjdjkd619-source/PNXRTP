from architecture import *
ROOT='fantasy_safflower_court'
CHESTS={(-25,1,16):('Safflower Market Ledger',[(0,'emerald',3)]),(25,1,16):('Court Artisan Chest',[(0,'gold_ingot',2)]),(0,4,-29):('Rain Hall Gifts',[(0,'lapis_lazuli',4)]),(0,13,-25):('Safflower Crown Reliquary',[(0,'diamond',1)])}
SPAWNERS={}
def safflower_court():
    v=Voxels(radius=65,low=-10,high=58)
    ochre='yellow_terracotta';red='red_terracotta';jade='green_terracotta';ebony='dark_oak_planks';cream=SAND
    v.box(-49,-5,-42,49,-2,42,SAND)
    v.box(-47,-1,-40,47,0,40,STONE)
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
            for j in range(3):
                v.box(x-w-1+j,h+j,z-7+j,x+w+1-j,h+j,z+7-j,ebony if j==0 else red)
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
                v.box(x-4,h+3,z-3,x+4,h+6,z+3,cream)
                v.box(x-5,h+7,z-4,x+5,h+7,z+4,red);v.box(x-3,h+8,z-2,x+3,h+8,z+2,jade)
            if i==3:
                v.column(x,z,h+2,h+6,red);v.box(x-2,h+6,z-2,x+2,h+6,z+2,cream);v.column(x,z,h+7,h+9,GOLD)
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
    v.goal('arrival',0,1,39);v.goal('garden west',-12,1,9);v.goal('garden east',12,1,9);v.goal('rain hall',0,4,-28)
    for (x,y,z),(name,_) in CHESTS.items():
        # gifts are an outdoor shrine; crown in the palace gallery
        v.set(x,y-1,z,cream);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
