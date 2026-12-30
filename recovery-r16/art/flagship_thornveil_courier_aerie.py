"""Thornveil courier aerie: cliff-side waystation with signal tower and winged roofs."""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_thornveil_courier_aerie"
CHESTS={
    (-12,1,7):("Thornveil Courier Satchel",[(4,"paper",3),(13,"bread",2),(22,"compass",1)]),
    (11,9,-2):("Thornveil Falconer's Stores",[(4,"feather",3),(13,"spyglass",1),(22,"emerald",1)]),
    (1,25,0):("Thornveil Beaconkeeper's Cache",[(4,"enchanted_book",1),(13,"amethyst_shard",3),(22,"gold_ingot",2)]),
}
SPAWNERS={}

def courier_aerie():
    v=Voxels(radius=56,low=-22,high=85)
    # Tapered rugged stone foundation, with buttressed cliff edge.
    for y in range(-10,1):
        for x in range(-19,20):
            for z in range(-17,18):
                radial=(x/20)**2+(z/18)**2
                if radial<=((y+15)/15)**1.2:
                    v.set(x,y,z,DARK if (x+y+z)%4 else BASALT)
    # deep organic cliffs, overhangs and layered erosion below the main terrace
    for cx,cz,h,r in ((-17,8,2,9),(20,-6,1,7),(-8,-17,0,7),(8,15,2,8)):
        for y in range(-18,h+1):
            rr=max(1,round(r*((y+19)/(h+19))**.70))
            v.octagon(cx,cz,y,y,rr,BASALT if (y%4==0) else DARK)
        v.octagon(cx,cz,h,h,max(2,r-1),MOSS)
    v.octagon(0,0,0,0,18,STONE)
    # Western dispatch wing, broad arched timber/tracery windows.
    v.box(-19,-2,-8,-7,0,14,DARK)
    v.box(-18,1,-7,-8,8,13,CUT)
    v.box(-16,1,-5,-10,7,11,AIR)
    v.box(-14,1,12,-11,4,14,AIR)
    for z in (-6,0,6,12):
        pillar(v,-18,z,1,10,LOG,IVORY)
        v.box(-18,3,z-1,-18,6,z+1,ICE)
        v.box(-19,2,z-2,-18,2,z+2,IVORY)
        v.box(-19,7,z-2,-18,7,z+2,GOLD)
    for x in (-17,-9):
        for z in (-7,13):pillar(v,x,z,1,10,LOG,IVORY)
    # Roof ridge sweeps up at the northern and southern tips; the eaves
    # themselves are thick and physically joined at every stepped rise.
    for z in range(-9,16):
        lift=min(4,max(0,abs(z-3)-8))
        for dx in range(-7,8):
            y=10+max(0,7-abs(dx))+lift
            v.box(-13+dx,y-1,z,-13+dx,y,z,'spruce_planks' if z%4 else WOOD)
            if dx in (-7,7):v.box(-13+dx,y,z,-13+dx,y+1,z,CUT)
        v.box(-14,17+lift,z,-12,17+lift,z,COPPER)
    for x,z in ((-16,-4),(-16,4),(-10,-4)):
        v.box(x,1,z,x,3,z+2,BOOK)
    v.box(-13,1,-1,-11,1,2,WOOD)
    v.set(-12,2,0,LANTERN)
    # Central hollow signal needle, carved outer supports, elevated gallery.
    v.octagon(0,0,-1,0,8,CUT)
    v.octagon(0,0,1,24,7,CUT,5)
    v.octagon(0,0,1,23,5,AIR)
    for y in (4,9,16,23):
        v.octagon(0,0,y,y,8,IVORY,6)
    for dx,dz in ((7,0),(-7,0),(0,7),(0,-7)):
        pillar(v,dx,dz,1,24,COLUMN,TEAL)
        for y in (5,12,19):
            if dx:
                v.box(dx-1,y,-1,dx+1,y+3,1,ICE)
                v.box(dx-1,y-1,-2,dx+1,y-1,2,CUT)
            else:
                v.box(-1,y,dz-1,1,y+3,dz+1,ICE)
                v.box(-2,y-1,dz-1,2,y-1,dz+1,CUT)
    v.box(-2,1,-8,2,5,-4,AIR)
    ex,ez=supported_spiral(v,0,0,1,24,3)
    v.octagon(0,0,24,24,9,CUT,4)
    v.box(-3,24,-3,3,24,3,CUT)
    ex,ez=supported_spiral(v,0,0,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    for dx,dz in ((-7,-7),(-7,7),(7,-7),(7,7)):
        pillar(v,dx,dz,25,30,COLUMN,GOLD)
    # Genuine signal lantern: open gallery and a suspended coloured glass
    # beacon inside the upper vaulted crown, cage connected by six ribs.
    # elongated pointed Gothic beacon spire, openwork bands and copper ribs
    last=9
    for y in range(31,59):
        r=max(1,round(8*(1-(y-31)/28)**.75))
        v.octagon(0,0,y,y,r,'oxidized_copper',max(1,r-2))
        if r<last:v.octagon(0,0,y,y,last,'oxidized_copper',r)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            v.set(dx,y,dz,IVORY)
        if y in (31,40,49):v.octagon(0,0,y,y,r+1,COPPER,r)
        last=r
    v.octagon(0,0,30,30,9,CUT,5)
    for y in range(30,34):v.disk(0,0,y,y,2,ICE)
    v.set(0,34,0,LIGHT)
    for dx,dz in ((4,0),(-4,0),(0,-4),(0,4)):
        v.box(dx,29,dz,dx,32,dz,COLUMN)
        v.line((dx,30,dz),(0,30,0),COLUMN)
        v.line((dx,30,dz),(dx*2,30,dz*2),COLUMN)
    v.box(0,34,0,0,59,0,GOLD)
    finial(v,0,0,60,AMETHYST)
    # East falconry terrace on stone corbels, reachable by an exterior stair.
    v.box(7,7,-10,23,8,10,STONE)
    for x in (9,15,21):
        v.box(x-1,1,-9,x+1,7,-7,DARK)
        v.box(x-2,7,-10,x+2,8,10,CUT)
    v.box(9,8,-8,21,8,8,CUT)
    for z in range(-14,-5):v.box(8,0,z,10,z+14,z,STONE)
    stair(v,9,-14,9,-6,0,8,3,STONE)
    # A small arched falcon pavilion, not a second version of the timber hall.
    for x in (12,19):
        for z in (-5,5):pillar(v,x,z,9,16,COLUMN,PRISM)
    for z in (-5,5):arch(v,15,9,z,3,6,1,CUT,GOLD)
    # falcon pavilion now an open vaulted aviary screen, not second conical roof
    for z in range(-7,8):
        for dx in range(-6,7):
            y=17+round(6*(1-abs(dx)/6))
            v.box(15+dx,y-1,z,15+dx,y,z,IVORY if z%3==0 else 'cyan_stained_glass')
    v.box(14,24,-7,16,24,7,COPPER)
    for z in (-6,0,6):v.column(15,z,25,26,COPPER);v.set(15,27,z,LIGHT)
    for x,z in ((12,-2),(18,2)):
        v.column(x,z,9,12,LOG);v.box(x-2,12,z,x+2,12,z,WOOD);v.set(x,13,z,LANTERN)
    for x in range(10,23,4):
        v.box(x,9,9,x+2,9,9,CUT);v.set(x,10,9,GOLD)
    # Low entry court with letter-sorting posts, stone planting pockets.
    v.box(-5,0,-17,5,0,-6,STONE)
    for x in (-5,5):
        pillar(v,x,-16,1,7,COLUMN,GOLD)
    arch(v,0,1,-16,4,6,1,CUT,TEAL)
    for x,z in ((-4,-10),(4,-10),(-5,14),(4,14)):
        v.box(x-1,1,z-1,x+1,1,z+1,CUT);v.set(x,2,z,GARDEN);v.set(x,3,z,LEAF2)
    # Sculpted flying buttresses flanking the needle support the wing,
    # leaving its actual lower entry and upper stairs unaffected.
    for sign in (-1,1):
        for i in range(10):
            x=sign*(16-i);y=10+i;z=9
            v.box(x,y,z,x,y+1,z+1,IVORY)
            if i:v.box(x+sign,y,z,x+sign,y,z+1,CUT)
        v.box(sign*16,9,8,sign*16,10,11,STONE)
        v.box(sign*7,19,7,sign*7,20,10,CUT)
        v.box(sign*7,19,6,sign*7,19,7,CUT)
    # Gold-and-cyan relief on the tower's upper face. Narrow central
    # mullions remain outside the actual interior staircase.
    for x,z in ((7,0),(-7,0),(0,7),(0,-7)):
        for y in (10,17):
            v.box(x,y,z,x,y+1,z,GOLD)
            if x:
                v.box(x+int(x/7),y,z-1,x+int(x/7),y,z+1,TEAL)
                v.box(x+int(x/7),y+1,z,x+int(x/7),y+2,z,IVORY)
            else:
                v.box(x-1,y,z+int(z/7),x+1,y,z+int(z/7),TEAL)
                v.box(x,y+1,z+int(z/7),x,y+2,z+int(z/7),IVORY)
    # upper navigational balcony branches into a real suspended courier dispatch platform
    v.box(-28,24,-4,-3,24,4,WOOD)
    v.box(-28,25,-5,-4,25,-5,CUT);v.box(-28,25,5,-4,25,5,CUT)
    for x in range(-27,-3,4):
        for z in (-5,5):
            pillar(v,x,z,25,29,LOG,IVORY)
            v.set(x,30,z,LANTERN)
    # flying buttresses physically brace the bridge into the cliff and tower
    for x in (-26,-18,-10):
        for z in (-4,4):
            v.line((x+4,10,z),(x,24,z),STONE,1)
            for y in (14,19,23):v.box(x-1,y,z-1,x+1,y,z+1,IVORY)
    v.octagon(-29,0,24,24,8,CUT)
    v.octagon(-29,0,25,25,7,WOOD)
    v.octagon(-29,0,26,28,8,IVORY,6)
    for x in (-34,-24):
        for z in (-5,5):pillar(v,x,z,26,35,COLUMN,COPPER)
    for z in range(-8,9):
        for dx in range(-7,8):
            y=35+round(6*(1-abs(dx)/7))
            v.box(-29+dx,y-1,z,-29+dx,y,z,'spruce_planks' if z%3 else COPPER)
    v.box(-30,42,-8,-28,42,8,COPPER)
    for x in (-33,-25):
        v.box(x-1,26,-2,x+1,26,1,WOOD);v.set(x,27,0,LANTERN)
    v.box(-33,26,5,-25,28,6,BOOK)
    v.box(-23,25,-3,-5,28,3,AIR)
    v.box(-23,25,-3,-23,25,3,WOOD)
    v.box(-8,25,-3,-4,27,3,AIR)
    
    # secondary stone lookout and organic wind-swept planting on exposed crags
    for cx,cz,h in ((-25,-10,2),(22,11,1),(-9,18,3)):
        for y in range(-3,h+1):v.octagon(cx,cz,y,y,max(2,6-y//2),MOSS if y==h else DARK)
        v.column(cx,cz,h+1,h+5,LOG)
        v.disk(cx-2,cz,h+5,h+6,3,'spruce_leaves')
        v.line((cx,h+4,cz),(cx-2,h+5,cz),LOG)
    # recessed tower windows, flying lancet mouldings and signal crest
    for x,z in ((7,0),(-7,0),(0,7),(0,-7)):
        for y in (6,13,20):
            if x:
                dx=1 if x>0 else -1
                v.box(x+dx,y,-2,x+dx,y+4,2,IVORY)
                v.box(x+dx,y+1,-1,x+dx,y+3,1,ICE)
                v.box(x+dx*2,y+4,-1,x+dx*2,y+4,1,COPPER)
            else:
                dz=1 if z>0 else -1
                v.box(-2,y,z+dz,2,y+4,z+dz,IVORY)
                v.box(-1,y+1,z+dz,1,y+3,z+dz,ICE)
                v.box(-1,y+4,z+dz*2,1,y+4,z+dz*2,COPPER)
    # supported mail path beneath cliff garden, no assumed external terrain
    v.box(-21,-1,-17,0,0,-15,STONE);v.box(-21,1,-17,0,3,-15,AIR)
    v.box(-22,-1,-16,-20,0,15,STONE);v.box(-22,1,-16,-20,3,15,AIR)
    v.box(-22,-1,14,-14,0,16,STONE);v.box(-21,1,14,-14,3,16,AIR)
    v.box(-14,0,14,0,0,16,STONE);v.box(-14,1,14,0,3,16,AIR)
    v.box(-14,0,11,-11,0,14,STONE);v.box(-14,1,12,-11,3,14,AIR)
    ex,ez=supported_spiral(v,0,0,1,24,3)
    v.box(ex,25,ez,ex,27,ez,AIR)
    # elaborate spire filigree: four open lancet ribs and secondary pinnacles
    for side in (-1,1):
        for axis in (0,1):
            px,pz=(side*9,0) if axis==0 else (0,side*9)
            v.column(px,pz,31,43,COLUMN)
            v.box(px-1,31,pz-1,px+1,32,pz+1,COPPER)
            for y in range(34,44,3):v.box(px-1,y,pz-1,px+1,y,pz+1,IVORY)
            v.box(px-2,44,pz-2,px+2,44,pz+2,COPPER)
            v.column(px,pz,45,49,COLUMN);v.set(px,50,pz,GOLD)
            prev=(px,39,pz)
            for y in range(40,54):
                xx=round(px*(54-y)/15);zz=round(pz*(54-y)/15)
                v.line(prev,(prev[0],y,prev[2]),IVORY);v.line((prev[0],y,prev[2]),(xx,y,prev[2]),IVORY);v.line((xx,y,prev[2]),(xx,y,zz),IVORY)
                prev=(xx,y,zz)
    # upper hanging garden bowls braced to the gallery bridge
    for x,z in ((-18,-7),(-25,7)):
        v.octagon(x,z,24,24,4,WOOD)
        v.octagon(x,z,25,25,3,GARDEN)
        v.column(x,z,26,30,LOG);v.disk(x-1,z,30,31,3,LEAF2)
        v.line((x,24,z),(x,24,0),STONE)
        v.line((x,20,0),(x,24,z),STONE,1)
    # decorative raised arches along existing bridge rails, preserving walkway
    for z in (-5,5):
        for x in range(-27,-5,4):
            v.box(x-1,29,z,x+1,30,z,CUT)
            v.box(x,31,z,x+2,31,z,COPPER)
    for label,x,y,z in [('Mail road',0,1,-17),('Dispatch wing',-13,1,11),('Signal stair',0,1,-6),('Signal gallery',ex,25,ez),('Falconry stair approach',9,1,-14),('Falconry platform',11,9,-7),('Falconry pavilion',15,9,0)]:
        v.goal(label,x,y,z)
    v.goal('upper dispatch platform',-29,26,0)
    # Accessible dispatch chart library on the suspended wing, independent workstations.
    v.box(-35,26,-4,-34,29,-1,BOOK);v.box(-33,26,-4,-31,26,-3,WOOD)
    v.set(-31,27,-4,LIGHT)
    v.box(-28,26,-5,-25,26,-4,WOOD);v.set(-26,27,-5,COPPER)
    v.box(-34,25,-2,-31,25,2,CUT);v.box(-34,26,-2,-31,28,2,AIR)
    v.goal('courier chart reading room',-32,26,-1)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
