"""Roseglass Herbal Cloister: medieval fantasy apothecary, healing gardens
and guest wards, with a buried herb archive. Purely in-game architecture."""
from architecture import *
ROOT="fantasy_roseglass_herbal_cloister"
CHESTS={
    (-23,1,7):("Roseglass Apothecary",[]),
    (23,1,9):("Roseglass Guest Steward",[]),
    (0,10,-10):("Roseglass Herbarium",[]),
    (0,-5,9):("Roseglass Hidden Seed Ledger",[]),
}
SPAWNERS={}
PALE="calcite"; ROSE="pink_terracotta"; GLASSROSE="pink_stained_glass"; REDWOOD="cherry_planks"; MOSSWOOD="stripped_dark_oak_log"
def roseglass_herbal_cloister():
    v=Voxels(radius=54,low=-12,high=55)
    for cx,cz,r in ((-23,-3,18),(23,1,18),(0,-18,20),(0,18,19)):
        for y in range(-5,1):v.octagon(cx,cz,y,y,r-(y+5)//3,'tuff')
        v.octagon(cx,cz,0,0,r-3,GARDEN)
    v.box(-30,0,-15,30,0,20,PALE)
    # Cloister inner garden: octagonal herb beds and protected pond.
    mosaic(v,0,6,0,10,IVORY,ROSE)
    for x,z in ((-9,3),(9,3),(-9,13),(9,13)):
        v.octagon(x,z,0,0,4,MOSS)
        for dx in (-2,2):
            v.box(x+dx-1,1,z-2,x+dx+1,1,z+2,GARDEN)
            for zz in (z-1,z+1):v.set(x+dx,2,zz,LEAF2)
        v.box(x-1,1,z-1,x+1,1,z+1,REDWOOD)
    v.disk(-9,20,-1,-1,5,PALE);v.disk(-9,20,0,0,5,ROSE)
    v.disk(-9,20,0,0,3,WATER);v.column(-9,20,0,3,COLUMN);v.set(-9,4,20,LIGHT)
    # Two distinct, genuinely usable wings: west apothecary arcade and
    # east private guest ward, shaped roof pitches and deep carved bays.
    for cx,cz,h in ((-23,8,9),(23,8,12)):
        v.box(cx-8,0,cz-6,cx+8,0,cz+8,PALE)
        v.box(cx-8,1,cz-6,cx+8,h,cz+8,IVORY)
        v.box(cx-6,1,cz-4,cx+6,h-1,cz+6,AIR)
        v.box(cx-2,1,cz+6,cx+2,4,cz+9,AIR)
        for x in (cx-8,cx,cx+8):
            for z in (cz-6,cz+8):pillar(v,x,z,1,h+1,MOSSWOOD,CUT)
        for x in range(cx-6,cx+7,4):arch(v,x,2,cz+9,2,6,1,PALE,ROSE)
        v.box(cx-8,0,cz+8,cx+8,0,cz+11,CUT)
        v.box(cx-8,6,cz+9,cx+8,6,cz+11,ROSE)
        v.box(cx-2,1,cz+8,cx+2,4,cz+10,AIR)
        for x in range(cx-9,cx+10):
            y=h+2+round((5 if cx<0 else 8)*(1-abs(x-cx)/9))
            v.box(x,y,cz-8,x,y,cz+10,ROSE if cx<0 else REDWOOD)
            if x%3==0:v.box(x,y+1,cz-8,x,y+1,cz+10,MOSSWOOD)
            v.box(x,h+1,cz-6,x,y-1,cz-6,IVORY)
        for side in (-1,1):
            x=cx+side*8
            for z in (cz-4,cz+1,cz+5):
                v.box(x,3,z-1,x,6,z+1,GLASSROSE)
                for dz in (-2,2):pillar(v,x+side,z+dz,1,h,MOSSWOOD,CUT)
                v.box(min(x,x+side*2),2,z-2,max(x,x+side*2),2,z+2,GARDEN)
                v.set(x+side*2,3,z,FLOWER)
        for x in (cx-4,cx+4):
            if cx<0:
                v.box(x-2,1,cz-3,x+2,1,cz-1,REDWOOD);v.set(x,2,cz-2,LANTERN)
                v.box(x-1,1,cz+3,x+1,3,cz+5,BOOK)
            else:
                v.box(x-2,1,cz-3,x+2,1,cz-1,REDWOOD)
                v.box(x-2,2,cz-3,x-1,2,cz-1,IVORY)
                v.box(x-2,1,cz+2,x+2,1,cz+4,ROSE);v.set(x,2,cz+3,LANTERN)
    # Central herbarium conservatory. A large stepped faceted glass roof,
    # different to the wooden gabled wings; plants on both upright levels.
    v.box(-13,0,-25,13,0,-6,PALE)
    v.box(-13,1,-25,13,14,-6,PALE);v.box(-11,1,-23,11,13,-8,AIR)
    v.box(-3,1,-8,3,5,-5,AIR)
    for x in (-12,-6,6,12):
        for z in (-25,-6):pillar(v,x,z,1,16,COLUMN,ROSE)
    for z in (-25,-6):
        for x in (-8,0,8):arch(v,x,2,z,4,9,1,IVORY,ROSE)
        v.box(-2,1,z,2,5,z,AIR)
    for z in (-27,-23,-8,-4):
        v.box(-12,0,z,12,0,z,CUT)
        v.box(-12,7,z,12,8,z,CUT)
    for side in (-1,1):
        for z in (-21,-16,-11):
            x=side*13
            v.box(x,4,z-1,x,11,z+1,GLASSROSE)
            pillar(v,x+side,z-2,1,14,COLUMN,ROSE)
    for y in range(15,26):
        r=max(1,round(13*(1-(y-15)/11)**.70))
        v.octagon(0,-15,y,y,r,GLASSROSE,max(0,r-2))
        if y%3==0:v.octagon(0,-15,y,y,r+1,IVORY,max(0,r-1))
    v.octagon(0,-15,14,14,13,IVORY);v.box(-2,24,-17,2,26,-13,IVORY);finial(v,0,-15,26,GOLD)
    # A giant rose-shaped carved finial replaces an ordinary cupola.
    # Four asymmetrical glass petals are joined to a solid central stem.
    v.column(0,-15,25,32,COLUMN)
    for cx,cy,r in ((-3,31,3),(3,31,3),(0,34,3),(0,28,2)):
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                if dx*dx+dy*dy<=r*r:v.box(cx+dx,cy+dy,-16,cx+dx,cy+dy,-14,GLASSROSE if (dx+dy)%3 else ROSE)
    v.box(-2,30,-16,2,32,-14,ROSE)
    for x in (-7,7):
        v.line((x,15,-15),(x,24,-15),IVORY,1)
        v.line((x,24,-15),(0,29,-15),COLUMN,1)
    # Two actual elevated herbarium galleries and stairs, open shelves,
    # private room and coloured stained-glass viewing niches.
    v.box(-10,9,-23,10,9,-10,REDWOOD)
    v.box(-10,10,-23,10,13,-10,AIR)
    for x in (-7,7):
        for z in (-21,-16):
            v.box(x-2,10,z-1,x+2,10,z+1,GARDEN);v.set(x,11,z,LEAF2)
        v.box(x-2,10,-23,x+2,12,-22,BOOK);v.set(x,13,-22,LANTERN)
    for z in range(0,-10,-1):
        y=-z
        v.box(-2,0,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,9,-13,2,9,-9,CUT);v.box(-2,10,-13,2,12,-9,AIR)
    # Private alcoves in the guest ward, separated by real low screens
    # and distinct beds with a central through corridor.
    for z in (5,12):
        for x in (19,27):
            v.box(x-2,1,z-1,x+1,1,z+1,REDWOOD)
            v.box(x-2,2,z-1,x-1,2,z+1,IVORY)
            v.box(x-2,2,z+2,x+2,3,z+2,ROSE)
            v.set(x,4,z+2,LANTERN)
    v.box(22,0,4,24,0,14,CUT);v.box(22,1,4,24,3,14,AIR)
    # Side covered cloisters connecting wings and conservatory.
    for side in (-1,1):
        x=side*14
        v.box(x-3,0,-5,x+3,0,17,CUT)
        for z in (-4,2,8,14):
            for xx in (x-3,x+3):pillar(v,xx,z,1,7,COLUMN,ROSE)
            arch(v,x,1,z,3,7,1,IVORY,ROSE)
        v.box(x-4,8,-6,x+4,8,16,REDWOOD)
        for z in range(-5,17,3):v.box(x-4,9,z,x+4,9,z,ROSE)
    # Secret ledger cellar, accessible from flank via stone steps.
    v.box(-8,-8,4,8,-1,18,SLATE);v.box(-6,-5,6,6,-2,16,AIR)
    v.box(-6,-6,6,6,-6,16,PALE)
    for z in range(23,17,-1):
        y=z-23
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,15,2,-6,18,CUT);v.box(-2,-5,15,2,-2,18,AIR)
    for x in (-5,5):v.box(x,-5,8,x,-3,14,BOOK)
    # Winding garden beds beside lavender trees.
    for x,z in ((-30,20),(30,19),(-14,22),(14,24),(-23,-17),(24,-17)):
        v.column(x,z,0,5,MOSSWOOD);v.disk(x,z,5,6,4,'cherry_leaves');v.disk(x,z,7,7,2,LEAF2)
    v.box(-2,0,20,5,0,23,CUT)
    for z in range(23,17,-1):
        y=z-23
        v.box(-2,-8,z,2,y,z,STONE);v.box(-2,y+1,z,2,y+3,z,AIR)
    for label,x,y,z in [('Cloister road',5,1,20),('Apothecary room',-23,1,11),('Guest ward',23,1,11),('Herb garden aisle',0,1,8),('Herbarium stair',0,1,0),('Upper herbarium',0,10,-13),('Secret descent',0,1,23),('Cellar aisle',0,-5,14)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
