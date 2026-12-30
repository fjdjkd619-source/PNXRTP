"""Winter's Crown Ice Palace: towering silver-ice royal fortress in a
sculpted glacier, great hall, twin wings, high crown balcony and secret vault."""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_winters_crown_ice_palace"
CHESTS={
    (-29,1,7):("Winter Crown Frostwarden",[]),
    (29,1,7):("Winter Crown Crystal Archivist",[]),
    (0,15,-9):("Winter Crown Royal Relic",[]),
    (0,29,-18):("Winter Crown High Court",[]),
    (0,-5,9):("Winter Crown Hidden Ice Seal",[]),
}
SPAWNERS={}
FROST="packed_ice"; BLUEICE="blue_ice"; PALE="calcite"; SILVER="smooth_quartz"; GLASSICE="light_blue_stained_glass"; SPRUCE="spruce_planks"
def winters_crown_ice_palace():
    v=Voxels(radius=72,low=-13,high=87)
    # Three irregular glacier shoulders with crystalline ice spurs and
    # stone at depth, not a generic solid octagonal plateau.
    for cx,cz,r,h in ((-38,-25,19,17),(-17,-39,19,25),(19,-39,21,30),(38,-24,18,19),(-39,14,15,7),(39,16,16,9)):
        for y in range(-8,h+1):
            rr=max(2,r-max(0,y)//4-(y+8)//9)
            x=cx+round(2*math.sin(y*.21+cx));z=cz+round(2*math.cos(y*.18+cz))
            v.octagon(x,z,y,y,rr,FROST if y>=0 else STONE)
            if y%5==0:v.box(x-rr,y,z-1,x+rr,y,z+1,BLUEICE)
    v.box(-39,-3,-23,39,0,29,SNOW)
    # Great ice gateway, deliberately unequal crystalline gate towers,
    # sloping glacier buttresses and deep silver arch.
    for cx,h in ((-14,28),(14,34)):
        v.octagon(cx,24,0,h,8,PALE,6);v.octagon(cx,24,1,h-1,5,AIR)
        for x,z in circle_points(cx,24,7)[::4]:pillar(v,x,z,1,h,COLUMN,BLUEICE)
        for y in (6,13,21,h):v.octagon(cx,24,y,y,9,BLUEICE,7)
        for y in range(h+1,h+16):
            rr=max(1,8-(y-h-1)//2)
            v.octagon(cx,24,y,y,rr,GLASSICE if y%3 else SILVER,max(0,rr-2))
        v.box(cx-2,h+14,22,cx+2,h+15,26,SILVER);finial(v,cx,24,h+15,GOLD)
    for z in (21,28):
        arch(v,0,1,z,8,18,2,SILVER,BLUEICE)
        v.box(-3,1,z-2,3,7,z+2,AIR)
    v.box(-15,18,21,15,19,29,PALE)
    for x in range(-14,15,4):v.column(x,29,20,23,COLUMN);v.set(x,24,29,LIGHT)
    v.box(-15,24,28,15,25,30,BLUEICE)
    v.box(-6,0,28,6,0,42,SNOW)
    # Royal hall with dramatic facade, floor and crown at full height.
    v.box(-17,0,-29,17,0,-7,SILVER)
    v.box(-17,1,-29,17,33,-7,PALE);v.box(-15,1,-27,15,32,-9,AIR)
    v.box(-4,1,-9,4,8,-5,AIR)
    for x in (-16,-10,0,10,16):
        for z in (-30,-6):pillar(v,x,z,1,34,COLUMN,BLUEICE)
    for x in (-10,0,10):arch(v,x,2,-6,4,14,1,SILVER,FROST)
    v.box(-4,1,-8,4,7,-5,AIR)
    for side in (-1,1):
        x=side*17
        for z in (-25,-18,-11):
            v.box(x,6,z-1,x,14,z+1,GLASSICE)
            v.box(x,19,z-1,x,28,z+1,GLASSICE)
            for dz in (-2,2):pillar(v,x+side,z+dz,1,33,COLUMN,BLUEICE)
            for y in (5,15,18,29):v.box(min(x,x+2*side),y,z-2,max(x,x+2*side),y,z+2,SILVER)
    # Crown rooftop: branching upward prisms, not a standard pyramidal
    # roof. Central blade rises higher and four uneven crystals embrace it.
    v.box(-19,34,-31,19,35,-5,SILVER)
    for cx,cz,h,r0 in ((-13,-22,57,6),(13,-14,65,6),(0,-18,77,8),(-9,-10,53,4),(9,-28,59,5)):
        for y in range(36,h+1):
            r=max(1,round(r0*((h-y+1)/(h-35))**.72))
            v.octagon(cx,cz,y,y,r,BLUEICE if y%4 else SILVER)
            if y%5==0:v.octagon(cx,cz,y,y,r+1,FROST,r)
        v.set(cx,h+1,cz,LIGHT)
    # Interlocking faceted ice ribs link the tall spikes into one actual
    # crown silhouette. White borders catch light against the blue prisms.
    for side in (-1,1):
        previous=None
        for i in range(25):
            t=i/24;x=side*round(14*(1-t));y=43+round(21*t+5*math.sin(math.pi*t));z=-16+round(4*math.sin(math.pi*t))
            if previous:v.line(previous,(x,y,z),SILVER,1)
            v.box(x-1,y,z-1,x+1,y+1,z+1,BLUEICE)
            if i%5==0:v.set(x,y+2,z,LIGHT);v.set(x,y+1,z,LIGHT)
            previous=(x,y,z)
        v.line((side*14,43,-16),(side*13,36,-18),SILVER,1)
    # Ground flank pavilions: western guard chamber, eastern crystal archive.
    for cx,cz,h in ((-29,7,10),(29,7,14)):
        v.box(cx-9,0,cz-8,cx+9,h,cz+8,PALE)
        v.box(cx-7,1,cz-6,cx+7,h-1,cz+6,AIR)
        side=1 if cx<0 else -1
        fx=cx+side*9
        v.box(min(fx,fx-2*side),1,cz-2,max(fx,fx-2*side),5,cz+2,AIR)
        for x in (cx-9,cx,cx+9):
            for z in (cz-8,cz+8):pillar(v,x,z,1,h+1,COLUMN,FROST)
        for z in (cz-8,cz+8):
            for x in range(cx-6,cx+7,4):arch(v,x,2,z,2,7,1,SILVER,BLUEICE)
        v.box(cx-2,1,cz+7,cx+2,4,cz+9,AIR)
        for x in range(cx-11,cx+12):
            y=h+2+round((5 if cx<0 else 8)*(1-abs(x-cx)/11))
            v.box(x,y,cz-10,x,y+1,cz+10,FROST if cx<0 else SPRUCE)
            if x%4==0:v.box(x,y+2,cz-10,x,y+2,cz+10,SILVER)
            v.box(x,h+1,cz-8,x,y-1,cz-8,PALE)
        for x in (cx-5,cx+5):
            if cx<0:
                v.box(x-2,1,cz-4,x+2,1,cz-2,SPRUCE)
                v.box(x-2,2,cz-4,x-1,2,cz-2,WHITE)
            else:v.box(x-2,1,cz-4,x+2,3,cz-2,BOOK)
            v.box(x-2,1,cz+3,x+2,1,cz+5,SPRUCE);v.set(x,2,cz+4,LANTERN)
    for cx,cz in ((-29,7),(29,7)):
        for z in (cz-10,cz-6,cz+6,cz+10):
            v.box(cx-9,0,z,cx+9,0,z,CUT)
            v.box(cx-9,7,z,cx+9,7,z,PALE)
    v.box(-5,17,-5,5,17,-4,PALE)
    for x in (-5,5):v.box(x,0,-5,x,17,-4,PALE)
    # Carved exterior lancet reliefs and thick snow-covered lintels
    # add secondary depth to the royal keep instead of blank wall faces.
    for x in (-15,-10,10,15):
        pillar(v,x,-5,1,33,BLUEICE,SILVER)
        for y in (8,17,26):v.box(x-1,y,-6,x+1,y+1,-4,SILVER)
        v.box(x,11,-6,x,15,-6,GLASSICE)
    for cx,cz,h in ((-38,-25,17),(-17,-39,25),(19,-39,30),(38,-24,19)):
        for y in range(1,h+1):
            rr=max(2,17-max(0,y)//4-(y+8)//9)
            x=cx+round(2*math.sin(y*.21+cx));z=cz+round(2*math.cos(y*.18+cz))
            v.box(x-1,y,z+rr-2,x+1,y,z+rr,BLUEICE)
            if y%4==0:v.set(x,y,z+rr,SILVER)
    # Accessible grand throne balcony and upper crystal crown gallery.
    v.box(-15,14,-27,15,14,-9,SILVER)
    v.box(-15,15,-27,15,23,-9,AIR)
    for z in range(8,-7,-1):
        y=8-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,14,-11,2,14,-6,CUT);v.box(-2,15,-11,2,17,-6,AIR)
    for x in (-9,9):
        for z in (-25,-18):pillar(v,x,z,15,22,COLUMN,BLUEICE)
        v.box(x-2,15,-14,x+2,15,-12,SPRUCE);v.set(x,16,-13,LANTERN)
    v.box(-4,14,-25,4,14,-22,BLUEICE);v.box(-3,15,-25,3,15,-24,AMETHYST)
    v.box(-13,28,-27,13,28,-12,SILVER)
    v.box(-13,29,-27,13,32,-12,AIR)
    supported_spiral(v,10,-18,14,28,4)
    cells=[(x,-4) for x in range(-4,5)]+[(4,z) for z in range(-3,5)]+[(x,4) for x in range(3,-5,-1)]+[(-4,z) for z in range(3,-4,-1)]
    for i,y in enumerate(range(14,29)):
        dx,dz=cells[i%len(cells)];v.box(10+dx,y+1,-18+dz,10+dx,y+3,-18+dz,AIR)
    v.box(9,28,-20,14,28,-13,CUT);v.box(9,29,-20,14,31,-13,AIR)
    for x in (-10,10):
        v.box(x-2,29,-25,x+2,29,-23,SPRUCE);v.set(x,30,-24,LANTERN)
    # Hidden vault through real downstairs passage below forecourt.
    v.box(-8,-8,3,8,-1,18,BLUEICE);v.box(-6,-5,5,6,-2,16,AIR)
    v.box(-6,-6,5,6,-6,16,SILVER)
    for z in range(25,19,-1):
        y=z-25
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,15,2,-6,20,SILVER);v.box(-2,-5,15,2,-2,20,AIR)
    for x in (-5,5):v.box(x,-5,8,x,-3,14,BOOK)
    # Faceted free-standing glacier sculptures and winter tree gardens.
    for x,z,h in ((-20,20,10),(20,20,11),(-34,4,8),(34,4,9),(-26,-6,8),(28,-7,9)):
        for y in range(1,h+1):v.octagon(x,z,y,y,max(1,4-y//3),BLUEICE if y%2 else FROST)
    for x,z in ((-35,25),(35,25),(-15,31),(15,31)):
        v.column(x,z,0,6,'stripped_spruce_log');v.disk(x,z,6,7,3,'spruce_leaves');v.disk(x,z,8,8,2,'spruce_leaves');v.set(x,9,z,SNOW)
    # Preserve all three route clearances after decoration.
    for z in range(8,-7,-1):
        y=8-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,14,-11,2,14,-6,CUT);v.box(-2,15,-11,2,17,-6,AIR)
    for i,y in enumerate(range(14,29)):
        dx,dz=cells[i%len(cells)];v.box(10+dx,y+1,-18+dz,10+dx,y+3,-18+dz,AIR)
    for z in range(25,19,-1):
        y=z-25
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    # Additional inhabited mezzanines independently articulated in the two wings.
    from architecture_study03 import supported_stair
    for side in (-1,1):
        cx=side*29
        v.box(cx-7,7,1,cx+7,7,13,SILVER)
        v.box(cx-7,8,1,cx+7,9 if side<0 else 13,13,AIR)
        for z in (2,7,12):
            x=cx+side*9
            v.box(x,8,z-1,x,10,z+1,GLASSICE)
            v.box(x+side,7,z-2,x+side*2,7,z+2,BLUEICE)
            for dz in (-2,2):pillar(v,x+side,z+dz,7,12,COLUMN,FROST)
        v.box(cx-6,8,2,cx-4,8,4,SPRUCE)
        v.set(cx-5,9,3,LANTERN)
        v.box(cx+4,8,10,cx+6,9,12,BOOK)
        supported_stair(v,cx-4,12,cx-4,3,0,7,3,SILVER)
    # Deep carved external crown arcade and crystalline shoulder reliefs.
    for side in (-1,1):
        x=side*17
        for z in (-25,-18,-11):
            for y in (6,20):
                v.box(x+side,y-1,z-2,x+side*3,y-1,z+2,SILVER)
                v.box(x+side,y+9,z-2,x+side*2,y+9,z+2,BLUEICE)
                for dz in (-2,2):
                    pillar(v,x+side*2,z+dz,y,y+8,COLUMN,BLUEICE)
                for k in range(3):v.box(x+side*2,y+8+k,z-k,x+side*2,y+8+k,z+k,SILVER)
    # Hidden adjoining chamber below the forecourt, reachable from the original vault.
    v.box(6,-8,6,15,-1,15,FROST)
    v.box(7,-5,7,14,-2,14,AIR);v.box(7,-6,7,14,-6,14,SILVER)
    v.box(5,-5,10,8,-2,12,AIR);v.box(5,-6,10,8,-6,12,SILVER)
    for z in (8,13):pillar(v,13,z,-5,-2,COLUMN,BLUEICE)
    v.box(12,-5,9,13,-5,11,AMETHYST);v.set(13,-4,10,LIGHT)
    for label,x,y,z in [('Glacier road',5,1,37),('Ice court',5,1,17),('Frost guard hall',-29,1,10),('Crystal archive',29,1,11),('Royal stair',0,1,8),('Throne balcony',0,15,-13),('Crown spiral entry',6,15,-22),('High crown balcony',0,29,-17),('Secret descent',0,1,25),('Hidden ice vault',0,-5,13)]:
        v.goal(label,x,y,z)
    v.goal('frostwarden barrack loft',-29,8,5);v.goal('crystal scholars reading loft',29,8,5);v.goal('hidden crystalline memorial',10,-5,11)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
