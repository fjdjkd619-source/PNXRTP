"""Deepglass mine exchange: a carved underworld mining station and crystal mill.

Three elevations around a deep excavated shaft, stone viaduct, forge chambers,
ore sorting gallery, hidden memorial and a traversable surface gate.
Unregistered author concept; no functional machinery or native claim.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_deepglass_mine_exchange'
CHESTS={
 (-26,-11,5):('The quarry payroll',[(4,'iron_ingot',4),(13,'coal',6),(22,'bread',3)]),
 (26,-21,-8):('Deepglass mineral assessor',[(4,'diamond_pickaxe',1),(13,'amethyst_shard',4),(22,'gold_ingot',3)]),
 (-8,-31,-15):('The buried miners oath',[(4,'enchanted_book',1),(13,'echo_shard',3),(22,'emerald',4)])
}
def deepglass_mine_exchange():
    v=Voxels(radius=61,low=-39,high=53)
    # Exact deep excavation box with solid shell, floors at three levels.
    # An eight-sided real shaft opens upward; every room is carved explicitly.
    v.box(-38,-35,-31,38,-34,31,SLATE)
    v.box(-38,-33,-31,38,0,31,STONE)
    v.box(-35,-33,-28,35,-1,28,AIR)
    v.box(-38,0,-31,38,0,31,CUT)
    v.box(-8,0,25,8,0,46,CUT);v.box(-4,1,25,4,5,46,AIR)
    # Main deep shaft: octagonal void down to the bottom, flanked by
    # walkable rings and curved supporting ribs visible from the surface.
    for y in range(-33,1):v.octagon(0,0,y,y,12,AIR)
    for y in (-32,-22,-12,0):
        v.octagon(0,0,y,y,15,IVORY,12)
        for k in range(12):
            a=k*math.tau/12;x=round(14*math.cos(a));z=round(14*math.sin(a))
            v.set(x,y+1,z,TEAL)
            if k%3==0:v.set(x,y+2,z,LIGHT)
        # Horizontal gallery extensions to each carved wing.
        v.box(-35,y,-25,-12,y,25,CUT)
        v.box(12,y,-25,35,y,25,CUT)
        v.box(-35,y,22,35,y,28,IVORY)
        v.box(-35,y,-28,35,y,-22,IVORY)
    for k in range(8):
        a=k*math.tau/8;x=round(16*math.cos(a));z=round(16*math.sin(a))
        for y in range(-32,1):
            v.box(x-1,y,z-1,x+1,y,z+1,SLATE if y%5 else CUT)
            if y%10==0:v.box(x-2,y,z-2,x+2,y,z+2,GOLD)
    # Surface portal: scored stone, timber hoist ramps and a tall skeletal
    # derrick. A static sculptural gear pulley is attached to the structure.
    arch(v,0,1,31,7,13,2,IVORY,GOLD)
    for x in (-18,18):
        for z in (-10,10):
            pillar(v,x,z,1,18,LOG,COPPER)
            v.line((x,2,z),(x//2,18,z),LOG,1)
    v.box(-20,18,-2,20,19,2,LOG)
    for x in (-18,18):v.box(x-1,18,-10,x+1,19,10,LOG)
    v.column(0,0,6,18,IRON if 'IRON' in globals() else 'iron_block')
    v.disk(0,0,5,6,3,COPPER);v.set(0,4,0,LIGHT)
    # Level one: clerks' payroll and inhabited break room. Wall stripes
    # follow the carved galleries and divide the two usable functions.
    v.box(-34,-11,-14,-17,-3,14,SLATE)
    v.box(-33,-11,-13,-18,-4,13,AIR)
    v.box(-18,-11,-3,-16,-7,3,AIR)
    for z in (-11,-5,9):
        v.box(-32,-11,z,-29,-10,z+2,WOOD)
        v.set(-31,-9,z,GOLD)
    for x in (-31,-25,-20):
        v.box(x,-11,11,x+1,-7,12,BOOK)
    for x in (-31,-20):pillar(v,x,-12,-11,-4,COLUMN,TEAL)
    # Opposite ore sorting floor: stepped processing troughs and fixed
    # copper hoppers represented as architectural fixtures, not machine logic.
    for z in (-16,-7,7,16):
        v.box(19,-11,z-2,28,-11,z+2,SLATE)
        for x in (20,24,28):
            v.box(x-1,-10,z-1,x+1,-9,z+1,COPPER)
            v.set(x,-8,z,'iron_block')
    for x in (19,30):
        for z in (-22,-10,2,14):pillar(v,x,z,-11,-3,COLUMN,COPPER)
    # Level two: ore assessor archive and a separate crystal exchange
    # on the western wall, with true cut niches and mineral infill.
    v.box(18,-21,-17,34,-13,15,DARK)
    v.box(20,-21,-15,32,-14,13,AIR)
    v.box(17,-21,-3,20,-17,3,AIR)
    for z in (-13,-5,9):
        v.box(30,-21,z,31,-18,z+1,BOOK);v.set(31,-17,z,GOLD)
    v.box(23,-21,-11,27,-21,-10,WOOD)
    v.set(25,-20,-11,AMETHYST)
    for k,z in enumerate((-16,-8,0,8,16)):
        v.box(-34,-21,z-2,-30,-15,z+2,STONE)
        v.box(-33,-20,z-1,-30,-17,z+1,AIR)
        v.box(-34,-20,z-1,-34,-17,z+1,AMETHYST if k%2 else PRISM)
        pillar(v,-29,z-2,-21,-16,COLUMN,TEAL)
        pillar(v,-29,z+2,-21,-16,COLUMN,TEAL)
        v.set(-31,-20,z,LIGHT)
    # Deepest level: burial memorial below the mining station. Curved
    # sarcophagus room accessed through concealed dogleg; no fake door.
    v.box(-15,-31,-20,-3,-24,-10,DARK)
    v.box(-14,-31,-19,-4,-25,-11,AIR)
    v.box(-8,-31,-11,-6,-27,-9,AIR)
    v.box(-14,-31,-19,-13,-27,-18,BOOK)
    v.box(-10,-32,-17,-6,-32,-13,GOLD)
    v.box(-11,-31,-17,-10,-30,-13,SLATE)
    v.box(-6,-31,-17,-5,-30,-13,SLATE)
    for x in (-13,-4):pillar(v,x,-19,-31,-25,COLUMN,TEAL)
    v.box(-18,-32,-16,-7,-32,-13,CUT)
    v.box(-18,-31,-16,-12,-28,-14,AIR)
    v.box(-13,-31,-14,-8,-28,-13,AIR)
    # Central shaft crystal and load ties to actual lower bedrock slab.
    for y in range(-31,-3):
        r=max(1,round(5*(1-abs(y+17)/15)))
        v.octagon(0,0,y,y,r,AMETHYST)
        if y%5==0:v.octagon(0,0,y,y,r+1,PRISM,r)
    v.column(0,0,-34,-28,SLATE)
    for k in range(6):
        a=k*math.tau/6;x=round(14*math.cos(a));z=round(14*math.sin(a))
        v.line((0,-20,0),(x,-22,z),COPPER,1)
    # Real external switchback service stair along the western gallery,
    # returning east on each level, with explicit supported treads.
    supported_stair(v,-25,24,-25,7,0,-12,5,IVORY)
    supported_stair(v,-24,7,-24,24,-12,-22,5,CUT)
    supported_stair(v,-23,24,-23,7,-22,-32,5,IVORY)
    for x,y,z in ((-25,-12,7),(-24,-22,24),(-23,-32,7)):
        v.box(x-2,y,z-2,x+2,y,z+2,CUT);v.box(x-2,y+1,z-2,x+2,y+3,z+2,AIR)
    # Re-cut only intentional stair corridors after floor/room authoring.
    supported_stair(v,-25,24,-25,7,0,-12,5,IVORY)
    supported_stair(v,-24,7,-24,24,-12,-22,5,CUT)
    supported_stair(v,-23,24,-23,7,-22,-32,5,IVORY)
    v.box(-5,1,29,5,5,46,AIR)
    # A true mining settlement surrounds the shaft, rather than a bare
    # surface slab. Two distinct industrial halls are set into rock-backed
    # terraces; their gabled timber/stone elevations have actual doors.
    v.box(-36,0,-22,-19,0,19,CUT)
    v.box(-35,1,-21,-20,15,17,SLATE);v.box(-34,1,-20,-21,14,16,AIR)
    v.box(-22,1,-6,-18,6,-1,AIR)
    for z in (-18,-9,0,9,15):
        pillar(v,-35,z,1,15,COLUMN,COPPER)
        pillar(v,-20,z,1,15,COLUMN,COPPER)
        v.box(-35,6,z-2,-34,11,z+2,ICE)
        v.box(-36,5,z-2,-34,5,z+2,IVORY)
    for yy in range(16,28):
        rr=max(1,round(10*(1-(yy-16)/12)**.7))
        v.box(-27-rr-1,yy,-23,-27-rr+1,yy,19,TEAL)
        v.box(-27+rr-1,yy,-23,-27+rr+1,yy,19,TEAL)
        if yy%3==0:
            v.box(-27-rr-1,yy,-23,-27+rr+1,yy,-22,CUT)
            v.box(-27-rr-1,yy,18,-27+rr+1,yy,19,CUT)
    v.box(-30,28,-23,-24,28,19,GOLD)
    # Timber sorting deck, workshop stalls and overhead ledge in the west
    # mill hall; furniture is not copied into the east assay house.
    for z in (-17,-6,6,14):
        v.box(-32,1,z,-27,1,z+2,WOOD)
        v.box(-32,2,z,-31,2,z+2,COPPER)
        v.set(-29,2,z,GOLD)
    v.box(-33,8,-20,-30,8,15,CUT)
    for z in range(-18,15,5):v.set(-30,9,z,TEAL)
    supported_stair(v,-32,15,-32,0,0,8,3,IVORY)
    # Asymmetric octagonal mineral assay house, taller lantern roof and
    # attached narrow customs wing; an occupied round floor with shelves.
    v.octagon(27,-11,0,0,12,CUT)
    v.octagon(27,-11,1,23,11,IVORY,9);v.octagon(27,-11,1,22,8,AIR)
    v.box(15,1,-13,19,6,-9,AIR)
    for k in range(12):
        a=k*math.tau/12;x=27+round(11*math.cos(a));z=-11+round(11*math.sin(a))
        if x<19:continue
        pillar(v,x,z,1,23,COLUMN,TEAL)
        v.box(x-1,8,z-1,x+1,17,z+1,ICE)
        for yy in (7,18):v.box(x-2,yy,z-2,x+2,yy,z+2,GOLD)
    for yy in range(24,37):
        rr=max(1,round(12*math.sqrt(max(.01,1-((yy-24)/14)**2))))
        v.disk(27,-11,yy,yy,rr,COPPER,max(0,rr-3))
        if yy%3==0:v.disk(27,-11,yy,yy,rr+1,IVORY,rr)
    v.disk(27,-11,37,37,6,CUT);finial(v,27,-11,38,GOLD)
    for x,z in ((22,-16),(31,-16),(32,-7)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,AMETHYST)
    v.box(18,1,4,36,12,17,BRICK);v.box(19,1,5,35,11,16,AIR)
    v.box(18,1,9,21,5,12,AIR)
    for z in (5,11,16):pillar(v,36,z,1,12,COLUMN,TEAL)
    for yy in range(13,20):
        rr=max(1,7-(yy-13));v.box(17,yy,10-rr,37,yy,10-rr+1,TEAL);v.box(17,yy,10+rr-1,37,yy,10+rr,TEAL)
    v.box(17,20,8,37,20,12,GOLD)
    for x in (23,30):v.box(x-1,1,14,x+1,4,15,BOOK)
    # Elaborate working headframe sculpture remains visually legible from
    # both sides: tall gantry, concentric metal pulley, carved braces and
    # lantern crossbars attached to actual existing timber posts.
    for x in (-18,18):
        for z in (-10,10):
            v.box(x-2,18,z-2,x+2,19,z+2,CUT)
            v.column(x,z,20,30,LOG);v.box(x-1,30,z-1,x+1,31,z+1,COPPER)
        v.box(x-1,30,-10,x+1,31,10,LOG)
    v.box(-19,30,-2,19,31,2,LOG)
    for x in range(-8,9):
        for dy in range(-8,9):
            d=math.hypot(x,dy)
            if 6.5<=d<=8 or d<6.5 and min(abs(x),abs(dy),abs(x-dy),abs(x+dy))<=1:
                v.box(x,30+dy,-1,x,30+dy,1,COPPER if d>4 else GOLD)
    v.box(-2,28,-2,2,32,2,CUT);v.set(0,30,3,LIGHT)
    # Surface forecourt: layered mineral market displays and actual paths.
    for cx,z in ((-18,23),(18,23),(-18,-24),(18,-24)):
        v.octagon(cx,z,0,0,5,CUT)
        v.box(cx-2,1,z-2,cx+2,1,z+2,SLATE)
        v.column(cx,z,2,5,COLUMN);v.set(cx,6,z,AMETHYST)
        for dx in (-2,2):v.set(cx+dx,2,z,PRISM)
    # Below ground, enrich the actual shaft floor rather than an empty
    # decorated surface: ore-specific stalls and sculpted panels.
    for cx,cy,cz in ((-20,-12,-12),(20,-22,12),(-20,-32,12)):
        mosaic(v,cx,cz,cy,5,CUT,GOLD)
        for x in (cx-3,cx+3):
            v.box(x-1,cy+1,cz-1,x+1,cy+1,cz+1,WOOD)
            v.set(x,cy+2,cz,AMETHYST if cy==-22 else GOLD)
    for z in (-18,-9,9,18):
        v.box(28,-31,z-2,31,-31,z+2,SLATE)
        v.column(30,z,-30,-24,COLUMN);v.set(30,-23,z,AMETHYST)
        v.box(31,-29,z-1,32,-26,z+1,PRISM)
    # Preserve the route around the shaft and into new workspaces.
    v.box(-22,0,-6,-15,0,-1,CUT);v.box(-22,1,-6,-15,6,-1,AIR)
    v.box(15,0,-13,19,0,-9,CUT);v.box(15,1,-13,19,6,-9,AIR)
    v.box(16,0,9,21,0,12,CUT);v.box(16,1,9,21,6,12,AIR)
    supported_stair(v,-25,24,-25,7,0,-12,5,IVORY)
    supported_stair(v,-24,7,-24,24,-12,-22,5,CUT)
    supported_stair(v,-23,24,-23,7,-22,-32,5,IVORY)
    # A supported overhead lintel ties the diagonal headframe brace into
    # the customs facade after carving the connecting door.
    v.box(15,8,9,20,9,11,LOG)
    # Deepest level gets actual carved mineral-vault alcoves, mine-cart
    # rail sculptures and a memorial avenue; these fill large empty regions
    # with distinct spaces and walkable paths instead of generic pillars.
    for z in (-19,-8,3,14):
        v.box(20,-31,z-3,32,-24,z+3,DARK)
        v.box(21,-31,z-2,30,-25,z+2,AIR)
        v.box(19,-31,z-1,21,-27,z+1,AIR)
        for x in (22,28):pillar(v,x,z-2,-31,-25,COLUMN,TEAL)
        v.box(29,-31,z-1,31,-31,z+1,COPPER)
        v.box(30,-30,z-1,31,-28,z+1,AMETHYST if z%2 else PRISM)
        v.set(30,-27,z,LIGHT)
        arch(v,25,-31,z-3,3,5,1,IVORY,GOLD)
    for z in (-19,-10,11,20):
        v.box(-30,-32,z-2,-22,-32,z+2,SLATE)
        v.box(-28,-31,z-1,-25,-31,z+1,WOOD)
        for x in (-28,-25):v.set(x,-30,z,GOLD)
        v.box(-31,-31,z-2,-30,-27,z+2,BOOK)
    for z in (-19,-13,-7,7,13,19):
        v.box(-16,-32,z,-12,-32,z,CUT)
        v.set(-14,-32,z,GOLD)
    # Accessible upper assay records floor and a separate mineral polishing room.
    v.octagon(27,-11,11,11,9,CUT)
    supported_stair(v,21,-16,21,-5,0,11,3,IVORY)
    for z in (-17,-13,-6):
        v.box(30,12,z,31,16,z+1,BOOK);v.set(32,12,z,GOLD)
    v.box(25,12,-14,27,12,-12,WOOD);v.set(26,13,-13,AMETHYST)
    v.box(30,12,-11,31,13,-9,COPPER);v.set(31,14,-10,PRISM)
    v.box(20,-32,-26,34,-32,-22,CUT)
    v.box(22,-31,-27,34,-24,-22,SLATE);v.box(23,-31,-26,33,-25,-23,AIR)
    v.box(23,-31,-23,25,-27,-21,AIR)
    for dx in (26,30):
        v.box(dx,-31,-26,dx+1,-30,-25,WOOD);v.set(dx,-29,-26,AMETHYST)
    v.box(32,-31,-26,33,-27,-25,BOOK)
    v.goal('upper assay records',27,12,-10)
    v.goal('hidden polishing room',27,-31,-24)
    v.goal('surface gallery gate',0,1,44)
    v.goal('surface sorting mill',-27,1,-3)
    v.goal('surface assay rotunda',27,1,-10)
    v.goal('surface customs office',27,1,11)
    v.goal('upper headframe',0,1,23)
    v.goal('payroll chamber',-26,-11,6)
    v.goal('sorting gallery',23,-11,0)
    v.goal('assessor chamber',26,-21,-7)
    v.goal('crystal exchange',-27,-21,0)
    v.goal('deep service landing',-23,-31,7)
    v.goal('miners memorial',-8,-31,-14)
    # A true full upper sorting mill floor, with connected old ledge
    # stairs and distinguishable sorting, record and tool storage bays.
    v.box(-33,8,-20,-22,8,15,CUT);v.box(-33,9,-20,-22,14,15,AIR)
    for z in (-18,-11,-4,5,12):
        v.box(-30,9,z-1,-27,9,z+1,WOOD)
        v.box(-30,10,z-1,-29,11,z+1,COPPER)
        v.set(-28,10,z,AMETHYST)
        v.box(-23,9,z-1,-22,12,z+1,BOOK);v.set(-24,10,z,LANTERN)
        v.box(-33,8,z-2,-33,8,z+2,IVORY)
    mosaic(v,-27,-3,8,4,CUT,COPPER)
    supported_stair(v,-32,15,-32,0,0,8,3,IVORY)
    v.box(-32,8,-1,-27,8,1,CUT);v.box(-32,9,-1,-27,11,1,AIR)
    v.goal('upper mill tool sorting workshop',-26,9,0)
    # Distinct underground housing/office cells, carved within the existing shell,
    # leaving the complete central shaft ring and its stairs intact.
    v.box(18,-11,-25,33,-3,-18,DARK)
    v.box(19,-11,-24,32,-4,-19,AIR)
    v.box(19,-12,-24,32,-12,-19,CUT)
    v.box(23,-11,-19,26,-7,-17,AIR)
    for x in (20,24,29):
        v.box(x,-11,-23,x+1,-11,-21,WOOD);v.set(x,-10,-22,LANTERN)
        v.box(x,-11,-24,x+1,-7,-24,BOOK)
        pillar(v,x,-19,-11,-4,COLUMN,TEAL)
    v.goal('upper miners rest and records room',27,-11,-21)
    v.box(-34,-21,14,-20,-13,25,SLATE);v.box(-33,-21,15,-21,-14,24,AIR)
    v.box(-33,-22,15,-21,-22,24,CUT);v.box(-28,-21,13,-24,-17,16,AIR)
    for x in (-31,-27,-23):
        v.box(x,-21,21,x+1,-20,23,WOOD);v.set(x,-19,22,AMETHYST)
        v.box(x,-21,15,x+1,-17,16,BOOK);v.set(x,-16,16,LIGHT)
    v.goal('middle ore engraving guild',-27,-21,19)
    # Sculpted raised headframe-side buttresses and visibly deeper hall facade.
    for z in (-18,-9,0,9,15):
        for y in (5,11):
            v.box(-37,y-1,z-3,-34,y-1,z+3,CUT)
            for dz in (-3,3):pillar(v,-36,z+dz,y,y+4,COLUMN,TEAL)
            v.box(-37,y+5,z-2,-35,y+5,z+2,COPPER)
            v.set(-36,y+6,z,GOLD)
    # Reopen original deep switchbacks after the new lower guild partition.
    supported_stair(v,-25,24,-25,7,0,-12,5,IVORY)
    supported_stair(v,-24,7,-24,24,-12,-22,5,CUT)
    supported_stair(v,-23,24,-23,7,-22,-32,5,IVORY)
    v.box(-28,-21,14,-26,-17,16,AIR);v.box(-28,-22,14,-26,-22,16,CUT)
    v.box(23,-11,-20,27,-7,-17,AIR);v.box(23,-12,-20,27,-12,-17,CUT)
    v.set(-27,-16,16,AIR)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
