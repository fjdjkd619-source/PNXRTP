"""Sunstone Kiln District: monumental amphora-shaped ceramic kiln, four artisan studios.
Dry natural candidate: only authored surface foundations and paths, no excavation."""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_sunstone_kiln_district"
CHESTS={
(-23,1,7):("Sunstone clay sculptors",[(4,"clay_ball",4),(13,"copper_ingot",3),(22,"enchanted_book",1)]),
(23,1,7):("Sunstone tile merchants",[(4,"brick",3),(13,"emerald",2),(22,"enchanted_book",1)]),
(0,19,-6):("Sunstone high firing ledger",[(4,"gold_ingot",3),(13,"paper",3),(22,"enchanted_book",1)]),
(-23,9,-4):("Sunstone hidden glaze formulae",[(4,"echo_shard",3),(13,"diamond",1),(22,"enchanted_book",1)])}
SPAWNERS={}
def sunstone_kiln_district():
    v=Voxels(radius=65,low=-3,high=87)
    # only authored local foundations, no synthetic terrain platform
    v.box(-4,0,-29,4,0,29,CUT);v.box(-32,0,-2,32,0,2,STONE)
    # giant inhabited amphora kiln and four surrounding kiln stacks
    v.disk(0,0,0,0,16,CUT)
    for y in range(1,46):
        if y<10:r=10+y//2
        elif y<27:r=16+round(4*math.sin(math.pi*(y-10)/17))
        elif y<36:r=16-round(7*(y-27)/9)
        else:r=9+round(3*(y-36)/9)
        v.disk(0,0,y,y,r,BRICK if y%5 else COPPER,max(1,r-2))
        if y%7==0:v.disk(0,0,y,y,r+1,CUT,r)
        for x,z in circle_points(0,0,r):
            if (x+y+z)%8==0:v.set(x,y,z,'orange_terracotta')
    v.disk(0,0,45,46,13,CUT,9);v.disk(0,0,47,47,12,COPPER,9)
    # two monumental curved vessel handles, physically bound to shell
    for side in (-1,1):
        p=(side*13,12,0)
        for i in range(1,25):
            t=i/24;q=(side*(13+round(14*math.sin(math.pi*t))),12+round(25*t),0)
            v.line(p,q,BRICK,2)
            v.box(q[0]-1,q[1],-2,q[0]+1,q[1],2,CUT if i%4==0 else COPPER)
            p=q
        v.box(side*10,35,-2,side*14,38,2,CUT)
    # carved geometric friezes around amphora, patterned glazed relief rather than painted wall
    for y in (10,17,24,31):
        r=16+round(4*math.sin(math.pi*(y-10)/17)) if y<27 else 16-round(7*(y-27)/9)
        for x,z in circle_points(0,0,r):
            if (x+z)%3==0:
                v.box(x-1,y,z-1,x+1,y+1,z+1,TEAL if (x-z)%2 else CUT)
                if (x-z)%5==0:v.set(x,y+2,z,GOLD)
    # central kiln nave, preserved firing alcoves and static sculpture
    v.box(-5,1,10,5,8,19,AIR);v.box(-4,0,10,4,0,28,CUT)
    for x in (-9,9):
        for z in (-8,0,8):pillar(v,x,z,1,16,COLUMN,BRICK)
        v.box(x-1,1,-6,x+1,3,-4,BRICK);v.set(x,4,-5,COPPER)
    for x in (-5,5):
        v.box(x-1,1,-10,x+1,1,-7,WOOD);v.set(x,2,-9,LIGHT)
    # two accessible clay workshops, separate upper glaze lofts, projecting ceramic decorative façades
    for side in (-1,1):
        cx=side*23
        v.box(cx-8,0,-10,cx+8,0,15,CUT);v.box(cx-8,1,-10,cx+8,14,15,BRICK)
        v.box(cx-7,1,-9,cx+7,13,14,AIR);v.box(cx-4,1,15,cx+4,6,16,AIR)
        v.box(cx-7,8,-9,cx+7,8,14,WOOD);supported_stair(v,cx-3,12,cx-3,3,0,8,3,CUT)
        for dx in (-8,-3,3,8):pillar(v,cx+dx,15,1,15,COLUMN,COPPER)
        for z in range(-8,14,5):
            x=cx+side*8
            v.box(x,4,z-1,x,6,z+1,ICE);v.box(x,10,z-1,x,12,z+1,PURPLE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,13,COLUMN,BRICK)
            v.box(x+side,7,z-2,x+side,7,z+2,CUT)
        for y in range(15,26):
            r=max(0,8-(y-15)//2 if side<0 else 8-(y-15))
            v.box(cx-r,y,-11,cx+r,y,16,BRICK if side<0 else TEAL)
            if r>2:v.box(cx-r+1,y,-10,cx+r-1,y,15,AIR)
        v.box(cx-2,26,-11,cx+2,26,16,COPPER)
        for z in (-5,3):
            v.box(cx+3,1,z,cx+5,1,z+2,WOOD);v.set(cx+4,2,z+1,LIGHT)
            v.box(cx-6,1,z,cx-5,4,z+2,BOOK)
            v.box(cx+3,9,z,cx+5,9,z+2,WOOD);v.set(cx+4,10,z+1,LIGHT)
            v.box(cx-6,9,z,cx-5,12,z+2,BOOK)
        v.box(min(cx,0),0,17,max(cx,0),0,20,CUT);v.box(cx-3,0,15,cx+3,0,20,CUT);v.box(cx-3,1,15,cx+3,4,20,AIR)
    # four independent pottery stack pavilions with different height and firing arch.
    for cx,cz,h,r in ((-19,-19,20,6),(19,-19,26,7),(-14,23,15,5),(14,23,18,6)):
        v.disk(cx,cz,0,0,r+1,CUT);v.disk(cx,cz,1,10,r,BRICK,r-2)
        v.disk(cx,cz,1,9,r-2,AIR)
        v.box(cx-2,1,cz-r,cx+2,5,cz+r,AIR)
        for dx in (-r,r):pillar(v,cx+dx,cz,1,10,COLUMN,COPPER)
        v.disk(cx,cz,11,11,r+1,CUT,2)
        for y in range(12,h):
            rr=max(2,r-(y-12)//3)
            v.disk(cx,cz,y,y,rr,BRICK,max(1,rr-2))
            if y%3==0:v.disk(cx,cz,y,y,rr+1,COPPER,rr)
        v.disk(cx,cz,h,h,r//2+2,CUT,r//2)
        v.box(cx-2,1,cz-2,cx+2,1,cz-1,WOOD);v.set(cx,2,cz-1,LIGHT)
        v.box(min(cx,0),0,cz,max(cx,0),0,cz+2,CUT);v.box(cx-2,0,cz+r-1,cx+2,0,cz+r+2,CUT)
    # actual elevated glaze gallery within giant vessel with graded access
    v.box(-10,18,-11,10,18,8,CUT);v.box(-10,19,-11,10,24,8,AIR)
    for x in (-9,9):
        v.box(x-1,19,-9,x+1,19,-6,WOOD);v.set(x,20,-7,LIGHT)
        v.box(x,19,1,x,22,4,BOOK)
    supported_stair(v,-6,26,-6,8,0,18,3,CUT);v.box(-7,18,7,-5,18,8,CUT);v.box(-7,19,7,-5,21,8,AIR)
    v.box(-7,0,25,-5,0,29,CUT);v.box(-7,1,27,-5,3,29,AIR)
    v.box(-3,0,-6,3,0,20,CUT);v.box(-3,1,-6,3,4,20,AIR)
    # Secondary upper kiln balconies and visible ornamental firing vessels.
    for cx,cz,h,r in ((-19,-19,20,6),(19,-19,26,7),(-14,23,15,5),(14,23,18,6)):
        v.box(cx-2,0,cz-1,cx+2,0,cz+2,CUT);v.box(cx-1,1,cz,cx+1,3,cz+1,AIR)
        v.box(cx-3,1,cz-3,cx-2,2,cz-2,BRICK);v.set(cx-3,3,cz-3,COPPER)
        v.box(cx+2,1,cz+1,cx+3,2,cz+2,'orange_terracotta');v.set(cx+3,3,cz+2,GOLD)
    v.box(-3,0,-20,3,0,-6,CUT);v.box(-3,1,-20,3,4,-6,AIR)
    v.box(-19,0,-20,19,0,-18,CUT);v.box(-19,1,-20,19,4,-18,AIR)
    v.goal('pottery market avenue',0,1,28);v.goal('clay sculptors',-23,1,12);v.goal('tile merchants',23,1,12);v.goal('kiln nave',0,1,-4);v.goal('high firing ledger',0,19,-3);v.goal('western glaze loft',-23,9,1);v.goal('eastern glaze loft',23,9,1)
    for i,(cx,cz) in enumerate(((-19,-19),(19,-19),(-14,23),(14,23))):v.goal('firing atelier '+str(i),cx,1,cz)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    v.a[:0-v.low,:,:]=0
    return v
