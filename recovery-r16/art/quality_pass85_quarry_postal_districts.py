"""P85: carved quarry industrial monuments and alpine postal skyline."""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
PALE='calcite';TUFF='tuff';SLATEBLUE='blue_terracotta';OX='oxidized_copper'

def marblewake(v):
    protected=protected_routes(v)
    # Deep rear quarry face becomes a broad articulated extraction
    # amphitheatre with actual two levels of stoneworkers' arcades.
    # A sequence of large carved rooms and staggered cut terraces is
    # visibly integrated into the cliff, not a few window fixtures.
    for cx,cz,r,high in ((-21,-34,11,30),(19,-37,10,32)):
        v.box(cx-r,10,cz-r,cx+r,10,cz+r,CUT)
        v.box(cx-r+1,11,cz-r+1,cx+r-1,high-3,cz+r-1,AIR)
        v.box(cx-r,11,cz-r,cx+r,high-2,cz-r,PALE)
        for x in range(cx-r+2,cx+r,5):
            pillar(v,x,cz-r-1,11,high-2,COLUMN,SLATE)
            v.box(x-2,10,cz-r-2,x+2,11,cz-r,IVORY)
            for y in (17,24):
                v.box(x-2,y,cz-r-2,x+2,y,cz-r,CUT)
        for x in (cx-6,cx,cx+6):
            arch(v,x,11,cz-r-1,3,11,1,IVORY,COPPER)
        for x in range(cx-r-1,cx+r+2):
            yy=high-1+round((5 if cx<0 else 8)*(1-abs(x-cx)/(r+1)))
            v.box(x,yy-2,cz-r-2,x,yy,cz-r,PALE)
            if x%3==0:v.set(x,yy+1,cz-r-1,COPPER)
        # Multiple actual cut stone bays, workbench and an upper
        # specimen display, joined by stairs inside the carved cliff.
        for x in (cx-6,cx,cx+6):
            v.box(x-2,11,cz-6,x+2,13,cz-3,IVORY)
            v.box(x-1,14,cz-5,x+1,15,cz-4,STONE)
        v.box(cx-7,20,cz-r+2,cx+7,20,cz+r-2,CUT)
        v.box(cx-7,21,cz-r+2,cx+7,25,cz+r-2,AIR)
        supported_stair(v,cx+6,cz+5,cx+6,cz-5,10,20,1,CUT)
        v.box(cx+5,20,cz-6,cx+7,20,cz-5,CUT);v.box(cx+5,21,cz-6,cx+7,23,cz-5,AIR)
        v.box(cx-5,21,cz-6,cx-2,21,cz-4,WOOD);v.set(cx-3,22,cz-5,BOOK)
        a,b=sorted((cx,0));v.box(a,10,-16,b,10,-14,CUT);v.box(a,11,-16,b,14,-14,AIR)
        v.box(cx-2,10,cz+r-1,cx+2,10,-14,CUT);v.box(cx-2,11,cz+r-1,cx+2,14,-14,AIR)
        v.goal('West carved quarry extraction hall' if cx<0 else 'East carved polishing chamber',cx,11,cz+4)
        v.goal('West upper marble specimen gallery' if cx<0 else 'East upper stone master gallery',cx,21,cz)
    # Broad exposed stepped cutting benches on the formerly uniform rear
    # hills. Mineral pale rock, distinct depth and sculptural quarry edges.
    for side in (-1,1):
        for j in range(3):
            cx=side*(29-j*4);cz=-33-j*3;y=5+j*5
            v.box(cx-5,y,cz-4,cx+5,y,cz+4,PALE)
            v.box(cx-4,y+1,cz-3,cx+4,y+3,cz+3,AIR)
            for x in (cx-4,cx+4):
                v.box(x-1,y+1,cz-4,x+1,y+4,cz-3,TUFF)
    for x,z in ((18,-50),(24,-50),(-22,-48),(-16,-48)):
        v.box(x,11,z,x,17,z+1,IVORY)
    for cx,cz in ((-21,-34),(19,-37)):
        supported_stair(v,cx+6,cz+5,cx+6,cz-5,10,20,1,CUT)
        v.box(cx+5,20,cz-6,cx+7,20,cz-5,CUT);v.box(cx+5,21,cz-6,cx+7,23,cz-5,AIR)
    restore(v,protected)

def quillstone(v):
    protected=protected_routes(v)
    from flagship_quillstone_postal_exchange import CHESTS
    for x,y,z in CHESTS:
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):
                    q=(x+dx,y+dy,z+dz);protected[q]=v.at(*q)
    # New monumental rear postal hall facade, carved depth into the
    # former blind rectangular tower, with a fully occupied upper floor
    # and two asymmetric alpine gable volumes.
    for cx,cz,r,high in ((14,-19,7,44),(33,-16,6,47)):
        v.octagon(cx,cz,23,high-5,r,LOG,r-2)
        v.octagon(cx,cz,24,high-6,r-2,AIR)
        v.octagon(cx,cz,22,22,r,CUT)
        for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
            x=cx+dx;z=cz+dz
            v.line((x,23,z),(x,high-5,z),COLUMN,1)
            for y in (28,35):
                v.box(x-1,y,z-1,x+1,y+3,z+1,ICE)
                v.box(x-2,y-1,z-2,x+2,y-1,z+2,OX)
                v.box(x-2,y+4,z-2,x+2,y+4,z+2,IVORY)
        for y in range(high-4,high+3):
            rr=max(1,r-(y-high+4)//2)
            v.octagon(cx,cz,y,y,rr,TEAL if cx<20 else SLATEBLUE,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        v.column(cx,cz,high-5,high+3,COPPER)
        v.octagon(cx,cz,35,35,r-2,CUT);v.octagon(cx,cz,36,39,r-3,AIR)
        ex,ez=supported_spiral(v,cx,cz,22,35,3);v.box(ex,36,ez,ex,38,ez,AIR)
        v.box(cx-2,36,cz-2,cx+2,36,cz-2,WOOD);v.set(cx,37,cz-2,BOOK)
        v.box(cx-2,22,cz+4,cx+2,22,cz+7,CUT);v.box(cx-2,23,cz+4,cx+2,25,cz+7,AIR)
        v.goal('Upper west mountain courier bell registry' if cx<20 else 'Upper east dispatch seal lookout',cx+1 if cx<20 else cx,36,cz+1 if cx<20 else cz)
    # Distinct covered street spanning summit guild, with long eaves
    # and solid supports descending onto the actual mountain terrace.
    v.box(14,35,-19,33,35,-17,CUT);v.box(14,36,-19,33,38,-17,AIR)
    for x in (15,20,25,30):
        for z in (-20,-16):
            v.line((x,29,z),(x,35,z),LOG,1)
            pillar(v,x,z,36,40,COLUMN,OX)
        v.box(x-1,41,-20,x+1,41,-16,COPPER)
    v.box(14,42,-20,33,42,-16,SLATEBLUE)
    v.goal('Covered summit courier roster street',24,36,-18)
    for cx,cz in ((14,-19),(33,-16)):
        ex,ez=supported_spiral(v,cx,cz,22,35,3);v.box(ex,36,ez,ex,38,ez,AIR)
    restore(v,protected)
