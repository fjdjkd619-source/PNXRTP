"""Obsidian Crown — fortress of the shattered volcano.
A monumental black-stone mountain stronghold, built around a crown-shaped
open arena, carved vaults below, three fortified summits and two vast exposed
bridges. The six treasure rooms and sentinels are real Bedrock actor intents.
The model is not a boss plugin: encounters/terrain still require acceptance.
"""
from architecture import *
from architecture_study03 import supported_stair
from architecture_study08 import supported_spiral

BLACK='blackstone'; POLISHED='polished_blackstone'; BRICKS='polished_blackstone_bricks'; GILDED='gilded_blackstone'; RAW='basalt'; MAGMA='magma'; ORANGE='orange_stained_glass'; RED='red_stained_glass'; LAVA='lava'; COPPER_D='weathered_cut_copper'; BONE='bone_block'; CRY='amethyst_block'
CHESTS={
    (-9,-14,8):('Cinderbound Ossuary',[(4,'iron_sword',1),(13,'bone',9),(22,'echo_shard',2)]),
    (7,-14,-19):('Archive of Sealed Oaths',[(3,'book',1),(12,'paper',8),(21,'emerald',3)]),
    (73,33,-7):('Ember Forge Commission',[(4,'diamond_pickaxe',1),(13,'gold_ingot',3),(22,'coal',8)]),
    (-72,41,3):('Keeper of the Black Archive',[(3,'crossbow',1),(12,'arrow',12),(21,'amethyst_shard',5)]),
    (11,40,-69):('Crownward Relics',[(4,'golden_helmet',1),(13,'blaze_rod',3),(22,'ender_pearl',2)]),
    (0,86,-66):('The Shattered Crown',[(4,'diamond_sword',1),(13,'netherite_scrap',1),(22,'echo_shard',4)]),
}
SPAWNERS={(-5,-1,0):'minecraft:wither_skeleton',(-8,-14,-8):'minecraft:skeleton',(71,20,-7):'minecraft:blaze',(-71,28,7):'minecraft:stray'}


def crag(v,cx,cz,base,top,r0,r1,phase):
    """Layered tapered basalt geological mass with irregular facets and veins.
    Predetermined outlines: not a cloned tower or randomly painted shell."""
    for y in range(base,top+1):
        t=(y-base)/max(1,top-base);r=round(r0+(r1-r0)*(t**.63));r=max(4,r)
        offx=round(3*math.sin(phase+t*2));offz=round(2*math.cos(phase+t*2));
        v.octagon(cx+offx,cz+offz,y,y,r,RAW if y%5<3 else BLACK)
        # Distinct fault-line ribs through strata; physically joined to the mass.
        for k in range(6):
            a=k*math.tau/6+phase*.28;dx=round((r-1)*math.cos(a));dz=round((r-1)*math.sin(a))
            v.box(cx+offx+dx-1,y,cz+offz+dz-1,cx+offx+dx+1,y,cz+offz+dz+1,SLATE if k%3 else GILDED)
    v.octagon(cx,cz,top,top,r1+1,POLISHED)
    v.octagon(cx,cz,top,top,r1-1,BRICKS)


