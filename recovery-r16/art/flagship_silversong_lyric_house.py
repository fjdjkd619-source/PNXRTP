"""Silversong Lyric House: a grand fantasy civic opera with playable backstage.

Unregistered independent architecture, authored geometry only. No encounter
or client claim. Stage, galleries, dressing rooms, costume archive and a
hidden conductor's vault are physically accessible.
"""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_silversong_lyric_house'
CHESTS={
    (-22,1,-17):('Costume guild treasury',[(4,'gold_ingot',4),(13,'emerald',3),(22,'book',1)]),
    (20,-7,-13):('The conductor hidden score',[(4,'enchanted_book',1),(13,'amethyst_shard',4),(22,'echo_shard',2)]),
    (0,15,12):('The silver balcony',[(4,'spyglass',1),(13,'diamond',1),(22,'gold_ingot',3)]),
}
def silversong_lyric_house():
    v=Voxels(radius=61,low=-12,high=69)
    # Plinth and backstage basement with two explicit route wings.
    v.octagon(0,0,-10,-9,32,STONE)
    v.octagon(0,0,-8,-2,32,SLATE,29);v.octagon(0,0,-8,-2,29,AIR)
    v.box(-38,-1,-30,38,0,30,CUT)
    v.box(-11,-1,30,11,0,42,CUT)
    v.box(-8,0,31,8,0,42,IVORY)
    # Enclosed theater and ribbed vaulted roof. The hall is more than a
    # pavilion: stepped seats flank a central aisle facing an elevated stage.
    v.box(-26,1,-24,26,29,25,STONE)
    v.box(-24,1,-22,24,28,23,AIR)
    v.box(-5,1,24,5,7,30,AIR)
    for z in range(-20,25,8):
        for x in (-25,25):
            pillar(v,x,z,1,29,COLUMN,TEAL)
            v.box(x-1,10,z-2,x+1,19,z+2,ICE)
            v.box(x-2,9,z-2,x+2,9,z+2,CUT)
            v.box(x-2,20,z-2,x+2,20,z+2,GOLD)
        for x in range(-24,25):
            rise=round(13*(1-abs(x)/24)**.6)
            v.box(x,29+rise,z-1,x,30+rise,z+1,IVORY)
        for x in (-21,21):v.column(x,z,24,32,COLUMN)
    # Thick continuous stepped roof shell, contrasting raised cornices.
    for y in range(30,43):
        half=max(2,round(25*(1-(y-30)/13)**.8))
        for side in (-1,1):
            v.box(side*half-1,y,-25,side*half+1,y,26,TEAL if y%3 else CUT)
            # Face-connected pitched roof bands across the staircase.
            if y>30:
                prev=max(2,round(25*(1-(y-31)/13)**.8))
                v.box(side*half,y, -25,side*prev,y,26,TEAL)
    v.box(-4,43,-25,4,43,26,GOLD)
    v.box(-1,44,-25,1,44,26,CUT)
    # Main entrance facade: recessed rosette, three deeply carved arches,
    # balconies and paired flanking monumental piers.
    for x in (-16,0,16):
        arch(v,x,1,26,5 if x else 7,14 if x else 19,2,IVORY,GOLD)
    v.box(-5,1,25,5,8,30,AIR)
    for x in (-23,-8,8,23):
        pillar(v,x,26,1,29,COLUMN,TEAL)
        for y in (8,18,28):v.box(x-2,y,25,x+2,y,29,CUT)
    for x in range(-10,11):
        for dy in range(-8,9):
            d=math.hypot(x,dy)
            if d<=8:
                m=IVORY if d>6 or abs(x*dy)<2 else PURPLE if d>3 else AMETHYST
                v.box(x,24+dy,26,x,24+dy,27,m)
    for x in (-22,22):
        for y in range(30,48):
            r=max(1,round(5*(1-(y-30)/18)**.7))
            v.octagon(x,24,y,y,r,TEAL if y%3 else IVORY,max(0,r-2))
        finial(v,x,24,48,GOLD)
    # Stage: layered proscenium, a rear painted-glass scenery wall, genuine
    # side passages, two functional dressing rooms beyond stage edge.
    v.box(-20,1,-22,20,3,-11,SLATE)
    v.box(-19,3,-21,19,3,-12,WOOD)
    for x in (-19,19):
        pillar(v,x,-10,1,23,COLUMN,GOLD)
        v.box(x-2,24,-12,x+2,25,-8,CUT)
    arch(v,0,4,-10,17,20,2,IVORY,TEAL)
    for z in (-20,-15):
        for x in (-15,-7,7,15):
            v.column(x,z,4,12,PURPLE)
            v.set(x,13,z,GOLD)
    v.box(-18,4,-22,18,18,-22,BLUE)
    for x in range(-15,16,5):
        v.box(x-1,6,-21,x+1,12,-21,ICE)
    supported_stair(v,0,-6,0,-12,0,3,7,IVORY)
    for side in (-1,1):
        cx=side*30
        v.box(cx-7,1,-24,cx+7,12,-9,BRICK)
        v.box(cx-6,1,-23,cx+6,11,-10,AIR)
        # Side door into stage service passage; exterior entry is lower.
        edge=side*24
        v.box(edge-2,1,-15,edge+2,6,-11,AIR)
        v.box(cx-3,1,-10,cx+3,5,-8,AIR)
        for z in (-22,-19,-16):
            v.box(cx-5,1,z,cx-3,1,z,WOOD);v.set(cx-4,2,z,GOLD)
        v.box(cx+3,1,-23,cx+5,4,-20,BOOK)
        for y in range(13,20):
            r=8-(y-13)
            for s in (-1,1):
                v.box(cx+s*r-1,y,-25,cx+s*r+1,y,-8,COPPER if side<0 else TEAL)
        v.box(cx-2,20,-25,cx+2,20,-8,CUT)
    # True graded horseshoe audience tiers, separated by open aisles. Each
    # row raises one block; seated areas are low stepped benches, not walls.
    for row in range(8):
        z=-5+row*3;h=row//2
        for side in (-1,1):
            x0,x1=sorted((side*6,side*21))
            v.box(x0,0,z-1,x1,h,z+1,SLATE)
            v.box(x0,h,z-1,x1,h,z+1,IVORY)
            for x in range(x0+1,x1,3):
                v.box(x,h+1,z,x+1,h+1,z,WOOD)
                v.box(x,h+1,z+1,x+1,h+2,z+1,PURPLE)
    supported_stair(v,0,23,0,0,3,0,5,CUT)
    v.box(-4,1,-10,4,4,-6,AIR)
    # Gallery at y14 wraps three sides. Balustrades are low except for the
    # structural piers and frame the stage view rather than filling it.
    v.box(-23,14,-8,-18,14,22,CUT);v.box(18,14,-8,23,14,22,CUT)
    v.box(-23,14,12,23,14,22,IVORY)
    for x in range(-22,23,3):v.set(x,15,12,TEAL)
    for z in range(-8,12,3):
        v.set(-18,15,z,TEAL);v.set(18,15,z,TEAL)
    for x in (-22,22):
        for z in (-6,3,12,21):
            pillar(v,x,z,1,14,COLUMN,GOLD)
    supported_stair(v,-21,23,-21,-1,0,14,3,IVORY)
    v.box(-22,14,-4,-20,14,-1,CUT);v.box(-22,15,-4,-20,17,-1,AIR)
    # Basement costume passages and hidden conductor's archive behind
    # book-screen walls; the treasure can be reached through a dogleg.
    v.box(-26,-8,-22,26,-8,21,IVORY)
    v.box(-26,-7,-22,26,-3,21,SLATE)
    v.box(-24,-7,-20,24,-4,19,AIR)
    for x in (-17,0,17):
        v.box(x,-7,-20,x,-4,19,STONE)
        v.box(x,-7,-2,x,-5,2,AIR)
    v.box(17,-7,-17,24,-4,-10,DARK)
    v.box(18,-7,-16,23,-5,-11,AIR)
    v.box(18,-7,-10,20,-5,-9,AIR)
    v.box(19,-8,-14,21,-8,-12,GOLD)
    v.box(18,-7,-16,19,-6,-16,BOOK)
    supported_stair(v,10,26,10,14,0,-8,3,CUT)
    v.box(9,-8,13,11,-8,15,CUT);v.box(9,-7,13,11,-4,15,AIR)
    # Explicit final stair/door clearance maintains physical route connectivity.
    v.box(-5,1,25,5,8,42,AIR)
    v.box(-4,0,24,4,0,30,IVORY)
    supported_stair(v,0,23,0,0,3,0,5,CUT)
    supported_stair(v,0,-6,0,-12,0,3,7,IVORY)
    supported_stair(v,-21,23,-21,-1,0,14,3,IVORY)
    supported_stair(v,10,26,10,14,0,-8,3,CUT)
    v.goal('lyric house entrance',0,1,40)
    v.goal('main foyer',0,1,27)
    v.goal('auditorium aisle',0,1,0)
    v.goal('stage',0,4,-13)
    v.goal('west dressing passage',-26,1,-13)
    v.goal('costume guild',-22,1,-16)
    v.goal('east dressing passage',26,1,-13)
    v.goal('upper gallery stair',-21,15,-1)
    v.goal('silver balcony',0,15,13)
    v.goal('basement stair',10,-7,14)
    v.goal('secret conductor archive',20,-7,-12)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
