from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_blackrose_lantern_city'
CHESTS={(-30,1,16):('West Lantern Guild Chest',[]),(30,1,16):('East Rose Apothecary Chest',[]),(-30,1,-17):('Market Coin Exchange Chest',[]),(30,1,-17):('Gothic Artisan Chest',[]),(0,17,-4):('High Rose Council Chest',[]),(0,-11,6):('Secret Lantern Crypt Chest',[]),(0,-23,14):('Blackrose Treasury',[])}
SPAWNERS={}
def blackrose_lantern_city():
    v=Voxels(radius=72,low=-35,high=69)
    black='blackstone';rose='pink_terracotta';glass='magenta_stained_glass';roof='brick_block'
    # Six irregular foundation districts, linked by a cross and garden approaches.
    for cx,cz,r in ((-30,-17,18),(30,-17,18),(-30,16,19),(30,16,19),(0,-14,22),(0,18,24)):
        v.disk(cx,cz,-4,0,r,DARK);v.disk(cx,cz,0,0,r,STONE)
    v.box(-46,0,-8,46,0,8,CUT);v.box(-8,0,-36,8,0,36,CUT)
    # Four inhabited guild districts with different forms, deep bay windows, separate interior fixtures.
    for ind,(cx,cz,w,d,h) in enumerate(((-30,16,10,9,13),(30,16,9,10,15),(-30,-17,11,8,12),(30,-17,8,11,16))):
        v.box(cx-w,1,cz-d,cx+w,h,cz+d,black);v.box(cx-w+1,1,cz-d+1,cx+w-1,h-1,cz+d-1,AIR)
        v.box(cx-3,1,cz+d,cx+3,7,cz+d+1,AIR);v.box(cx-3,1,cz-d-1,cx+3,7,cz-d,AIR)
        for side in (-1,1):
            x=cx+side*w
            for z in range(cz-d+3,cz+d-1,6):
                pillar(v,x+side,z,1,h,COLUMN,SLATE)
                v.box(x+side,4,z-1,x+side,h-3,z+1,glass)
                v.box(x+side*2,3,z-2,x+side*2,3,z+2,rose)
                v.box(x+side*2,h-2,z-2,x+side*2,h-2,z+2,CUT)
                for k in range(3):v.box(x+side,h-2+k,z-1+k//2,x+side*2,h-2+k,z+1-k//2,rose)
            z=cz+side*d
            for x in (cx-w+3,cx+w-3):
                arch(v,x,1,z,2,8,1,IVORY,rose)
                pillar(v,x,z+side,1,h,COLUMN,SLATE)
                v.box(x-1,h,z+side,x+1,h+1,z+side,rose)
                v.set(x,h+2,z+side,GOLD)
        if ind%2==0:
            for z in range(cz-d-1,cz+d+2):
                yy=h+1+round(9*(1-abs(z-cz)/(d+1)))
                v.box(cx-w-1,yy-1,z,cx+w+1,yy,z,SLATE if z%3 else black)
                v.set(cx-w-2,yy,z,rose);v.set(cx+w+2,yy,z,rose)
        else:
            for x in range(cx-w-1,cx+w+2):
                yy=h+1+round(9*(1-abs(x-cx)/(w+1)))
                v.box(x,yy-1,cz-d-1,x,yy,cz+d+1,SLATE)
                v.set(x,yy,cz-d-2,rose);v.set(x,yy,cz+d+2,rose)
        # Distinct dormer bays and projecting gables break up the large dark roofs.
        if ind%2==0:
            for ox,wide in ((-4,2),(4,3)):
                x=cx+ox;z=cz+d-2
                v.box(x-wide,h,z-2,x+wide,h+6,z+3,black)
                v.box(x-1,h+2,z+3,x+1,h+4,z+3,glass)
                for dx in range(-wide-1,wide+2):
                    yy=h+6+round(4*(1-abs(dx)/(wide+1)))
                    v.box(x+dx,h+6,z-3,x+dx,yy,z+4,SLATE)
                    v.set(x+dx,yy,z+4,rose)
                v.column(x,z+3,h+8,h+11,rose);v.set(x,h+12,z+3,GOLD)
        else:
            for oz,wide in ((-4,3),(4,2)):
                x=cx+w-2;z=cz+oz
                v.box(x-2,h,z-wide,x+3,h+6,z+wide,black)
                v.box(x+3,h+2,z-1,x+3,h+4,z+1,glass)
                for dz in range(-wide-1,wide+2):
                    yy=h+6+round(4*(1-abs(dz)/(wide+1)))
                    v.box(x-3,h+6,z+dz,x+4,yy,z+dz,SLATE);v.set(x+4,yy,z+dz,rose)
                v.column(x+3,z,h+8,h+11,rose);v.set(x+3,h+12,z,GOLD)
        for x in (cx-w+4,cx+w-4):
            v.box(x-2,1,cz-4,x+2,1,cz-2,WOOD);v.set(x,2,cz-3,LIGHT)
            v.box(x,1,cz+3,x,5,cz+5,BOOK)
        # Unique secondary annex for each neighborhood: deep porch with individual roof height.
        sx=1 if cx<0 else -1
        ax=cx+sx*(w+5)
        v.box(ax-4,0,cz-4,ax+4,0,cz+4,CUT)
        for x in (ax-3,ax+3):
            for z in (cz-3,cz+3):pillar(v,x,z,1,7+ind,COLUMN,rose)
        for k in range(4):v.box(ax-4+k,8+ind+k,cz-5+k,ax+4-k,8+ind+k,cz+5-k,black if k%2 else rose)
        v.box(ax-1,1,cz-1,ax+1,1,cz+1,WOOD);v.set(ax,2,cz,LANTERN)
        v.box(min(cx,0),0,cz+2,max(cx,0),0,cz+4,CUT)
    # Civic center: high gothic rose hall, tall spires and front facade carved in deep tiers.
    v.box(-14,1,-13,14,24,13,black);v.box(-12,1,-11,12,23,11,AIR)
    v.box(-4,1,13,4,10,15,AIR);v.box(-4,1,-15,4,10,-13,AIR)
    for z in (-15,-12,13,15):arch(v,0,1,z,5,13,2,IVORY,rose)
    for side in (-1,1):
        for z in (-9,-3,3,9):
            x=side*14
            pillar(v,x+side,z,1,24,COLUMN,SLATE)
            v.box(x+side,6,z-1,x+side,18,z+1,glass)
            v.box(x+side*2,4,z-2,x+side*2,5,z+2,rose)
            v.box(x+side*2,19,z-2,x+side*2,20,z+2,CUT)
            v.line((x+side*3,3,z),(x+side*3,10,z),SLATE,1)
            v.line((x+side*3,10,z),(x,22,z),IVORY,1)
        for x in (side*11,side*16):
            for z in (-13,13):
                v.column(x,z,24,33,SLATE);v.box(x-1,31,z-1,x+1,32,z+1,rose);v.set(x,34,z,GOLD)
    for x in range(-15,16):
        yy=25+round(12*(1-abs(x)/15))
        v.box(x,yy-1,-14,x,yy,14,SLATE)
        if x%3==0:v.box(x,yy,-15,x,yy+1,15,black)
    # High rose towers, divergent asymmetry and secondary needle turrets.
    for cx,h in ((-12,54),(12,48)):
        v.octagon(cx,-12,0,h,6,black,4);v.octagon(cx,-12,1,h-1,4,AIR)
        for t in range(0,360,45):
            a=math.radians(t);x=cx+round(6*math.cos(a));z=-12+round(6*math.sin(a))
            pillar(v,x,z,1,h,COLUMN,rose)
            for y in range(12,h-4,10):
                v.box(x-1,y,z-1,x+1,y+4,z+1,glass)
                v.box(x-2,y+5,z-2,x+2,y+5,z+2,CUT)
        v.octagon(cx,-12,h,h,7,IVORY)
        for k in range(11):
            rr=max(1,6-k//2);v.octagon(cx,-12,h+k+1,h+k+1,rr,SLATE,max(1,rr-2))
        v.column(cx,-12,h,h+13,black);v.set(cx,h+14,-12,GOLD)
    # Huge front rose window clocks the square, with actual inset glazed spokes.
    for x in range(-8,9):
        for y in range(12,29):
            d=x*x+(y-20)**2
            if d<=64:
                v.box(x,y,14,x,y,15,glass if d<49 else IVORY)
                if d>=49 or x==0 or y==20 or abs(x)==abs(y-20):v.set(x,y,16,rose)
    # Civic interior and accessible second council level.
    v.box(-10,16,-7,10,16,8,CUT);v.box(-10,17,-7,10,23,8,AIR)
    for x in (-7,0,7):
        v.box(x-2,17,-5,x+2,17,-3,WOOD);v.set(x,18,-4,LIGHT)
        v.box(x,17,3,x,20,5,BOOK)
    supported_stair(v,0,25,0,9,0,16,3,CUT)
    v.box(-1,16,7,1,16,9,CUT);v.box(-1,17,7,1,20,9,AIR)
    # Garden square with contained reflecting basins and separate rose-colored garden walks.
    for x in (-11,11):
        for z in (23,-26):
            v.disk(x,z,-1,-1,5,PRISM);v.disk(x,z,0,0,5,CUT);v.disk(x,z,0,0,4,WATER)
            for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
                v.column(x+dx,z+dz,1,3,COLUMN);v.set(x+dx,4,z+dz,LIGHT)
    for x in (-20,20):
        for z in (-2,7):
            v.box(x-2,0,z-2,x+2,0,z+2,GARDEN);v.column(x,z,1,5,LOG);v.disk(x,z,5,6,3,LEAF2);v.set(x,7,z,LIGHT)
    # Actual connected lower secret crypts and royal treasury strata.
    v.box(-27,-13,-10,27,-1,24,DARK);v.box(-25,-11,-8,25,-2,22,AIR);v.box(-25,-12,-8,25,-12,22,CUT)
    supported_stair(v,7,18,7,6,0,-12,3,CUT)
    for x in (-21,-13,13,21):
        for z in (-4,6,16):pillar(v,x,z,-11,-2,COLUMN,rose);v.box(x-1,-11,z-1,x+1,-10,z+1,BOOK);v.set(x,-9,z,LIGHT)
    v.box(-22,-25,-2,22,-13,24,SLATE);v.box(-20,-23,0,20,-14,22,AIR);v.box(-20,-24,0,20,-24,22,CUT)
    supported_stair(v,-8,0,-8,12,-12,-24,3,CUT)
    for x in (-16,-10,10,16):
        for z in (4,16):
            pillar(v,x,z,-23,-14,COLUMN,AMETHYST);v.box(x-1,-23,z-1,x+1,-22,z+1,BOOK);v.set(x,-21,z,LIGHT)
    v.box(-3,-23,18,3,-22,20,AMETHYST);v.set(0,-21,19,GOLD)
    v.box(2,0,9,4,0,25,CUT);v.box(2,1,9,4,3,25,AIR);v.box(0,0,25,4,0,26,CUT);v.box(1,1,25,4,3,26,AIR)
    for cx,cz in ((-30,16),(30,16),(-30,-17),(30,-17)):
        v.box(cx-2,0,cz-12,cx+2,0,cz+12,CUT)
        v.box(cx-2,1,cz-11,cx+2,3,cz+11,AIR)
    # Northwest market loft: an independent upper accountancy room with reachable desk.
    v.box(-35,7,-22,-25,7,-15,CUT);v.box(-35,8,-22,-25,10,-15,AIR)
    v.box(-28,8,-20,-26,8,-19,WOOD);v.set(-27,9,-19,LANTERN)
    v.box(-26,8,-17,-26,10,-16,BOOK)
    supported_stair(v,-34,-11,-34,-18,0,7,1,CUT)
    v.box(-34,7,-18,-32,7,-17,CUT);v.box(-34,8,-18,-32,10,-17,AIR)
    v.box(-34,1,-10,-32,3,-10,AIR)
    supported_stair(v,-34,-11,-34,-18,0,7,1,CUT)
    v.box(-34,8,-18,-32,10,-18,AIR)
    # A true Gothic polygonal apse gives the cathedral a unique plan
    # unlike the Ivory bridge keep. The existing rear rose towers remain;
    # reachable choir stalls, stained windows and carved exterior piers.
    v.octagon(0,-22,-1,0,6,CUT)
    v.octagon(0,-22,1,16,6,black,4);v.octagon(0,-22,1,15,4,AIR)
    v.box(-3,1,-17,3,7,-12,AIR);v.box(-3,0,-22,3,0,-12,CUT)
    for x,z in circle_points(0,-22,6)[::3]:
        pillar(v,x,z,1,16,COLUMN,rose)
        if z<-17:
            v.box(x,5,z,x,12,z,glass)
            v.box(x-1,4,z-1,x+1,4,z+1,IVORY)
            v.box(x-1,13,z-1,x+1,14,z+1,rose)
    for y in range(17,30):
        r=max(1,6-(y-17)//2);v.octagon(0,-22,y-1,y,r,SLATE,max(0,r-2))
    finial(v,0,-22,30,GOLD)
    for x in (-3,3):
        v.box(x-1,1,-26,x+1,1,-22,WOOD);v.set(x,2,-25,LANTERN)
    v.box(-2,1,-27,2,1,-25,rose);v.set(0,2,-26,AMETHYST)
    v.box(-3,1,-22,3,3,-17,AIR)
    # West artisan street: irregular stone shopfront and narrow raised
    # lane around the westward guild facade. Actual second-floor weaving room.
    v.box(-51,-2,-5,-39,0,6,STONE)
    v.box(-50,1,-4,-40,13,5,black);v.box(-49,1,-3,-41,12,4,AIR)
    v.box(-40,1,-1,-39,4,2,AIR)
    for z in (-4,0,5):
        pillar(v,-50,z,1,14,COLUMN,rose)
        v.box(-51,4,z-1,-50,8,z+1,glass)
        v.box(-52,3,z-1,-50,3,z+1,IVORY)
        v.box(-51,9,z-2,-50,10,z+2,rose)
    for x in range(-52,-38):
        y=14+round(9*(1-abs(x+45)/7))
        v.box(x,y-2,-5,x,y,6,SLATE)
        if x%3==0:v.box(x,y+1,-5,x,y+1,-4,rose)
    v.box(-49,7,-3,-41,7,4,CUT);v.box(-48,8,-2,-42,12,3,AIR)
    v.box(-47,8,-2,-44,8,-1,WOOD);v.set(-45,9,-2,BOOK)
    v.box(-47,1,2,-44,1,3,WOOD);v.set(-45,2,3,LANTERN)
    v.box(-40,0,-1,-30,0,2,CUT);v.box(-40,1,-1,-30,3,2,AIR)
    supported_stair(v,-41,8,-41,1,0,7,1,CUT)
    v.box(-43,7,0,-41,7,1,CUT);v.box(-43,8,0,-41,10,1,AIR)
    supported_stair(v,-41,8,-41,1,0,7,1,CUT)
    # East open lantern market is a contrasting ambulatory with a
    # curved lantern crown and small theatrical stage, not a closed house.
    v.box(39,-2,-5,51,0,6,STONE)
    for x in (40,50):
        for z in (-4,5):pillar(v,x,z,1,10,COLUMN,rose)
    for z in (-4,5):arch(v,45,1,z,5,10,2,IVORY,rose)
    v.box(39,11,-5,51,11,6,CUT)
    for y in range(12,21):
        rr=max(1,6-(y-12)//2);v.octagon(45,0,y-1,y,rr,black,max(0,rr-2))
    finial(v,45,0,21,GOLD)
    v.box(42,1,-3,48,1,-1,WOOD);v.set(45,2,-2,LANTERN)
    v.box(40,0,0,30,0,2,CUT);v.box(40,1,0,30,3,2,AIR)
    v.goal('lantern square',0,1,25);v.goal('west lantern guild',-30,1,18);v.goal('east rose apothecary',30,1,18);v.goal('northwest coin market',-30,1,-16);v.goal('northeast artisan hall',30,1,-16);v.goal('upper rose council',0,17,0);v.goal('secret lantern crypt',0,-11,9);v.goal('blackrose treasury',0,-23,13)
    v.goal('Upper northwestern coin ledger',-30,8,-17)
    v.goal('Northern cathedral choir apse',0,1,-24)
    v.goal('West artisan street workshop',-45,1,0)
    v.goal('West weaving loft',-45,8,1)
    v.goal('East open lantern market',45,1,2)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
