"""Eclipse Necropolis: a suspended funeral city, not a rescaled burial mound.
Four independent ceremonial precincts, vaulted halls and stacked playable floors.
Original geometry. All actor metadata is separate until native validation.
"""
from architecture import *
from architecture_study08 import supported_spiral

CHESTS={
    (-4,-10,7):("Buried Pilgrim's Offering",[(4,"gold_ingot",3),(13,"amethyst_shard",3),(22,"bread",5)]),
    (0,37,-61):("Regent's Sepulchre",[(3,"echo_shard",3),(11,"diamond",1),(22,"gold_ingot",5)]),
    (55,37,4):("Astronomer's Testament",[(4,"spyglass",1),(13,"book",4),(22,"amethyst_shard",5)]),
    (-58,37,5):("Lantern Keeper's Reliquary",[(3,"glow_berries",6),(12,"emerald",2),(21,"experience_bottle",2)]),
    (4,37,58):("Shadow Choir's Memorial",[(4,"ender_pearl",2),(13,"echo_shard",2),(22,"gold_ingot",4)]),
    (7,65,2):("Eclipse Crown",[(4,"ender_eye",1),(13,"diamond",2),(22,"amethyst_shard",6)]),
}
SPAWNERS={(-7,37,-55):"minecraft:skeleton",(0,-10,8):"minecraft:stray"}

def ring_roof(v,cx,cz,y0,r,roof,trim):
    """Curved closed ribbed dome with massive carved ribs, not a solid ball."""
    for dy in range(24):
        rr=max(1,round(r*((1-(dy/24)**1.5)**.70)))
        v.disk(cx,cz,y0+dy,y0+dy,rr,roof,max(0,rr-2))
        if dy%4==0:v.disk(cx,cz,y0+dy,y0+dy,rr+1,trim,max(0,rr-1))
        for k in range(10):
            a=k*math.tau/10;v.set(cx+round(rr*math.cos(a)),y0+dy,cz+round(rr*math.sin(a)),trim)
    finial(v,cx,cz,y0+24,GOLD)

