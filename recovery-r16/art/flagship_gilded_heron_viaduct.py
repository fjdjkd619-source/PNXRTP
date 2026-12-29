from architecture import *
ROOT='fantasy_gilded_heron_viaduct'
CHESTS={(-37,1,3):('West Toll Chest',[(0,'emerald',3)]),(34,1,3):('East Survey Chest',[(0,'compass',1)]),(0,-10,4):('Heron Maintenance Vault',[(0,'iron_ingot',4)])}
SPAWNERS={}
def gilded_heron_viaduct():
    v=Voxels(radius=65,low=-32,high=40)
    ash='polished_diorite';rust=BRICK;green='oxidized_copper';white=WHITE
    # deep independent abutments and stone arch piers
    for x in (-48,-24,0,24,48):
        v.box(x-5,-26,-8,x+5,-22,8,STONE)
        v.box(x-4,-21,-7,x+4,-13,7,ash)
        v.box(x-3,-12,-6,x+3,-2,6,ash)
        for z in (-7,7):
            v.box(x-2,-20,z,x+2,-17,z,rust);v.column(x,z,-16,-4,STONE)
        v.box(x-5,-3,-9,x+5,-1,9,CUT)
    # arch rings oriented along x, stepped underside and deep voussoirs
    for cx in (-36,-12,12,36):
        for x in range(cx-12,cx+13):
            d=abs(x-cx);bottom=round(-18+14*math.sqrt(max(0,1-(d/12)**2)))
            v.box(x,bottom,-6,x,-2,6,ash)
            for z in (-7,7):
                v.box(x,bottom,z,x,bottom+1,z,rust)
                v.box(x,bottom+2,z,x,bottom+3,z,white)
                v.box(x,-2,z,x,-1,z,STONE)
    v.box(-53,-1,-8,53,0,8,ash)
    for x in range(-53,54):
        v.set(x,0,0,rust)
        for z in (-8,8):
            v.set(x,1,z,STONE);v.set(x,3,z,ash)
            if x%3==0:v.set(x,2,z,COLUMN)
        if x%8==0:
            for z in (-7,7):v.column(x,z,1,5,LOG);v.set(x,6,z,LANTERN)
    # two open toll halls with copper curving hipped roofs and layered gables
    for cx in (-36,36):
        v.box(cx-8,0,-9,cx+8,0,9,ash);v.box(cx-7,1,-7,cx+7,10,7,ash);v.box(cx-6,1,-6,cx+6,9,6,AIR)
        v.box(cx-7,1,-3,cx-7,6,3,AIR);v.box(cx+7,1,-3,cx+7,6,3,AIR)
        for x in range(cx-5,cx+6,5):
            arch(v,x,1,-7,2,6,1,white,rust)
            v.box(x-1,4,7,x+1,7,7,'yellow_stained_glass')
        for s in (-1,1):
            pillar(v,cx+s*7,-7,1,10,ash,rust);pillar(v,cx+s*7,7,1,10,ash,rust)
        for j in range(6):
            v.box(cx-8+j,10+j,-8+j,cx+8-j,10+j,8-j,green)
            v.box(cx-8+j,10+j,-8+j,cx+8-j,10+j,-8+j,rust)
        v.box(cx-2,16,-2,cx+2,16,2,ash);v.column(cx,0,17,20,GOLD)
        v.box(cx-5,1,5,cx+4,1,6,WOOD);v.set(cx-4,2,6,BOOK)
        v.goal('toll hall '+str(cx),cx,1,0)
    # central open belvedere with twin high heron neck silhouettes
    for x in (-6,6):
        for z in (-7,7):pillar(v,x,z,1,15,ash,rust)
        v.box(x-1,14,-8,x+1,15,8,ash)
    for z in (-7,7):
        v.box(-7,15,z-1,7,16,z+1,ash)
        for x in (-6,6):
            v.column(x,z,17,25,white);v.line((x,25,z),(x,29,z//2),white,1)
            v.box(x-1,29,z//2-1,x+1,30,z//2+1,ash);v.set(x,30,z//2-2,GOLD)
    v.box(-7,16,-8,7,16,8,green)
    # deep observation balconies projecting over each central span
    for cx in (-12,12):
        for side in (-1,1):
            z=side*10
            v.box(cx-5,-2,min(side*7,z),cx+5,0,max(side*7,z),ash)
            for x in (cx-4,cx+4):
                v.line((x,-8,side*6),(x,-3,z),rust,1)
                v.column(x,z,1,3,STONE)
            v.box(cx-5,3,z,cx+5,3,z,ash)
            for x in range(cx-4,cx+5,2):v.column(x,z,1,2,COLUMN)
            v.box(cx-3,1,side*8,cx+3,3,side*8,AIR)
            v.goal('span overlook '+str(cx)+str(side),cx,1,side*9)
    # heron medallions set into the lower masonry, sculpted wings in bilateral relief
    for x in (-48,-24,0,24,48):
        for side in (-1,1):
            z=side*7
            v.box(x-3,-14,z,x+3,-8,z,rust)
            v.box(x-2,-13,z,x+2,-9,z,ash)
            v.line((x,-12,z),(x-2,-10,z),white)
            v.line((x,-12,z),(x+2,-10,z),white)
            v.column(x,z,-12,-9,white);v.set(x+1,-9,z,GOLD)
    v.goal('belvedere',0,1,0)
    # central subterranean service chamber within pier, stairs along deck side
    v.box(-3,-11,-5,3,-4,5,AIR)
    v.box(-3,-11,-5,3,-11,5,STONE)
    stair(v,-14,-2,0,-2,0,-11,width=3,m=ash)
    for x in range(-14,1):
        y=round((x+14)*-11/14)
        v.box(x,y+1,-3,x,3,-1,AIR)
    v.box(-2,-10,-2,2,-7,3,AIR)
    v.box(-2,-11,-2,2,-11,5,STONE);v.box(-3,-11,-3,-3,-10,-1,ash)
    for x in (-2,2):v.column(x,4,-10,-8,BOOK)
    for x in (-52,52):v.goal('abutment '+str(x),x,1,0)
    for (x,y,z),(name,_) in CHESTS.items():
        v.set(x,y-1,z,ash);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