def spine(v,axis,a,b,y0,y1,width=7):
    """Rising high bridge, stepped road, vaulted dark arch and cast-metal rail.
    Every walkway is physically supported by its adjacent bridge sections."""
    lo,hi=sorted((a,b));span=hi-lo
    for t in range(lo,hi+1):
        h=round(y0+(y1-y0)*(t-a)/(b-a));u=(t-lo)/span
        low=h-3-round(10*math.sin(u*math.pi));along_x=axis=='x'
        if along_x:
            v.box(t,h-3,-width//2,t,h,width//2,BRICKS); v.box(t,h,-2,t,h,2,DARK);v.box(t,low,-1,t,h-3,1,BLACK)
            v.box(t,h+1,-2,t,h+3,2,AIR)
        else:
            v.box(-width//2,h-3,t,width//2,h,t,BRICKS);v.box(-2,h,t,2,h,t,DARK);v.box(-1,low,t,1,h-3,t,BLACK)
            v.box(-2,h+1,t,2,h+3,t,AIR)
        for side in (-1,1):
            x,z=(t,side*(width//2)) if along_x else (side*(width//2),t)
            v.set(x,h+1,z,POLISHED)
            if t%5==0: v.set(x,h+2,z,GILDED);v.set(x,h+3,z,LIGHT)
        if t%6==0:
            if along_x:v.box(t,low,-3,t,h-2,3,DARK)
            else:v.box(-3,low,t,3,h-2,t,DARK)


def buttress(v,cx,cz,y0,y1,root_r):
    """Massive forked crown spines taper into a real pointed crown silhouette."""
    distance=math.hypot(cx,cz);dx=cx/max(1,distance);dz=cz/max(1,distance)
    for y in range(y0,y1+1):
        t=(y-y0)/max(1,y1-y0);x=cx+round(9*t**1.5*dx);z=cz+round(9*t**1.5*dz);r=max(1,round(root_r*(1-t)**.7))
        v.octagon(x,z,y,y,r,BRICKS if y%6 else POLISHED)
        if r>=3:
            for i in (-1,1):
                px=x+round((r-1)*dz*i);pz=z+round((r-1)*dx*i);v.set(px,y,pz,GILDED)
        if y%8==0:v.octagon(x,z,y,y,r+1,DARK,max(0,r-1))
    v.set(x,y1+1,z,CRY);v.set(x,y1+2,z,LIGHT)


def tall_keep(v,cx,cz,base,wall_top,r,roof_top,entry='south'):
    """Gothic asymmetric watchtower with a real internal supported stair,
    slit windows, heavy carved cornices, castellated upper gallery, needle."""
    v.octagon(cx,cz,base,wall_top,r,BRICKS,max(1,r-2));v.octagon(cx,cz,base+1,wall_top-1,r-3,AIR)
    for y in range(base,wall_top+1,11):
        v.octagon(cx,cz,y,y,r+1,DARK,r-1)
        for k in range(8):
            a=k*math.tau/8;x=cx+round((r-1)*math.cos(a));z=cz+round((r-1)*math.sin(a));v.column(x,z,y,min(wall_top,y+7),POLISHED)
    for side in (-1,1):
        for y in range(base+6,wall_top-5,13):
            v.box(cx-1,y,cz+side*(r-1),cx+1,y+5,cz+side*r,RED)
            v.box(cx+side*(r-1),y,cz-1,cx+side*r,y+5,cz+1,ORANGE)
    v.octagon(cx,cz,base,base,r,SLATE);v.octagon(cx,cz,wall_top,wall_top,r+1,DARK)
    # Broad accessible gallery at the tower top, connected through a supported spiral.
    sx,sz=supported_spiral(v,cx,cz,base+1,wall_top,r-4)
    v.box(sx,wall_top+1,sz,sx,wall_top+3,sz,AIR)
    for side in (-1,1):
        if entry in ('north','south'):
            z=cz+(r if entry=='south' else -r);v.box(cx-2,base+1,z-2,cx+2,base+5,z+2,AIR)
        else:
            x=cx+(r if entry=='east' else -r);v.box(x-2,base+1,cz-2,x+2,base+5,cz+2,AIR)
    for x,z in circle_points(cx,cz,r)[::4]:
        v.box(x-1,wall_top+1,z-1,x+1,wall_top+2,z+1,POLISHED);v.set(x,wall_top+3,z,GILDED)
    # Upper needle rests on four solid piers, leaving gallery open beneath.
    for x,z in ((cx-r+3,cz),(cx+r-3,cz),(cx,cz-r+3),(cx,cz+r-3)):
        pillar(v,x,z,wall_top+1,wall_top+7,POLISHED,DARK)
    v.octagon(cx,cz,wall_top+7,wall_top+7,r-2,DARK)
    for y in range(wall_top+8,roof_top+1):
        t=(y-wall_top-8)/max(1,roof_top-wall_top-8);rr=max(1,round((r-2)*(1-t)**.76))
        v.octagon(cx,cz,y,y,rr,BLACK if y%5 else GILDED,max(0,rr-2))
    v.column(cx,cz,roof_top,roof_top+3,GILDED);v.set(cx,roof_top+4,cz,LIGHT)
    v.goal(f'watchtower {cx},{cz} roof gallery',sx,wall_top+1,sz)


def obsidian_crown():
    v=Voxels(radius=110,low=-20,high=139)
    # Entrance, four connected volcanic masses. Central foundation supports
    # actual hidden vaults and the upper ring, not an arbitrary solid platform.
    crag(v,0,0,-18,22,17,34,.2)
    crag(v,70,0,-2,32,12,22,1.9)
    crag(v,-70,0,-2,40,11,22,3.8)
    crag(v,0,-64,-2,39,13,28,5.1)
    # Basal bridge ribs: building masses remain connected even without terrain.
    spine(v,'x',31,52,22,32);spine(v,'x',-31,-52,22,40)
    # North bridge distributes the rise across a 23-block corridor.
    spine(v,'z',-25,-48,22,39)
    # Approach: stepped stone bridge up from genuine ground entrance.
    v.box(-5,-2,85,5,0,93,BRICKS); v.box(-3,0,85,3,0,93,DARK)
    spine(v,'z',88,30,0,22,width=9);v.goal('outer gate approach',0,1,90)
    # monumental jaw/gate, black pillars and bone teeth, two sweep horns and eyes.
    gate_z=57;floor=round(22*(88-gate_z)/58)
    for side in (-1,1):
        for x in range(side*16-4,side*16+5):
            v.box(x,floor-7,gate_z-5,x,floor+21,gate_z+5,BRICKS)
        v.box(side*16-6,floor-1,gate_z-7,side*16+6,floor+2,gate_z+7,DARK)
        v.box(side*16-6,floor+17,gate_z-7,side*16+6,floor+19,gate_z+7,GILDED)
        v.box(side*16-3,floor+20,gate_z-4,side*16+3,floor+26,gate_z+4,BLACK)
        v.line((side*16,floor+25,gate_z),(side*28,floor+42,gate_z-3),BLACK,2)
        v.line((side*28,floor+42,gate_z-3),(side*34,floor+47,gate_z-8),GILDED,1)
        v.box(side*13-3,floor+16,gate_z+6,side*13+3,floor+19,gate_z+6,RED)
        v.box(side*13-2,floor+17,gate_z+7,side*13+2,floor+18,gate_z+7,LIGHT)
    # support of the two gate pillars extends onto bridge understructure.
    v.box(-17,floor-7,gate_z-3,17,floor-2,gate_z+3,BLACK)
    arch(v,0,floor+1,gate_z,11,24,4,BRICKS,GILDED)
    for x in (-7,-4,4,7):
        v.box(x,floor+13,gate_z+5,x,floor+16,gate_z+5,BONE)
        # Teeth hang from a continuous sculpted jaw bar, not isolated blocks.
        v.box(x,floor+17,gate_z+3,x,floor+17,gate_z+5,BRICKS)
    v.box(-11,floor+17,gate_z+4,11,floor+17,gate_z+4,BRICKS)
    v.goal('dragon gate inner arch',0,floor+1,gate_z)
    # Crown ring: cracked mosaic, heated channels with real contained lava.
    v.disk(0,0,21,22,34,SLATE);v.disk(0,0,22,22,23,DARK)
    for x,z in circle_points(0,0,25):
        v.set(x,22,z,GILDED)
    for x,z in circle_points(0,0,33):v.set(x,22,z,POLISHED)
    # Four small lava basins fully bounded by masonry (rather than a leaking moat).
    for cx,cz in ((-19,-19),(19,-19),(-19,19),(19,19)):
        v.disk(cx,cz,20,20,6,BRICKS);v.disk(cx,cz,21,22,6,POLISHED)
        v.disk(cx,cz,21,21,4,LAVA);v.disk(cx,cz,22,22,4,AIR)
        for x,z in circle_points(cx,cz,6)[::8]:v.set(x,23,z,GILDED)
    mosaic(v,0,0,22,12,SLATE,GILDED)
    for side in (-1,1):
        for y in (22,23,24):v.box(side*7-1,y,-1,side*7+1,y,1,POLISHED)
        v.box(side*7-2,25,-2,side*7+2,25,2,GILDED)
    # Jagged crown buttresses, connected supporting outer walking ring.
    for k in range(10):
        a=(k+.5)*math.tau/10;cx=round(31*math.cos(a));cz=round(31*math.sin(a));
        # Leave four approach/bridge apertures clear.
        if abs(cx)<7 or abs(cz)<7:continue
        buttress(v,cx,cz,21,78+(k%3)*7,5)
        v.box(cx-3,23,cz-3,cx+3,25,cz+3,POLISHED)
    # Great web of vaulted gothic ribs between crown pillars. The ring is a distinct
    # high silhouette; no decorative floating pixels.
    ring=[(round(37*math.cos(k*math.tau/10+math.tau/20)),round(37*math.sin(k*math.tau/10+math.tau/20))) for k in range(10)]
    for (ax,az),(bx,bz) in zip(ring,ring[1:]+ring[:1]):
        for j in range(33):
            t=j/32;x=round(ax+(bx-ax)*t);z=round(az+(bz-az)*t);y=54+round(9*math.sin(t*math.pi));v.box(x-1,y-1,z-1,x+1,y+1,z+1,POLISHED)
            v.set(x,y+2,z,GILDED)
    # Connect ribs at the bearing points to the solid spines, including arch ends.
    for x,z in ring:
        px=round(x*31/37);pz=round(z*31/37);v.line((px,53,pz),(x,54,z),BRICKS,2)
    v.goal('arena entrance',0,23,28);v.goal('central duel circle',0,23,9);v.goal('southwest heated gallery',-12,23,13);v.goal('northwest heated gallery',-12,23,-12)
    # Crypt under the arena: three galleries and rooms, with a deliberate turn and
    # staircase from an exposed alcove. Authored air removes buried rock.
    v.box(-15,-17,-25,15,-15,15,BRICKS);v.box(-15,-14,-25,15,-8,15,BLACK)
    for x0,x1,z0,z1 in ((-13,-3,-23,13),(3,13,-23,13),(-2,2,-23,13)):
        v.box(x0,-14,z0,x1,-9,z1,AIR)
    v.box(-15,-8,-25,15,-8,15,BRICKS)
    for z in (-22,-10,2,12):
        v.box(-14,-14,z,-11,-10,z+1,POLISHED);v.box(11,-14,z,14,-10,z+1,POLISHED)
        v.set(-10,-13,z,LIGHT);v.set(10,-13,z,LIGHT)
    for x in (-8,8):
        for z in (-18,5):v.box(x-2,-15,z-2,x+2,-15,z+2,GILDED)
    # Descend a long switchback inside the mountain, two broad stretches.
    # Create solid two-course stair treads and explicitly clear headroom.
    supported_stair(v,5,24,5,-12,22,-14,5,BRICKS)
    v.box(3,-13,-23,7,-11,-12,AIR)
    v.goal('crypt stair mouth',5,23,24);v.goal('crypt lower landing',5,-13,-12);v.goal('ossuary side chamber',-10,-14,8);v.goal('archive hidden chamber',7,-14,-18)
    # East fortress: forge with huge ribbed chimney, balcony, cavern floor and loot.
    v.octagon(70,0,32,32,22,DARK);v.octagon(70,0,33,45,20,BRICKS,18);v.octagon(70,0,33,44,17,AIR)
    v.box(48,33,-4,54,38,4,AIR)
    for z in range(-14,15,7):
        for x in (55,85):pillar(v,x,z,33,48,POLISHED,GILDED)
    for y in range(45,65):
        r=max(3,round(19*(1-(y-45)/20)**.7));v.octagon(70,0,y,y,r,BLACK,r-2 if r>2 else 0)
        if y%5==0:v.octagon(70,0,y,y,r+1,GILDED,max(0,r-1))
    v.octagon(70,0,45,45,8,AIR)
    # Real workshop crucible under open chimney, no leaked lava.
    v.disk(70,0,30,30,4,BRICKS);v.disk(70,0,31,32,4,POLISHED);v.disk(70,0,31,31,2,LAVA);v.disk(70,0,32,32,2,AIR)
    for x,z in ((61,-9),(79,9),(79,-9)):
        v.box(x-2,33,z-2,x+2,33,z+2,GILDED);v.box(x-1,34,z-1,x+1,35,z+1,BLACK)
    for x,z in ((63,11),(77,11),(63,-11),(77,-11)):
        v.set(x,33,z,GILDED);v.set(x,34,z,LIGHT)
    v.goal('forge bridge entry',52,33,0);v.goal('forge anvil gallery',73,33,-6);v.goal('forge lower workshop',62,33,-4)
    # West fortress: high archive tower and prison terraces facing the crown.
    v.octagon(-70,0,40,40,22,DARK);v.box(-52,41,-4,-48,46,4,AIR)
    v.box(-86,41,-15,-54,54,15,BRICKS);v.box(-84,41,-13,-56,53,13,AIR)
    v.box(-56,41,-3,-52,47,3,AIR)
    for z in range(-11,12,5):
        v.box(-84,41,z,-82,47,z+1,BOOK);v.box(-58,41,z,-56,46,z+1,BOOK)
    for x in (-82,-75,-68,-61):
        v.column(x,-14,41,53,POLISHED);v.column(x,14,41,53,POLISHED)
        v.box(x-1,45,-15,x+1,50,-15,ORANGE);v.box(x-1,45,15,x+1,50,15,RED)
    for y in range(54,73):
        inset=round((y-54)*.6);v.box(-86+inset,y,-15+inset,-54-inset,y,15-inset,BLACK)
        if y%4==0:v.box(-86+inset,y,-15+inset,-54-inset,y,-14+inset,GILDED)
    # Separate spire beside the archive; connects via an open courtyard.
    tall_keep(v,-70,-18,40,77,8,105,'south')
    v.box(-75,41,-18,-65,45,-14,AIR);v.goal('archive bridge entry',-52,41,0);v.goal('archive prison hall',-72,41,2)
    # Northern summit: royal throne and cathedral with two diverging tall towers.
    v.octagon(0,-64,39,39,28,SLATE);v.box(-14,40,-82,14,65,-46,BRICKS);v.box(-12,40,-80,12,64,-48,AIR)
    v.box(-4,40,-47,4,47,-44,AIR)
    for z in (-78,-69,-60,-51):
        for x in (-11,11):pillar(v,x,z,40,64,POLISHED,GILDED)
        v.box(-14,47,z-2,-14,57,z+2,RED);v.box(14,47,z-2,14,57,z+2,ORANGE)
    arch(v,0,40,-47,5,19,2,BRICKS,GILDED)
    # Shattered-thorn portal: layered blackstone archivolts frame, but never
    # occupy, the eight-wide walk-through. Broken crown points flare asymmetrically.
    for side in (-1,1):
        x=side*6
        v.box(x,40,-50,x+side*2,43,-44,BRICKS)
        v.box(x,44,-50,x+side*2,54,-44,POLISHED)
        v.box(x-side,45,-51,x+side,47,-43,DARK)
        v.box(x-side,51,-51,x+side,53,-43,GILDED)
        v.box(x,55,-50,x+side*2,58,-44,BLACK)
        v.line((x+side,56,-47),(side*10,62,-47),BRICKS,2)
        v.line((side*10,62,-47),(side*12,68,-49),GILDED,1)
        v.box(side*10,45,-49,side*10,52,-45,ORANGE if side>0 else RED)
        v.box(side*9,47,-50,side*9,50,-44,POLISHED)
        for y in (43,55):
            v.box(side*5,y,-51,side*7,y,-43,DARK)
        v.box(side*7,58,-50,side*11,59,-44,POLISHED)
    # Crown keystone has a recessed garnet eye, nested in a stepped stone boss.
    v.box(-4,58,-50,4,60,-44,BRICKS)
    v.box(-2,61,-49,2,63,-45,GILDED)
    v.box(-1,64,-48,1,66,-46,CRY)
    v.box(0,67,-47,0,68,-47,LIGHT)
    # Black ribbed pointed vaulted roof, four through-arches and golden crest.
    for y in range(65,82):
        half=max(1,round(15*(1-(y-65)/17)));v.box(-half,y,-82,-half+1,y,-46,BLACK);v.box(half-1,y,-82,half,y,-46,BLACK)
        for z in (-81,-75,-69,-63,-57,-51,-47):v.box(-half,y,z,half,y,z,BRICKS)
    v.box(-1,82,-82,1,82,-46,GILDED)
    for z in (-80,-72,-64,-56,-48):v.column(0,z,83,86,GILDED);v.set(0,87,z,LIGHT)
    # Throne steps at back; second-level treasury gallery above west wing.
    for k in range(5):v.box(-4+k//2,40+k,-78+k,4-k//2,40+k,-76+k,GILDED if k%2 else POLISHED)
    v.box(-3,39,-79,3,49,-78,BRICKS);v.box(-2,47,-79,2,51,-79,GILDED)
    v.goal('throne cathedral entrance',0,40,-52);v.goal('throne floor',0,40,-73);v.goal('royal relic nave',9,40,-69)
    tall_keep(v,-20,-64,39,85,9,119,'east');tall_keep(v,20,-64,39,86,9,131,'west')
    # High bridges from the two actual roof galleries to a hidden royal vault.
    # Use broad connecting platforms at gallery heights, clear walking access.
    v.box(-20,85,-69,20,85,-59,POLISHED);v.box(-18,86,-68,18,89,-60,AIR)
    v.box(-6,86,-70,6,92,-58,BRICKS);v.box(-4,86,-68,4,91,-60,AIR);v.box(-2,86,-70,2,89,-68,AIR)
    v.box(-2,86,-60,2,89,-58,AIR)
    for x in (-5,5):v.box(x,89,-69,x,91,-59,RED)
    v.goal('high crown treasury',0,86,-65)
    # The central magical focus is a suspended, faceted obsidian/amber heart.
    # Four load-bearing curved arms join the crown to its cage; the luminous
    # crystal is a three-dimensional architectural element, not a flat icon.
    cy=63;r=14
    for y in range(cy-r,cy+r+1):
        rr=max(1, round(math.sqrt(max(0,r*r-(y-cy)**2))))
        v.disk(0,0,y,y,rr,CRY if (y-cy)%4 else PURPLE,max(0,rr-2))
        if abs(y-cy)<=9:v.disk(0,0,y,y,max(1,rr-4),LIGHT,0)
        if (y-cy)%5==0:v.disk(0,0,y,y,rr+1,GILDED,rr)
    # Latitudinal orb frame and two crossed great-circle rings in gold and black.
    for k in range(144):
        a=k*math.tau/144;x=round(15*math.cos(a));h=cy+round(15*math.sin(a))
        v.box(x-1,h,-1,x+1,h,1,GILDED)
        v.box(-1,h,x-1,1,h,x+1,GILDED)
        z=round(15*math.sin(a));v.box(x-1,cy,z-1,x+1,cy,z+1,POLISHED)
    # Tangential ornate suspensions connect at four crown buttresses, plus
    # smaller jewel glows. This leaves the actual player arena unobstructed.
    for k in (0,2,5,7):
        a=(k+.5)*math.tau/10;cx=round(31*math.cos(a));cz=round(31*math.sin(a))
        if abs(cx)<7 or abs(cz)<7:continue
        ex=round(10*math.cos(a));ez=round(10*math.sin(a))
        v.line((cx,48,cz),(round(21*math.cos(a)),55,round(21*math.sin(a))),BRICKS,2)
        v.line((round(21*math.cos(a)),55,round(21*math.sin(a))),(ex,63,ez),GILDED,1)
        for i in range(3):
            t=(i+1)/4;x=round(cx+(ex-cx)*t);z=round(cz+(ez-cz)*t);y=round(48+15*t)
            v.box(x-1,y,z-1,x+1,y,z+1,POLISHED);v.set(x,y+1,z,LIGHT)
    # Final arterial interfaces: clear the overlapping assembly seams only.
    # Deck-to-dais transition is one block per step, despite the circular slab.
    supported_stair(v,0,88,0,30,0,22,5,DARK)
    spine(v,'x',31,52,22,32);spine(v,'x',-31,-52,22,40);spine(v,'z',-25,-48,22,39)
    # Secure the landing from the west bridge and north cathedral.
    v.box(-56,41,-2,-52,44,2,AIR);v.box(-56,40,-2,-52,40,2,DARK)
    v.box(-2,40,-52,2,43,-48,AIR);v.box(-2,39,-52,2,39,-48,DARK)
    # Reopen actual roof spiral treads after all ornamental cornices/pillars.
    for cx,cz,b,t,r in ((-70,-18,40,77,8),(-20,-64,39,85,9),(20,-64,39,86,9)):
        sx,sz=supported_spiral(v,cx,cz,b+1,t,r-4)
        v.box(sx,t+1,sz,sx,t+3,sz,AIR)
    # Both roof landings join the hidden chamber via solid gallery walkway.
    v.box(-20,85,-69,20,85,-59,POLISHED);v.box(-18,86,-68,18,89,-60,AIR)
    supported_stair(v,18,-65,21,-65,85,86,3,POLISHED)
    v.box(-4,86,-68,4,91,-60,AIR);v.box(-2,86,-70,2,89,-68,AIR)
    # Do not let the connecting deck bury the final two steps of either spiral.
    for cx,cz,b,t,r in ((-20,-64,39,85,9),(20,-64,39,86,9)):
        sx,sz=supported_spiral(v,cx,cz,b+1,t,r-4)
        v.box(sx,t+1,sz,sx,t+3,sz,AIR)
    # Real darkness-aware encounter rooms. PNX's native spawner explicitly
    # rejects EntityMob spawn when getFullLight(spawner)>7. Never put sentinels
    # beside the illuminated orb, forge lava, or open sky. The guardian pit and
    # two undercroft branches have opaque roofs, dark floors and real stairs.
    v.box(-12,-3,-9,12,-2,9,BRICKS)
    v.box(-12,-1,-9,12,7,9,BLACK);v.box(-10,-1,-7,10,5,7,AIR)
    v.box(-12,6,-9,12,8,9,BLACK)
    # Entry through the existing crypt staircase, no direct sky shaft.
    v.box(3,-1,-2,7,3,7,AIR);v.box(3,-2,-2,7,-2,7,BRICKS)
    supported_stair(v,5,9,5,-12,7,-14,5,BRICKS)
    v.box(-6,-1,-1,-4,-1,1,AIR);v.box(-7,-2,-2,-3,-2,2,GILDED)
    v.goal('lower guardian pit approach',5,1,2);v.goal('guardian arena flank',-3,-1,0)
    # Black ossuary remains dark: remove only the two authored lamps close
    # enough to suppress the skeleton spawner; distant lamps guide approach.
    for x,z in ((-10,-10),(10,-10)):
        v.set(x,-13,z,BRICKS)
    # East underforge — an enclosed sentinel vault with its own stair and ledge.
    v.box(58,18,-13,82,19,10,BRICKS);v.box(58,20,-13,82,28,10,BLACK)
    v.box(60,20,-11,80,26,8,AIR);v.box(58,27,-13,82,29,10,BLACK)
    supported_stair(v,76,15,76,-2,32,19,5,POLISHED)
    v.box(73,20,-4,79,23,-2,AIR);v.box(73,19,-4,79,19,-2,POLISHED)
    v.goal('underforge stair',76,33,15);v.goal('underforge guard chamber',71,20,-5)
    # West sealed archive: stone-vault prison floor underneath the library.
    v.box(-82,26,-11,-58,27,13,BRICKS);v.box(-82,28,-11,-58,36,13,BLACK)
    v.box(-80,28,-9,-60,34,11,AIR);v.box(-82,35,-11,-58,37,13,BLACK)
    supported_stair(v,-76,-13,-76,4,40,27,5,POLISHED)
    v.box(-78,28,4,-74,31,9,AIR);v.box(-78,27,4,-74,27,9,POLISHED)
    v.goal('archive prison stair',-76,41,-13);v.goal('sealed archive lower guard',-69,28,7)
    # Keep every real actor inside an accessible chamber; actual typed metadata added in composer.
    for x,y,z in CHESTS:v.set(x,y,z,'chest')
    for x,y,z in SPAWNERS:v.set(x,y,z,'mob_spawner')
    return v


def audit_guardian_darkness(v):
    """Conservative authored-light obstruction check, not a native light/spawn test.
    PNX source rejects EntityMob spawn when full light at the spawner exceeds 7.
    Treat unknown cells, glass, water, partial-tile cells and spawners as light
    transparent; any reachable emissive cell or direct sky column within seven
    steps fails the design. Native skylight/physics and player activation remain
    separate acceptance requirements.
    """
    from collections import deque
    transparent={'','air','mob_spawner','chest','lava','water','glass','red_stained_glass','orange_stained_glass','purple_stained_glass'}
    emitting={'sea_lantern','lava','glowstone','lantern','fire','soul_fire'}
    def name(x,y,z):return v.names[v.at(x,y,z)]
    report=[]
    for origin,entity in SPAWNERS.items():
        x,y,z=origin
        assert name(*origin)=='mob_spawner' and name(x,y-1,z) not in transparent,'invalid authored sentinel support'
        q=deque([(origin,0)]);seen={origin};issues=[]
        while q:
            (x,y,z),d=q.popleft()
            if name(x,y,z) in emitting:issues.append(('emitter',d,(x,y,z)))
            if all(name(x,h,z) in transparent for h in range(y+1,v.high+1)):issues.append(('direct_sky',d,(x,y,z)))
            if d==7:continue
            for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
                p=(x+dx,y+dy,z+dz)
                if p not in seen and (name(*p) in transparent or name(*p) in emitting):seen.add(p);q.append((p,d+1))
        report.append({'position':list(origin),'entity':entity,'reachable_light_cells':len(seen),'light_conflicts':issues,'passed':not issues})
    return report
