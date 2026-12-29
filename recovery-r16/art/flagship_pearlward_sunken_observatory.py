"""Pearlward Sunken Observatory: sealed undersea viewing halls linked by a
dry staircase to a surface beacon. All water sources are contained in an
authored diagnostic basin. No natural underwater placement claim."""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_pearlward_sunken_observatory"
CHESTS={
    (0,5,21):("Pearlward Beacon Keeper",[]),
    (-20,-6,4):("Pearlward Western Lens",[]),
    (20,-6,4):("Pearlward Eastern Survey",[]),
    (0,-6,-10):("Pearlward Sunken Codex",[]),
}
SPAWNERS={}
PALE="calcite"; AQUA="prismarine_bricks"; PEARL="smooth_quartz"; COP="oxidized_copper"; BLUEGLASS="light_blue_stained_glass"
def pearlward_sunken_observatory():
    v=Voxels(radius=61,low=-13,high=40)
    # Diagnostic contained water volume surrounds, not fills, the sealed
    # rooms. Boulder shoulders disguise the solid verification boundary.
    v.box(-37,-10,-33,37,-9,33,STONE)
    v.box(-36,-8,-32,36,3,32,WATER)
    for x in (-37,37):v.box(x,-8,-33,x,3,33,AQUA)
    for z in (-33,33):v.box(-37,-8,z,37,3,z,STONE)
    for cx,cz,r,h in ((-32,-27,6,6),(32,-26,6,7),(-34,17,5,5),(33,25,5,6)):
        for y in range(-9,h+1):
            v.octagon(cx,cz,y,y,max(2,r-max(0,y)//2),STONE if y<h else MOSS)
    # Central contiguous submerged observatory: a sealed stone shell
    # and gold-traced glass screen, dry viewing room above ocean floor.
    v.box(-12,-8,-20,12,-7,7,AQUA)
    v.box(-12,-6,-20,12,1,7,PALE)
    v.box(-10,-6,-18,10,0,5,AIR)
    v.box(-12,1,-20,12,2,7,AQUA)
    for x in (-12,12):
        for z in range(-17,5,5):
            v.box(x,-5,z-1,x,-2,z+1,BLUEGLASS)
            v.column(x,z-2,-6,3,PEARL)
            v.box(x,-6,z-2,x,-6,z+2,GOLD)
    for z in (-20,7):
        for x in (-8,-3,3,8):
            v.box(x-1,-5,z,x+1,-2,z,BLUEGLASS)
            v.column(x-2,z,-6,2,PEARL)
    # Dome on a fully sealed roof, broad radial ribs and pearl keystone.
    for y in range(3,14):
        r=max(1,round(13*(1-(y-3)/11)**.70))
        v.octagon(0,-7,y,y,r,BLUEGLASS,max(0,r-2))
        if y%3==0:v.octagon(0,-7,y,y,r+1,PEARL,max(0,r-1))
    v.octagon(0,-7,2,2,13,PALE)
    v.box(-2,12,-9,2,14,-5,PEARL);finial(v,0,-7,15,GOLD)
    # Monumental static brass-and-prism telescope rises above the central
    # observatory roof. The carved supporting mount is solid; lens points
    # diagonally skyward, making the skyline unmistakable.
    for x in (-5,5):
        v.box(x-2,12,-9,x+2,15,-5,PEARL)
        v.box(x-3,15,-10,x+3,16,-4,AQUA)
        v.line((x,16,-7),(0,20,-7),PALE,2)
    for x in range(-9,12):
        y=19+round((x+9)*.35)
        r=2 if x<5 else 3
        for dy in range(-r-1,r+2):
            for dz in range(-r-1,r+2):
                if dy*dy+dz*dz<=r*r:v.set(x,y+dy,-7+dz,COP)
                elif x%4==0 and dy*dy+dz*dz<=(r+1)**2:v.set(x,y+dy,-7+dz,PEARL)
    for x in range(11,14):
        for dy in range(-4,5):
            for dz in range(-4,5):
                if dy*dy+dz*dz<=16:
                    v.set(x,27+dy,-7+dz,BLUEGLASS if x==13 and dy*dy+dz*dz<=9 else AQUA if x==11 else PALE)
    # Four arch reliefs outside the sealed windows (don't carve main shell).
    for x in (-8,0,8):
        for z in (-22,9):
            arch(v,x,-6,z,3,7,1,PEARL,AQUA)
            v.box(x-3,-7,z-2,x+3,-7,z+2,AQUA)
    for z in (-22,9):v.box(-12,1,z-2,12,2,z+2,PEARL)
    # Side sealed lens halls, two different roof crowns. Complete walls
    # maintain actual water/air separation with glazed ocean windows.
    for cx,cz,h in ((-21,4,0),(21,4,1)):
        v.box(cx-8,-8,cz-7,cx+8,-7,cz+7,AQUA)
        v.box(cx-8,-6,cz-7,cx+8,h,cz+7,PEARL)
        v.box(cx-6,-6,cz-5,cx+6,h-1,cz+5,AIR)
        v.box(cx-8,h,cz-7,cx+8,h+1,cz+7,AQUA)
        for z in (cz-7,cz+7):
            for x in (cx-6,cx,cx+6):
                v.column(x,z,-6,h+1,PALE)
                v.box(x-1,-5,z,x+1,-2,z,BLUEGLASS)
        for y in range(h+2,h+8):
            r=max(1,7-(y-(h+2)))
            v.octagon(cx,cz,y,y,r,COP if cx<0 else AQUA,max(0,r-2))
        v.octagon(cx,cz,h+1,h+1,7,PALE)
        finial(v,cx,cz,h+8,GOLD)
        for x,z in ((cx-4,cz-3),(cx+4,cz-3)):
            v.box(x-1,-6,z-1,x+1,-5,z+1,BOOK);v.set(x,-4,z,LANTERN)
    # Fully enclosed corridors join each wing's dry interior to main hall:
    # establish solid corridor body before cutting a smaller internal tunnel.
    v.box(-16,-8,1,16,-1,7,AQUA)
    v.box(-14,-6,3,14,-3,5,AIR)
    v.box(-17,-6,3,-14,-3,5,AIR);v.box(14,-6,3,17,-3,5,AIR)
    # South sealed stair tower links underwater gallery to surface.
    v.box(-8,-8,7,8,2,25,AQUA)
    v.box(-6,-6,8,6,0,23,AIR)
    v.box(-2,-6,-2,2,-3,9,AIR)
    v.box(-7,1,12,7,4,24,PALE)
    v.box(-5,1,14,5,3,22,AIR)
    v.box(-7,4,12,7,4,24,PEARL)
    supported_spiral(v,0,18,-7,4,3)
    cells=[(x,-3) for x in range(-3,4)]+[(3,z) for z in range(-2,4)]+[(x,3) for x in range(2,-4,-1)]+[(-3,z) for z in range(2,-3,-1)]
    for i,y in enumerate(range(-7,5)):
        dx,dz=cells[i%len(cells)]
        v.box(dx,y+1,18+dz,dx,y+3,18+dz,AIR)
    v.box(3,4,19,5,4,23,CUT)
    v.box(-7,4,12,7,4,24,PEARL)
    for i,y in enumerate(range(-7,5)):
        dx,dz=cells[i%len(cells)]
        v.box(dx,y+1,18+dz,dx,y+3,18+dz,AIR)
    # Surface beacon pavilion, complete public platform and stylised lantern crown.
    v.box(-12,4,12,12,4,27,CUT)
    for x in (-10,-4,4,10):
        for z in (13,26):pillar(v,x,z,5,12,COLUMN,AQUA)
    for x in (-7,0,7):arch(v,x,5,26,3,7,1,PEARL,AQUA)
    v.box(-12,4,26,12,4,28,PEARL)
    v.box(-12,9,26,12,10,28,PEARL)
    v.box(-12,13,12,12,13,28,PEARL)
    for y in range(14,24):
        r=max(1,round(12*(1-(y-14)/10)**.7))
        v.octagon(0,20,y,y,r,COP,max(0,r-2))
    v.octagon(0,20,13,13,12,PEARL);v.box(-2,22,18,2,24,22,PEARL);finial(v,0,20,24,GOLD)
    # Sealed surface platform continuous with stair top opening; bridge
    # to the basin's rocky south bank, higher than the water level.
    v.box(-2,4,27,2,4,34,CUT)
    v.box(-2,-9,33,2,4,34,STONE)
    for i,y in enumerate(range(-7,5)):
        dx,dz=cells[i%len(cells)]
        v.box(dx,y+1,18+dz,dx,y+3,18+dz,AIR)
    # Main-room furniture and luminous lens sculpture, completely dry.
    for x in (-7,7):
        v.box(x-1,-6,-14,x+1,-4,-11,BOOK)
        v.column(x,-7,-6,-3,PEARL);v.set(x,-2,-7,LIGHT)
    v.box(-3,-6,-12,3,-6,-8,AQUA);v.set(0,-5,-12,AMETHYST)
    # Irregular shoreline rock spurs remain outside the finite diagnostic
    # water boundary; they do not breach the protective basin walls.
    for cx,cz,r,h in ((-38,-21,5,5),(38,9,5,5),(-19,34,6,6),(22,-34,5,5)):
        for y in range(-9,h+1):
            v.octagon(cx,cz,y,y,max(2,r-max(0,y)//2),STONE if y<h else MOSS)
    # Decorative exterior arch apertures are flooded, not dry tunnels.
    # The sealed building interior is never touched by this restoration.
    for z in range(-24,-20):
        for y in range(-6,4):
            for x in range(-12,13):
                if v.at(x,y,z)<=1:v.set(x,y,z,WATER)
    for z in range(8,12):
        for y in range(-6,4):
            for x in range(-12,13):
                if abs(x)>8 and v.at(x,y,z)<=1:v.set(x,y,z,WATER)
    v.box(-1,-7,-13,1,-7,-8,AQUA);v.box(-1,-6,-13,1,-4,-8,AIR)
    for label,x,y,z in [('Bank bridge',0,5,32),('Surface beacon',0,5,23),('Stair top',3,5,20),('Dry stair base',-3,-6,15),('Main viewing hall',0,-6,-4),('West lens room',-21,-6,2),('East survey room',21,-6,2)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
