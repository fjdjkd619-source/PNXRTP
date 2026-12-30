"""Celadon Rice Shrine Village: stepped paddy terraces, wooden granary,
tea-house, harvest shrine and hidden seed room. Water cells are contained;
no live crop simulation or irrigation claims."""
from architecture import *
ROOT="fantasy_celadon_rice_shrine_village"
CHESTS={
    (-23,1,-9):("Celadon Harvest Steward",[]),
    (20,5,7):("Celadon Granary Keeper",[]),
    (0,9,23):("Celadon Shrine Offering",[]),
    (0,-5,9):("Celadon Forgotten Seed Cache",[]),
}
SPAWNERS={}
DARKWOOD="stripped_spruce_log"; CELADON="cyan_terracotta"; OAK="oak_planks"; RED="red_terracotta"
def celadon_rice_shrine_village():
    v=Voxels(radius=54,low=-12,high=55)
    # Three broad but irregular planted terraces with rough stone skirts.
    for z in range(-28,34):
        top=0 if z<0 else 4 if z<18 else 8
        half=31-abs(z)//5+(z%7)//3
        for y in range(-8,top):
            width=half+(top-y)//5
            v.box(-width,y,z,width,y,z,'tuff')
        v.box(-half,top,z,half,top,z,GARDEN)
    # Four distinct rice paddies, actual source cells with solid closed
    # basin walls and raised individual green planted rows.
    for x0,x1,z0,z1,y in ((7,26,-22,-9,0),(-26,-6,5,14,4),(7,26,22,28,8),(-25,-8,22,29,8)):
        v.box(x0,y-1,z0,x1,y-1,z1,STONE)
        v.box(x0,y,z0,x1,y,z1,MOSS)
        for z in range(z0+1,z1):
            for x in range(x0+1,x1):
                if z%3==0:
                    v.set(x,y,z,'dirt')
                    if x%3!=0:v.set(x,y+1,z,LEAF)
                else:v.set(x,y,z,WATER)
        for z in (z0,z1):v.box(x0,y,z,x1,y,z,STONE)
        for x in (x0,x1):v.box(x,y,z0,x,y,z1,STONE)
    # Winding dry central stair ascending each terrace and cedar railings.
    for z in range(-2,6):
        y=min(4,max(0,z+2))
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for z in range(16,24):
        y=min(8,4+max(0,z-16))
        v.box(-2,-8,z,2,y,z,CUT);v.box(-2,y+1,z,2,y+3,z,AIR)
    for z,y in ((-6,0),(7,4),(14,4),(25,8)):
        for x in (-3,3):v.column(x,z,y+1,y+3,DARKWOOD);v.set(x,y+4,z,LANTERN)
    # Lower tea-house, genuine wooden guest rooms, deep verandah windows
    # and gently curved Japanese-inspired roof planes.
    v.box(-28,0,-23,-7,0,-6,STONE)
    v.box(-28,1,-23,-7,10,-6,OAK)
    v.box(-26,1,-21,-9,9,-8,AIR)
    v.box(-9,1,-15,-6,4,-11,AIR)
    for x in (-28,-21,-14,-7):
        for z in (-23,-6):pillar(v,x,z,1,11,DARKWOOD,IVORY)
    for x in (-24,-18,-12):
        for z in (-23,-6):
            v.box(x-1,4,z,x+1,7,z,WHITE)
            v.box(x-2,3,z,x+2,3,z,WOOD)
    for z in range(-25,-4):
        y=11+round(6*(1-((z+14.5)/10.5)**2))
        v.box(-30,y,z,-5,y,z,CELADON)
        if z%3==0:v.box(-30,y+1,z,-5,y+1,z,SLATE)
        v.box(-28,11,z,-28,y-1,z,WOOD);v.box(-7,11,z,-7,y-1,z,WOOD)
    v.box(-29,0,-5,-7,0,-3,OAK)
    for x in (-27,-21,-15,-9):
        pillar(v,x,-3,1,5,DARKWOOD,IVORY);v.set(x,6,-3,LANTERN)
    v.box(-29,5,-6,-6,5,-2,WOOD)
    for x in (-24,-18,-12):
        v.box(x-1,1,-19,x+1,1,-17,WOOD);v.set(x,2,-18,LANTERN)
    # A sweeping raised wooden gateway and side verandah define the
    # lower village silhouette. Deep louvered end bays and roof finials.
    for x in (-28,-7):
        for z in (-20,-15,-10):
            v.box(x,3,z-1,x,7,z+1,IVORY)
            side=-1 if x<0 else 1
            for dz in (-2,2):pillar(v,x+side,z+dz,1,10,DARKWOOD,RED)
            v.box(min(x,x+side*2),3,z-2,max(x,x+side*2),3,z+2,WOOD)
    for x in (-30,-5):
        v.line((x,15,-23),(x,19,-15),CELADON,1)
        v.line((x,19,-15),(x,15,-6),CELADON,1)
        v.set(x,19,-15,GOLD)
    for x in (-4,4):pillar(v,x,-25,0,9,RED,DARKWOOD)
    v.box(-6,9,-26,6,10,-24,DARKWOOD);v.box(-5,11,-26,5,11,-24,CELADON)
    # Upper granary with open store room, dark raised beams and a
    # second asymmetric small threshing shed.
    v.box(8,4,4,28,4,15,STONE)
    v.box(8,5,4,28,13,15,DARKWOOD);v.box(10,5,6,26,12,13,AIR)
    v.box(7,5,8,10,9,11,AIR)
    for x in (9,15,21,27):
        for z in (4,15):pillar(v,x,z,5,14,DARKWOOD,CUT)
        v.box(x-1,8,15,x+1,10,15,IVORY)
    for x in range(6,31):
        y=14+round(6*(1-abs(x-18)/12))
        v.box(x,y,2,x,y,17,SLATE)
        if x%4==0:v.box(x,y+1,2,x,y+1,17,RED)
        v.box(x,14,4,x,y-1,4,WOOD)
    for x in (13,24):
        v.box(x-2,5,12,x+2,6,13,WOOD);v.set(x,7,13,LANTERN)
    v.box(13,4,-2,25,4,3,STONE)
    for x in (13,25):
        for z in (-2,3):pillar(v,x,z,5,10,DARKWOOD,CUT)
    v.box(12,10,-3,26,10,4,CELADON)
    v.box(15,5,0,23,5,1,WOOD)
    # Shrine at the highest level, sculpted torii and three-tier curved
    # roof silhouette, actual open central worship room and side alcoves.
    v.box(-8,8,21,8,8,32,CUT)
    v.box(-7,9,22,7,15,31,RED)
    v.box(-5,9,24,5,14,29,AIR)
    v.box(-2,9,21,2,12,24,AIR)
    for x in (-7,-3,3,7):
        for z in (22,31):pillar(v,x,z,9,16,DARKWOOD,IVORY)
    for y,r in ((16,9),(17,8),(18,6),(20,6),(21,5),(22,4),(24,3),(25,2)):
        v.octagon(0,26,y,y,r,CELADON if y%2==0 else RED)
    v.column(0,26,18,26,RED);finial(v,0,26,26,GOLD)
    for x in (-3,3):
        v.box(x-1,9,28,x+1,9,30,WOOD);v.set(x,10,29,LANTERN)
    for x in (-5,5):pillar(v,x,20,8,17,RED,DARKWOOD)
    v.box(-7,17,19,7,18,21,DARKWOOD)
    v.box(-6,19,19,6,19,21,CELADON)
    for x in (-7,7):v.box(x-1,18,19,x+1,20,21,RED)
    # Distinct paddy lookout: open raised wooden irrigation-control
    # gallery, with a sealed narrow elevated water trough rather than
    # an unsupported animated water claim.
    for x in (8,14,20,26):
        for z in (18,20):pillar(v,x,z,4,10,DARKWOOD,CUT)
    v.box(7,10,17,27,10,21,WOOD)
    v.box(7,11,17,27,11,19,STONE)
    v.box(8,11,18,26,11,18,WATER)
    v.box(7,11,18,7,11,18,STONE);v.box(27,11,18,27,11,18,STONE)
    for x in range(8,27,5):v.column(x,21,11,12,DARKWOOD);v.set(x,13,21,LANTERN)
    # Seed archive below the middle terrace: solid stairs through hillside.
    v.box(-8,-8,3,8,-1,16,SLATE)
    v.box(-6,-5,5,6,-2,14,AIR);v.box(-6,-6,5,6,-6,14,STONE)
    for z in range(-3,4):
        y=-z-3
        v.box(-8,-8,z,-6,y,z,STONE);v.box(-8,y+1,z,-6,y+3,z,AIR)
    v.box(-8,-6,3,-2,-6,7,CUT);v.box(-8,-5,3,-2,-2,7,AIR)
    for x in (-5,5):v.box(x,-5,8,x,-3,13,BOOK)
    # Irregular retaining ribs, flowering field edges and lookout trees.
    for z,top in ((-1,4),(17,8)):
        for side in (-1,1):
            for x in range(6,25,5):
                xx=side*x
                v.box(xx-1,top-4,z-1,xx+1,top-1,z,STONE)
    for x,z,y in ((-30,-6,0),(30,14,4),(-29,20,8),(29,30,8)):
        v.column(x,z,y,y+6,DARKWOOD);v.disk(x,z,y+6,y+7,3,LEAF2);v.disk(x,z,y+8,y+8,2,LEAF)
    # Restore central terraces/ramp and cellar entry after all raised beds.
    for z in range(16,25):
        y=min(8,4+max(0,z-16))
        v.box(-2,-8,z,2,y,z,CUT);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(25,4,27,30,8,33,STONE)
    for z in range(-2,6):
        y=min(4,max(0,z+2))
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for label,x,y,z in [('Village road',0,1,-25),('Tea-house entrance',-6,1,-13),('Tea-room',-16,1,-12),('Middle terrace',0,5,7),('Granary room',16,5,10),('Upper terrace',0,9,22),('Shrine room',0,9,27),('Seed descent',-7,1,-3),('Seed archive',0,-5,8)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
