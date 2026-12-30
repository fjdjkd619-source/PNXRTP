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
    # Distinct civic opera wings break up the original rectangle. East
    # luminous music salon is a rounded glazed rotunda; west is the ornate
    # costume guild rehearsal hall with a deeply stepped gable.
    v.octagon(35,12,0,0,13,CUT)
    v.octagon(35,12,1,25,12,IVORY,10);v.octagon(35,12,1,24,9,AIR)
    v.box(23,1,10,27,6,14,AIR)
    for k in range(12):
        a=k*math.tau/12;x=35+round(12*math.cos(a));z=12+round(12*math.sin(a))
        if x<27:continue
        pillar(v,x,z,1,25,COLUMN,TEAL)
        v.box(x-1,8,z-1,x+1,19,z+1,PURPLE)
        v.box(x-2,7,z-2,x+2,7,z+2,GOLD)
        v.box(x-2,20,z-2,x+2,20,z+2,CUT)
    for y in range(26,39):
        rr=max(1,round(13*math.sqrt(max(.01,1-((y-26)/13)**2))))
        v.disk(35,12,y,y,rr,TEAL,max(0,rr-3))
        if y%3==0:v.disk(35,12,y,y,rr+1,IVORY,rr)
    v.disk(35,12,39,39,5,CUT);finial(v,35,12,40,GOLD)
    mosaic(v,35,12,0,9,CUT,PURPLE)
    for x,z in ((30,8),(40,8),(30,17),(40,17)):
        v.box(x-1,1,z-1,x+1,1,z+1,WOOD);v.set(x,2,z,GOLD)
    # West rehearsal hall and articulated timber/stone guild elevation.
    v.box(-49,0,-1,-25,0,23,CUT)
    v.box(-48,1,0,-26,20,22,SLATE);v.box(-47,1,1,-27,19,21,AIR)
    v.box(-27,1,9,-23,6,14,AIR)
    for z in (2,9,16,21):
        pillar(v,-48,z,1,20,COLUMN,TEAL)
        v.box(-49,6,z-1,-48,14,z+1,ICE)
        v.box(-50,5,z-2,-48,5,z+2,GOLD)
        v.box(-49,15,z-2,-48,15,z+2,CUT)
    for yy in range(21,34):
        rr=max(1,round(12*(1-(yy-21)/13)**.7))
        v.box(-37-rr-1,yy,-1,-37-rr+1,yy,23,COPPER)
        v.box(-37+rr-1,yy,-1,-37+rr+1,yy,23,COPPER)
        if yy%3==0:v.box(-37-rr-1,yy,22,-37+rr+1,yy,23,IVORY)
    v.box(-40,34,-1,-34,34,23,GOLD)
    for x in (-44,-37,-30):
        pillar(v,x,23,1,20,COLUMN,GOLD)
        v.box(x-2,7,23,x+2,14,24,PURPLE)
        v.box(x-3,6,23,x+3,6,25,IVORY)
    for z in (4,12,19):
        v.box(-44,1,z-1,-40,1,z+1,WOOD);v.set(-42,2,z,GOLD)
        v.box(-28,1,z-1,-27,4,z+1,BOOK)
    # Real theater side façade receives deep fluted buttresses and two
    # rows of framed stained windows, sculpted arches, projecting cornices.
    for side in (-1,1):
        x=side*26
        for z in (-21,-13,-5,3):
            v.box(x-side,3,z-2,x+side*2,22,z+2,DARK)
            v.box(x+side*2,6,z-1,x+side*2,14,z+1,PURPLE if z<0 else ICE)
            pillar(v,x+side*3,z-3,1,26,COLUMN,TEAL)
            pillar(v,x+side*3,z+3,1,26,COLUMN,TEAL)
            for yy in (5,15,23):v.box(x-side,yy,z-3,x+side*4,yy+1,z+3,CUT)
            v.set(x+side*3,25,z,GOLD)
        v.box(x-side,27,-24,x+side*4,29,25,CUT)
    # Deep frontal loggia and upper ornate heraldic arch. The existing
    # rosette is now surrounded by layers of actual projecting masonry.
    for x in (-22,-13,13,22):
        pillar(v,x,30,1,17,COLUMN,TEAL)
        v.box(x-2,17,28,x+2,19,32,CUT)
        v.box(x-1,20,29,x+1,24,31,PURPLE)
        finial(v,x,30,25,GOLD)
    v.box(-23,17,27,-8,18,33,IVORY);v.box(8,17,27,23,18,33,IVORY)
    for dx in range(-10,11):
        for dy in range(-9,10):
            d=math.hypot(dx,dy)
            if 8<d<=10:v.box(dx,25+dy,27,dx,25+dy,29,GOLD if d<9 else IVORY)
    for x in (-7,7):pillar(v,x,31,1,14,COLUMN,GOLD)
    arch(v,0,1,31,6,14,2,IVORY,GOLD)
    v.box(-4,1,25,4,8,42,AIR)
    # Central roof crest rises above the broad theater: narrow lantern
    # structure with visible colored clerestory and cap, opening the skyline.
    v.box(-8,43,-10,8,44,10,CUT)
    for x in (-7,7):
        for z in (-9,0,9):pillar(v,x,z,45,54,COLUMN,TEAL)
    for z in (-10,10):v.box(-6,45,z,6,54,z,ICE)
    for y in range(55,63):
        rr=max(1,8-(y-55));v.box(-rr-1,y,-11,-rr+1,y,11,TEAL);v.box(rr-1,y,-11,rr+1,y,11,TEAL)
    v.box(-2,63,-11,2,63,11,GOLD);finial(v,0,0,64,AMETHYST)
    # The actual auditorium receives an ornamental stage curtain, low
    # orchestra benches and two themed box seats rather than broad empty
    # balcony platforms. Leave center stage and all path goals clear.
    for side in (-1,1):
        x=side*16
        v.box(x-2,4,-21,x+2,15,-20,PURPLE)
        for yy in (5,10,15):v.box(x-2,yy,-20,x+2,yy,-19,GOLD)
        v.box(x-3,16,-21,x+3,17,-19,CUT)
        v.box(side*10-2,1,-7,side*10+2,1,-5,WOOD)
        v.set(side*10,2,-7,GOLD)
        v.box(side*19-1,15,16,side*19+1,15,18,WOOD)
        v.box(side*19-1,16,18,side*19+1,17,18,PURPLE)
        v.set(side*19,18,18,GOLD)
    for x in (-11,11):
        v.box(x-2,1,20,x+2,1,22,CUT)
        v.box(x-2,2,22,x+2,2,22,GOLD)
        v.set(x,3,22,LIGHT)
    # Rehearsal/rotunda passages and all previous stages remain walkable.
    v.box(-27,0,9,-23,0,14,CUT);v.box(-27,1,9,-23,6,14,AIR)
    v.box(23,0,10,27,0,14,CUT);v.box(23,1,10,27,6,14,AIR)
    supported_stair(v,-21,23,-21,-1,0,14,3,IVORY)
    # Rehearsal wing becomes a genuine two-storey music school: real
    # supported stair, furnished score-library balcony and lit niches.
    v.box(-46,10,2,-28,10,20,WOOD)
    v.box(-46,11,2,-28,17,20,AIR)
    supported_stair(v,-44,21,-44,9,0,10,3,IVORY)
    v.box(-45,10,7,-42,10,9,CUT);v.box(-45,11,7,-42,13,9,AIR)
    for x,z in ((-38,5),(-32,5),(-38,16),(-32,16)):
        v.box(x-2,11,z-1,x+2,11,z+1,WOOD);v.set(x,12,z,LANTERN)
    v.box(-41,11,3,-30,14,3,BOOK)
    for x in range(-43,-28,3):v.column(x,20,11,12,COLUMN);v.set(x,13,20,GOLD)
    for z in range(21,8,-1):
        y=round((21-z)*10/12)
        v.box(-45,y+1,z,-43,y+3,z,AIR)
    # Backstage prop studio now has a specific accessible second room
    # for instrument storage, not merely a vast empty basement.
    v.box(-24,-8,-16,-16,-8,-6,CUT)
    v.box(-17,-7,-13,-17,-5,-9,AIR)
    for x,z in ((-22,-14),(-21,-9)):
        v.box(x-1,-7,z-1,x+1,-5,z+1,BOOK);v.set(x,-4,z,LANTERN)
    v.box(-24,-7,-16,-23,-4,-7,PURPLE)
    # Decorative roof dormers and heraldic decorative visible spire bases
    # break the theatre's continuous roof planes without altering hall routes.
    for side in (-1,1):
        for z in (-17,10):
            x=side*17
            v.box(x-3,35,z-3,x+3,39,z+3,CUT)
            v.box(x-2,36,z-3,x+2,38,z-3,ICE)
            v.box(x-4,40,z-4,x+4,40,z+4,TEAL)
            v.box(x-3,41,z-3,x+3,41,z+3,IVORY)
    v.goal('lyric house entrance',0,1,40)
    v.goal('upper score school',-37,11,10)
    v.goal('backstage prop room',-20,-7,-11)
    v.goal('rehearsal guild wing',-37,1,11)
    v.goal('music salon rotunda',35,1,12)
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
    # A fully inhabited rotunda upper music salon, circular balcony and visible
    # carved arches; the lower hall retains open acoustical volume at its center.
    v.octagon(35,12,12,12,9,CUT,4)
    v.octagon(35,12,13,20,8,AIR)
    v.octagon(35,12,13,13,5,TEAL,4)
    supported_stair(v,39,20,39,6,0,12,3,IVORY)
    v.box(38,12,5,40,12,7,CUT);v.box(38,13,5,40,15,7,AIR)
    for x,z in ((30,8),(40,8),(30,17),(40,17)):
        v.box(x-1,13,z-1,x+1,13,z+1,WOOD)
        v.box(x-1,14,z+1,x+1,15,z+1,PURPLE)
        v.set(x,16,z+1,GOLD)
    for z in (4,20):
        v.box(34,13,z,36,16,z,BOOK);v.set(35,17,z,LANTERN)
    v.box(38,12,6,42,12,19,CUT);v.box(38,13,6,42,16,19,AIR)
    v.box(35,12,18,42,12,19,CUT);v.box(35,13,18,42,16,19,AIR)
    supported_stair(v,39,20,39,6,0,12,3,IVORY)
    v.goal('rotunda patrons upper music salon',35,13,19)
    # Backstage prop studio gains music instrument display stations and
    # a real costume textile workshop rather than an ornamental storage shell.
    v.box(18,-7,7,23,-7,8,WOOD);v.set(20,-6,7,LANTERN)
    v.box(18,-7,10,19,-4,14,BOOK)
    for z in (10,15):
        v.box(21,-7,z-1,23,-6,z+1,PURPLE)
        v.box(20,-5,z-1,23,-5,z+1,COPPER)
    v.box(17,-7,10,19,-5,13,AIR)
    v.goal('east costume restoration workshop',20,-7,12)
    # Deep carved glass relief on the rehearsal school's rear and rotunda.
    for x in (-44,-37,-30):
        for y in (6,13):
            v.box(x-3,y-1,-1,x+3,y-1,0,IVORY)
            for dx in (-3,3):pillar(v,x+dx,-1,y,y+4,COLUMN,TEAL)
            v.box(x-2,y+5,-2,x+2,y+5,0,GOLD)
            v.box(x-1,y,-1,x+1,y+3,-1,ICE)
    for k in range(8):
        a=k*math.tau/8;x=35+round(12*math.cos(a));z=12+round(12*math.sin(a))
        if x<28:continue
        for y in (7,20):
            v.box(x-2,y,z-2,x+2,y,z+2,CUT)
            v.box(x-1,y+1,z-1,x+1,y+1,z+1,GOLD)
    # Sculpted ceiling chandeliers in fully occupied auditorium; connected ceiling supports.
    for z in (-2,8,16):
        v.column(0,z,28,40,LOG)
        v.disk(0,z,27,27,3,GOLD,2)
        v.line((-3,27,z),(3,27,z),GOLD);v.line((0,27,z-3),(0,27,z+3),GOLD)
        for dx,dz in ((3,0),(-3,0),(0,3),(0,-3)):
            v.set(dx,26,z+dz,LANTERN);v.set(dx,27,z+dz,GOLD)
    for x,y,z in CHESTS:
        v.set(x,y-1,z,CUT);v.set(x,y,z,'chest')
    return v
