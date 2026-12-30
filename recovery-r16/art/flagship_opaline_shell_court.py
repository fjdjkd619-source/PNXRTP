"""Opaline Shell Court: curved pearlescent palace and sheltered coastal ceremonial hall.
The shape is a static architectural shell, not a living or moving entity."""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_opaline_shell_court"
CHESTS={
    (-18,1,7):("Opaline Pearl Steward",[]),
    (20,1,9):("Opaline Court Archivist",[]),
    (0,10,-10):("Opaline Shell Balcony",[]),
    (0,-5,9):("Opaline Hidden Pearl Vault",[]),
}
SPAWNERS={}
PEARL="calcite"; ROSE="pink_terracotta"; SHELL="smooth_quartz"; GLINT="pink_stained_glass"
def opaline_shell_court():
    v=Voxels(radius=54,low=-12,high=55)
    for cx,cz,r in ((-22,-4,18),(22,-4,18),(0,14,23),(0,-18,20)):
        for y in range(-7,1):
            v.octagon(cx,cz,y,y,r-(y+7)//3,SAND)
        v.octagon(cx,cz,0,0,r-4,PEARL)
    v.box(-29,0,-12,29,0,22,CUT)
    # Main fan-shaped shell hall. Eleven high arch ribs follow an
    # asymmetric curved ellipse; its rear crown carries pearl inlays.
    for z in range(-23,9):
        half=round(8+23*((z+23)/31)**0.78)
        rise=round(12+20*math.sin(math.pi*(z+23)/62))
        for x in range(-half,half+1):
            y=3+round(rise*math.sqrt(max(0,1-(x/half)**2)))
            v.box(x,y-1,z,x,y,z,PEARL)
            if x>-half:
                py=3+round(rise*math.sqrt(max(0,1-((x-1)/half)**2)))
                v.box(x,min(py,y)-1,z,x,max(py,y),z,PEARL)
            if z>-23:
                ph=round(8+23*((z+22)/31)**0.78)
                pr=round(12+20*math.sin(math.pi*(z+22)/62))
                if abs(x)<=ph:
                    pz=3+round(pr*math.sqrt(max(0,1-(x/ph)**2)))
                    v.box(x,min(pz,y)-1,z,x,max(pz,y),z,PEARL)
            if (z+23)%4==0:
                v.box(x,y,z,x,y+1,z,ROSE)
                if x%4==0:v.set(x,y+2,z,SHELL);v.set(x,y+1,z,SHELL)
        for side in (-1,1):
            x=side*half
            v.box(x-1,0,z,x+1,3,z,PEARL)
            if (z+23)%4==0:pillar(v,x,z,1,6,COLUMN,SHELL)
    # Rear curved screen and light wells; entrance intentionally open.
    for z in range(-23,-17):
        half=round(8+23*((z+23)/31)**.78)
        for x in range(-half+2,half-1):
            top=3+round((12+20*math.sin(math.pi*(z+23)/62))*math.sqrt(max(0,1-(x/half)**2)))
            if z==-23:
                v.box(x,1,z,x,top-1,z,ROSE)
                if x%3==0:v.box(x,4,z,x,top-3,z,GLINT)
    # Radial floor inlays, separate throne dais and rising balcony.
    mosaic(v,0,-1,0,12,PEARL,ROSE)
    for x in range(-25,26,5):
        v.box(x,0,-11,x,0,12,ROSE)
    v.octagon(0,-12,9,9,9,SHELL)
    v.box(-9,9,-14,9,9,-7,CUT)
    for x in (-7,7):
        pillar(v,x,-11,0,9,COLUMN,PEARL)
        arch(v,x,1,-7,4,7,1,SHELL,ROSE)
    for x in (-6,6):
        v.box(x-2,10,-14,x+2,10,-11,ROSE)
        for xx in (x-2,x+2):pillar(v,xx,-12,10,14,COLUMN,PEARL)
    for z in range(5,-5,-1):
        y=round((5-z)*9/9)
        v.box(-2,0,z,2,y,z,PEARL);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,9,-8,2,9,-4,CUT);v.box(-2,10,-8,2,12,-4,AIR)
    # Two distinct low wings: west jewel salon and east reading archive.
    for cx,cz,h in ((-21,8,7),(21,8,9)):
        v.octagon(cx,cz,0,0,8,CUT)
        v.octagon(cx,cz,1,h,8,PEARL,6);v.octagon(cx,cz,1,h-1,6,AIR)
        v.box(cx-2,1,cz+6,cx+2,4,cz+8,AIR)
        for x,z in circle_points(cx,cz,7)[::3]:pillar(v,x,z,1,h+1,COLUMN,ROSE)
        for r in range(8,0,-1):
            y=h+1+round((8-r)*.8)
            v.octagon(cx,cz,y,y,r,ROSE if r%2 else PEARL,max(0,r-2))
        finial(v,cx,cz,h+8,GOLD)
        for dx in (-4,4):
            v.box(cx+dx,1,cz-4,cx+dx,3,cz-1,BOOK if cx>0 else WOOD)
            v.set(cx+dx,4,cz-2,LANTERN)
    # Shell-front side galleries with layered carved capitals, lamps and
    # a stepped reading niche connect to the open ceremonial aisle.
    for side in (-1,1):
        x=side*16
        v.box(x-3,0,-5,x+3,0,6,CUT)
        for z in (-5,0,5):
            for xx in (x-3,x+3):pillar(v,xx,z,1,6,COLUMN,PEARL)
            arch(v,x,1,z,3,6,1,SHELL,ROSE)
        v.box(x-4,7,-6,x+4,7,6,PEARL)
        for z in range(-5,7,3):v.box(x-4,8,z,x+4,8,z,ROSE)
        v.box(x-2,1,-1,x+2,1,1,ROSE);v.set(x,2,0,LANTERN)
    # Small dry maze beneath the front court. Two connected rooms and
    # secure open secret route, no automatic locking puzzles claimed.
    v.box(-9,-8,6,9,-1,21,SLATE);v.box(-7,-5,8,7,-2,19,AIR)
    v.box(-7,-6,8,7,-6,19,PEARL)
    for z in range(24,18,-1):
        y=z-24
        v.box(-2,-8,z,2,y,z,PEARL);v.box(-2,y+1,z,2,y+3,z,AIR)
    v.box(-2,-6,17,2,-6,19,CUT);v.box(-2,-5,17,2,-2,19,AIR)
    for x in (-5,5):
        v.box(x,-5,15,x,-3,17,BOOK);v.set(x,-2,16,LANTERN)
    # Fountain in sheltered sea-facing prismatic courtyard.
    v.disk(10,25,-1,-1,5,PEARL);v.disk(10,25,0,0,5,ROSE)
    v.disk(10,25,0,0,3,WATER)
    v.column(10,25,0,3,PRISM);v.set(10,4,25,LIGHT)
    v.box(-2,0,22,2,0,24,CUT)
    for z in range(24,18,-1):
        y=z-24
        v.box(-2,-8,z,2,y,z,PEARL);v.box(-2,y+1,z,2,y+3,z,AIR)
    for x,z in ((-9,24),(9,24),(-31,12),(30,14),(-27,-13),(28,-16)):
        v.column(x,z,0,5,LOG);v.disk(x,z,5,6,3,LEAF);v.disk(x,z,7,7,2,LEAF2)
    for label,x,y,z in [('Pearl court entry',7,1,22),('Central shell aisle',0,1,7),('West salon',-21,1,11),('East archive',21,1,11),('Balcony stair',0,1,5),('High balcony',0,10,-8),('Rear shell gallery',-8,1,-14),('Hidden descent',0,1,24),('Hidden vault',0,-5,16)]:
        v.goal(label,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
