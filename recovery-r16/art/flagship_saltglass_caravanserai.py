"""Saltglass caravanserai: desert trade court and sheltered travellers' cistern.
Author geometry only, not a feature registration or a climate-specific native proof.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT="fantasy_saltglass_caravanserai"
CHESTS={
    (-19,2,6):("Saltglass Dyer's Assortment",[(4,"lapis_lazuli",3),(13,"string",3),(22,"gold_ingot",1)]),
    (20,2,-1):("Saltglass Caravan Reserve",[(4,"bread",3),(13,"leather",2),(22,"emerald",1)]),
    (0,-5,15):("Saltglass Hidden Cistern Tribute",[(4,"enchanted_book",1),(13,"gold_ingot",2),(22,"diamond",1)]),
}
SPAWNERS={}

def caravanserai():
    v=Voxels(radius=55,low=-12,high=58)
    # weathered sandstone terraces and patterned courtyard paving
    for yy,r in ((-9,24),(-6,29),(-3,32)):
        v.octagon(0,0,yy,yy+2,r,SAND)
    v.box(-30,-3,-23,30,0,23,SAND)
    v.box(-29,0,-22,29,0,22,SAND)
    for x in range(-28,29):
        for z in range(-21,22):
            if (abs(x)%6 in (0,1) and abs(z)%6 in (0,1)):v.set(x,0,z,BRICK)
            elif (x*7+z*13)%17==0:v.set(x,0,z,'yellow_terracotta')
    # Distinct geometric courtyard pattern and sunken concealed spring chamber.
    mosaic(v,0,0,0,10,SAND,PRISM)
    v.box(-9,-8,8,9,-4,21,DARK)
    v.box(-7,-5,9,7,-2,19,AIR)
    v.box(-7,-6,9,7,-6,19,PRISM)
    stair(v,0,3,0,10,0,-6,3,STONE)
    for z in range(3,11):
        y=round(-6*(z-3)/7)
        v.box(-1,-8,z,1,y,z,STONE)
        v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-2,-6,10,2,-6,15,STONE)
    v.box(-2,-5,10,2,-3,15,AIR)
    for x in (-6,6):
        pillar(v,x,11,-5,-2,COLUMN,PRISM)
        pillar(v,x,17,-5,-2,COLUMN,PRISM)
        v.box(x-1,-5,13,x+1,-4,15,BOOK)
    # Small contained side basins leave main axis walkable.
    for cx in (-5,5):
        v.box(cx-1,-6,16,cx+1,-6,18,IVORY)
        v.set(cx,-5,17,WATER)
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):v.set(cx+dx,-5,17+dz,PRISM)
    # Two opposed lodging wings, each with a distinct staggered domed room
    # sequence, deep stone arches and carved ornamental walls.
    for cx,color in ((-21,TEAL),(21,COPPER)):
        v.box(cx-8,1,-14,cx+8,1,16,CUT)
        for cz,r,h in ((-9,6,14),(3,7,18),(14,5,12)):
            v.octagon(cx,cz,2,8,r+1,SAND,r-1)
            v.octagon(cx,cz,2,7,r-1,AIR)
            v.octagon(cx,cz,8,8,r+2,IVORY,r)
            # west: ribbed onion domes; east: tapered crenellated desert-house terraces
            if cx<0:
                last=r+1
                for y in range(9,h+1):
                    t=(y-9)/max(1,h-9);rr=max(2,round((r+1)*(1-t)**0.8+2*math.sin(math.pi*t)))
                    v.disk(cx,cz,y,y,rr,color,max(1,rr-2))
                    if rr<last:v.disk(cx,cz,y,y,last,color,rr)
                    for dx,dz in circle_points(cx,cz,rr):
                        a=math.atan2(dz-cz,dx-cx)
                        if abs(math.sin(a*6))<.32:v.set(dx,y,dz,IVORY)
                    last=rr
                v.disk(cx,cz,h,h,4,CUT)
            else:
                for y in range(9,h+1):
                    rr=max(2,r+1-(y-8)//3)
                    v.octagon(cx,cz,y,y,rr,SAND,max(1,rr-2))
                    if y in (9,12,h):v.octagon(cx,cz,y,y,rr+1,BRICK,rr-1)
                v.octagon(cx,cz,h,h,max(2,r+1-(h-8)//3),COPPER)
                for dx,dz in ((2,2),(-2,2),(2,-2),(-2,-2)):v.column(cx+dx,cz+dz,h,h+2,CUT)
            v.disk(cx,cz,h+1,h+1,2,CUT);finial(v,cx,cz,h+2,GOLD)
            # Deep jambs on inner-facing entrance and external glazed niche
            edge=cx+(r+1 if cx<0 else -r-1)
            v.box(edge-2,2,cz-2,edge+2,5,cz+2,AIR)
            for q in (-3,3):
                pillar(v,edge,cz+q,2,8,COLUMN,GOLD)
            v.box(edge-1,6,cz-2,edge+1,6,cz+2,IVORY)
            v.box(edge-1,7,cz-1,edge+1,7,cz+1,PRISM)
            outer=cx-(r+1 if cx<0 else -r-1)
            v.box(outer,4,cz-2,outer,6,cz+2,ICE)
            v.box(outer-1,3,cz-3,outer+1,3,cz+3,CUT)
            v.box(cx-2,2,cz-1,cx+2,2,cz+1,WOOD)
            v.set(cx,3,cz,BOOK if cx<0 else LANTERN)
            for x in (cx-2,cx+2):v.set(x,3,cz,PRISM)
        # Roofed inner colonnade, continuous arcade walkway
        x=cx+10 if cx<0 else cx-10
        v.box(x-2,1,-16,x+2,1,18,CUT)
        for z in (-15,-7,1,9,17):
            pillar(v,x,z,2,8,COLUMN,GOLD)
            v.box(x-2,9,z-2,x+2,9,z+2,IVORY)
        v.box(x-2,9,-17,x+2,9,19,CUT)
        v.box(x-3,10,-17,x+3,10,19,color)
        for z in range(-15,18,8):
            v.box(x-3,10,z-2,x+3,10,z+2,IVORY)
            v.box(x-2,11,z-1,x+2,11,z+1,color)
        for z in range(-14,18,4):v.set(x,11,z,GOLD)
        for z in (-11,-3,5,13):v.box(x,7,z,x,9,z,CUT);v.set(x,6,z,LIGHT)
    # Monumental iwan facade at the south: deep pointed entrance flanked
    # by two asymmetrical lantern towers. Not a simple flat rectangular wall.
    v.box(-14,1,-22,14,2,-17,SAND)
    for x in (-12,12):
        v.box(x-3,2,-23,x+3,13,-17,CUT)
        for z in (-23,-17):pillar(v,x,z,2,14,COLUMN,PRISM)
        v.box(x-4,14,-24,x+4,15,-16,IVORY)
        for y in range(16,23 if x<0 else 21):
            r=max(1,4-(y-16)//2);v.octagon(x,-20,y,y,r,TEAL if x<0 else COPPER,max(1,r-2))
        v.column(x,-20,15,23 if x<0 else 21,CUT)
        finial(v,x,-20,23 if x<0 else 21,GOLD)
    for z in (-22,-20,-18):arch(v,0,2,z,7,12,1,IVORY,PRISM)
    for x in (-8,8):
        v.box(x-1,2,-23,x+1,13,-18,SAND)
        for y in (4,8,12):v.box(x-2,y,-24,x+2,y,-17,CUT)
    v.box(-8,15,-23,8,15,-17,CUT)
    for x in range(-6,7,3):
        v.box(x-1,16,-22,x+1,18,-19,TEAL)
        v.set(x,19,-20,GOLD)
    # Rear market dais and a distinctive perforated awning across the north.
    v.box(-10,1,17,10,1,22,CUT)
    for x in (-9,-3,3,9):
        pillar(v,x,21,2,8,COLUMN,PRISM)
    for x in range(-11,12):
        crown=9+max(0,4-abs(x)//3)
        v.box(x,crown-1,19,x,crown,22,TEAL if x%4 else GOLD)
    for cx in (-6,6):
        v.box(cx-2,2,20,cx+2,2,21,WOOD)
        v.set(cx-1,3,20,AMETHYST);v.set(cx+1,3,20,GOLD)
    for x,z in ((-6,-10),(6,-10),(-6,11),(6,11)):
        v.box(x-1,1,z-1,x+1,1,z+1,IVORY)
        v.set(x,2,z,GARDEN);v.set(x,3,z,LEAF2)
    # Functional distinction between western dyers and eastern camel
    # merchants: suspended coloured sample panels and extended dye racks
    # in the west; stone bins with a roofed storage bay in the east.
    for z,col in ((-6,BLUE),(2,AMETHYST),(10,ICE)):
        v.box(-15,3,z-1,-14,5,z+1,col)
        v.box(-15,6,z-2,-14,6,z+2,WOOD)
        v.box(-15,2,z-2,-14,2,z+2,CUT)
    for z in (-5,5,14):
        v.box(15,2,z-1,17,2,z+1,SAND)
        v.box(15,3,z-1,15,3,z+1,STONE)
        v.box(17,3,z-1,17,3,z+1,STONE)
        v.set(16,3,z,WOOD)
    # Low exterior crenellations and geometric base relief.
    for x in (-30,30):
        for z in range(-19,20,5):
            v.box(x,1,z-1,x,2,z+1,CUT)
            v.set(x,3,z,PRISM if x<0 else COPPER)
    # ornamental vaulted gateway: a tall recess with three levels of carved frame
    for zz in (-25,-24,-23):
        arch(v,0,2,zz,8,18,1,IVORY,GOLD)
    for x in (-10,10):
        for z in (-25,-23):pillar(v,x,z,2,23,COLUMN,BRICK)
        v.box(x-3,21,-26,x+3,23,-22,IVORY)
        for y in (5,10,15,20):
            v.box(x-2,y,-26,x+2,y+2,-25,'orange_stained_glass')
    v.box(-12,23,-26,12,24,-22,SAND)
    for x in range(-10,11,4):v.box(x-1,24,-25,x+1,26,-23,PRISM);v.set(x,27,-24,GOLD)
    # asymmetrical city-watch corner towers with exposed terraces, doors and access
    for side in (-1,1):
        cx=side*30;cz=side*11
        v.octagon(cx,cz,-3,1,6,SAND)
        v.octagon(cx,cz,2,18,5,BRICK,3)
        v.octagon(cx,cz,2,17,3,AIR)
        v.box(cx-2,2,cz+3,cx+2,5,cz+6,AIR)
        for yy in (6,12,18):
            v.octagon(cx,cz,yy,yy,6,IVORY,4)
        for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
            pillar(v,cx+dx,cz+dz,2,18,COLUMN,BRICK)
        v.octagon(cx,cz,18,19,6,IVORY)
        for dx,dz in circle_points(cx,cz,5):
            if (dx+dz)%3==0:v.column(dx,dz,20,22,BRICK)
        v.octagon(cx,cz,19,19,3,COPPER)
        v.box(cx-4,1,cz+6,cx+4,1,cz+9,SAND)
        v.goal('watch tower '+str(side),cx,2,cz+2)
    # market and relief gardens: foliage niches, fabric stalls and varied seating
    for cx in (-6,6):
        for z in (-2,7):
            v.box(cx-2,0,z-2,cx+2,0,z+2,GARDEN)
            v.column(cx,z,1,4,LOG);v.disk(cx,z,4,5,2,LEAF);v.set(cx,6,z,LEAF2)
    for cx in (-7,7):
        z=14
        for x in (cx-2,cx+2):
            for zz in (z-2,z+2):v.column(x,zz,1,5,LOG)
        for zz in range(z-3,z+4):v.box(cx-3,5,zz,cx+3,5,zz,'orange_terracotta' if zz%2 else IVORY)
        v.box(cx-2,1,z,cx+2,1,z+1,WOOD);v.set(cx,2,z,LANTERN)
    # irregular dune-like outcrops and carved relief terraces surrounding outer walls
    for side in (-1,1):
        for z in (-16,1,17):
            cx=side*33
            for y in range(-7,1):
                v.octagon(cx,z,y,y,max(2,8-(y+7)//2),SAND)
            v.column(cx,z,1,4,LOG);v.disk(cx,z,4,5,2,LEAF)
    stair(v,0,-34,0,-23,-4,0,width=5,m=SAND)
    for z in range(-34,-22):
        y=round((z+34)*4/11)-4
        v.box(-2,-7,z,2,y-1,z,SAND)
    # detailed royal gate upper niche and recessed outer stone reliefs
    for x in (-7,7):
        for y in range(7,18):
            if y%3==0:v.box(x-1,y,-26,x+1,y,-26,PRISM)
        v.box(x-1,17,-27,x+1,19,-26,IVORY)
        v.set(x,18,-27,'orange_stained_glass')
    for x in (-12,12):
        v.box(x-4,2,-26,x+4,3,-24,SAND)
        for dx in (-3,3):v.column(x+dx,-26,4,19,BRICK);v.set(x+dx,20,-26,LIGHT)
    for side in (-1,1):
        cx=side*30;cz=side*11
        for z in range(cz-4,cz+5,4):
            x=cx+side*5
            v.box(x,7,z-1,x,10,z+1,'orange_stained_glass')
            v.box(x+side,6,z-2,x+side,6,z+2,IVORY)
            v.box(x+side,11,z-2,x+side,11,z+2,BRICK)
    # caravan benches and wells distinguish separate guest quarters
    for x in (-18,18):
        for z in (-12,12):
            v.box(x-2,2,z-1,x+2,2,z,WOOD);v.set(x-1,3,z,LANTERN)
    # A true upper lodging gallery on the eastern terrace, and distinct
    # western dyer loft with drying racks and work benches.
    v.box(17,7,-12,25,7,-6,CUT)
    supported_stair(v,18,-5,18,-13,1,7,3,IVORY)
    v.box(20,8,-11,24,8,-10,WOOD);v.set(22,9,-11,BOOK)
    v.box(-25,7,-12,-17,7,-5,WOOD)
    supported_stair(v,-24,-4,-24,-13,1,7,3,CUT)
    v.box(-21,8,-10,-18,8,-9,WOOD);v.set(-19,9,-10,AMETHYST)
    v.goal('east lodging mezzanine',22,8,-8)
    v.goal('west dyer upper drying loft',-21,8,-7)
    v.goal('outer caravan stair',0,-3,-34)
    for name,x,y,z in [('Iwan road',0,1,-23),('Caravan gathering court',0,1,-4),('West shaded arcade',-11,2,-11),('East shaded arcade',11,2,-11),('Dyer room',-21,2,6),('Eastern lodgings',19,2,0),('Northern market',0,2,20),('Hidden cistern',0,-5,13)]:
        v.goal(name,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