def eclipse_necropolis():
    v=Voxels(radius=94,low=-13,high=110)
    # A narrow actual contact pedestal, then a waisted/layered elevated body.
    v.octagon(0,0,-5,0,13,SLATE);v.octagon(0,0,0,0,16,CUT)
    v.octagon(0,0,1,35,15,DARK,12)
    v.box(-5,1,-17,5,7,-12,AIR);v.box(-5,0,-24,5,0,-13,CUT)
    # Gate ribs and crenellated pedestal.
    for x in (-7,7):
        pillar(v,x,-16,1,12,COLUMN,TEAL);finial(v,x,-16,13,PURPLE)
    for y in range(2,35):
        rr=15+round(5*(math.sin(math.pi*y/35)**2))
        if y%5==0:v.octagon(0,0,y,y,rr,CUT,15)
        for k in range(12):
            a=k*math.tau/12;x=round(rr*math.cos(a));z=round(rr*math.sin(a))
            v.box(x-1,y,z-1,x+1,y,z+1,IVORY if y%4 else TEAL)
    # Tall tower windows, stained crystalline insets.
    for y in (8,19,29):
        for x,z in ((0,-15),(15,0),(0,15),(-15,0)):
            if x:v.box(x,y,z-2,x,y+5,z+2,ICE)
            else:v.box(x-2,y,z,x+2,y+5,z,PURPLE)
    # Three outward stepped cornice decks turn the central tower into a
    # tiered funerary keep. Each ring grows from the existing octagonal wall;
    # alternating merlons, narrow galleries, and carved ribs create real depth.
    for level,outer in ((7,19),(18,21),(28,19)):
        v.octagon(0,0,level,level,outer,CUT,15)
        v.octagon(0,0,level+1,level+1,outer-1,TEAL,outer-2)
        for k in range(16):
            a=k*math.tau/16
            x=round((outer-1)*math.cos(a));z=round((outer-1)*math.sin(a))
            v.set(x,level+2,z,IVORY if k%2 else GOLD)
            if k%2==0:
                v.column(x,z,level+2,level+4,COLUMN)
                v.set(x,level+5,z,LIGHT)
            # Deep-set triangular enamel tabs between projecting supports.
            bx=round((outer-2)*math.cos(a+math.pi/16));bz=round((outer-2)*math.sin(a+math.pi/16))
            v.set(bx,level+2,bz,PURPLE if k%4 else AMETHYST)
        for k in range(8):
            a=k*math.tau/8
            x=round(14*math.cos(a));z=round(14*math.sin(a))
            v.line((x,level+1,z),(round(x*1.25),level+5,round(z*1.25)),IVORY,1)
    # Main pedestal access and stairs. Real floors on all intended routes.
    v.box(-5,1,-17,5,7,-11,AIR);v.box(-4,0,-16,4,0,-9,CUT)
    v.box(-9,0,-9,9,0,9,CUT)
    v.octagon(0,0,35,35,23,SLATE);v.octagon(0,0,36,36,23,IVORY)
    v.octagon(0,0,36,36,21,CUT)
    v.box(-10,0,-9,-8,0,-7,CUT);v.box(-10,1,-9,-8,3,-7,AIR)
    ex,ez=supported_spiral(v,0,0,1,35,10)
    # Clear top stair before the promenade.
    v.box(ex-1,36,ez-1,ex+1,38,ez+1,AIR)
    v.set(ex,35,ez,STONE);v.set(ex+1,36,ez,CUT)
    v.box(ex+1,37,ez,ex+1,39,ez,AIR)
    # Four flying bridge decks. The supporting stone curves descend into the
    # pedestal rather than requiring terrain-wide foundations.
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        for t in range(17,45):
            xx,zz=dx*t,dz*t
            if dx:v.box(xx,34,zz-4,xx,36,zz+4,CUT)
            else:v.box(xx-4,34,zz,xx+4,36,zz,CUT)
            for s in (-1,1):
                px,pz=xx+s*dz*4,zz+s*dx*4
                v.set(px,37,pz,TEAL)
                if t%5==0:v.set(px,38,pz,LIGHT)
            p=(xx,round(10+25*((t-17)/27)**.62),zz)
            if t==17:prev=p
            v.line(prev,p,DARK,2);v.line((prev[0],prev[1]+1,prev[2]),(p[0],p[1]+1,p[2]),IVORY,1);prev=p
    # North wing: monumental high Gothic funerary cathedral.
    v.box(-18,34,-74,18,36,-42,SLATE)
    v.box(-17,37,-73,-15,56,-42,DARK);v.box(15,37,-73,17,56,-42,DARK)
    v.box(-17,37,-73,17,56,-71,DARK);v.box(-17,37,-44,17,56,-42,DARK)
    v.box(-5,37,-45,5,45,-41,AIR)
    for z in range(-69,-43,6):
        for x in (-17,17):
            pillar(v,x,z,37,57,COLUMN,CUT)
            for y in range(43,54):
                width=max(0,2-(y-43)//4)
                v.box(x,y,z-width,x,y,z+width,ICE)
        # interior tall arch ribs, with unobstructed nave.
        for x in range(-14,15):
            yy=57+round(10*(1-abs(x)/14)**.72)
            v.box(x,yy-1,z,x,yy+1,z,CUT)
        for x in (-13,13):
            v.column(x,z,37,55,COLUMN);v.set(x,56,z,LIGHT)
    for y in range(57,68):
        r=17-(y-57)
        v.box(-r,y,-74,-r+1,y,-42,TEAL)
        v.box(r-1,y,-74,r,y,-42,TEAL)
    v.box(-7,68,-74,7,68,-42,TEAL)
    v.box(-18,57,-73,18,57,-72,CUT)
    # Rear rosette and spires.
    for x in range(-8,9):
        for y in range(45,63):
            r2=x*x+(y-54)**2
            if 28<r2<=64:v.set(x,y,-74,IVORY)
            elif r2<=28:v.set(x,y,-74,PURPLE if (x+y)%3 else ICE)
    for x in (-17,17):
        for y in range(57,80):
            r=max(0,round(4*(1-(y-57)/23)**.8))
            v.box(x-r,y,-72-r,x+r,y,-72+r,IVORY if y%4 else TEAL)
        finial(v,x,-72,80,GOLD)
    v.box(-10,36,-64,10,36,-58,BLUE)
    # East wing: circular astronomical archive with radial reading alcoves.
    v.disk(53,0,34,36,19,CUT)
    v.disk(53,0,37,51,17,DARK,15)
    v.box(34,37,-4,40,44,4,AIR)
    for k in range(12):
        a=k*math.tau/12;x=53+round(17*math.cos(a));z=round(17*math.sin(a))
        if abs(a-math.pi)<.25:continue
        pillar(v,x,z,37,52,COLUMN,TEAL);v.set(x,53,z,LIGHT)
        if k%2:
            bx=53+round(13*math.cos(a));bz=round(13*math.sin(a))
            v.box(bx-1,37,bz-1,bx+1,41,bz+1,BOOK)
    ring_roof(v,53,0,52,18,TEAL,IVORY)
    mosaic(v,53,0,36,9,IVORY,PURPLE)
    # Four reading desks face the archive's azimuthal windows. Each is
    # low enough to preserve a two-wide circuit around the central atlas.
    for k in range(4):
        a=k*math.pi/2
        cx,cz=53+round(10*math.cos(a)),round(10*math.sin(a))
        v.box(cx-2,36,cz-1,cx+2,36,cz+1,TEAL)
        v.box(cx-1,37,cz-1,cx+1,37,cz+1,WOOD)
        v.set(cx,38,cz,CUT)
        bx,bz=53+round(14*math.cos(a)),round(14*math.sin(a))
        v.set(bx,37,bz,BOOK);v.set(bx,38,bz,AMETHYST)
        for side in (-1,1):
            tx,tz=round(-math.sin(a)),round(math.cos(a))
            sx,sz=cx+side*tx*2,cz+side*tz*2
            v.box(sx,36,sz,sx,37,sz,IVORY)
            v.set(sx,38,sz,PURPLE)
    v.set(53,37,0,GOLD)
    v.disk(53,0,37,37,3,CUT,2)
    # West wing: hanging memorial garden, stepped terraces and rootlike ribs.
    for y,r in ((28,8),(29,10),(30,12),(31,14),(32,16),(33,18),(34,21),(35,22),(36,22)):
        v.disk(-53,0,y,y,r,SLATE if y<35 else CUT)
    v.disk(-53,0,36,36,20,GARDEN);v.box(-72,36,-3,-34,36,3,CUT)
    v.box(-56,36,-19,-50,36,18,CUT)
    for x,z in ((-66,-10),(-66,10),(-43,-12),(-43,12)):
        v.column(x,z,37,47,LOG)
        for y,r in ((42,4),(43,5),(44,6),(45,5),(46,4),(47,2)):
            v.disk(x,z,y,y,r,LEAF2 if (x+y)%3 else LEAF)
        v.set(x,37,z,LOG)
    for k in range(12):
        a=k*math.tau/12;x=-53+round(21*math.cos(a));z=round(21*math.sin(a))
        if k==0:continue
        pillar(v,x,z,37,45,COLUMN,TEAL);finial(v,x,z,46,PURPLE)
        # Delicate suspended stone garlands around the terrace's underside.
        mid=(-53+round(15*math.cos(a)),18,round(15*math.sin(a)))
        v.line((x,33,z),mid,IVORY,1);v.line(mid,(-53,28,0),TEAL,1)
    # Four memorial alcoves interrupt the garden's stone circuit. Their
    # low carved benches and individual sapling plinths frame the existing
    # living canopy instead of filling the terrace with repeated towers.
    for k in range(4):
        a=math.pi/4+k*math.pi/2
        cx,cz=-53+round(12*math.cos(a)),round(12*math.sin(a))
        mosaic(v,cx,cz,36,3,SLATE,TEAL if k%2 else PURPLE)
        for side in (-1,1):
            tx,tz=round(-math.sin(a)),round(math.cos(a))
            x,z=cx+side*tx*3,cz+side*tz*3
            v.box(x-1,37,z-1,x+1,38,z+1,WOOD if k%2 else CUT)
            v.set(x,39,z,LIGHT if k%2 else AMETHYST)
        x,z=cx+round(2*math.cos(a)),cz+round(2*math.sin(a))
        v.box(x-1,37,z-1,x+1,39,z+1,IVORY)
        v.set(x,40,z,TEAL);v.set(x,41,z,PURPLE)
        v.set(x,42,z,LIGHT)
    # South wing: open octagonal amphitheatre and shadow choir.
    v.octagon(0,54,34,36,21,DARK)
    v.octagon(0,54,36,36,19,CUT)
    v.octagon(0,54,37,43,20,TEAL,18)
    v.box(-4,37,33,4,44,39,AIR)
    for k in range(12):
        a=k*math.tau/12;x=round(18*math.cos(a));z=54+round(18*math.sin(a))
        if z<39 and abs(x)<7:continue
        pillar(v,x,z,37,56,COLUMN,CUT);v.set(x,57,z,LIGHT)
    for y,r in ((45,20),(46,20),(47,19),(48,18),(49,17)):
        v.octagon(0,54,y,y,r,IVORY,max(2,r-2))
    v.octagon(0,54,36,36,10,SLATE)
    mosaic(v,0,54,36,8,IVORY,TEAL)
    # Central upper mausoleum, crown of six impossibly slender petal-like
    # curved ribs. Lower shell is walkable with an upper memorial terrace.
    v.octagon(0,0,37,64,15,TEAL,12)
    for x,z in ((0,-15),(15,0),(0,15),(-15,0)):
        v.box(x-3,37,z-3,x+3,44,z+3,AIR)
    for y in (46,55):
        v.octagon(0,0,y,y,16,IVORY,14)
    v.octagon(0,0,64,64,17,SLATE)
    v.box(-10,36,-9,-8,36,-7,CUT);v.box(-10,37,-9,-8,39,-7,AIR)
    for k in range(8):
        a=k*math.tau/8
        prev=(round(15*math.cos(a)),60,round(15*math.sin(a)))
        for y in range(61,101):
            t=(y-60)/40;r=15+round(15*math.sin(math.pi*t))-round(10*t)
            p=(round(r*math.cos(a)),y,round(r*math.sin(a)))
            v.line(prev,p,COLUMN,1)
            if y%5==0:v.set(p[0],y+1,p[2],LIGHT)
            prev=p
    v.disk(0,0,65,65,6,GOLD,4)
    for y in range(66,96):
        r=max(1,round(6*(1-(y-66)/30)**.6))
        v.disk(0,0,y,y,r,PURPLE,max(0,r-1))
        if y%5==0:v.disk(0,0,y,y,r+1,GOLD,max(0,r-1))
    v.disk(0,0,96,98,2,AMETHYST);v.set(0,99,0,LIGHT)
    # Flying buttresses, ribbed roof and profiled rosette gables: the north
    # precinct reads as a monumental gothic edifice, not a barn with towers.
    for z in (-68,-60,-52):
        for side in (-1,1):
            x=side*20
            v.box(x-2,34,z-2,x+2,37,z+2,SLATE)
            pillar(v,x,z,37,48,COLUMN,TEAL)
            for y in range(48,58):
                xx=side*round(20-5*((y-48)/9)**.66)
                v.box(xx-1,y,z-1,xx+1,y,z+1,IVORY)
                v.set(xx+side*2,y,z,TEAL)
            finial(v,x,z,49,PURPLE)
    for z in (-72,-66,-60,-54,-48,-42):
        for dy in range(11):
            rr=17-dy
            for side in (-1,1):
                v.box(side*rr,57+dy,z-1,side*rr,57+dy,z+1,IVORY)
                if dy%4==0:v.set(side*rr,58+dy,z,GOLD)
        v.box(-7,69,z-1,7,69,z+1,CUT)
    for z in (-70,-62,-54,-46):
        for side in (-1,1):
            x=side*8
            for y in range(68,76):
                rr=max(0,round(2*(1-(y-68)/8)))
                v.box(x-rr,y,z-rr,x+rr,y,z+rr,CUT if y%3 else TEAL)
            finial(v,x,z,76,LIGHT)
    # East archive exterior flying ribs and hanging crystal lanterns.
    for k in range(12):
        a=k*math.tau/12
        if k==6:continue
        x=53+round(18*math.cos(a));z=round(18*math.sin(a))
        for y in range(38,51):
            px=53+round((18+2*math.sin(math.pi*(y-38)/12))*math.cos(a))
            pz=round((18+2*math.sin(math.pi*(y-38)/12))*math.sin(a))
            v.box(px-1,y,pz-1,px+1,y,pz+1,IVORY)
        v.set(x,51,z,LIGHT);v.set(x,37,z,CUT)
    # Sky garden hangs from narrow buttresses, with terrace pergolas and
    # individual memorial sculptures rather than a repeating tree field.
    for x,z in ((-65,-13),(-65,13),(-42,-13),(-42,13)):
        for y in range(29,35):
            r=1+(34-y)//3;v.disk(x,z,y,y,r,TEAL)
        v.set(x,28,z,LIGHT)
        for y in (37,38):v.disk(x,z,y,y,2,LEAF2,1)
    for z in (-13,13):
        for x in (-61,-57,-49,-45):
            pillar(v,x,z,37,44,COLUMN,TEAL)
        v.box(-61,45,z,-45,45,z,IVORY)
        for x in (-61,-57,-49,-45):v.set(x,46,z,LIGHT)
        for x in range(-60,-45,2):v.set(x,45,z+1,LEAF2)
    # Lower hanging prismatic tendrils, tied to the underbody.
    for k in (1,3,5,7,9,11):
        a=k*math.tau/12;x=-53+round(18*math.cos(a));z=round(18*math.sin(a))
        for y in range(22,31):
            v.column(x,z,y,y,AMETHYST if y%3 else LIGHT)
        v.line((x,30,z),(-53+round(16*math.cos(a)),34,round(16*math.sin(a))),IVORY,1)
    # Choir: height-graded crescent seating and side wings, with monumental
    # swept bronze-white arches framing the stage but keeping the nave clear.
    for i,(r,y) in enumerate(((15,37),(16,38),(17,39))):
        for x in range(-r,r+1):
            for z in range(54,54+r+1):
                rr=x*x+(z-54)**2
                if (r-1)**2<=rr<=r*r and abs(x)>4:v.column(x,z,37,y,IVORY if i%2 else TEAL)
    for s in (-1,1):
        for z in (44,64):
            pillar(v,s*20,z,37,50,COLUMN,TEAL)
            prev=(s*20,50,z)
            for y in range(51,71):
                t=(y-50)/20;point=(s*round(20-12*t+3*math.sin(math.pi*t)),y,z)
                v.line(prev,point,IVORY,1)
                if y%4==0:v.set(point[0],y+1,z,LIGHT)
                prev=point
            finial(v,prev[0],z,71,GOLD)
    # Four overhead ceremonial arches merge the outer precincts with the
    # central crown. Different end elevations preserve their distinct silhouettes.
    for dx,dz,target,end_y in ((0,-1,50,68),(1,0,48,69),(-1,0,42,45),(0,1,44,55)):
        prev=None
        for t in range(17,target+1):
            ratio=(t-17)/(target-17);yy=round(66*(1-ratio)+end_y*ratio+13*math.sin(math.pi*ratio))
            p=(dx*t,yy,dz*t)
            if prev:
                v.line(prev,p,IVORY,1)
                if t%4==0:v.set(p[0],p[1]-1,p[2],TEAL)
            prev=p
        # The arch attaches to actual masonry at both ends, rather than hanging
        # disconnected from the crown or the outer precinct.
        v.column(dx*17,dz*17,60,66,IVORY)
        v.column(dx*target,dz*target,min(end_y,36),end_y,IVORY)
    # A concealed reliquary below the entry pedestal. The spur turns behind
    # a screen of false memorial pillars before descending into an actual
    # roofed crypt. Stairs, accessible reward, and guardian are real block IO.
    v.box(-10,-12,-6,10,-5,11,SLATE)
    v.box(-9,-10,-5,9,-6,10,AIR)
    v.box(-9,-11,-5,9,-11,10,CUT)
    for x in (-7,7):
        for z in (-2,3,9):pillar(v,x,z,-10,-6,COLUMN,TEAL)
    v.box(-8,-11,5,-2,-11,9,BLUE)
    # Descending spur guarded by an occluding stone screen, not visible from
    # the main gate. It meets the crypt floor exactly on the lower tread.
    v.box(5,1,-7,8,4,-6,DARK)
    v.box(6,1,-8,8,3,-8,AIR)
    stair(v,7,-4,7,7,0,-11,3,CUT)
    v.box(6,-11,5,8,-10,5,CUT)
    v.box(5,-11,7,8,-11,9,CUT)
    v.box(5,-10,7,8,-7,9,AIR)
    v.box(4,-11,7,5,-11,9,CUT)
    v.box(4,-10,7,5,-7,9,AIR)
    # Regency funerary chapel: paired deep recessed shrine bays built
    # inside the northern cathedral, with altar, low benches, carved frames.
    # Preserve the nave, regent chest and guardian clearances.
    for side in (-1,1):
        cx=side*12
        v.box(cx-2,36,-66,cx+2,36,-60,PURPLE)
        v.box(cx-2,37,-66,cx+2,38,-65,CUT)
        v.box(cx-1,39,-66,cx+1,41,-65,AMETHYST)
        for z in (-68,-60):
            pillar(v,cx,z,37,48,COLUMN,GOLD)
            v.set(cx,49,z,LIGHT)
        v.box(cx-2,48,-68,cx+2,48,-60,IVORY)
        for z in (-65,-63):
            v.box(cx-1,37,z,cx+1,37,z,WOOD)
    # Archive instrument niches: physical star charts, low writing desk,
    # and stepped shelf alcoves, not identical empty colored chambers.
    for z in (-9,9):
        v.box(63,37,z-2,66,37,z+2,WOOD)
        v.box(65,38,z-1,65,41,z+1,BOOK)
        v.set(64,38,z,GOLD if z<0 else AMETHYST)
        v.box(66,42,z-2,67,42,z+2,CUT)
        v.box(66,38,z-2,67,41,z-2,COLUMN)
        v.box(66,38,z+2,67,41,z+2,COLUMN)
    # Protect the access core from the curved crown ribs.
    e2x,e2z=supported_spiral(v,0,0,37,64,10);v.set(e2x,64,e2z,STONE)
    # Entry and playable routes. Chests in actual accessible rooms.
    for goal,x,y,z in [('pilgrim entry',0,1,-20),('lower vault',0,1,5),('crypt descent',7,1,-4),('hidden reliquary',4,-10,7),('first spiral',ex,36,ez),('processional terrace',0,37,-18),('north nave',0,37,-56),('east archive',49,37,-3),('west gardens',-48,37,0),('south choir',0,37,54),('upper crown',e2x,65,e2z)]:
        v.goal(goal,x,y,z)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y,z,"chest")
        v.goal(name+' approach',x,y,z-1)
    for x,y,z in SPAWNERS:v.set(x,y,z,"mob_spawner")
    return v
