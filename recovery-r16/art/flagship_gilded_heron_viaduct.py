from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_gilded_heron_viaduct'
CHESTS={(-37,1,3):('West Toll Chest',[(0,'emerald',3)]),(34,1,3):('East Survey Chest',[(0,'compass',1)]),(0,-10,4):('Heron Maintenance Vault',[(0,'iron_ingot',4)])}
SPAWNERS={}
def gilded_heron_viaduct():
    v=Voxels(radius=65,low=-32,high=40)
    ash='polished_diorite';rust=BRICK;green='oxidized_copper';white=WHITE
    # deep independent abutments and stone arch piers
    for x in (-48,-24,0,24,48):
        # stepped rounded piers, cut back corners, carved shafts and secondary plinths
        for y in range(-26,-20):
            r=5 if y<-24 else 4
            v.octagon(x,0,y,y,r,STONE)
            v.box(x-3,y,-7,x+3,y,7,ash)
        v.box(x-2,-20,-6,x+2,-4,6,ash)
        for z in (-6,6):
            v.box(x-3,-20,z-1,x+3,-19,z+1,rust)
            v.box(x-1,-18,z-1,x+1,-7,z+1,ash)
            for yy in (-17,-12,-7):v.box(x-2,yy,z-1,x+2,yy,z+1,white)
            v.box(x-2,-6,z-1,x+2,-5,z+1,rust)
        for y,r in ((-4,3),(-3,4),(-2,5)):
            v.box(x-r,y,-7,x+r,y,7,ash)
        v.box(x-5,-1,-9,x+5,-1,9,CUT)
    # arch rings oriented along x, stepped underside and deep voussoirs
    for cx in (-36,-12,12,36):
        for x in range(cx-12,cx+13):
            d=abs(x-cx);bottom=round(-19+16*math.sqrt(max(0,1-(d/12)**2)))
            v.box(x,bottom,-5,x,-2,5,ash)
            for z in (-6,6):
                v.box(x,bottom,z,x,bottom+1,z,rust)
                v.box(x,bottom+2,z,x,bottom+3,z,white)
                v.box(x,bottom-1,z,x,bottom,z,white)
                if d%3==0:
                    v.box(x,bottom-1,z+(1 if z>0 else -1),x,bottom+2,z+(1 if z>0 else -1),rust)
                v.box(x,-2,z,x,-1,z,STONE)
            # spandrel niches: depth-two recessed mosaic, framed by deep stone rib
            if 3<=d<=9 and x%2==0 and bottom<-8:
                for z in (-5,5):
                    v.box(x,bottom+5,z,x,min(-4,bottom+7),z,AIR)
                    v.set(x,bottom+4,z,white)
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
        for j in range(8):
            rr=max(1,round(8*math.sqrt(max(.05,1-(j/8)**2)))-j//4)
            v.box(cx-8+j//2,10+j,-rr,cx+8-j//2,10+j,rr,green)
            v.box(cx-8+j//2,10+j,-rr,cx+8-j//2,10+j,-rr,rust)
            v.box(cx-8+j//2,10+j,rr,cx+8-j//2,10+j,rr,rust)
        for x in (cx-8,cx+8):
            for z in (-8,8):v.column(x,z,10,12,rust);v.set(x,13,z,GOLD)
        for x in range(cx-6,cx+7,3):
            for z in (-7,7):v.box(x,8,z-1,x,9,z+1,white)
        v.box(cx-2,18,-2,cx+2,18,2,ash);v.column(cx,0,19,23,GOLD)
        v.box(cx-5,1,5,cx+4,1,6,WOOD);v.set(cx-4,2,6,BOOK)
        v.goal('toll hall '+str(cx),cx,1,0)
    # East customs hall: true elevated survey gallery, glazed cabinet and supported access.
    v.box(31,5,1,41,5,6,CUT)
    v.box(31,6,1,41,8,6,AIR)
    v.box(32,6,5,35,7,5,BOOK);v.box(38,6,4,40,6,5,WOOD)
    v.set(39,7,5,LANTERN)
    for x in (31,34,37,40):v.set(x,6,1,COLUMN)
    v.box(35,6,1,37,6,1,AIR)
    supported_stair(v,30,0,36,0,0,5,1,CUT)
    v.box(36,5,0,36,5,2,CUT);v.box(36,6,0,36,8,3,AIR)
    v.goal('east elevated survey ledger',36,6,3)
    # central open belvedere with twin high heron neck silhouettes
    for x in (-6,6):
        for z in (-7,7):pillar(v,x,z,1,15,ash,rust)
        v.box(x-1,14,-8,x+1,15,8,ash)
    for z in (-7,7):
        v.box(-7,15,z-1,7,16,z+1,ash)
        for x in (-6,6):
            # sculpted heron: broad layered folded wings, curved breast, arched neck, beak
            v.box(x-2,17,z-2,x+2,20,z+2,ash)
            for t in range(5):
                v.box(x-2-t//2,18+t,z-3+t//2,x+2+t//2,19+t,z+3-t//2,white)
                v.box(x-2-t//2,17+t,z-2+t//2,x+2+t//2,17+t,z+2-t//2,green)
            v.column(x,z,22,25,white)
            sg=1 if z>0 else -1
            prev=(x,25,z)
            for off,yy in ((1,26),(2,27),(3,28),(4,29)):
                cur=(x,yy,z-sg*off);v.line(prev,(x,yy,prev[2]),white,1);v.line((x,yy,prev[2]),cur,white,1);prev=cur
            v.box(x-1,29,prev[2]-1,x+1,31,prev[2]+1,ash)
            v.set(x-1,30,prev[2],DARK);v.set(x+1,30,prev[2],DARK)
            v.box(x,29,prev[2]-sg,x,29,prev[2]-sg*4,GOLD)
    v.box(-7,16,-8,7,16,8,green)
    for x in range(-6,7,3):
        for z in (-8,8):v.set(x,17,z,white)
    # central pavilion high ribbed vault without naked supports
    for z in (-4,0,4):
        for x in (-5,5):pillar(v,x,z,1,14,ash,rust)
        for x in range(-5,6):
            yy=14+round(4*(1-abs(x)/5))
            v.box(x,yy,z-1,x,yy+1,z+1,white)
            if x:
                prev=14+round(4*(1-abs(x-(1 if x>0 else -1))/5))
                v.box(x,min(yy,prev),z,x,max(yy,prev),z,white)
    for x in (-4,4):
        v.box(x-1,1,-1,x+1,1,1,WOOD);v.set(x,2,0,LANTERN)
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
            v.box(x-1,-14,z,x+1,-8,z,rust)
            v.box(x-1,-13,z,x+1,-9,z,ash)
            v.line((x,-12,z),(x-1,-10,z),white)
            v.line((x,-12,z),(x+1,-10,z),white)
            v.column(x,z,-12,-9,white);v.set(x+1,-9,z,GOLD)
    # deep ornamental outer arches, secondary carved voussoirs
    for cx in (-36,-12,12,36):
        for side in (-1,1):
            z=side*8
            for x in range(cx-11,cx+12):
                d=abs(x-cx);bottom=round(-19+16*math.sqrt(max(0,1-(d/12)**2)))
                v.box(x,bottom+1,z,x,bottom+2,z,rust)
                v.box(x,bottom+2,z-side,x,bottom+2,z,white)
                if d%4==0:v.box(x,bottom,z,x,bottom+3,z,white)
            for x in (cx-10,cx+10):
                v.column(x,z,-17,-8,ash)
                v.box(x-1,-9,z-side,x+1,-8,z,white)
    for x in (-48,48):
        for z in (-6,6):
            v.box(x-2,-23,z-2,x+2,-21,z+2,STONE)
            v.box(x-1,-20,z-1,x+1,-12,z+1,white)
    v.goal('belvedere',0,1,0)
    # central subterranean service chamber within pier, stairs along deck side
    v.box(-3,-11,-5,3,-4,5,AIR)
    v.box(-3,-11,-5,3,-11,5,STONE)
    stair(v,-14,-2,0,-2,0,-11,width=3,m=ash)
    for x in range(-14,1):
        y=round((x+14)*-11/14)
        v.box(x,y+1,-3,x,3,-1,AIR);v.box(x,y-2,-2,x,y-1,-2,ash)
    v.box(-2,-10,-2,2,-7,3,AIR)
    v.box(-2,-11,-2,2,-11,5,STONE);v.box(-3,-11,-3,-3,-10,-1,ash)
    for x in (-2,2):v.column(x,4,-10,-8,BOOK)
    # West toll hall is now a different silhouette: asymmetrical stone
    # clock turret and raised customs balcony, not a second mirrored dome.
    v.box(-46,-2,-7,-43,0,7,ash)
    v.box(-47,1,-7,-43,19,7,ash)
    v.box(-46,1,-6,-44,18,6,AIR)
    v.box(-43,1,-3,-43,6,3,AIR)
    for z in (-6,0,6):
        pillar(v,-47,z,1,20,ash,rust)
        v.box(-48,5,z-1,-47,10,z+1,'yellow_stained_glass')
        v.box(-49,4,z-2,-47,4,z+2,white)
        v.box(-48,11,z-2,-47,12,z+2,rust)
    v.box(-48,20,-8,-42,21,8,CUT)
    for y in range(22,33):
        rr=max(1,4-(y-22)//3);v.octagon(-45,0,y-1,y,rr,green,max(0,rr-2))
    finial(v,-45,0,33,GOLD)
    v.box(-42,6,-6,-31,6,-1,CUT);v.box(-42,7,-6,-31,9,-1,AIR)
    for x in (-40,-36,-32):
        v.box(x-1,7,-6,x+1,7,-5,WOOD);v.set(x,8,-6,BOOK if x!= -36 else LANTERN)
    for x in (-41,-38,-34,-31):v.set(x,7,-1,white)
    supported_stair(v,-31,3,-37,3,0,6,1,CUT)
    v.box(-38,6,0,-36,6,3,CUT);v.box(-38,7,0,-36,9,3,AIR)
    v.box(-38,6,-2,-36,6,1,CUT);v.box(-38,7,-2,-36,9,1,AIR)
    supported_stair(v,-31,3,-37,3,0,6,1,CUT)
    # A true external maintenance landing beside the central arch. It is
    # held by sculpted braces tied to the pier and reachable on a recessed
    # stepped route, without removing the main deck lane.
    v.box(-28,-7,7,-19,-6,12,ash)
    for x in (-27,-23,-20):
        v.line((x,-15,6),(x,-7,11),rust,1)
        v.box(x-1,-6,10,x+1,-6,12,CUT)
    for x in range(-28,-18):
        v.set(x,-5,12,white)
        if x%3==0:v.set(x,-4,12,green)
    v.box(-26,-6,8,-23,-6,10,WOOD);v.set(-24,-5,9,LANTERN)
    supported_stair(v,-18,9,-24,9,0,-6,1,CUT)
    v.box(-19,0,7,-17,0,9,CUT);v.box(-19,1,7,-17,3,9,AIR)
    v.box(-25,-6,8,-23,-6,10,CUT);v.box(-25,-5,8,-23,-3,10,AIR)
    supported_stair(v,-18,9,-24,9,0,-6,1,CUT)
    # Continuous sculptural spandrel frames, individually articulated
    # triangular reliefs along every outer bridge arch, left and right.
    for cx in (-36,-12,12,36):
        for side in (-1,1):
            z=side*8
            for offset in (-8,-5,5,8):
                x=cx+offset
                bottom=round(-19+16*math.sqrt(max(0,1-(abs(offset)/12)**2)))
                v.box(x-1,bottom+3,z,x+1,bottom+5,z+side,rust)
                v.box(x,bottom+4,z+side,x,bottom+5,z+side,white)
                v.box(x-1,bottom+6,z,x+1,bottom+6,z+side,ash)
    v.box(-49,0,-2,-42,0,2,CUT);v.box(-49,1,-2,-42,3,2,AIR)
    v.box(-18,0,5,-18,0,9,CUT);v.box(-18,1,5,-18,3,9,AIR)
    v.box(-24,-6,9,-23,-6,10,CUT);v.box(-24,-5,9,-23,-3,10,AIR)
    supported_stair(v,-18,9,-24,9,0,-6,1,CUT)
    v.goal('West raised clock tower customs balcony',-37,7,-3)
    v.goal('West lower arch maintenance landing',-23,-5,10)
    for x in (-52,52):v.goal('abutment '+str(x),x,1,0)
    for (x,y,z),(name,_) in CHESTS.items():
        v.set(x,y-1,z,ash);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
